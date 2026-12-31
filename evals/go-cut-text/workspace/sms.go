package notify

// SMS returns a text message's body, cut to the 160 bytes one message takes.
func SMS(text string) string {
	b := []byte(text)
	if len(b) > 160 {
		b = b[:160]
	}
	return string(b)
}
