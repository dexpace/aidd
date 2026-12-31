// Package report holds a customer's report.
package report

// Row is one line of a report.
type Row struct {
	ID    string
	Name  string
	Cents int64
}

// Total sums the rows' amounts.
func Total(rows []Row) int64 {
	var sum int64
	for _, row := range rows {
		sum += row.Cents
	}
	return sum
}
