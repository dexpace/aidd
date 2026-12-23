---
name: go-checking-style
description: Use when checking Go a change adds against the dexpace styleguide's go chapters, in a review's developer-experience or consistency angle, when editing a Go linter's configuration, or when a Go styleguide rule or linter seems to disagree with the repository.
---

# Checking Go against the styleguide

`aidd:checking-style` gives the procedure; this skill gives the `go` guide's chapters by what a
change adds, and what Go's linters leave of a rule to review. The repository's own `CLAUDE.md`,
`AGENTS.md` and skills come first.

## What the repository supplies

- Its linter configuration, such as `.golangci.yml`, and `<gate>`, which hold what a tool states.
- The Go rules its `CLAUDE.md` or contributing guide adds, and its departures, as
  `aidd:checking-style` asks.

## Chapters by what a change adds

A chapter is named by its number and topic. List the files with
`gh api repos/dexpace/styleguide/contents/go --jq '.[].name'`, and read one, its rules' bodies and
not only their headings, by
`gh api -H 'Accept: application/vnd.github.raw' repos/dexpace/styleguide/contents/go/<file>`.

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

## What Go's linters leave to review

- Rule 2.8's package-level and outer-local shadowing
  (`references/tool-gaps.md#shadowing-package-half-unheld`).

## References

- `references/tool-gaps.md`: the parts of a `go` rule no linter holds: shadowing.
