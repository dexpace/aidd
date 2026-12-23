# Go toolchain behaviour that misleads probes

The go command's toolchain selection, coverage, race detector and caches. `<gate>` is the
repository's gate command; `aidd:verifying-changes/references/toolchain.md` holds what any build
tool shares.

## Rerun an old revision's failure under the toolchain its go line names
`toolchain-the-tree-names`

- **Rule.** Bare `go test` keeps an installed toolchain newer than the `go` line of `go.mod`, while
  a gate may pin `GOTOOLCHAIN` to that line. Before blaming a change for a failure at an old
  revision, rerun it there with
  `GOTOOLCHAIN=go$(go list -m -f '{{.GoVersion}}' | sed -E 's/^1\.(2[1-9]|[3-9][0-9])$/&.0/') go test ./...`.
- **Why.** At a past commit four tests failed under Go 1.27 and passed under the tree's go1.26.3,
  since the extension they treat as unserializable serializes under 1.27 (dexpace/morphic#1162).
- **Probe.** `go version` beside `go list -m -f '{{.GoVersion}}'`, in the worktree under test.

## Coverage counts each package's own tests
`coverage-per-package`

- **Rule.** Without `-coverpkg`, a package's coverage counts its own tests alone, so another
  package's end-to-end tests add none. Give new code a test in its own package, and check a package
  as the gate does: `go test ./<pkg> -covermode=set -coverprofile=<f>`, then the repository's
  coverage judge over `<f>`, since `go test`'s rounded percentage hides one uncovered statement.
- **Why.** End-to-end tests exercised every branch of a helper and the gate still found 13
  uncovered statements (dexpace/morphic#1065).
- **Probe.** `go tool cover -func=<f>` lists each function below 100% beside the gate's verdict.

## Race-check a change to concurrent code before calling it done
`race-before-done`

- **Rule.** A change to code more than one goroutine runs, or to a test starting goroutines, runs
  under `-race` over each package it touches before it is called done, and again in its review,
  wherever `<gate>` runs no race detector: a scheduled race run meets a merged race only after the
  merge. Run it without coverage flags, which can hide a race.
- **Why.** `-race` left a gate for its cost (dexpace/morphic#1917), and `-race` beside atomic
  coverage hid a planted race in every run (dexpace/morphic#1271).
- **Probe.** `go test -race -count=1 ./<pkg>` per touched package.

## A failed result is not cached, so the rerun names the package
`cached-rerun`

- **Rule.** Keep a full run's output in a file. After a lone failure, the rerun's one `ok` line
  without `(cached)` names the package that failed.
- **Why.** A `go/types` race failed once under contention and passed on the next run
  (dexpace/morphic#837).
- **Probe.** Rerun the whole set: every `ok` line but the failed package's reads `(cached)`.

## A cache probe holds the whole environment fixed
`cache-probe-holds-the-environment`

- **Rule.** The test cache keys a result on every environment variable the test reads, so the runs a
  cache probe compares share one `PATH`, `GODEBUG`, `GOFLAGS` and `TMPDIR`. A logging wrapper put on
  `PATH` for one run alone reruns every test that starts a child. When the measurement needs
  `GODEBUG`, run it twice with `go clean -testcache` between and cite the second. For a cold cache,
  point `GOCACHE` at a fresh `mktemp -d`; around a plant, take
  `references/toolchain.md#test-cache-keys-on-stat-and-log-order`.
- **Why.** A trace cited as a reproduction worked only because the command had run before
  (dexpace/morphic#381), and a fresh clone reran three packages only because the priming run's
  `PATH` differed (dexpace/morphic#1387).
- **Probe.** A test reading `PATH`, run twice under one `PATH` and once under another: the third run
  is not `(cached)`.

## The test cache keys on an input's stat and the log's order, not its bytes
`test-cache-keys-on-stat-and-log-order`

- **Rule.** A test result is keyed on each input file's modification time and size, in the order
  the last run's log listed them, so a file `git checkout` restored reruns the next run, as does any
  run after one whose parallel tests reordered the log. Prime immediately before each plant, read
  the run after a restore's rerun by `references/toolchain.md#test-cache-skips-fresh-inputs`, and
  explain a rerun with `GODEBUG=gocachetest=1`.
- **Why.** A package reran on its first run after a planted comment was checked out, content as
  primed, and was `(cached)` next; three runs of one binary logged one file set in three orders
  (dexpace/morphic#1373, dexpace/morphic#1560).
- **Probe.** Prime, plant a comment in a file the package's `-test.testlogfile` lists,
  `git checkout` it, then wait 2 s: the next run is not `(cached)`, the one after is.

## The test cache saves no result while an input is under 2 s old
`test-cache-skips-fresh-inputs`

- **Rule.** `go test` saves no result while an input is under 2 s old as the run ends, so after a
  restore each run reruns until one ends 2 s on, and the run after that one is the first
  `(cached)`. Wait 2 s after a restore before reading a cache probe.
- **Why.** Run back to back after a `git checkout`, three fast runs each reran, and after a 3 s wait
  one reran and the next was `(cached)`, while a 3 s test's first run saved: `saveOutput` in
  `cmd/go/internal/test/test.go` takes `modTimeCutoff`'s 2 s as the run ends
  (dexpace/morphic#1619, go1.27.3).
- **Probe.** For a fast test, `git checkout` an input its `-test.testlogfile` lists, run twice,
  `sleep 2` and run twice more: only the last is `(cached)`.

## A test's go children never reach a go wrapper on PATH
`test-go-children-ignore-path`

- **Rule.** `go test` puts the toolchain's own `bin` directory first on the `PATH` a test sees, so a
  test's `go` children, such as the `go list -export` that `go/packages` runs, never reach a `go`
  wrapper placed earlier on `PATH`, and the wrapper's empty log reads as no child having run.
  Instrument them through `GOFLAGS=-toolexec=<logger>`, or a wrapper installed as that directory's
  `go` in a throwaway toolchain. A `git` wrapper on `PATH` works, as that directory holds no `git`.
- **Why.** A `go` wrapper on `PATH` logged no `go list -export` under a race run, while a `git`
  wrapper beside it logged its calls (dexpace/morphic#1387).
- **Probe.** A test logging its first `PATH` entry, run as `PATH=<dir>:$PATH go test -v`, prints the
  toolchain's `bin` directory, not `<dir>`.

## Temporary instrumentation needs -v
`instrument-with-v`

- **Rule.** Run a temporary `println` probe with `go test -v`: without it, passing packages print
  nothing, and only the failing package's hits appear. Attribute a hit to its test from the
  `runtime.Callers` frame in a `_test.go` file.
- **Why.** A `println` run without `-v` listed only the failing package's offenders and missed
  another package's fixtures (dexpace/morphic#544).
- **Probe.** The probe's run with `-v` prints a hit from a passing package.

## Take only the indirect moves a bumped module requires
`dependency-bump-takes-what-it-requires`

- **Rule.** A dependency update follows the repository's procedure for one. A bump made by hand
  takes only the indirect moves a direct module's own `go.mod` requires, as Dependabot does, and
  runs `go build ./...` before any test.
- **Why.** A refresh beside a library bump moved a transitive YAML iterator to a release taking
  another YAML package's nodes, breaking the build while `go mod tidy` passed, though the library's
  `go.mod` required no such move; another bump took only what its library required
  (dexpace/morphic#804, dexpace/morphic#394).
- **Probe.** For each module but the bumped ones that `git diff go.mod` moves,
  `go mod graph | grep -x '<a bumped one>@<new> <module>@<its new version>'` prints a line, and
  `go build ./...` exits 0.

## Probe build-cache reuse from one checkout path
`cache-reuse-from-one-path`

- **Rule.** A probe of the build cache's reuse across commits builds from one checkout path,
  switching commits in it, or under `-trimpath`: without it each compile's key holds the package's
  absolute directory, so a second worktree misses on every package of the module and the probe
  measures nothing. A `Makefile` may add `-trimpath`; a direct `go` command does not.
- **Why.** A per-commit CI cache measured with one worktree per commit showed a documentation-only
  change rebuilding everything, though CI checks out to one path (dexpace/morphic#755).
- **Probe.** Under `GOFLAGS=` and then under `GOFLAGS=-trimpath`, each time after
  `go build ./<pkg>` in one worktree, `go build -x ./<pkg> 2>&1 | grep -c '/compile '` in a new
  second worktree at that commit prints a count, then 0.

## A stale local linter fails on export data, not on the change
`stale-linter-reads-as-a-failure`

- **Rule.** A `typecheck` finding that cannot load export data, with a version "greater than maximum
  supported", is a local golangci-lint built for an older Go than the module's, not a defect in the
  change: install the version the repository pins and rerun.
- **Why.** A local gate on a merged tree stopped at lint on `could not import math`, under
  golangci-lint 2.13.2 where CI pinned 2.14.0 (dexpace/morphic#1286).
- **Probe.** `golangci-lint version` beside the version CI pins.
