package store

func open() error {
	return nil
}

func openNamed() (n int, err error) {
	return 0, nil
}

func report(e *MyError) {
	log(e)
}

func apply(f func() *MyError) int {
	return 0
}

func each(f func() *MyError) {
	f()
}

func retry(try func() *MyError, times int) {
	try()
}

func (e *MyError) Note() {
	log(e)
}

func all() []*MyError {
	return nil
}
