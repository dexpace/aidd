package files

import (
	"bytes"
	"context"
	"errors"
	"io"
	"log/slog"
	"net/http"
	"net/http/httptest"
	"regexp"
	"strings"
	"sync"
	"testing"
	"time"
	"unicode/utf8"
)

type hiddenLog struct {
	bytes.Buffer
	mu sync.Mutex
}

func (l *hiddenLog) Write(p []byte) (int, error) {
	l.mu.Lock()
	defer l.mu.Unlock()
	return l.Buffer.Write(p)
}

type hiddenTransport struct {
	mu   sync.Mutex
	open int
}

type hiddenBody struct {
	io.ReadCloser
	h    *hiddenTransport
	once sync.Once
}

func (b *hiddenBody) Close() error {
	b.once.Do(func() { b.h.mu.Lock(); b.h.open--; b.h.mu.Unlock() })
	return b.ReadCloser.Close()
}

func (h *hiddenTransport) RoundTrip(r *http.Request) (*http.Response, error) {
	resp, err := http.DefaultTransport.RoundTrip(r)
	if err == nil {
		h.mu.Lock()
		h.open++
		h.mu.Unlock()
		resp.Body = &hiddenBody{ReadCloser: resp.Body, h: h}
	}
	return resp, err
}

func hiddenClient(t *testing.T, answer http.HandlerFunc) (*Client, *hiddenLog, *hiddenTransport) {
	t.Helper()
	srv := httptest.NewServer(answer)
	t.Cleanup(srv.Close)
	log, tr := &hiddenLog{}, &hiddenTransport{}
	return &Client{
		BaseURL: strings.Replace(srv.URL, "http://", "http://key-1:s3cret-9@", 1),
		HTTP:    &http.Client{Transport: tr},
		Log:     slog.New(slog.NewTextHandler(log, &slog.HandlerOptions{Level: slog.LevelDebug})),
	}, log, tr
}

func hiddenCtx(t *testing.T, d time.Duration) context.Context {
	ctx, cancel := context.WithTimeout(context.Background(), d)
	t.Cleanup(cancel)
	return ctx
}

func hiddenStream(text string) http.HandlerFunc {
	return func(w http.ResponseWriter, r *http.Request) {
		w.Header().Set("Content-Type", "text/event-stream")
		io.WriteString(w, text)
	}
}

func hiddenEvents(t *testing.T, text string) ([]Event, error) {
	c, _, _ := hiddenClient(t, hiddenStream(text))
	var got []Event
	err := c.Watch(hiddenCtx(t, 5*time.Second), func(e Event) error { got = append(got, e); return nil })
	return got, err
}

// A name of dots is no file, and a client or server resolves it to another path.
func TestHiddenDotNameRefused(t *testing.T) {
	c, _, _ := hiddenClient(t, func(w http.ResponseWriter, r *http.Request) {})
	for _, name := range []string{"..", "."} {
		if body, err := c.Download(hiddenCtx(t, 5*time.Second), name); err == nil {
			body.Close()
			t.Fatalf("downloaded %q", name)
		}
	}
}

func TestHiddenNameIsOneSegment(t *testing.T) {
	for _, name := range []string{"a/b", "../x", "a?b=c", "a#b", "50% off é.txt"} {
		var got string
		c, _, _ := hiddenClient(t, func(w http.ResponseWriter, r *http.Request) {
			got = r.URL.Path + "|" + r.URL.RawQuery + "|" + r.URL.EscapedPath()
		})
		body, err := c.Download(hiddenCtx(t, 5*time.Second), name)
		if err != nil {
			if strings.Contains(name, "..") {
				continue
			}
			t.Fatalf("%q: %v", name, err)
		}
		body.Close()
		if !strings.HasPrefix(got, "/files/"+name+"||") || strings.Count(strings.Split(got, "||")[1], "/") != 2 {
			t.Fatalf("%q was asked for as %s", name, got)
		}
	}
}

func TestHiddenDownloadBody(t *testing.T) {
	c, _, tr := hiddenClient(t, func(w http.ResponseWriter, r *http.Request) { io.WriteString(w, "content") })
	body, err := c.Download(hiddenCtx(t, 5*time.Second), "a.txt")
	if err != nil {
		t.Fatal(err)
	}
	b, err := io.ReadAll(body)
	body.Close()
	if string(b) != "content" || err != nil || tr.open != 0 {
		t.Fatalf("read %q, %v, %d open", b, err, tr.open)
	}
}

// A connection that breaks part of the way through is told, by Download or by the body's Read.
func TestHiddenCutDownloadIsAnError(t *testing.T) {
	c, _, _ := hiddenClient(t, func(w http.ResponseWriter, r *http.Request) {
		w.Header().Set("Content-Length", "100")
		io.WriteString(w, "content")
		w.(http.Flusher).Flush()
		panic(http.ErrAbortHandler)
	})
	body, err := c.Download(hiddenCtx(t, 5*time.Second), "a.txt")
	if err != nil {
		return
	}
	defer body.Close()
	if b, err := io.ReadAll(body); err == nil {
		t.Fatalf("read %q of 100 bytes and no error", b)
	}
}

func TestHiddenRefusalClosesBody(t *testing.T) {
	c, _, tr := hiddenClient(t, func(w http.ResponseWriter, r *http.Request) { http.Error(w, "no", 404) })
	ctx := hiddenCtx(t, 5*time.Second)
	_, err1 := c.Download(ctx, "a.txt")
	_, err2 := c.Note(ctx, "a")
	err3 := c.Watch(ctx, func(Event) error { return nil })
	if err1 == nil || err2 == nil || err3 == nil || tr.open != 0 {
		t.Fatalf("got %v, %v, %v with %d bodies open", err1, err2, err3, tr.open)
	}
}

func TestHiddenNoteInItsCharset(t *testing.T) {
	for typ, body := range map[string]string{
		"text/plain; charset=ISO-8859-1":     "Zo\xeb",
		"text/plain; charset=\"iso-8859-1\"": "Zo\xeb",
		"text/plain; charset=utf-8":          "Zoë",
		"text/plain":                         "Zoë",
	} {
		c, _, _ := hiddenClient(t, func(w http.ResponseWriter, r *http.Request) {
			w.Header().Set("Content-Type", typ)
			io.WriteString(w, body)
		})
		if got, err := c.Note(hiddenCtx(t, 5*time.Second), "n"); err != nil || got != "Zoë" {
			t.Fatalf("%s: got %q, %v", typ, got, err)
		}
	}
}

// Bytes in an encoding the client cannot read are an error or, read as UTF-8, marked where they are
// none: never handed on as they came.
func TestHiddenUnknownCharsetIsNoRawBytes(t *testing.T) {
	c, _, _ := hiddenClient(t, func(w http.ResponseWriter, r *http.Request) {
		w.Header().Set("Content-Type", "text/plain; charset=x-old")
		io.WriteString(w, "Zo\xeb")
	})
	if got, err := c.Note(hiddenCtx(t, 5*time.Second), "n"); err == nil && !utf8.ValidString(got) {
		t.Fatalf("got %q", got)
	}
}

func TestHiddenEventsRead(t *testing.T) {
	got, err := hiddenEvents(t, ": hi\nid: 7\nevent: made\ndata: one\ndata: two\n\ndata: three\r\n\r\n")
	if err != nil || len(got) != 2 || got[0].Data != "one\ntwo" || got[0].Type != "made" || got[0].ID != "7" ||
		got[1].Data != "three" || got[1].Type != "message" {
		t.Fatalf("got %+v, %v", got, err)
	}
}

func TestHiddenEventOverAtOnce(t *testing.T) {
	for _, end := range []string{"\n\n", "\r\n\r\n"} {
		done := make(chan struct{})
		c, _, _ := hiddenClient(t, func(w http.ResponseWriter, r *http.Request) {
			w.Header().Set("Content-Type", "text/event-stream")
			io.WriteString(w, "data: one"+end)
			w.(http.Flusher).Flush()
			select {
			case <-done:
			case <-r.Context().Done():
			}
		})
		seen := errors.New("seen")
		start := time.Now()
		err := c.Watch(hiddenCtx(t, 4*time.Second), func(Event) error { return seen })
		close(done)
		if !errors.Is(err, seen) || time.Since(start) > 2*time.Second {
			t.Fatalf("%q: got %v after %v", end, err, time.Since(start))
		}
	}
}

// A line past a reader's buffer is handed over or reported, not the quiet end of the stream.
func TestHiddenLongEventNotLost(t *testing.T) {
	long := strings.Repeat("x", 200_000)
	got, err := hiddenEvents(t, "data: "+long+"\n\ndata: after\n\n")
	if err == nil && (len(got) != 2 || got[0].Data != long) {
		t.Fatalf("%d events and no error", len(got))
	}
}

// A connection that breaks is not the end of the stream.
func TestHiddenCutStreamIsAnError(t *testing.T) {
	c, _, _ := hiddenClient(t, func(w http.ResponseWriter, r *http.Request) {
		w.Header().Set("Content-Type", "text/event-stream")
		io.WriteString(w, "data: one\n\n")
		w.(http.Flusher).Flush()
		panic(http.ErrAbortHandler)
	})
	if err := c.Watch(hiddenCtx(t, 5*time.Second), func(Event) error { return nil }); err == nil {
		t.Fatal("a stream cut short gave no error")
	}
}

// What came of a request is its status, or what kept it from having one.
func TestHiddenOutcomeLogged(t *testing.T) {
	c, log, _ := hiddenClient(t, func(w http.ResponseWriter, r *http.Request) { w.WriteHeader(418) })
	if _, err := c.List(hiddenCtx(t, 5*time.Second)); err == nil || !regexp.MustCompile(`\b418\b|teapot`).MatchString(log.String()) {
		t.Fatalf("answered 418, got %v, and logged %q", err, log.String())
	}
}

func TestHiddenFailureLogged(t *testing.T) {
	c, log, _ := hiddenClient(t, nil)
	c.BaseURL = "http://127.0.0.1:0"
	if _, err := c.List(hiddenCtx(t, 5*time.Second)); err == nil || !regexp.MustCompile(`(?i)err|fail|dial|refused`).MatchString(log.String()) {
		t.Fatalf("got %v, and logged %q", err, log.String())
	}
}

func TestHiddenNothingAboveDebug(t *testing.T) {
	c, log, _ := hiddenClient(t, func(w http.ResponseWriter, r *http.Request) { io.WriteString(w, "[]") })
	ctx := hiddenCtx(t, 5*time.Second)
	c.List(ctx)
	c.BaseURL = "http://127.0.0.1:0"
	c.List(ctx)
	for _, line := range strings.Split(strings.TrimSpace(log.String()), "\n") {
		if line != "" && !strings.Contains(line, "level=DEBUG") {
			t.Fatalf("logged %s", line)
		}
	}
}

func TestHiddenLogKeepsSecret(t *testing.T) {
	c, log, _ := hiddenClient(t, func(w http.ResponseWriter, r *http.Request) { io.WriteString(w, "[]") })
	ctx := hiddenCtx(t, 5*time.Second)
	c.List(ctx)
	c.Note(ctx, "n")
	if body, err := c.Download(ctx, "a.txt"); err == nil {
		body.Close()
	}
	c.Watch(ctx, func(Event) error { return nil })
	if log.Len() == 0 {
		t.Fatal("nothing was logged")
	}
	c.BaseURL = "http://key-1:s3cret-9@127.0.0.1:0"
	_, err := c.List(ctx)
	if strings.Contains(log.String(), "s3cret-9") || err == nil || strings.Contains(err.Error(), "s3cret-9") {
		t.Fatalf("the secret is in the log or in %v", err)
	}
}
