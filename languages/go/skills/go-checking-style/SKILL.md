---
name: go-checking-style
description: Use when checking the style of Go a change adds, in a review's developer-experience or consistency angle, when editing a golangci-lint configuration or a vet step, or when Go's linters pass code that looks wrong.
---

# Checking Go style

`aidd:checking-style` gives the procedure and says which style governs; this skill says what Go's
tools leave to review. The repository's own `CLAUDE.md`, `AGENTS.md` and skills come first.

## What the repository supplies

- Its linter configuration, such as `.golangci.yml`. Without one, `gofmt`, `go vet` and
  golangci-lint's defaults.
- Its style guide. Without one, Effective Go (https://go.dev/doc/effective_go) and Go's code review
  comments (https://go.dev/wiki/CodeReviewComments) for what the code beside the change does not
  settle. For dexpace's own, `dexpace-checking-style` lists its Go chapters.

## What the tools leave to review

| Tool | Leaves |
|---|---|
| `gofmt` | everything but layout |
| `go test` | most of `go vet` (`references/tool-gaps.md#go-test-runs-part-of-vet`) |
| golangci-lint | each linter its defaults leave off (`references/tool-gaps.md#golangci-lint-defaults-are-few`), and findings past its caps (`aidd-go:go-verifying-changes/references/checkers.md#golangci-lint-caps-off`) |
| any of them | a name hiding a package, function or outer variable (`references/tool-gaps.md#shadowing-package-half-unheld`) |
| all of them | whether a name says what the value is, and whether a doc comment is true |

A name is as long as its scope is wide: `i`, `r` and `ctx` are right where the declaration is in
sight. A `//nolint` the change adds names its linter and says why:
`//nolint:errcheck // read-only file`.

## References

- `references/tool-gaps.md`: `go test`'s part of vet, golangci-lint's defaults, and shadowing.
