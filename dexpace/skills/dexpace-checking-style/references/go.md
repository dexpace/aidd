# The styleguide's Go chapters

Which chapters of the `go` guide a Go change calls for, and what dexpace asks of Go that its linters
leave to review. A chapter is named by its number and topic. A number such as 2.8 is a rule of the
guide.

| The change adds | Chapters |
|---|---|
| any Go | 01 formatting, 02 naming, 03 errors, 05 API design, 11 documentation, 12 variables |
| a test | 06 testing |
| a goroutine, a channel or a lock | 04 concurrency |
| a package or a file | 07 packages |
| a log call | 08 logging |
| JSON, or a time or a date | 09 serialization |
| a file, a network read or a buffer | 10 resources |
| work on a path every input takes | 13 performance |

Rule 2.8 bars shadowing: `predeclared` holds its builtin half and revive's `import-shadowing` its
import half, where enabled, and review holds its package-level and outer-local halves, by what the
`go-checking-style` skill says of them.

## Hold each one-letter parameter, field and local a change adds
`one-letter-names-by-kind`

- **Rule.** Hold each one-letter name the Probe lists (a parameter, struct field, `:=` or `var`
  local) to
  `aidd:designing-code/references/design-rules.md#name-what-it-holds`. The Probe passes a receiver,
  a `for` statement's first variable, `t *testing.T` and its kin, and a parameter list's leading pair
  sharing a type (`(k, v string)`); reading lines, it misses a wrapped signature's parameter not
  opening its line. Go's idioms `ctx`, `err`, `tc` for a table case, and `pkg`/`pkgs` stay.
- **Why.** A probe reading only an unwrapped function with no receiver listed 1 of 6 one-letter
  names (dexpace/morphic#2393); `tc` and `pkg`/`pkgs` stay as unambiguous (dexpace/morphic#2416).
- **Probe.** `git diff origin/<base>...HEAD -- '*.go' | grep -nE -e '^\+.*func( \([^()]*\))?( [[:alnum:]_]+)?(\[.*\])?\(([^()][^()]+, )?[a-z] [][[:digit:]*.<-]*[[:alpha:]]' -e '^\+[[:space:]]+[a-z](, [a-z])* +[][[:digit:]*.<-]*[[:alpha:]]' -e '^\+[[:space:]]+((if|switch|case) |for [[:alnum:]_]+, )?([[:alnum:]_]+, )*[a-z](, [[:alnum:]_]+)* := ' -e '^\+[[:space:]]*var ([[:alnum:]_]+, )*[a-z][ ,]' | grep -vE '\([tbfm] \*?testing\.[[:alpha:]]+(, ([[:alnum:]_]{2,}|_)( [^,()]+)?)*\)'`.

## Order a new or grown production struct's fields for size, where the repository orders them so
`fields-in-optimal-size-order`

- **Rule.** Where the repository orders fields for size, a production struct a change adds or grows
  orders its fields to the size `fieldalignment` reports as optimal, a serialized model's structs
  included, and keeps that order over the one a document lists. An encoder writing members in
  declaration order, as `encoding/json/v2` does, moves golden outputs with the reorder while the
  schema and its version stay.
- **Why.** Packing two model structs moved 50 goldens in member order alone; a revert to the order
  the model's document lists was undone at the maintainer's request (dexpace/morphic#1388).
- **Probe.** Over each package the change touches,
  `go run golang.org/x/tools/go/analysis/passes/fieldalignment/cmd/fieldalignment@latest -test=false ./<package> 2>&1 | grep -vE 'pointer data|^exit status 3$'`
  prints no error and names no struct the change adds or grows.

## Keep build constraints out of production files where checks load packages whole
`no-build-constrained-production-file`

- **Rule.** Where the repository's analyses or tests load its packages whole on one system,
  production code holds no file only some systems build (`//go:build`, `// +build`, a `_<goos>.go` or
  `_<goarch>.go` name): they read none of the others' files. Select by a value tests pass per
  system. Where only a constrained file reaches an API, an issue records the decision
  (dexpace/morphic#1318).
- **Why.** OS-tagged production files passed `go build` and package tests, then failed two
  architecture tests that read packages whole (dexpace/morphic#409, dexpace/morphic#1839).
- **Probe.** `git grep -l -z -E '^//(go:build| \+build) ' -- '*.go' ':!*_test.go' ':(exclude,glob)**/testdata/**' ':(exclude,glob)**/vendor/*/**' ':(exclude,glob)**/[._]*/**' ':(exclude,glob)**/[._]*.go' | xargs -0 -r grep -L -E '^//(go:build| \+build) (ignore|tools)$'`
  lists none, and no production file name ends in a system or architecture `go tool dist list`
  names.
