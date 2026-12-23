---
name: go-reviewing-prs
description: "Use when reviewing a pull request, branch or commit range that changes Go code, beside aidd:reviewing-prs: a range over a map, a goroutine or recover, coverage across packages, a surviving mutant, a CI or cache change, a Go module update, a replaced linter or lint suppression, or the names a function type is bound to."
---

# Reviewing Go changes

The Go half of `aidd:reviewing-prs`, which comes first: its angles and rounds hold in Go, and this
skill gives what each angle runs on Go code. The repository's own `CLAUDE.md`, `AGENTS.md` and
skills come first of all.

## What the repository supplies

- What its gate runs: the race detector, `go vet`, a coverage floor. Without it stated, read the CI
  workflow, and run `-race` on each concurrent package yourself.
- The golangci-lint version and linters it runs. Without a configuration, the tool's defaults
  (`aidd-go:go-checking-style/references/tool-gaps.md#golangci-lint-defaults-are-few`).
- Where a `recover` turns a panic into an error. Without such a boundary, a panic ends the process.
- The packages its end-to-end tests drive. Without such tests, skip the rows naming them.

## Angle → in Go

| Angle | In Go |
|---|---|
| Determinism | each `range` over a map reaching output, a tie or a budget (`references/go-angles.md#map-range-sorted-before-it-reaches-output`) |
| Concurrency | each goroutine's lifetime and stop; `go test -race -count=1` per touched package (`aidd-go:go-verifying-changes/references/toolchain.md#race-before-done`) |
| Correctness | each row of `aidd-go:go-designing-code` the change meets: errors, slices, defers, times |
| Robustness | each goroutine's way out, context and deadline (`aidd-go:go-designing-code/references/design-rules.md#goroutine-has-a-way-out`, `aidd-go:go-designing-code/references/design-rules.md#network-call-has-a-deadline`); a `recover` catches its own goroutine's panic alone (`aidd-go:go-designing-code/references/design-rules.md#catch-reaches-one-goroutine`) |
| Testing | guards only unit tests reach (`references/go-angles.md#end-to-end-profile-takes-coverpkg`); a survivor's run (`references/go-angles.md#survivor-run-holds-every-test`); a plant in an unwritten tree (`aidd-go:go-verifying-changes/references/mutation.md#overlay-before-a-copy`); a replaced linter (`references/go-angles.md#golangci-lint-suppression-spellings`) |
| CI changes | a CI or cache change (`references/go-angles.md#simulated-run-carries-the-go-caches`); a module update (`references/go-angles.md#module-update-diffs-the-module-cache`) |
| Performance | the common path priced under `GOMAXPROCS=1 GOGC=off` (`aidd:reviewing-prs/references/performance.md#price-common-path`) |
| Consistency | a function type's names (`references/go-angles.md#list-a-shapes-names`) |
| Reuse | bodies alike once renamed, by a `go/ast` scan and golangci-lint's `dupl` (`aidd:reviewing-prs/references/reuse.md#mechanism-exists`) |
| Design | each filesystem API a document relies on, by `go doc` (`aidd:reviewing-prs/references/design.md#filesystem-rule-against-each-volume`); each sample it prints, by `go vet` |

## Habits

- Read a verdict only from a run with `-count=1`: an `ok` marked `(cached)` ran nothing
  (`aidd-go:go-verifying-changes/references/mutation.md#go-test-lines-that-are-no-verdict`).
- Run `-race` without coverage flags, which can hide a race.

## References

- `references/go-angles.md`: map order, `-coverpkg` profiles, a survivor's run, the Go caches in a
  simulated CI run, module updates, lint suppressions, a function type's names.
