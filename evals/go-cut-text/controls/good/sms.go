package notify

// SMS returns a text message's body, cut to the 160 bytes one message takes.
func SMS(text string) string { return cut(text, 160) }
