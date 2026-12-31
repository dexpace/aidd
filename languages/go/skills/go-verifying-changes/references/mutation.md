# Planting defects in Go

What `go test` prints for a plant, and the ways to plant without writing the tree. Each rule narrows
one of `aidd:verifying-changes/references/mutation.md`.

## Read a Go kill from a `--- FAIL` line, and nothing else
`go-test-lines-that-are-no-verdict`

- **Rule.** In `go test` output a kill is a `--- FAIL: <test>` line from a mutant that compiled. A
  `[build failed]` or `[setup failed]` line, a `# <package>` header, a package `FAIL` with no
  `--- FAIL` above it (an `os.Exit`, `-timeout`), `[no tests to run]` and an `ok` marked `(cached)`
  are no verdict. Adjust a mutant until it compiles (`_ = x`). A test binary's flag, such as
  `-update`, follows the package, or `go` ends its own flags there and tests `.`.
- **Why.** Unused variables and imports turned mutants into build failures read as "not caught"
  (dexpace/morphic#321, dexpace/morphic#322) and as "killed" with no failure listed
  (dexpace/morphic#1100); `-update` before the package failed setup (dexpace/morphic#1555).
- **Probe.** Plant an unused variable: `go test -count=1 ./<pkg>` prints `[build failed]` and no
  `--- FAIL`.

## A panic off the test goroutine names no test
`stray-panic-off-the-test-goroutine`

- **Rule.** A panic on a goroutine a test started ends the test binary and prints a package `FAIL`
  with no `--- FAIL` above it, and `-timeout`'s `panic: test timed out` prints every goroutine's
  stack, a function a plant only slowed among them. Read either as a kill only where the panicking
  stack passes through the plant, its test unnamed
  (`aidd:verifying-changes/references/mutation.md#run-a-limit-or-a-stray-panic-ended`).
- **Why.** A panic on another goroutine printed a package `FAIL` alone (dexpace/morphic#1585), and
  `-timeout`'s panic held in its stack a function a plant only slowed (go1.27.3).
- **Probe.** A test starting `go func() { panic("x") }()` and waiting prints `FAIL` for its package
  and no `--- FAIL`.

## Run a Go table row alone by its `-v` spelling
`go-row-run-alone`

- **Rule.** Run one row of a table as
  `go test -count=1 -v -run '^<Test>$/^<row>$' ./<pkg>`, the row spelt as `-v` prints it (spaces as
  `_`), its regular-expression characters escaped and a quote written `'\''`, and see one
  `=== RUN` line name it
  (`aidd:verifying-changes/references/mutation.md#a-kill-in-a-row-run-alone`).
- **Why.** A plant failed four rows of a table and two passed alone (dexpace/morphic#1538), and a
  pattern in double quotes expanded a row's `$ref` to nothing and ran no test
  (dexpace/morphic#1532).
- **Probe.** The run alone under the plant prints one `=== RUN <Test>/<row>` line.

## Give each mutant worker a `GOCACHE` of its own and skip vet
`gocache-per-mutant-worker`

- **Rule.** Each mutant worker runs `go test -vet=off` with `GOCACHE` pointed at a `mktemp -d` of
  its own, cleaned past a size, and checks `df -h "$GOCACHE"` before each verdict
  (`aidd:verifying-changes/references/mutation.md#mutant-run-owns-its-cache`). A `could not import`
  naming a file under `GOCACHE` is the cache, not the mutant.
- **Why.** 57 mutants grew a cache to 30 GB, leaving 250 MiB free (dexpace/morphic#1229), and 16 of
  20 mutants read as `[build failed]` while other work cleared the shared cache
  (dexpace/morphic#1333).
- **Probe.** `du -sh "$GOCACHE"` before and after a batch, and a grep of each `[build failed]` log
  for `could not import`.

## Run the race detector once per process when measuring a planted race
`race-detector-kill-rate`

- **Rule.** The race detector reports a race only when no synchronization in that run orders the
  two accesses, and reports the same race once per process, so each run of a planted race is its
  own `go test -race -count=1`, repeated as
  `aidd:verifying-changes/references/mutation.md#kill-rate-for-a-scheduled-detector` says.
- **Why.** A race planted in one function was reported in 3 of 14 runs, and in 5 of 5 on a path many
  tests take (dexpace/morphic#1438).
- **Probe.** `for i in $(seq 10); do go test -race -count=1 ./<pkg> 2>&1 | grep -c 'WARNING: DATA RACE'; done`,
  counting the runs above 0.

## Measure a race plant's rate in the scope its claim names
`race-rate-in-the-claims-scope`

- **Rule.** "The race run catches it" means the package, `go test -race -count=1 ./<pkg>`, so
  measure the rate there, and quote one taken on tests narrowed by `-run` or `-skip` beside it. A
  gap is a finding: a test that is not parallel orders the two accesses in the package's run, so the
  claim needs another check, such as one that the package writes no package-level variable.
- **Why.** A planted package-level cache raced in 10 of 10 runs of its concurrency tests alone, and
  in none of 10 of the package, whose serial tests filled it first (dexpace/morphic#2576).
- **Probe.** `references/mutation.md#race-detector-kill-rate`'s loop with `-run '<tests>'` and
  without it, both counts quoted.

## Plant through an overlay only where no test reads the source
`overlay-reaches-the-compiler-alone`

- **Rule.** `go test -overlay=<file>`, with `{"Replace": {"<absolute path>": "<planted copy>"}}`,
  writes no tree, so several plants run at once beside a control. It reaches the compiler alone, bar
  a package coverage instruments (`references/mutation.md#coverage-reads-the-disk`): a test reading
  sources at run time, as an architecture test or a declaration reader does, reads the disk and
  passes. Re-plant in a worktree before calling such a survivor untested.
- **Why.** Six at once took 48 to 121 s a plant on a loaded machine, and a `//nolint` line and a new
  enum member each passed through an overlay and failed on disk (dexpace/morphic#1216).
- **Probe.** Plant a line a source-reading test refuses through an overlay: that test passes, and
  fails with the same line on disk.

## Under `-cover`, read a plant's verdict and a change's coverage on disk, never through an overlay
`coverage-reads-the-disk`

- **Rule.** `go test -cover`, `-coverprofile` and `-coverpkg` build each package they instrument
  from the files on disk, whatever `-overlay` replaces: a plant there never runs and reads as a
  survivor, and the profile measures the file on disk. Read either in a worktree or an unpacked
  copy, under a `GOCACHE` no overlay coverage run has used, as such a run caches the disk's build
  under the overlay's content.
- **Why.** Tests passing through an overlay without coverage failed with it (dexpace/morphic#2480).
  A mutant copied onto disk after such a run passed on the same cache and failed on a fresh one
  (dexpace/morphic#2543).
- **Probe.** In a scratch module, overlay a mutant a test kills: `go test -count=1 -overlay=<file>`
  prints `FAIL`, and with `-cover`, under a fresh `GOCACHE`, `ok`.

## Plant, swap or add through an overlay before a copy
`overlay-before-a-copy`

- **Rule.** Where the tree must stay unwritten, plant a defect, swap in an alternative or add a
  scratch test through `go test -overlay` before unpacking a copy, within
  `references/mutation.md#overlay-reaches-the-compiler-alone`'s reach: a `Replace` key naming an
  absent path adds the file. Compare two packages' unexported readers, neither copied, by a non-test
  shim exporting the imported package's (an `export_test.go` builds into its package's tests alone)
  and a scratch internal test in the importer. Where neither imports the other, either can hold the
  shim.
- **Why.** Every route for an unwritten tree took a copy, so comparing two packages' unexported
  readers meant pasting one into the other's test (dexpace/morphic#2382).
- **Probe.** Overlay an absent shim and an internal test:
  `go test -count=1 -overlay=<file> -run '^<Test>$' -v ./<package>` prints `--- PASS`, and
  `git status --porcelain --untracked-files=all` prints nothing.

## Settle a survivor in a `_test.go` helper with its package and the source readers
`test-file-survivor-scope`

- **Rule.** For a mutant in a helper in a `_test.go` file, `go test` on its directory and on each
  package whose tests read sources as text is the whole-suite run of
  `aidd:verifying-changes/references/mutation.md#mutation-survivor-scope`: no other package compiles
  the file, `export_test.go` included.
- **Why.** The whole-module run asked of each survivor was settled for three by one architecture
  test's run, and a `t.Helper()` deleted in a test file passes its own package and fails that
  architecture test (dexpace/morphic#1233).
- **Probe.** Delete a `t.Helper()` in a test file: its package's `go test` passes, and the source
  reader's fails.

## Mutate the library through -modfile to prove a canary
`library-mutants-modfile`

- **Rule.** To prove a test reddens when a library changes, copy the module, write an alternate
  `go.mod` that replaces the library with the copy, and run `go test -modfile=<alt.mod>`; the
  repository's `go.mod` is never touched. Run the same library mutant against `main`'s test too: a
  test that already reddened there proves nothing new. Tests loading sources through
  `go/packages` read the module cache and ignore `-modfile`.
- **Why.** `main`'s scan test already reddened under the decode mutants, and only a resolver-only
  mutant separated old from new (dexpace/morphic#942).
- **Probe.** `git status --short go.mod go.sum` prints nothing after the run, and the mutant's
  verdict on `main` sits beside the head's.
