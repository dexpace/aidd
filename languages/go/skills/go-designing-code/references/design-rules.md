# Go design rules

Where Go does other than it reads, and the Go forms of `aidd:designing-code`'s probes. Unless a Why
names a repository's work, it gives what a run on go1.27.5 showed.

## Wrap an error with `%w`, and match it with `errors.Is` or `errors.As`
`error-wrapped-and-matched`

- **Rule.** An error passed up gains what the caller does not know,
  `fmt.Errorf("load %s: %w", path, err)`, and is matched by `errors.Is` for a value and `errors.As`
  for a type, never by `==`, a type assertion or its text. `%v` in place of `%w` is a choice to hide
  the cause from callers, said in the doc comment. An error is handled or returned, not logged and
  returned.
- **Why.** Wrapped with `%w`, a missing file matched `fs.ErrNotExist` by `errors.Is` and not by
  `==`; wrapped with `%v`, by neither (https://pkg.go.dev/errors).
- **Probe.** golangci-lint's `errorlint`, run by
  `aidd-go:go-verifying-changes/references/checkers.md#golangci-lint-caps-off`, lists each
  comparison and verb.

## Return a literal `nil`, never a nil pointer, as an error
`nil-pointer-is-no-nil-error`

- **Rule.** A function returning `error`, or any interface, returns the word `nil` on success. A nil
  `*MyError` held in a variable of that type and returned as `error` makes an interface holding a
  type, which is not nil. Declare results and helpers as `error`, not as the concrete type.
- **Why.** `var e *MyError; return e` from a function returning `error` passed the caller's
  `err != nil` (https://go.dev/doc/faq).
- **Probe.** `git grep -nE '^func .*\) (\*[[:alnum:]_.]*Err(or)?|\(([^()]*[ ,])?\*[[:alnum:]_.]*Err(or)?(,[^()]*)?\)) +\{' -- '*.go'`
  lists the functions returning a concrete error so named; a test of each caller asserts
  `err == nil` on success.

## Give each goroutine a way out before starting it
`goroutine-has-a-way-out`

- **Rule.** Before `go`, name what ends the goroutine and who waits for it. One that sends its
  result uses a channel with room for it, or selects on `ctx.Done()` beside the send, since the
  receiver may have left. One that loops returns on `ctx.Done()` or a closed channel. Its caller
  waits, by `errgroup`, a `WaitGroup` or the channel, or documents that it does not.
- **Why.** Twenty calls that timed out waiting on an unbuffered channel left twenty goroutines
  blocked on the send; with a buffer of one, none (https://pkg.go.dev/context).
- **Probe.** Cancel each call early in a loop, and compare `runtime.NumGoroutine()` before and
  after.

## Take a context first, pass it on, and call its cancel
`context-first-and-cancelled`

- **Rule.** A function that waits, or calls one that does, takes `ctx context.Context` as its first
  parameter and passes that one on: not `context.Background()`, which drops the caller's cancel and
  deadline, and not one kept in a struct. The function that makes a context defers its cancel. Work
  meant to outlive the call takes `context.WithoutCancel(ctx)` with a deadline of its own.
- **Why.** A discarded cancel function passed `go test` and drew `lostcancel` from `go vet`, the
  context's timer and children living until the parent ends (https://pkg.go.dev/context).
- **Probe.** `git grep -nE 'context\.(Background|TODO)\(\)' -- '*.go' ':!*_test.go'` lists each root;
  only `main`, an entry point or a detached task holds one.

## Give each network call and server a deadline
`network-call-has-a-deadline`

- **Rule.** An HTTP request carries a context with a deadline or goes through a client with
  `Timeout` set; `http.Get`, `http.DefaultClient` and a zero `http.Client` wait for ever. A server
  sets `ReadHeaderTimeout` and `IdleTimeout`, which `http.ListenAndServe` cannot. A dial, a query
  and a subprocess take their `Context` form. A response's body is closed once `err` is nil, and
  read under a limit where the peer is not trusted: `http.MaxBytesReader` on a server, or
  `io.LimitReader(body, n+1)` refused past `n`, as at `n` it ends a cut body like a whole one.
- **Why.** `http.Get` to a server that never answered was waiting when the test gave up; with
  a 50 ms context it failed on time. A body cut by `io.LimitReader` parsed with no error
  (https://pkg.go.dev/net/http).
- **Probe.** Point each call at a listener that accepts and never writes: it returns.

## Copy a slice before keeping or appending to part of it
`append-may-write-the-source`

- **Rule.** `append` to a slice cut from another writes into the shared array while there is room.
  Before appending to a part, take `slices.Clone(part)`, or cap it with `s[low:high:high]` so that
  `append` must allocate. A part kept while its source may change is cloned: a capped one still
  shares the array. A function storing a slice or map it was given copies it, or documents that it
  takes it over. A small part of a large buffer kept for long is cloned too, as it holds the whole
  array.
- **Why.** `append(a[:2], 9)` changed the third element of `a`; through `a[:2:2]` or a clone it did
  not. A kept `a[1:3:3]` still changed with `a` (https://go.dev/blog/slices-intro).
- **Probe.** Append to the part and compare the source with a copy taken before.

## Release in a function of its own what a loop acquires
`defer-runs-at-function-end`

- **Rule.** A deferred call runs when its function returns, not at the end of a block or an
  iteration, and its arguments are read where it is written. A loop that opens something moves its
  body into a function, or closes without `defer` on each path. A defer needing a final value takes
  a closure: `defer func() { log(n) }()`.
- **Why.** Three resources opened and deferred in a loop were all open when it ended, and a deferred
  `Println(x)` printed the value `x` had at the `defer` (https://go.dev/doc/effective_go).
- **Probe.** `git grep -nE -A6 '^[[:space:]]+for ' -- '*.go' | grep 'defer '` lists candidates.

## Read the error of the flush and the close that finish a write
`write-failure-arrives-at-close`

- **Rule.** Something written is written once `Flush` and `Close` return nil. Call `Flush` on a
  `bufio.Writer`, and `Close` on a gzip or tar writer, before closing what is beneath, and return
  the error of each. A `csv.Writer`'s `Flush` returns none: return its `Error()` after it. For the
  file, `defer f.Close()` alone drops the failure: name the result and join the errors in the
  deferred closure, `err = errors.Join(err, f.Close())`. Reading needs only the `defer`.
- **Why.** A `bufio.Writer` whose file was closed first left the file empty, with no error until a
  late `Flush`; a `csv.Writer` over a full disk told only `Error()` (https://pkg.go.dev/bufio).
- **Probe.** Write through a writer whose `Close` fails: the function returns that error.

## Hold a type with a lock by pointer, everywhere
`lock-is-never-copied`

- **Rule.** A type holding a `sync.Mutex`, `WaitGroup`, `Once` or an `atomic` value is used by
  pointer: every method has a pointer receiver, and it is not passed, returned, ranged over or
  stored by value. Unexported, the lock sits beside the fields it guards, with a comment naming
  them.
- **Why.** `Inc` on a value receiver locked and counted in a copy, leaving the original at 0;
  `go test` passed it, and `go vet` reported `passes lock by value` (https://pkg.go.dev/sync).
- **Probe.** `go vet -copylocks ./...` prints nothing.

## Compare times with `Equal`, and store them without the monotonic reading
`times-compared-by-equal`

- **Rule.** Two `time.Time`s are the same instant by `t.Equal(u)`: `==`, and a struct or map key
  holding one, also compare the location and the monotonic clock. A key, or a value compared after a
  round trip, is normalized first, `t.UTC().Round(0)`. Elapsed time is `time.Since(start)`, never
  the difference of two parsed times.
- **Why.** A time was not `==` to itself after `Round(0)` or `UTC()`, and was `Equal` to both
  (https://pkg.go.dev/time).
- **Probe.** golangci-lint's `staticcheck`, run by
  `aidd-go:go-verifying-changes/references/checkers.md#golangci-lint-caps-off`, reports each
  `time.Time` compared by `==` as QF1009.

## Read what a loop's closure captures by the module's `go` line
`go-line-decides-the-loop-variable`

- **Rule.** Since Go 1.22 each iteration has its own loop variable, in a module whose `go.mod` says
  `go 1.22` or later, whatever toolchain builds it. In an older module, a closure, goroutine or
  pointer taken in a loop copies the variable first (`i := i`). Raising the `go` line across 1.22
  changes what such loops do: run the tests before and after, and drop the copies only then.
- **Why.** One program built by go1.27.5 printed `3 3 3` under `go 1.21` and `0 1 2` under `go 1.22`
  (https://go.dev/blog/loopvar-preview).
- **Probe.** `go list -m -f '{{.GoVersion}}'` prints the line the module is read by.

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

## Count a Go type's methods by receiver and its functions by any parameter
`methods-and-functions-over-a-type`

- **Rule.** For `aidd:designing-code/references/design-rules.md#functional-core` and
  `aidd:designing-code/references/design-rules.md#function-over-a-type-is-its-method`, count a
  type's methods by receiver, a generic receiver included, and list the same-package functions and
  other types' methods taking the type or its pointer as any parameter, over production files; read
  each one listed for a field read. The second grep also lists the type's own methods taking it,
  counted already, and misses a signature wrapping, or holding a parenthesis, before the type.
- **Why.** A count by first parameter is evaded by reordering parameters, and missed 34 of the 40
  functions taking one type, 28 of them after the context parameter (dexpace/morphic#2377).
- **Probe.** `git grep -hE '^func \(([[:alnum:]_]+ )?\*?<Type>(\[[^]]*\])?\) ' -- ':(glob)<dir>/*.go' ':!*_test.go' | wc -l`
  counts methods;
  `git grep -hE '^func (\([^()]*\) )?[[:alnum:]_]+(\[.*\])?\(([^()]*[ ,])?(\.\.\.)?\*?<Type>(\[[^]]*\])?[,)]' -- ':(glob)<dir>/*.go' ':!*_test.go'`
  lists the rest.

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
