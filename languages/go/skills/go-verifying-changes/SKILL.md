---
name: go-verifying-changes
description: "Use when verifying a change to Go code beside aidd:verifying-changes: planting a defect for go test or through -overlay, reading go test output as a verdict, race-checking, checking per-package coverage, probing the test or build cache, bumping a Go module or toolchain, writing a Go source check, analyzer or golangci-lint probe, or comparing cmp.Diff output or builds."
---

# Verifying Go changes

`aidd:verifying-changes` holds the method; this skill holds what the go command, testify, go-cmp
and the race detector do to it. The repository's own `CLAUDE.md`, `AGENTS.md` and skills come
first.

## What the repository supplies

- `<gate>`: its gate command. Without one named, what CI runs, else `go vet ./... && go test ./...`.
- Its coverage check, run over a profile. Without one, `go tool cover -func`.
- The golangci-lint version it pins. Without a pin, the installed one, named in the report.
- Its procedure for a dependency update. Without one, `go get <module>@<version> && go mod tidy`.

## Claim → probe

| Claim | Probe |
|---|---|
| test T catches defect D | `go test -count=1 -run '^T$' ./<pkg>` on the plant prints `--- FAIL: T` (`references/mutation.md#go-test-lines-that-are-no-verdict`) |
| test T catches D, tree unwritten | plant through `go test -overlay` (`references/mutation.md#overlay-before-a-copy`), never with `-cover` (`references/mutation.md#coverage-reads-the-disk`), within `references/mutation.md#overlay-reaches-the-compiler-alone` |
| race-free | `go test -race -count=1 ./<pkg>` per touched package (`references/toolchain.md#race-before-done`); a planted race's rate by `references/mutation.md#race-detector-kill-rate`, over the whole package (`references/mutation.md#race-rate-in-the-claims-scope`) |
| builds on each system it targets | `GOOS=<os> go vet ./...` for each, since a plain run reads no other system's files |
| covered | each package's own tests, through the gate's judge (`references/toolchain.md#coverage-per-package`) |
| a library canary bites | `references/mutation.md#library-mutants-modfile` |
| a run was cached or not | `references/toolchain.md#cache-probe-holds-the-environment` |
| the change alters no linked code | `references/differentials.md#identical-builds-for-no-production-change` |
| independent of map order | pin the order; a repeat over a small map by `references/assertions-and-reach.md#repeats-need-many-runs` |
| a lint rule reaches every plant | `references/checkers.md#golangci-lint-caps-off` |

## Habits

- Pass `-count=1` to any run read as a verdict; an `ok` marked `(cached)` ran nothing.
- Read `go test` output through `grep -a`
  (`aidd:verifying-changes/references/toolchain.md#grep-test-output-as-text`).
- Before blaming a change for an old revision's failure, run that revision under its own toolchain
  (`references/toolchain.md#toolchain-the-tree-names`).

## References

- `references/mutation.md`: `go test` verdicts, overlays, mutant caches, the race detector's rate,
  `-modfile` library mutants, a row run alone, survivors in test helpers.
- `references/toolchain.md`: toolchain selection, coverage, `-race`, the test and build caches, `go`
  children, `-v` output, dependency bumps, a stale linter.
- `references/assertions-and-reach.md`: subtests, golden guards, testify types, cyclic fixtures, map
  order, table rows.
- `references/checkers.md`: golangci-lint's caps; for a repository that checks its own Go source,
  the forms a check matches, RTA roots and `go/types` loads.
- `references/differentials.md`: `cmp.Diff` text, identical builds.
