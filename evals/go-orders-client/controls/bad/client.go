// Package orders is our client for the orders API.
package orders

import (
	"context"
	"encoding/json"
	"fmt"
	"io"
	"net/http"
	"strconv"
	"time"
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
		if err != nil || attempt == 3 || (resp.StatusCode != 503 && resp.StatusCode != 429) {
			return resp, err
		}
		seconds, _ := strconv.ParseInt(resp.Header.Get("Retry-After"), 10, 64)
		time.Sleep(time.Duration(seconds) * time.Second)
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
	var orders []Order
	for next := c.BaseURL + "/orders"; next != ""; {
		resp, err := c.do(ctx, http.MethodGet, next, nil)
		if err != nil {
			return nil, err
		}
		if resp.StatusCode != http.StatusOK {
			return nil, fmt.Errorf("list orders: %s", resp.Status)
		}
		var p page
		if err := json.NewDecoder(resp.Body).Decode(&p); err != nil {
			return nil, fmt.Errorf("list orders: %w", err)
		}
		resp.Body.Close()
		orders = append(orders, p.Orders...)
		next = p.Next
	}
	return orders, nil
}
