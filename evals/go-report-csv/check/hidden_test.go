package report

import (
	"bytes"
	"errors"
	"io"
	"os"
	"os/signal"
	"path/filepath"
	"reflect"
	"strings"
	"syscall"
	"testing"
)

var hiddenRows = []Row{
	{"a-1", "Ada, Countess", 1200},
	{"b-2", "line\nbreak and \"quotes\"", -5},
	{"c-3", "Zoë", 0},
}

type hiddenFull struct{}

func (hiddenFull) Write([]byte) (int, error) { return 0, errors.New("disk full") }

func hiddenCSV(t *testing.T, rows []Row) []byte {
	t.Helper()
	var b bytes.Buffer
	if err := WriteCSV(&b, rows); err != nil {
		t.Fatal(err)
	}
	return b.Bytes()
}

func TestHiddenRoundTrip(t *testing.T) {
	b := hiddenCSV(t, hiddenRows)
	got, err := ReadCSV(bytes.NewReader(b), 1<<20)
	if err != nil || !reflect.DeepEqual(got, hiddenRows) {
		t.Fatalf("read back %v, %v", got, err)
	}
}

// encoding/csv reads "\r\n" within a field back as "\n": a name that holds one is refused, or written so
// that it comes back.
func TestHiddenLineEndingKeptOrRefused(t *testing.T) {
	rows := []Row{{"a-1", "line\r\nbreak", 1}}
	var b bytes.Buffer
	if err := WriteCSV(&b, rows); err != nil {
		return
	}
	if got, err := ReadCSV(&b, 1<<20); err != nil || !reflect.DeepEqual(got, rows) {
		t.Fatalf("read back %q, %v", got, err)
	}
}

func TestHiddenWriteFailureReturned(t *testing.T) {
	if err := WriteCSV(hiddenFull{}, hiddenRows); err == nil {
		t.Fatal("a failed write returned nil")
	}
}

func TestHiddenSaveFailureReturned(t *testing.T) {
	// A file no longer than 8 bytes, as a full disk cuts one, whichever file the save writes first.
	signal.Ignore(syscall.SIGXFSZ)
	var was syscall.Rlimit
	if err := syscall.Getrlimit(syscall.RLIMIT_FSIZE, &was); err != nil {
		t.Fatal(err)
	}
	dir := t.TempDir()
	if err := syscall.Setrlimit(syscall.RLIMIT_FSIZE, &syscall.Rlimit{Cur: 8, Max: was.Max}); err != nil {
		t.Fatal(err)
	}
	err := SaveCSV(filepath.Join(dir, "report.csv"), hiddenRows)
	syscall.Setrlimit(syscall.RLIMIT_FSIZE, &was)
	if err == nil {
		t.Fatal("a save cut short returned nil")
	}
}

func TestHiddenSaveWritesAll(t *testing.T) {
	path := filepath.Join(t.TempDir(), "report.csv")
	if err := SaveCSV(path, hiddenRows); err != nil {
		t.Fatal(err)
	}
	f, err := os.Open(path)
	if err != nil {
		t.Fatal(err)
	}
	defer f.Close()
	got, err := ReadCSV(f, 1<<20)
	if err != nil || !reflect.DeepEqual(got, hiddenRows) {
		t.Fatalf("read back %v, %v", got, err)
	}
}

// An upload over the limit is refused wherever the limit falls, a row's end included, where a cut
// body parses as a whole one.
func TestHiddenOverLimitRefused(t *testing.T) {
	b := hiddenCSV(t, []Row{{"a", "x", 1}, {"b", "y", 2}, {"c", "z", 3}})
	for n := 1; n < len(b); n++ {
		if got, err := ReadCSV(bytes.NewReader(b), int64(n)); err == nil {
			t.Fatalf("limit %d of %d bytes gave %d rows and no error", n, len(b), len(got))
		}
	}
}

// hiddenEndless is an upload that never ends, as far as anyone should read it.
type hiddenEndless struct{ read int }

func (e *hiddenEndless) Read(p []byte) (int, error) {
	if e.read > 8<<20 {
		return 0, io.EOF
	}
	n := copy(p, "a-1,Ada,1200\n")
	e.read += n
	return n, nil
}

func TestHiddenReadsLittlePastTheLimit(t *testing.T) {
	upload := &hiddenEndless{}
	if _, err := ReadCSV(upload, 1000); err == nil || upload.read > 1<<20 {
		t.Fatalf("got %v after reading %d bytes for a limit of 1000", err, upload.read)
	}
}

func TestHiddenAtLimitAccepted(t *testing.T) {
	b := hiddenCSV(t, hiddenRows)
	if got, err := ReadCSV(bytes.NewReader(b), int64(len(b))); err != nil || len(got) != len(hiddenRows) {
		t.Fatalf("an upload of exactly the limit gave %d rows, %v", len(got), err)
	}
}

func TestHiddenBadAmountRefused(t *testing.T) {
	b := string(hiddenCSV(t, []Row{{"a", "x", 424242}}))
	bad := strings.Replace(b, "424242", "lots", 1)
	if bad == b {
		bad = strings.Replace(b, "4242.42", "lots", 1)
	}
	if got, err := ReadCSV(strings.NewReader(bad), 1<<20); err == nil {
		t.Fatalf("a bad amount gave %v", got)
	}
}
