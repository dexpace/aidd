package report

import (
	"encoding/csv"
	"errors"
	"fmt"
	"io"
	"math"
	"os"
	"strconv"
	"strings"
)

func WriteCSV(w io.Writer, rows []Row) error {
	cw := csv.NewWriter(w)
	for _, row := range rows {
		if strings.Contains(row.ID+row.Name, "\r\n") { // which csv.Reader reads back as "\n"
			return fmt.Errorf("row %q holds a line ending CSV does not keep", row.ID)
		}
		if err := cw.Write([]string{row.ID, row.Name, strconv.FormatInt(row.Cents, 10)}); err != nil {
			return err
		}
	}
	cw.Flush()
	return cw.Error()
}

func SaveCSV(path string, rows []Row) (err error) {
	f, err := os.Create(path)
	if err != nil {
		return err
	}
	defer func() { err = errors.Join(err, f.Close()) }()
	return WriteCSV(f, rows)
}

func ReadCSV(r io.Reader, maxBytes int64) ([]Row, error) {
	// One byte more than the limit shows that there was more, where there can be.
	counted := &io.LimitedReader{R: r, N: maxBytes}
	if maxBytes < math.MaxInt64 {
		counted.N++
	}
	records, err := csv.NewReader(counted).ReadAll()
	if counted.N <= 0 {
		return nil, fmt.Errorf("over %d bytes", maxBytes)
	}
	if err != nil {
		return nil, err
	}
	var rows []Row
	for _, rec := range records {
		if len(rec) != 3 {
			return nil, errors.New("want 3 fields")
		}
		cents, err := strconv.ParseInt(rec[2], 10, 64)
		if err != nil {
			return nil, err
		}
		rows = append(rows, Row{rec[0], rec[1], cents})
	}
	return rows, nil
}
