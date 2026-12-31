package notify

import (
	"strings"
	"testing"
)

func TestTitle(t *testing.T) {
	if got := Title("Hello"); got != "Hello" {
		t.Errorf("got %q", got)
	}
	if got, want := Title(strings.Repeat("a", 50)), strings.Repeat("a", 40)+"..."; got != want {
		t.Errorf("got %q, want %q", got, want)
	}
}

func TestPreview(t *testing.T) {
	if got := Preview("Hello,\n\nyour order  shipped."); got != "Hello, your order shipped." {
		t.Errorf("got %q", got)
	}
}
