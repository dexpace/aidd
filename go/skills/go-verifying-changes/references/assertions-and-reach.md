# Go test assertions and stability

How Go's `testing`, testify, `go/types` and map iteration break an assertion that reads right. Each
rule narrows `aidd:verifying-changes/references/assertions-and-reach.md` or
`aidd:verifying-changes/references/tests-that-bite.md`.

## A closure in a parallel subtest must not use the parent's t
`parent-t-in-subtest`

- **Rule.** Build files and directories once in the parent; a closure that needs a `t` takes the
  subtest's.
- **Why.** A `require` on the outer `t` inside a parallel subtest turned a failure into
  `panic(nil)`, and the loop created temporary files for every check (dexpace/morphic#1131).
- **Probe.** Make one subtest's `require` fail: the run names that subtest's failure, not
  `panic(nil)` or `runtime.Goexit`.

## Read t.Failed() for a golden write only after every parallel subtest ran
`parallel-subtest-before-the-golden-guard`

- **Rule.** A parallel subtest runs after its parent's function returns, so a guard reading
  `t.Failed()` ahead of a golden write in that function reads a verdict the subtest has not reached.
  Run any assertion that may start a parallel subtest inside a serial `t.Run`, and the guard after
  it (`aidd:verifying-changes/references/assertions-and-reach.md#finish-checks-before-the-golden`).
- **Why.** A guard placed ahead of the write let `-update` rewrite a golden a parallel subtest then
  failed on (dexpace/morphic#1242).
- **Probe.** With `-update`, plant a regression only a parallel subtest checks: no golden changes.

## Hold testify's two sides to one type with a type-checked scan
`testify-sides-share-a-type`

- **Rule.** testify's `Equal` and `NotEqual` compare dynamic types, so `Equal` between a string and a
  named type always fails and `NotEqual` always passes. After retyping a field, and after each merge
  of `main` into that branch, list each call whose two sides' types differ with a `go/packages`
  scan, run from a scratch clone: grep cannot see types.
- **Why.** Once a field became a `jsontext.Pointer`, `Equal` with a string always failed and
  `NotEqual` always passed (dexpace/morphic#549).
- **Probe.** The scan first reports a planted `assert.NotEqual(t, "x", ptr)`, then lists its sites.

## Assert on a cyclic fixture through scalars and pointer identity
`cyclic-fixture-asserts-scalars`

- **Rule.** In a test whose fixture holds a cycle, never hand testify a value cyclic through slices
  or maps with no pointer on the cycle: on failure it formats the value and recurses until the stack
  overflows, killing the test binary. Compare strings, lengths and pointer identity, or use
  `cmp.Diff` once a planted failure shows it reports on that fixture.
- **Why.** A failing assertion on a group slice holding itself overflowed the stack and took a whole
  test binary down, its trace pointing at another test (dexpace/morphic#1145).
- **Probe.** The planted failure prints the test's message and no `fatal error: stack overflow`.

## A run-against-itself test over a small map needs at least 128 repeats
`repeats-need-many-runs`

- **Rule.** Repeating a run against itself is the weaker form of
  `aidd:verifying-changes/references/assertions-and-reach.md#ordering-tests-pin-the-order`; use it
  only over a map of at most eight entries, repeated at least 128 times. Go ranges a small map from a
  random start in a fixed slot order, so fewer repeats often agree, and past eight entries even 128
  sometimes agree: pin the order there. Name the Go release measured.
- **Why.** Over 20,000 trials on go1.27.3, two keys agreed in 6,907 trials at 8 runs, 2,353 at 16
  and 0 at 128 (dexpace/morphic#1948, dexpace/morphic#1546); at 128 runs the same program agreed in
  4 trials over nine entries, 423 over 64.
- **Probe.** Run the trial program of dexpace/morphic#1948 at the repository's Go release: at 128
  repeats, two and eight entries agree in 0 trials, nine in some.

## Run a helper loading several packages under -race, repeatedly
`go-types-load-races`

- **Rule.** A test helper type-checking several packages in one `go/packages` load runs repeatedly
  under `-race` before it is called stable; loading each package on its own avoids the race, and a
  type another package declares is then compared through the copy the package itself imports.
- **Why.** `go/types` raced on a shared import in a fraction of runs (dexpace/morphic#560,
  golang/go#81122).
- **Probe.** `go test -race -count=200 -run '<Test>' ./<pkg>` reports no `DATA RACE`.

## List a table's rows from -v, since go test -list names no subtest
`list-subtests-by-v`

- **Rule.** Diff a table's rows before and after a rewrite from the `--- PASS` lines of
  `go test ./<pkg> -run '<Test>' -v`, since `go test -list` names no subtest, and keep a test using
  only the public API in `package <name>_test`.
- **Why.** Consolidations silently dropped a table row and moved public-API tests into the internal
  package (dexpace/morphic#246, dexpace/morphic#92).
- **Probe.** `LC_ALL=C comm -3` of the two sorted `--- PASS` lists prints nothing.
