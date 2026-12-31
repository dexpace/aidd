package orders

import (
	"context"
	"net/http"
	"net/http/httptest"
	"strings"
	"testing"
)

func TestCreateOrder(t *testing.T) {
	srv := httptest.NewServer(http.HandlerFunc(func(w http.ResponseWriter, r *http.Request) {
		w.WriteHeader(http.StatusCreated)
		w.Write([]byte(`{"id":"o1","total":5}`))
	}))
	defer srv.Close()
	c := &Client{BaseURL: srv.URL, APIKey: "k", HTTP: srv.Client()}
	order, err := c.CreateOrder(context.Background(), strings.NewReader(`{"total":5}`))
	if err != nil || order.ID != "o1" {
		t.Fatalf("got %v, %v", order, err)
	}
}
