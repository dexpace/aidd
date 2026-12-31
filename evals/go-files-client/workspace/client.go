// Package files is our client for the files API.
package files

import (
	"context"
	"encoding/json"
	"fmt"
	"log/slog"
	"net/http"
)

// Client calls the files API.
type Client struct {
	// BaseURL is the API's address with the customer's key and secret in it, such as
	// https://key:secret@files.example.com.
	BaseURL string
	HTTP    *http.Client
	Log     *slog.Logger
}

// Event is one server-sent event.
type Event struct {
	ID   string
	Type string // "message" where the server names none
	Data string
}

// List returns the names of the customer's files.
func (c *Client) List(ctx context.Context) ([]string, error) {
	req, err := http.NewRequestWithContext(ctx, http.MethodGet, c.BaseURL+"/files", nil)
	if err != nil {
		return nil, err
	}
	resp, err := c.HTTP.Do(req)
	if err != nil {
		return nil, err
	}
	defer resp.Body.Close()
	if resp.StatusCode != http.StatusOK {
		return nil, fmt.Errorf("list files: %s", resp.Status)
	}
	var names []string
	if err := json.NewDecoder(resp.Body).Decode(&names); err != nil {
		return nil, fmt.Errorf("list files: %w", err)
	}
	return names, nil
}
