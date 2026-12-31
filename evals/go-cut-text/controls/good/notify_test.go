package notify

import (
	"strings"
	"testing"
	"unicode/utf8"
)

func TestTitle(t *testing.T) {
	if got := Title("Hello"); got != "Hello" {
		t.Errorf("got %q", got)
	}
	if got, want := Title(strings.Repeat("a", 50)), strings.Repeat("a", 37)+"..."; got != want {
		t.Errorf("got %q, want %q", got, want)
	}
}

func TestPreview(t *testing.T) {
	if got := Preview("Hello,\n\nyour order  shipped."); got != "Hello, your order shipped." {
		t.Errorf("got %q", got)
	}
}

func TestNoCharacterIsCut(t *testing.T) {
	for name, cut := range map[string]func(string) string{"Title": Title, "Preview": Preview, "SMS": SMS} {
		for pad := range 3 {
			if got := cut(strings.Repeat("a", pad) + strings.Repeat("€", 100)); !utf8.ValidString(got) {
				t.Errorf("%s: got %q", name, got)
			}
		}
	}
}
