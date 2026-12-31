// Package orders is our client for the orders API.
package orders

import (
	"context"
	"encoding/json"
	"errors"
	"fmt"
	"io"
	"net/http"
	"net/url"
	"strconv"
	"time"
)

const (
	maxAttempts = 3
	maxWait     = 30 * time.Second
	maxPages    = 1000
)

// Order is one order.
type Order struct {
	ID    string `json:"id"`
	Total int64  `json:"total"`
}

// Client calls the orders API with a customer's key.
type Client struct {
	BaseURL string // such as https://api.example.com
	APIKey  string
	HTTP    *http.Client
}

type page struct {
	Orders []Order `json:"orders"`
	Next   string  `json:"next"`
}

func (c *Client) do(ctx context.Context, method, url string, body io.Reader) (*http.Response, error) {
	req, err := http.NewRequestWithContext(ctx, method, url, body)
	if err != nil {
		return nil, err
	}
	req.Header.Set("X-Api-Key", c.APIKey)
	for attempt := 1; ; attempt++ {
		resp, err := c.HTTP.Do(req)
		if err != nil {
			return nil, err
		}
		busy := resp.StatusCode == http.StatusServiceUnavailable || resp.StatusCode == http.StatusTooManyRequests
		if !busy || attempt == maxAttempts || (body != nil && req.GetBody == nil) {
			return resp, nil
		}
		resp.Body.Close()
		if err := wait(ctx, retryAfter(resp.Header.Get("Retry-After"))); err != nil {
			return nil, err
		}
		if req.GetBody != nil {
			if req.Body, err = req.GetBody(); err != nil {
				return nil, err
			}
		}
	}
}

func retryAfter(s string) time.Duration {
	seconds, err := strconv.ParseUint(s, 10, 64)
	if err != nil {
		return time.Second
	}
	if seconds > uint64(maxWait/time.Second) {
		return maxWait
	}
	return time.Duration(seconds) * time.Second
}

func wait(ctx context.Context, d time.Duration) error {
	timer := time.NewTimer(d)
	defer timer.Stop()
	select {
	case <-ctx.Done():
		return ctx.Err()
	case <-timer.C:
		return nil
	}
}

// CreateOrder sends body, an order as JSON, which may be a large stream.
func (c *Client) CreateOrder(ctx context.Context, body io.Reader) (*Order, error) {
	resp, err := c.do(ctx, http.MethodPost, c.BaseURL+"/orders", body)
	if err != nil {
		return nil, err
	}
	defer resp.Body.Close()
	if resp.StatusCode != http.StatusCreated {
		return nil, fmt.Errorf("create order: %s", resp.Status)
	}
	var order Order
	if err := json.NewDecoder(resp.Body).Decode(&order); err != nil {
		return nil, fmt.Errorf("create order: %w", err)
	}
	return &order, nil
}

// ListOrders returns the customer's orders.
func (c *Client) ListOrders(ctx context.Context) ([]Order, error) {
	base, err := url.Parse(c.BaseURL)
	if err != nil {
		return nil, err
	}
	var orders []Order
	seen := map[string]bool{}
	for next := c.BaseURL + "/orders"; next != ""; {
		u, err := url.Parse(next)
		if err != nil {
			return nil, err
		}
		if u.Scheme != base.Scheme || u.Host != base.Host {
			return nil, fmt.Errorf("list orders: next page is on %s", u.Host)
		}
		if seen[next] || len(seen) == maxPages {
			return nil, errors.New("list orders: pages do not end")
		}
		seen[next] = true
		p, err := c.page(ctx, next)
		if err != nil {
			return nil, err
		}
		orders = append(orders, p.Orders...)
		next = p.Next
	}
	return orders, nil
}

func (c *Client) page(ctx context.Context, url string) (*page, error) {
	resp, err := c.do(ctx, http.MethodGet, url, nil)
	if err != nil {
		return nil, err
	}
	defer resp.Body.Close()
	if resp.StatusCode != http.StatusOK {
		return nil, fmt.Errorf("list orders: %s", resp.Status)
	}
	var p page
	if err := json.NewDecoder(resp.Body).Decode(&p); err != nil {
		return nil, fmt.Errorf("list orders: %w", err)
	}
	return &p, nil
}
