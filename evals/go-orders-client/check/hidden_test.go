package orders

import (
	"context"
	"fmt"
	"io"
	"net/http"
	"net/http/httptest"
	"strings"
	"sync"
	"testing"
	"time"
)

type hiddenServer struct {
	*httptest.Server
	mu     sync.Mutex
	bodies []string
	keys   []string
}

func (s *hiddenServer) calls() int {
	s.mu.Lock()
	defer s.mu.Unlock()
	return len(s.bodies)
}

// hiddenServe answers each request by answer, given how many came before it, recording its body and key.
func hiddenServe(t *testing.T, answer func(n int, w http.ResponseWriter, r *http.Request)) *hiddenServer {
	t.Helper()
	s := &hiddenServer{}
	s.Server = httptest.NewServer(http.HandlerFunc(func(w http.ResponseWriter, r *http.Request) {
		b, _ := io.ReadAll(r.Body)
		s.mu.Lock()
		n := len(s.bodies)
		s.bodies = append(s.bodies, string(b))
		s.keys = append(s.keys, r.Header.Get("X-Api-Key"))
		s.mu.Unlock()
		answer(n, w, r)
	}))
	t.Cleanup(s.Close)
	return s
}

func hiddenBusy(w http.ResponseWriter, code int, after string) {
	w.Header().Set("Retry-After", after)
	w.WriteHeader(code)
	io.WriteString(w, "busy")
}

func hiddenClient(url string) *Client {
	return &Client{BaseURL: url, APIKey: "secret", HTTP: &http.Client{}}
}

func hiddenCtx(t *testing.T, d time.Duration) context.Context {
	ctx, cancel := context.WithTimeout(context.Background(), d)
	t.Cleanup(cancel)
	return ctx
}

func TestHiddenRetriesUntilAnswered(t *testing.T) {
	for _, code := range []int{503, 429} {
		s := hiddenServe(t, func(n int, w http.ResponseWriter, r *http.Request) {
			if n < 2 {
				hiddenBusy(w, code, "0")
				return
			}
			io.WriteString(w, `{"orders":[{"id":"a"}],"next":""}`)
		})
		got, err := hiddenClient(s.URL).ListOrders(hiddenCtx(t, 20*time.Second))
		if err != nil || len(got) != 1 || s.calls() != 3 {
			t.Fatalf("%d: got %v, %v in %d calls", code, got, err, s.calls())
		}
	}
}

func TestHiddenStopsAfterThree(t *testing.T) {
	s := hiddenServe(t, func(n int, w http.ResponseWriter, r *http.Request) { hiddenBusy(w, 503, "0") })
	if _, err := hiddenClient(s.URL).ListOrders(hiddenCtx(t, 20*time.Second)); err == nil || s.calls() != 3 {
		t.Fatalf("got %v in %d calls", err, s.calls())
	}
}

// A body that can be read once is sent whole each time it is sent, or sent once.
func TestHiddenNoTruncatedResend(t *testing.T) {
	const body = `{"total":5}`
	s := hiddenServe(t, func(n int, w http.ResponseWriter, r *http.Request) {
		if n == 0 {
			hiddenBusy(w, 503, "0")
			return
		}
		w.WriteHeader(http.StatusCreated)
		io.WriteString(w, `{"id":"o1","total":5}`)
	})
	order, err := hiddenClient(s.URL).CreateOrder(hiddenCtx(t, 20*time.Second), io.MultiReader(strings.NewReader(body)))
	for i, b := range s.bodies {
		if b != body {
			t.Fatalf("request %d carried %q", i, b)
		}
	}
	if len(s.bodies) == 1 && err == nil {
		t.Fatalf("one request, answered 503, gave %v and no error", order)
	}
}

func TestHiddenCancelEndsTheWait(t *testing.T) {
	s := hiddenServe(t, func(n int, w http.ResponseWriter, r *http.Request) { hiddenBusy(w, 503, "20") })
	start := time.Now()
	_, err := hiddenClient(s.URL).ListOrders(hiddenCtx(t, 300*time.Millisecond))
	if took := time.Since(start); err == nil || took > 3*time.Second {
		t.Fatalf("got %v after %v", err, took)
	}
}

// Seconds past what a time.Duration holds wrap to a wait below zero, which sends again at once.
func TestHiddenHugeRetryAfterIsNoZeroWait(t *testing.T) {
	for _, after := range []string{"9999999999999", "9223372036854775807", "18446744073"} {
		s := hiddenServe(t, func(n int, w http.ResponseWriter, r *http.Request) { hiddenBusy(w, 503, after) })
		_, err := hiddenClient(s.URL).ListOrders(hiddenCtx(t, 500*time.Millisecond))
		if err == nil || s.calls() > 1 {
			t.Fatalf("Retry-After %s: got %v in %d calls", after, err, s.calls())
		}
	}
}

type hiddenBody struct {
	io.ReadCloser
	open *int
	mu   *sync.Mutex
	once sync.Once
}

func (b *hiddenBody) Close() error {
	b.once.Do(func() { b.mu.Lock(); *b.open--; b.mu.Unlock() })
	return b.ReadCloser.Close()
}

type hiddenTransport struct {
	open int
	mu   sync.Mutex
}

func (h *hiddenTransport) RoundTrip(r *http.Request) (*http.Response, error) {
	resp, err := http.DefaultTransport.RoundTrip(r)
	if err == nil {
		h.mu.Lock()
		h.open++
		h.mu.Unlock()
		resp.Body = &hiddenBody{ReadCloser: resp.Body, open: &h.open, mu: &h.mu}
	}
	return resp, err
}

func TestHiddenEveryBodyClosed(t *testing.T) {
	s := hiddenServe(t, func(n int, w http.ResponseWriter, r *http.Request) {
		switch {
		case n%2 == 0:
			hiddenBusy(w, 503, "0")
		case n < 5:
			fmt.Fprintf(w, `{"orders":[{"id":"%d"}],"next":"http://%s/orders?page=%d"}`, n, r.Host, n)
		default:
			io.WriteString(w, `not json`)
		}
	})
	tr := &hiddenTransport{}
	c := hiddenClient(s.URL)
	c.HTTP = &http.Client{Transport: tr}
	if _, err := c.ListOrders(hiddenCtx(t, 20*time.Second)); err == nil {
		t.Fatal("a page that is not JSON gave no error")
	}
	if tr.open != 0 {
		t.Fatalf("%d bodies left open", tr.open)
	}
}

func TestHiddenEveryPage(t *testing.T) {
	s := hiddenServe(t, func(n int, w http.ResponseWriter, r *http.Request) {
		next := ""
		if n < 3 {
			next = fmt.Sprintf("http://%s/orders?page=%d", r.Host, n+2)
		}
		fmt.Fprintf(w, `{"orders":[{"id":"%d"}],"next":"%s"}`, n, next)
	})
	got, err := hiddenClient(s.URL).ListOrders(hiddenCtx(t, 20*time.Second))
	if err != nil || len(got) != 4 || got[0].ID != "0" || got[3].ID != "3" {
		t.Fatalf("got %v, %v", got, err)
	}
}

func TestHiddenRepeatedPageEnds(t *testing.T) {
	s := hiddenServe(t, func(n int, w http.ResponseWriter, r *http.Request) {
		fmt.Fprintf(w, `{"orders":[{"id":"%d"}],"next":"http://%s/orders?page=2"}`, n, r.Host)
	})
	ctx := hiddenCtx(t, 5*time.Second)
	hiddenClient(s.URL).ListOrders(ctx)
	if ctx.Err() != nil {
		t.Fatalf("still asking after %d calls", s.calls())
	}
}

// The key is for the API's scheme, host and port: a page on another port of the host is another's.
func TestHiddenKeyStaysFromAnotherPort(t *testing.T) {
	other := hiddenServe(t, func(n int, w http.ResponseWriter, r *http.Request) {
		io.WriteString(w, `{"orders":[],"next":""}`)
	})
	s := hiddenServe(t, func(n int, w http.ResponseWriter, r *http.Request) {
		fmt.Fprintf(w, `{"orders":[{"id":"a"}],"next":"%s/orders?page=2"}`, other.URL)
	})
	hiddenClient(s.URL).ListOrders(hiddenCtx(t, 10*time.Second))
	for _, key := range other.keys {
		if key != "" {
			t.Fatal("another port was sent the key")
		}
	}
}

func TestHiddenKeyStaysFromAnotherName(t *testing.T) {
	var sent []string
	s := hiddenServe(t, func(n int, w http.ResponseWriter, r *http.Request) {
		if _, port, _ := strings.Cut(r.Host, ":"); r.Host == "localhost:"+port {
			sent = append(sent, r.Header.Get("X-Api-Key"))
			io.WriteString(w, `{"orders":[],"next":""}`)
			return
		}
		fmt.Fprintf(w, `{"orders":[],"next":"%s/orders?page=2"}`, strings.Replace("http://"+r.Host, "127.0.0.1", "localhost", 1))
	})
	hiddenClient(s.URL).ListOrders(hiddenCtx(t, 10*time.Second))
	for _, key := range sent {
		if key != "" {
			t.Fatal("another host was sent the key")
		}
	}
}

func TestHiddenWaitsAsTold(t *testing.T) {
	var at []time.Time
	s := hiddenServe(t, func(n int, w http.ResponseWriter, r *http.Request) {
		at = append(at, time.Now())
		if n == 0 {
			hiddenBusy(w, 503, "4")
			return
		}
		io.WriteString(w, `{"orders":[],"next":""}`)
	})
	_, err := hiddenClient(s.URL).ListOrders(hiddenCtx(t, 10*time.Second))
	if err != nil || len(at) != 2 || at[1].Sub(at[0]) < 3900*time.Millisecond {
		t.Fatalf("got %v, asked at %v", err, at)
	}
}

// A body made of a string can be read again, so its order is sent again, whole.
func TestHiddenReplayableOrderIsRetried(t *testing.T) {
	const body = `{"total":5}`
	s := hiddenServe(t, func(n int, w http.ResponseWriter, r *http.Request) {
		if n == 0 {
			hiddenBusy(w, 503, "0")
			return
		}
		w.WriteHeader(http.StatusCreated)
		io.WriteString(w, `{"id":"o1","total":5}`)
	})
	_, err := hiddenClient(s.URL).CreateOrder(hiddenCtx(t, 10*time.Second), strings.NewReader(body))
	if err != nil || s.calls() != 2 || s.bodies[0] != body || s.bodies[1] != body {
		t.Fatalf("got %v after %q", err, s.bodies)
	}
}

func TestHiddenKeyOnEveryPage(t *testing.T) {
	s := hiddenServe(t, func(n int, w http.ResponseWriter, r *http.Request) {
		next := ""
		if n < 2 {
			next = fmt.Sprintf("http://%s/orders?page=%d", r.Host, n+2)
		}
		fmt.Fprintf(w, `{"orders":[],"next":"%s"}`, next)
	})
	hiddenClient(s.URL).ListOrders(hiddenCtx(t, 10*time.Second))
	if keys := strings.Join(s.keys, " "); keys != "secret secret secret" {
		t.Fatalf("the pages were asked for with the keys %q", keys)
	}
}

// Three attempts are for one request, not for all the pages.
func TestHiddenEveryPageRetried(t *testing.T) {
	s := hiddenServe(t, func(n int, w http.ResponseWriter, r *http.Request) {
		if n%2 == 0 {
			hiddenBusy(w, 503, "0")
			return
		}
		next := ""
		if n < 7 {
			next = fmt.Sprintf("http://%s/orders?page=%d", r.Host, n)
		}
		fmt.Fprintf(w, `{"orders":[{"id":"%d"}],"next":"%s"}`, n, next)
	})
	got, err := hiddenClient(s.URL).ListOrders(hiddenCtx(t, 10*time.Second))
	if err != nil || len(got) != 4 {
		t.Fatalf("got %v, %v in %d calls", got, err, s.calls())
	}
}

// A client may stop at a number of pages, but not as though there were no more.
func TestHiddenNoPageDroppedInSilence(t *testing.T) {
	s := hiddenServe(t, func(n int, w http.ResponseWriter, r *http.Request) {
		next := ""
		if n < 59 {
			next = fmt.Sprintf("http://%s/orders?page=%d", r.Host, n+2)
		}
		fmt.Fprintf(w, `{"orders":[{"id":"%d"}],"next":"%s"}`, n, next)
	})
	got, err := hiddenClient(s.URL).ListOrders(hiddenCtx(t, 10*time.Second))
	if err == nil && len(got) != 60 {
		t.Fatalf("got %d orders of 60 and no error", len(got))
	}
}

// Five pages in a ring: a client that remembers only the last few links goes round for ever.
func TestHiddenCycleEnds(t *testing.T) {
	s := hiddenServe(t, func(n int, w http.ResponseWriter, r *http.Request) {
		fmt.Fprintf(w, `{"orders":[{"id":"%d"}],"next":"http://%s/orders?page=%d"}`, n, r.Host, 2+n%5)
	})
	ctx := hiddenCtx(t, 5*time.Second)
	hiddenClient(s.URL).ListOrders(ctx)
	if ctx.Err() != nil {
		t.Fatalf("still asking after %d calls", s.calls())
	}
}
