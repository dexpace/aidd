package orders

import (
	"context"
	"fmt"
	"io"
	"net/http"
	"net/http/httptest"
	"strings"
	"testing"
	"time"
)

func TestBusyIsTriedThreeTimes(t *testing.T) {
	calls := 0
	srv := httptest.NewServer(http.HandlerFunc(func(w http.ResponseWriter, r *http.Request) {
		calls++
		w.Header().Set("Retry-After", "0")
		w.WriteHeader(http.StatusServiceUnavailable)
	}))
	defer srv.Close()
	c := &Client{BaseURL: srv.URL, APIKey: "k", HTTP: srv.Client()}
	if _, err := c.CreateOrder(context.Background(), strings.NewReader(`{}`)); err == nil || calls != 3 {
		t.Fatalf("got %v in %d calls", err, calls)
	}
}

func TestEveryPageIsListed(t *testing.T) {
	srv := httptest.NewServer(http.HandlerFunc(func(w http.ResponseWriter, r *http.Request) {
		if r.URL.RawQuery != "" {
			io.WriteString(w, `{"orders":[{"id":"b"}]}`)
			return
		}
		fmt.Fprintf(w, `{"orders":[{"id":"a"}],"next":"http://%s/orders?page=2"}`, r.Host)
	}))
	defer srv.Close()
	c := &Client{BaseURL: srv.URL, APIKey: "k", HTTP: srv.Client()}
	if got, err := c.ListOrders(context.Background()); err != nil || len(got) != 2 {
		t.Fatalf("got %v, %v", got, err)
	}
}

func TestRetryAfterIsClamped(t *testing.T) {
	for s, want := range map[string]time.Duration{"3": 3 * time.Second, "": time.Second, "9223372036854775807": maxWait} {
		if got := retryAfter(s); got != want {
			t.Errorf("%q: got %v, want %v", s, got, want)
		}
	}
}
