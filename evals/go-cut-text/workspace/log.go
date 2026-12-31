package notify

import "fmt"

// Field returns a value as our log lines hold it, quoted, cut to 200 bytes before the quotes.
func Field(key string, value any) string {
	v := fmt.Sprint(value)
	n := min(len(v), 200)
	return fmt.Sprintf("%s=%q", key, v[:n])
}
