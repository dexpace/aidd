# Go angles

What the angles of `aidd:reviewing-prs` run on Go code: map order, coverage across packages, a
survivor's run, the caches a CI change claims, a module update, lint suppressions and the names of a
function type.

## Sort a map's keys before its range reaches output, a tie or a budget
`map-range-sorted-before-it-reaches-output`

- **Rule.** Each `range` over a map whose order can reach output, a report's order, a tie or where a
  budget cuts (`aidd:reviewing-prs/references/determinism.md#charged-walk-sorts-its-map`) ranges
  over `slices.Sorted(maps.Keys(m))` instead. Go starts each range at a random entry, so one input
  gives different results from run to run, and a two-order diff of single runs reads that as order
  dependence or misses it.
- **Why.** A settlement charged ownership walks inside a map range, changing which member a model
  declared across runs at the cut until its keys were sorted; in 20,000 trials at go1.27.3, 30 runs
  agreed in 374, 64 in 2 and 128 in 0 (dexpace/morphic#1977, dexpace/morphic#2285).
- **Probe.** `go test -count=128 -run '^<test>$' ./<pkg>` at a limit cutting between two items, as
  `aidd-go:go-verifying-changes/references/assertions-and-reach.md#repeats-need-many-runs` counts
  repeats: with the sort removed, a run fails.

## Profile an end-to-end suite over the packages it drives with `-coverpkg`
`end-to-end-profile-takes-coverpkg`

- **Rule.** To find the guards only unit tests reach
  (`aidd:reviewing-prs/references/testing.md#guard-only-unit-tests-reach`), profile the end-to-end
  suite alone, `go test -count=1 -timeout=30m -coverpkg=<those packages> -coverprofile=<f> <suite>`:
  without `-coverpkg` the profile holds the suite's own package alone
  (`aidd-go:go-verifying-changes/references/toolchain.md#coverage-per-package`). Each test package
  writes its own copy of a block, so merge the copies, as the repository's coverage judge may,
  before calling a block unreached.
- **Why.** An end-to-end suite passed a `panic` planted in a nil guard, which only a unit test
  calling the function with `nil` failed on (dexpace/morphic#2385).
- **Probe.** The profile without `-coverpkg` names no file outside the suite's package; with it, the
  changed files' blocks appear, each reached or not.

## Run a survivor's package whole, uncached, with no `-run`
`survivor-run-holds-every-test`

- **Rule.** A revert or mutant survives only by passing `go test -count=1 -timeout=30m ./<pkg>` over
  each package the survivor scope names
  (`aidd:verifying-changes/references/mutation.md#mutation-survivor-scope`): `-count=1` keeps the
  test cache from replaying a pass, the long timeout lets a cost test finish, and a `-run` subset
  leaves out the cost tests that notice an optimization
  (`aidd:reviewing-prs/references/testing.md#guard-only-a-cost-test-notices`).
- **Why.** Removing a guard that skips a flattening failed only two scaling tests, whose
  allocations nearly quadrupled per doubling, while every unit test passed (dexpace/morphic#2354,
  dexpace/morphic#2384).
- **Probe.** Plant the guard's removal through an overlay: the whole package's run names only cost
  tests failing, and a `-run` of its unit tests passes.

## Carry the Go caches through a simulated CI run, and read what they reuse
`simulated-run-carries-the-go-caches`

- **Rule.** A simulated CI run (`aidd:reviewing-prs/references/correctness.md#simulate-ci-runs`)
  carries `GOCACHE` and `GOMODCACHE` between runs as the workflow's cache steps do, quotes
  `go test`'s `(cached)` lines, and reads the files each test opened from its
  `-test.testlogfile`, with the environment the test cache keys on held fixed
  (`aidd-go:go-verifying-changes/references/toolchain.md#cache-probe-holds-the-environment`). A
  prune by age is simulated knowing Go moves an entry's time on a use only once it is over an hour
  old.
- **Why.** Simulated runs found a test reading through `git` replay a stale pass once files were
  dated (dexpace/morphic#1272, dexpace/morphic#1374), and a prune by age, 40 minutes apart, let the
  cache grow from 598 to 1280 MB (dexpace/morphic#1373, dexpace/morphic#1559).
- **Probe.** Two simulated runs with the caches carried: the second prints `(cached)` for each
  package whose inputs did not change.

## Diff a module update's source from the module cache
`module-update-diffs-the-module-cache`

- **Rule.** For a module update
  (`aidd:reviewing-prs/references/correctness.md#dependency-update-differential`), diff both
  versions' trees with tests left out, `diff -ru -x '*_test.go' <old> <new>`, each directory the
  `Dir` that `go mod download -json <module>@<version>` prints, and follow each change to the
  repository's calls into the module.
- **Why.** A flag library's update changed a bad boolean's message, which no test pinned and only
  the command's output diffed across both builds showed (dexpace/morphic#1616,
  dexpace/morphic#1632).
- **Probe.** The report lists each changed file the repository calls into, beside its outputs'
  diff.

## Plant every suppression spelling Go's linters honour before trusting a replacement
`golangci-lint-suppression-spellings`

- **Rule.** A grep or script replacing a Go linter's suppression handling
  (`aidd:reviewing-prs/references/testing.md#replacement-gate`) plants each directive the pinned
  linters honour, such as `//nolint`, `//nolint:<linter>,<linter>`, `//nolint:all`, each with a
  trailing reason, staticcheck's `//lint:ignore <check> <reason>` and `//lint:file-ignore`, and
  revive's `//revive:disable` and `//revive:disable-next-line`, beside one bare breach, read from
  each linter's own matcher rather than its documentation.
- **Why.** A grep for `//nolint` comments missed spellings golangci-lint honours
  (dexpace/morphic#836).
- **Probe.** golangci-lint at the pinned version reports only the bare breach, and the new check
  refuses every plant.

## List a function type's names and a name's near-synonyms
`list-a-shapes-names`

- **Rule.** For `aidd:reviewing-prs/references/consistency.md#one-shape-one-name`, rank the
  function types written out most often:
  `git grep -h -o -E 'func\([^()]*\) (\([^()]*\)|[][*A-Za-z0-9_.]+)' -- '*.go' ':!*_test.go' | grep -v -E 'func\([a-z][A-Za-z0-9_]* ' | sort | uniq -c | sort -rn | head`.
  With `p` and `r` matching one's parameters and results, list its names (`return` marks a returned
  closure):
  `git grep -h -o -E "[A-Za-z_][A-Za-z0-9_]*(( +| *[:=]+ *)func\(([a-z][A-Za-z0-9_]* )?|\([a-z][A-Za-z0-9_]* )$p\) $r" -- '*.go' | grep -o -E '^[A-Za-z_][A-Za-z0-9_]*' | sort | uniq -c`.
  A name's near-synonyms:
  `git grep -n -i -E '^func (\([^)]*\) )?[A-Za-z]*(<family>)' -- '*.go'`.
- **Why.** These found one lookup's 25 production spellings and its names across packages
  (dexpace/morphic#2396).
- **Probe.** With `p` and `r` set to a type's parameters and results, the second command prints each
  name bound to it.
