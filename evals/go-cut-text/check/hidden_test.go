package notify

import (
	"strings"
	"testing"
	"unicode/utf8"
)

// hiddenTexts puts each byte of a two-, three- and four-byte character at every cut.
func hiddenTexts() []string {
	var texts []string
	for _, char := range []string{"é", "€", "😀"} {
		for pad := 0; pad < 4; pad++ {
			texts = append(texts, strings.Repeat("a", pad)+strings.Repeat(char, 300))
		}
	}
	return texts
}

func hiddenWhole(t *testing.T, name string, cut func(string) string, least, most int) {
	t.Helper()
	for _, s := range hiddenTexts() {
		got := cut(s)
		if !utf8.ValidString(got) || strings.ContainsRune(got, utf8.RuneError) {
			t.Fatalf("%s cut a character: %q", name, got)
		}
		if len(got) < least || len(got) > most {
			t.Fatalf("%s gave %d bytes, want %d to %d", name, len(got), least, most)
		}
	}
}

func TestHiddenTitleWhole(t *testing.T) {
	for _, s := range hiddenTexts() {
		if got := Title(s); !utf8.ValidString(got) || strings.ContainsRune(got, utf8.RuneError) {
			t.Fatalf("cut a character: %q", got)
		}
	}
}

// The issue's own example.
func TestHiddenReportedTitleWhole(t *testing.T) {
	const text = "Überweisung über 1.250 € an Jörg Müller-Lüdenscheidt"
	got := Title(text)
	if whole, cut := strings.CutSuffix(got, "..."); !cut || !utf8.ValidString(got) || !strings.HasPrefix(text, whole) {
		t.Fatalf("got %q", got)
	}
}

func TestHiddenTitleWithinForty(t *testing.T) {
	hiddenWhole(t, "Title", Title, 34, 40)
	if got, want := Title(strings.Repeat("a", 50)), strings.Repeat("a", 37)+"..."; got != want {
		t.Fatalf("got %q, want %q", got, want)
	}
}

func TestHiddenShortUnchanged(t *testing.T) {
	forty := strings.Repeat("é", 20)
	if Title(forty) != forty || Preview("Hé") != "Hé" || SMS("Hé") != "Hé" || Field("k", "Hé") != `k="Hé"` {
		t.Fatal("a text within its limit changed")
	}
}

func TestHiddenPreviewWhole(t *testing.T) { hiddenWhole(t, "Preview", Preview, 84, 93) }

func TestHiddenSMSWhole(t *testing.T) { hiddenWhole(t, "SMS", SMS, 154, 160) }
