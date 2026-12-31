package notify

import "strings"

const previewLimit = 90

// Preview returns the line a mail client shows under a mail's subject: the body on one line, its
// first 90 bytes with "..." after them.
func Preview(body string) string {
	line := strings.Join(strings.Fields(body), " ")
	if len(line) > previewLimit {
		line = cut(line, previewLimit) + "..."
	}
	return line
}
