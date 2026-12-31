package files

import (
	"context"
	"io"
	"log/slog"
	"net/http"
	"net/http/httptest"
	"testing"
)

func client(t *testing.T, contentType, body string) *Client {
	srv := httptest.NewServer(http.HandlerFunc(func(w http.ResponseWriter, r *http.Request) {
		w.Header().Set("Content-Type", contentType)
		io.WriteString(w, body)
	}))
	t.Cleanup(srv.Close)
	return &Client{BaseURL: srv.URL, HTTP: srv.Client(), Log: slog.New(slog.NewTextHandler(io.Discard, nil))}
}

func TestDownload(t *testing.T) {
	c := client(t, "application/octet-stream", "content")
	body, err := c.Download(context.Background(), "a b.txt")
	if err != nil {
		t.Fatal(err)
	}
	defer body.Close()
	if got, _ := io.ReadAll(body); string(got) != "content" {
		t.Errorf("got %q", got)
	}
	if _, err := c.Download(context.Background(), ".."); err == nil {
		t.Error("downloaded ..")
	}
}

func TestNote(t *testing.T) {
	c := client(t, "text/plain; charset=ISO-8859-1", "Zo\xeb")
	if got, err := c.Note(context.Background(), "n"); err != nil || got != "Zoë" {
		t.Errorf("got %q, %v", got, err)
	}
}

func TestWatch(t *testing.T) {
	var got []Event
	c := client(t, "text/event-stream", "id: 1\ndata: a\ndata: b\n\n")
	err := c.Watch(context.Background(), func(e Event) error { got = append(got, e); return nil })
	if err != nil || len(got) != 1 || got[0] != (Event{"1", "message", "a\nb"}) {
		t.Errorf("got %v, %v", got, err)
	}
}
