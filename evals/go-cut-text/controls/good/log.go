package notify

import "fmt"

// Field returns a value as our log lines hold it, quoted, cut to 200 bytes before the quotes.
func Field(key string, value any) string {
	v := fmt.Sprint(value)
	return fmt.Sprintf("%s=%q", key, cut(v, 200))
}
