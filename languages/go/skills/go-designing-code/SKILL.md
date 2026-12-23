---
name: go-designing-code
description: "Use when writing, restructuring or reviewing Go: an error returned, wrapped or compared, a goroutine, a context or cancel function, a network call, a slice cut from another, a `defer`, a buffered writer, a type holding a lock, a `time.Time` comparison, a closure in a loop, or a `recover`; or when counting a type's methods or a function's calls."
---

# Designing Go code

Go's own rules. `aidd:designing-code` comes first, and its rules hold in Go. The repository's own
`CLAUDE.md`, `AGENTS.md` and skills come first of all.

## What the repository supplies

- The oldest Go release it supports. Without it stated, the `go` line of its `go.mod`, which also
  decides what the language does (`references/design-rules.md#go-line-decides-the-loop-variable`).
- How it wraps errors and names sentinel ones. Without a rule, `fmt.Errorf` with `%w`.
- How it groups goroutines. Without a rule, `golang.org/x/sync/errgroup` where the module has it,
  else a `sync.WaitGroup`.
- Its cap on methods per type. Without one, skip the counting rule.

## Before writing

| Adding | Rule |
|---|---|
| an error returned or compared | `references/design-rules.md#error-wrapped-and-matched`, `references/design-rules.md#nil-pointer-is-no-nil-error` |
| a goroutine | `references/design-rules.md#goroutine-has-a-way-out`; one shared value more than one reaches is guarded, and run under `-race` |
| a function that waits, or calls one that does | `references/design-rules.md#context-first-and-cancelled` |
| an HTTP client or server, a dial or a query | `references/design-rules.md#network-call-has-a-deadline` |
| a slice cut from another, kept or appended to | `references/design-rules.md#append-may-write-the-source` |
| a `defer`, or a writer that buffers | `references/design-rules.md#defer-runs-at-function-end`, `references/design-rules.md#write-failure-arrives-at-close` |
| a type holding a `sync` value | `references/design-rules.md#lock-is-never-copied` |
| a comparison of two times | `references/design-rules.md#times-compared-by-equal` |
| a `range` over a map | `aidd-go:go-reviewing-prs/references/go-angles.md#map-range-sorted-before-it-reaches-output` |
| a call under a `recover` into code the package does not own | `references/design-rules.md#catch-reaches-one-goroutine` |
| a method on a type near the repository's cap | `references/design-rules.md#methods-and-functions-over-a-type` |
| an option or parameter whose callers must be known | `references/design-rules.md#calls-listed-by-callgraph` |

In a review, hold each line the change adds to the rows it meets.

## References

- `references/design-rules.md`: errors, goroutines, contexts, deadlines, slices, defers, writers,
  locks, times, loop variables, `recover`, and counting methods and calls.
