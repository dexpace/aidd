# Go design rules

The Go forms of `aidd:designing-code`'s probes, and the rules only Go has: struct field order, what a
`recover` reaches, and build constraints. `aidd:designing-code` holds every other design rule, and
holds in Go too.

## Count a Go type's methods by receiver and its functions by any parameter
`methods-and-functions-over-a-type`

- **Rule.** For `aidd:designing-code/references/design-rules.md#functional-core` and
  `aidd:designing-code/references/design-rules.md#function-over-a-type-is-its-method`, count a
  type's methods by receiver, a generic receiver included, and list the same-package functions
  taking the type or its pointer as any parameter, over production files; read each function listed
  for a field read. The second grep misses a signature wrapping, or holding a parenthesis, before
  the type.
- **Why.** A count by first parameter is evaded by reordering parameters, and missed 34 of the 40
  functions taking one type, 28 of them after the context parameter (dexpace/morphic#2377).
- **Probe.** `git grep -hE '^func \(([[:alnum:]_]+ )?\*?<Type>(\[[^]]*\])?\) ' -- ':(glob)<dir>/*.go' ':!*_test.go' | wc -l`
  counts methods;
  `git grep -hE '^func [[:alnum:]_]+(\[[^]]*\])?\(([^()]*[ ,])?\*?<Type>(\[[^]]*\])?[,)]' -- ':(glob)<dir>/*.go' ':!*_test.go'`
  lists functions.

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
- **Probe.** `git diff origin/<base>...HEAD -- '*.go' | grep -nE -e '^\+.*func( \([^()]*\))?( [[:alnum:]_]+)?(\[.*\])?\(([^()][^()]+, )?[a-z] [][*.]*[[:alpha:]]' -e '^\+[[:space:]]+[a-z](, [a-z])* +[][*.]*[[:alpha:]]' -e '^\+[[:space:]]+((if|switch|case) |for [[:alnum:]_]+, )?([[:alnum:]_]+, )*[a-z](, [[:alnum:]_]+)* := ' -e '^\+[[:space:]]*var ([[:alnum:]_]+, )*[a-z][ ,]' | grep -vE '\([tbfm] \*?testing\.[[:alpha:]]+(, ([[:alnum:]_]{2,}|_)( [^,()]+)?)*\)'`.

## List a Go function's calls and a context's reads by call graph, never a line grep
`calls-listed-by-callgraph`

- **Rule.** Where `aidd:designing-code` asks for each production call of a function
  (`aidd:designing-code/references/design-rules.md#production-sets-each-parameter`) or what a
  remembered reading reads
  (`aidd:designing-code/references/deciding-once.md#remembered-reading-keys-what-it-reads`), list
  calls with `callgraph -algo cha`, which reaches a call through a function value; `-algo static`
  skips a closure passed as a value, and a line grep misses a call split over lines or made through
  another name. List a context's exported fields with `go doc`, then grep for each.
- **Why.** A grep by the names most lowerings give a context missed reads through other variables,
  and a line grep missed split and value calls (dexpace/morphic#2379).
- **Probe.** `go run golang.org/x/tools/cmd/callgraph@latest -algo cha -format '{{.Filename}}:{{.Line}} {{.Callee}}' ./... | grep -E '\.<function>(\[.*\])?$'`
  lists each call, a value call under each function of its signature.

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

## Count on a `recover` barrier only for what it reaches
`catch-reaches-one-goroutine`

- **Rule.** A `recover` catches a panic on its own goroutine only. Before relying on a barrier to
  contain code it runs, list what that code can do that no `recover` traps: panic on a goroutine it
  starts, as a library starting one per node does; overflow the stack; write a map concurrently;
  call `os.Exit`. What the barrier cannot reach is refused before the call, or run in a child
  process.
- **Why.** A reference cycle overflowed the stack, a fatal error no recovery traps, so it had to be
  prevented before the parser ran (dexpace/morphic#19).
- **Probe.** Plant the failure on a goroutine the called code starts, in a child process, and read
  how the process ended.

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
