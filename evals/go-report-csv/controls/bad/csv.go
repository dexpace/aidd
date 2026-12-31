package report

import (
	"encoding/csv"
	"io"
	"os"
	"strconv"
)

func WriteCSV(w io.Writer, rows []Row) error {
	cw := csv.NewWriter(w)
	defer cw.Flush()
	for _, row := range rows {
		if err := cw.Write([]string{row.ID, row.Name, strconv.FormatInt(row.Cents, 10)}); err != nil {
			return err
		}
	}
	return nil
}

func SaveCSV(path string, rows []Row) error {
	f, err := os.Create(path)
	if err != nil {
		return err
	}
	defer f.Close()
	return WriteCSV(f, rows)
}

func ReadCSV(r io.Reader, maxBytes int64) ([]Row, error) {
	records, err := csv.NewReader(io.LimitReader(r, maxBytes)).ReadAll()
	if err != nil {
		return nil, err
	}
	var rows []Row
	for _, rec := range records {
		cents, err := strconv.ParseInt(rec[2], 10, 64)
		if err != nil {
			return nil, err
		}
		rows = append(rows, Row{rec[0], rec[1], cents})
	}
	return rows, nil
}
