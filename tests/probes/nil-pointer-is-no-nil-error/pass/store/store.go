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
