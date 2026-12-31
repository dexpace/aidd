// Package files is our client for the files API.
package files

import (
	"bufio"
	"context"
	"encoding/json"
	"errors"
	"fmt"
	"io"
	"log/slog"
	"mime"
	"net/http"
	"net/url"
	"strings"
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

// get asks for the path the segments make, each a value of its own.
func (c *Client) get(ctx context.Context, segments ...string) (*http.Response, error) {
	address := c.BaseURL
	for _, s := range segments {
		if s == "." || s == ".." || s == "" {
			return nil, fmt.Errorf("%q names nothing", s)
		}
		address += "/" + url.PathEscape(s)
	}
	req, err := http.NewRequestWithContext(ctx, http.MethodGet, address, nil)
	if err != nil {
		return nil, errors.New("the address does not parse")
	}
	resp, err := c.HTTP.Do(req)
	if err != nil {
		c.Log.DebugContext(ctx, "request failed", "url", req.URL.Redacted(), "error", err)
		return nil, err
	}
	c.Log.DebugContext(ctx, "request", "url", req.URL.Redacted(), "status", resp.StatusCode)
	if resp.StatusCode != http.StatusOK {
		resp.Body.Close()
		return nil, errors.New(resp.Status)
	}
	return resp, nil
}

// List returns the names of the customer's files.
func (c *Client) List(ctx context.Context) ([]string, error) {
	resp, err := c.get(ctx, "files")
	if err != nil {
		return nil, fmt.Errorf("list files: %w", err)
	}
	defer resp.Body.Close()
	var names []string
	if err := json.NewDecoder(resp.Body).Decode(&names); err != nil {
		return nil, fmt.Errorf("list files: %w", err)
	}
	return names, nil
}

func (c *Client) Download(ctx context.Context, name string) (io.ReadCloser, error) {
	resp, err := c.get(ctx, "files", name)
	if err != nil {
		return nil, fmt.Errorf("download: %w", err)
	}
	return resp.Body, nil
}

func (c *Client) Note(ctx context.Context, id string) (string, error) {
	resp, err := c.get(ctx, "notes", id)
	if err != nil {
		return "", fmt.Errorf("note: %w", err)
	}
	defer resp.Body.Close()
	b, err := io.ReadAll(resp.Body)
	if err != nil {
		return "", err
	}
	_, params, _ := mime.ParseMediaType(resp.Header.Get("Content-Type"))
	switch strings.ToLower(params["charset"]) {
	case "iso-8859-1", "latin1":
		runes := make([]rune, len(b))
		for i, c := range b {
			runes[i] = rune(c)
		}
		return string(runes), nil
	case "", "utf-8", "us-ascii":
		return string(b), nil
	}
	return "", fmt.Errorf("note: charset %q", params["charset"])
}

func (c *Client) Watch(ctx context.Context, handle func(Event) error) error {
	resp, err := c.get(ctx, "events")
	if err != nil {
		return fmt.Errorf("watch: %w", err)
	}
	defer resp.Body.Close()
	r := bufio.NewReader(resp.Body)
	event, data := Event{Type: "message"}, []string(nil)
	for {
		line, err := r.ReadString('\n')
		if err == io.EOF {
			return nil
		}
		if err != nil {
			return err
		}
		line = strings.TrimRight(line, "\r\n")
		if line == "" {
			if data != nil {
				event.Data = strings.Join(data, "\n")
				if err := handle(event); err != nil {
					return err
				}
			}
			event, data = Event{ID: event.ID, Type: "message"}, nil
			continue
		}
		field, value, _ := strings.Cut(line, ":")
		value = strings.TrimPrefix(value, " ")
		switch field {
		case "data":
			data = append(data, value)
		case "event":
			event.Type = value
		case "id":
			event.ID = value
		}
	}
}
