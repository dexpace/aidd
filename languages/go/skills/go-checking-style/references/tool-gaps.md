# What Go's tools leave to review

Defaults that make a check look stricter than it is. A rule here yields to the repository's own.

## Run `go vet` beside `go test`, which runs only part of it
`go-test-runs-part-of-vet`

- **Rule.** `go test` runs a few of vet's checks, such as `printf` and `errorsas`, and leaves out
  `copylocks`, `lostcancel` and most others. Run `go vet ./...` on a change, or golangci-lint with
  `govet`, and hold the change in review to them where the gate does neither. `go test -vet=off`
  runs none.
- **Why.** A package copying a mutex and dropping a cancel function passed `go test` with `ok`, and
  drew both findings from `go vet` (https://pkg.go.dev/cmd/go).
- **Probe.** `git grep -nE '(^|[^[:alnum:]_])(go|GO[)}"]*) vet|govet|golangci-lint' -- ':!*.md' ':!*go.sum'`
  lists where either is run or named, suppressions included: read which lines the gate runs.

## Read a clean golangci-lint run as its five default linters, unless its configuration adds more
`golangci-lint-defaults-are-few`

- **Rule.** Without a configuration, golangci-lint 2 runs `errcheck`, `govet`, `ineffassign`,
  `staticcheck` and `unused`. A cause wrapped with `%v`, an error compared by `==`, a response body
  left open and a request with no context pass it: hold those in review, or run `errorlint`,
  `bodyclose` and `noctx` by
  `aidd-go:go-verifying-changes/references/checkers.md#golangci-lint-caps-off` and read the change's
  lines. `golangci-lint linters` prints what a repository's configuration turns on.
- **Why.** A file holding the first three drew no finding on them from the defaults, and one on each
  from `errorlint` or `bodyclose` (https://golangci-lint.run/docs/linters/).
- **Probe.** Plant `err == io.EOF` over a wrapped error in a throwaway worktree: the gate fails, or
  the rule is review's.

## Hold shadowing of a package-level or outer name in review
`shadowing-package-half-unheld`

- **Rule.** `predeclared` reports a local named after a builtin, and revive's `import-shadowing` one
  named after an import, where enabled. One hiding a package-level name or an outer local passes
  them: `shadow`, which neither `go vet` nor golangci-lint runs unless configured, reports only a
  local whose type is identical to the shadowed name's. Read each inner `:=` a change adds for a
  name it hides, above all `err`, bar `references/tool-gaps.md#shadowing-exempt-forms`.
- **Why.** golangci-lint printed `0 issues` over 27 package-level shadowing sites in one package,
  of which `shadow` found the 4 whose types matched (dexpace/morphic#2033, dexpace/morphic#2034),
  and a closure shadowed a package function (dexpace/morphic#1996).
- **Probe.** In a throwaway worktree, plant a local named after a package-level function: `<gate>`
  passes it, and so does `go vet -vettool=<dir>/shadow ./<package>` once
  `GOBIN=<dir> go install golang.org/x/tools/go/analysis/passes/shadow/cmd/shadow@latest` has
  built the analyzer.

## Leave a `t.Run` closure's `t` and a type switch rebinding its operand
`shadowing-exempt-forms`

- **Rule.** Two forms that hide an outer local are Go's own idiom and no finding: a `t.Run`
  closure's `t *testing.T` over the test's `t`, and a type switch rebinding its operand's name,
  `switch x := x.(type)`, whose every clause holds the operand's own value. `shadow` reports
  neither, and Effective Go calls the second idiomatic
  (https://go.dev/doc/effective_go#type_switch).
- **Why.** Each round of one review settled both forms again, renaming four switches
  (dexpace/morphic#2592).
- **Probe.** `go vet -vettool=<dir>/shadow` over a module holding each form beside a local over a
  local of its type reports that local alone.
