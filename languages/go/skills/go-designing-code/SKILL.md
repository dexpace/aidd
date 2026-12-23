---
name: go-designing-code
description: Use when writing or restructuring production Go code (a struct or a field on one, a `recover` around code the package does not own, a file only some systems build, a one-letter name), or when counting a Go type's methods, a function's production calls or what a remembered reading reads off a context.
---

# Designing Go code

The Go half of `aidd:designing-code`, which comes first: its rules hold in Go, and this skill adds
the Go forms of its probes and the rules only Go has. The repository's own `CLAUDE.md`, `AGENTS.md`
and skills come first of all.

## What the repository supplies

Read these in its `CLAUDE.md` or `<repository>-designing-code` skill:

- Its method cap per type, and the linter configuration and architecture tests (layering, callers,
  reachability, recursion) that hold its caps.
- Its panic barrier, where it has one, and which libraries it calls start goroutines of their own.
- The systems it targets, each run as `GOOS=<os> go vet ./...`.
- Whether it orders struct fields for size, and whether its encoder writes members in declaration
  order, so a field reorder moves goldens.
- A good example in its own code for each row below.

## Before writing

| Adding | Rule |
|---|---|
| a method, or a function taking a type | `references/design-rules.md#methods-and-functions-over-a-type` |
| a one-letter name or an abbreviation | `references/design-rules.md#one-letter-names-by-kind` |
| an option or parameter, or a remembered reading over a context | `references/design-rules.md#calls-listed-by-callgraph` |
| a struct, or a field on one | `references/design-rules.md#fields-in-optimal-size-order` |
| a call under a `recover` into code the package does not own | `references/design-rules.md#catch-reaches-one-goroutine` |
| code only some systems build | `references/design-rules.md#no-build-constrained-production-file` |

## Already checked

Leave what the repository's `golangci-lint` configuration and architecture tests hold, such as
function length, `modernize`, layering and method caps counted by receiver, to them; a function
over a type, which a receiver count misses, takes
`references/design-rules.md#methods-and-functions-over-a-type`.

## References

- `references/design-rules.md`: counting a type's methods and functions, one-letter names, call
  graphs, struct field order, `recover` barriers and build constraints.
