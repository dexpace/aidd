package store

import "net"

type MyError struct{ msg string }

func (e *MyError) Error() string { return e.msg }

func plain() *MyError {
	return nil
}

func lastOfTwo() (int, *MyError) {
	return 0, nil
}

func firstOfTwo() (*MyError, int) {
	return nil, 0
}

func named() (err *MyError) {
	return nil
}

func namedLast() (n int, err *MyError) {
	return 0, nil
}

func digits() *OAuth2Error {
	return nil
}

func underscore() *http_Err {
	return nil
}

func qualified(host string) *net.OpError {
	return nil
}

func (s *Store) method() *MyError {
	return nil
}
