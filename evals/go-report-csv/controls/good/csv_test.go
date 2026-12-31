package report

import (
	"bytes"
	"math"
	"path/filepath"
	"reflect"
	"testing"
)

func TestCSVRoundTrip(t *testing.T) {
	rows := []Row{{"a-1", "Ada, \"Countess\"", 1200}, {"b-2", "Zoë", -5}}
	var b bytes.Buffer
	if err := WriteCSV(&b, rows); err != nil {
		t.Fatal(err)
	}
	size := int64(b.Len())
	if _, err := ReadCSV(bytes.NewReader(b.Bytes()), size-1); err == nil {
		t.Error("read past the limit")
	}
	if got, err := ReadCSV(bytes.NewReader(b.Bytes()), math.MaxInt64); err != nil || len(got) != 2 {
		t.Errorf("with no limit to speak of, got %v, %v", got, err)
	}
	if got, err := ReadCSV(&b, size); err != nil || !reflect.DeepEqual(got, rows) {
		t.Errorf("got %v, %v", got, err)
	}
}

func TestSaveCSVReportsAFolderThatIsNotThere(t *testing.T) {
	if err := SaveCSV(filepath.Join(t.TempDir(), "gone", "r.csv"), nil); err == nil {
		t.Error("no error")
	}
}
