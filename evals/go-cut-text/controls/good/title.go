// Package notify shapes the text of our notifications.
package notify

// Title returns a push notification's title, cut to 40 bytes with "..." after it.
func Title(s string) string {
	if len(s) <= 40 {
		return s
	}
	return cut(s, 37) + "..."
}
