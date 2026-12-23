# Assertions, fixtures and corpus reach

Assert the property the name claims, with inputs that reach the code and an expectation from outside
it. `<harness>` is the repository's runner of its oracles over one input, where it has one.

## Confirm a fixture still reaches its stage after an upstream change
`fixture-still-reaches-its-stage`

- **Rule.** A new earlier check, a moved validation or a classifier change can stop a fixture
  earlier, where it passes for the wrong reason. Confirm each affected fixture reaches its stage
  past every earlier error return, assert that precondition before the outcome, and re-plant each
  refusal arm the earlier check may now shadow.
- **Why.** Fixtures for the round-trip and order oracles stopped at an unrelated error, and a
  grammar check moved ahead of a float parse shadowed its infinity arm, all while green
  (dexpace/morphic#549, dexpace/morphic#269).
- **Probe.** `<harness>` on the fixture prints each oracle that fired, with its code, and what each
  declined; without one, a planted failure at the stage reddens the fixture's test.

## Show a corpus witness for every site a transform handles
`corpus-witnesses-every-site`

- **Rule.** List the domain a transform branches over (literal kinds, keyword positions, sites
  writing a reference, fields the code assigns itself, both halves of a rule) and confirm the
  committed corpus has an input reaching each member. Presence per capability is not coverage per
  branch.
- **Why.** Keywords were dropped at declaration level because the corpus wrote them only on
  properties, and fields the compiler assigns were never non-zero, so the code writing them had no
  witness (dexpace/morphic#137, dexpace/morphic#119).
- **Probe.** Grep the code for every site writing the construct, then the corpus for an input
  reaching each; give each site with no hit a fixture, confirmed by a mutant planted there.

## Make a test's name and labels claim only what it reaches
`test-claims-match-reach`

- **Rule.** A test name, comment, witness label or coverage note describes what its assertions check
  and which inputs run: count skipped against exercised inputs, confirm a named witness shows the
  outcome in its golden, and check that no other test of the same input negates a timeout or guard.
- **Why.** Sweeps implied coverage of fixtures the code declined, conformance inputs claimed rows
  their goldens did not show, and a time bound protected nothing because the fixture ran unbounded
  elsewhere (dexpace/morphic#342, dexpace/morphic#119).
- **Probe.** Plant the defect the test claims to catch; for a sweep, print the skipped and checked
  counts; for a witness, grep the golden for the construct.

## Assert the field, location or direction the name claims
`assertion-targets-what-the-name-names`

- **Rule.** Read each test name and fixture comment as a claim and check its assertions pin it: a
  gap cell asserts the field the gap names, a location test fails when the location is remapped, a
  direction fixture traverses that direction, a copy test asserts the state it preserves. Rename or
  split a case whose input has another property.
- **Why.** Gap cells asserted other fields than the one they named, and query-string tests stayed
  green with the location remapped (dexpace/morphic#111, dexpace/morphic#364).
- **Probe.** Write the one-line mutation the name describes and confirm that test, specifically,
  reddens; an unrelated change leaves it green.

## Make guards, self-checks, globs, fixtures and oracles fail on missing or unclassified input
`test-guards-fail-closed`

- **Rule.** A declaration guard, self-check, glob, fixture path or oracle that can decline fails on
  input it cannot classify or find: no unreported skip of unparsed spellings or aliases, no log-only
  self-check, no glob matching nothing, no skip on a missing fixture in a gate run, no oracle
  returning ok without comparing, no case expecting failure that does not first assert its fixture
  exists.
- **Why.** Const-block guards skipped conversions and aliases, a benchmark read a missing path and
  exited 0, the order oracle returned ok without comparing on anchor-bearing inputs, and a misspelt
  fixture satisfied a "fails" case (dexpace/morphic#111, dexpace/morphic#344,
  dexpace/morphic#381).
- **Probe.** Feed each guard an input it cannot classify, assert every glob matches a file, fail
  when no comparison ran, and rename a fixture.

## Probe a new distinction where what it compares ignores its property
`distinction-where-nothing-depends`

- **Rule.** A check telling two things apart by a property matters only where what it compares
  depends on that property, as text depends on a base only through a relative reference. Run a
  fixture with the dependent deleted, moved outside what it compares, and made irrelevant (an
  absolute reference), on `main` and the branch: outputs and diagnostics match unless the change
  says why not. The probe matches `main` by design, so its control is a build whose check fires
  without the dependency, which must differ (`references/differentials.md#planted-control`). Test
  rows pin each form.
- **Why.** New checks fired on text under another base, and every input testing them wrote a
  reference: types lost a constraint of a branch writing none, and a description whose reference
  sat elsewhere or was absolute (dexpace/morphic#1406).

## Assert diagnostics by code, severity and subject, and the whole list
`assert-diagnostics-by-identity-and-completely`

- **Rule.** Assert each diagnostic or error by its stable code, severity, pointer or named subject
  and per-site count, not by message substring or a generic "something degraded"; assert the full
  list a call returns (never discard the error or leave diagnostics unasserted), give every emitted
  diagnostic a case that triggers it, and when matching an external tool's message match only the
  fragment the code controls.
- **Why.** Reworded or duplicated announcements passed substring tests, a dropped
  constraint-reporting call left the suite green, and count-based tests silently changed meaning
  when a split changed the count (dexpace/morphic#382, dexpace/morphic#834).
- **Probe.** Delete each diagnostic-emitting call and reword each message; the first must redden a
  test and the second must not. Run the fixture and diff the full diagnostic list against the
  test's expectation.

## Test a consumer on real output through the production entry point
`exercise-the-production-path`

- **Rule.** A verifier, pass or oracle meets the real output of the stage feeding it, built by
  production constructors and read from the tree the system read, and a cached path is diffed
  against the fresh one over the corpus. Hand-built inputs, hand-set internal fields and test-only
  wrappers do not show the real path works.
- **Why.** A verifier ran only on hand-built fixtures, so an empty reason passed, and a reused parse
  dropped a stream's tail on every command-line run with the suite green (dexpace/morphic#119,
  dexpace/morphic#485).
- **Probe.** Plant the defect in the producing stage and confirm the consumer's test reddens; grep
  tests for literals of internal state.

## Assert the value itself, not a count, length or non-panic
`assert-the-value-not-a-proxy`

- **Rule.** A test compares the actual value or identity it is about against an expectation: not
  only a length, a digest's length, the entry's existence, that nothing crashed, that the outcome
  is not X, or count-plus-membership (each expected key exactly once), and never a computed value
  discarded unread. A proxy that a wrong value also satisfies asserts nothing.
- **Why.** Wrong example values, dangling derived keys, path-derived hashes and empty substitutes
  for skipped references all passed tests that checked only count, existence, length or no crash
  (dexpace/morphic#222).
- **Probe.** For each assertion, plant a mutant that keeps the proxy true but changes the value
  (wrong example, different key, fresh hash, duplicate at one key and none at another) and confirm
  the test reddens; grep tests for computed results assigned to a discard.

## Assert absence on the field, not on an encoding
`absence-on-the-field`

- **Rule.** Assert that a value is absent by reading the field that would hold it, not by searching
  an encoding of the document: a spelling the encoder never writes matches nothing, on any
  document. Where the encoding is the subject, assert the same spelling present in a control first,
  so the search is shown to match.
- **Why.** A not-contains assertion of a spaced `"minItems": 1` in compact JSON passed whatever the
  document held, and a planted bound survived until the assertion read the node's field
  (dexpace/morphic#1302).
- **Probe.** Plant the value where the assertion looks; it reddens.

## Assert every output a change writes or preserves
`assert-every-output-the-change-touches`

- **Rule.** When code fills several outputs, merges several fields, writes several structural keys,
  or promises to leave its input or a copy untouched, assert each of them, and give sibling cases
  the same guard set. Deleting any element a fixture declares reddens some test.
- **Why.** A reference's docs merge narrowed to description alone, an alias losing its co-declared
  keyword, a builder dropping paths, and an in-place sort of the caller's list all passed because
  only one projection was asserted (dexpace/morphic#119, dexpace/morphic#363).
- **Probe.** Delete each field the code writes (or each element of the fixture) one at a time and
  run the suite; for no-mutation promises, plant an in-place sort or fresh construction and assert
  on the caller's own value after the call.

## Make a failing test fail fast and name its cause
`tests-fail-fast-and-legibly`

- **Rule.** Guard preconditions with a fatal assertion (not null, a length) before dereferencing or
  indexing; diff member sets rather than counts; and give a hang-prone guard a bounded-time case
  that fails in seconds.
- **Why.** A crash or a whole-run timeout hides the cause, and a count mismatch names no member
  (dexpace/morphic#149, dexpace/morphic#379).
- **Probe.** Break the code under test and read the failure: it must name the cause within seconds
  and not crash.

## Finish every check before a golden write
`finish-checks-before-the-golden`

- **Rule.** Finish every check before any golden write. No assertion follows the write, and the
  guard ahead of the write reads a verdict no check still to run can change, a check the runner
  defers past the test's own body included.
- **Why.** A non-fatal assertion under the update flag rewrote the golden from regressed output
  (dexpace/morphic#149, dexpace/morphic#379). A deferred parallel check and an assertion after the
  write had not run when the guard read the verdict, so neither stopped the write
  (dexpace/morphic#1242).
- **Probe.** With the update flag, plant a regression that changes the golden at each kind of check,
  on both sides of the write and in each deferred check, and confirm no golden changes.

## When two paths give one answer, assert which one ran
`prove-which-path-answered`

- **Rule.** A test of a fast path, cache, rebuild branch, reuse check or stop point shows which path
  produced the result, by asserting the path was taken (index populated, counter, hook, distinct
  sentinel) or by planting a value only one path would return. Comparing results alone passes when
  the path is bypassed.
- **Why.** An index-versus-scan test compared the scan with itself when the index was disabled, a
  reuse test passed under content equality, and a cancellation row passed whichever boundary fired
  (dexpace/morphic#379).
- **Probe.** Disable the fast path or weaken the identity check (byte identity to content equality,
  skip the rebuild) and confirm the test reddens; if not, add the path-taken assertion or plant the
  divergence.

## A golden records; it does not assert a decision
`goldens-record-not-verify`

- **Rule.** A golden records what happened, not what is correct, and regeneration absorbs any
  change. Where a golden carries a design decision (field placement), a layout rule (column width)
  or is cited as pinning a behaviour, add a direct assertion; never hard-code a layout constant; and
  a golden writer must refuse trivially empty outputs such as null.
- **Why.** A literal column width of 9 misaligned longer commands and the regeneration accepted it,
  and a golden for a null document matched every later null document, asserting nothing
  (dexpace/morphic#312, dexpace/morphic#321).
- **Probe.** Delete the behaviour the golden is cited for from the input and confirm the golden
  bytes change; lengthen a rendered name past any constant width; call the golden writer with null
  and confirm it errors.

## Loop timing- and scheduling-sensitive tests before committing them
`nondeterministic-tests-proven-stable`

- **Rule.** Run a test that depends on timing or thread scheduling hundreds of times, through the
  path CI uses, with and without the race detector where the platform has one, before calling it
  stable, and diagnose without adding output. A cost is pinned by a count of the work done, never a
  timing ratio.
- **Why.** A ratio allowance of 3 against a separation of 2 failed CI on noise, a type checker raced
  on a shared import in a fraction of runs, and a leak test failing 2 in 1000 runs passed every run
  once a print was added (dexpace/morphic#494, dexpace/morphic#560, dexpace/morphic#535).
- **Probe.** Run it a thousand times through the runner's repeat option, plain and under the race
  detector: no failure for the test, every run for its planted defect, a planted race as
  `references/mutation.md#kill-rate-for-a-scheduled-detector` measures it.

## Keep a test's verdict independent of platform and privilege
`environment-independent-tests`

- **Rule.** Test each platform branch on any host by injecting that platform's reading: a test that
  runs the code on the host reaches the host's branch alone, and a fix that matters only on a
  platform CI does not run is such a branch. A fixture a privileged runner can bypass (a permission
  change under root) is replaced by one nobody can bypass, and a test that depends on a tool driver
  pins its mode.
- **Why.** A rooted-path fix was indistinguishable from the check it replaced on every CI host, and
  a permission-based test skipped under root, failing the coverage gate (dexpace/morphic#833,
  dexpace/morphic#344); scripts tested only the host's branch of a unit conversion and a command
  choice (dexpace/morphic#1143).
- **Probe.** Revert the platform fix and confirm the injected-reading test reddens; run the coverage
  gate once as root.

## Pin the expected order literally; never compare a run with itself or rely on map order
`ordering-tests-pin-the-order`

- **Rule.** A test asserting a sort or an order-invariant result pins the expected order or
  positions literally; a run compared with its own first output, or two orders compared only with
  each other, passes for any deterministic wrong answer, and an input whose order comes from a hash
  map passes a broken comparator by chance.
- **Why.** A comparator returning 0 passed sort tests, a two-order test passed when every finding
  was dropped, and a missing version tie-break passed about one run in five (dexpace/morphic#119,
  dexpace/morphic#565).
- **Probe.** Plant a comparator returning 0 and a dropped tie-break, run the test 50 times, and
  confirm every run fails; plant a uniformly wrong result and confirm the two-order test fails.

## Name fixtures so the right answer sorts last
`sort-order-fixture`

- **Rule.** When a change sorts for determinism, give each rule a fixture in which the semantically
  right site sorts last (declared at `/z`, reused at `/a`).
- **Why.** Pointer order picked the right site by coincidence in every fixture while the rule was
  not implemented, which a two-order oracle cannot see (dexpace/morphic#548).
- **Probe.** Make the code take the first site in sort order instead of applying the rule; the
  fixture whose right site sorts last reddens.

## When moving or rewriting tests, keep every case and the right file and package
`test-moves-preserve-cases-and-scope`

- **Rule.** Diff test case names before and after a table rewrite; file each test with the source
  file that defines the private symbol it calls; keep tests that use only the public API outside
  the package they test.
- **Why.** Consolidations silently dropped a table row and moved public-API tests into the internal
  package (dexpace/morphic#246, dexpace/morphic#92).
- **Probe.** Diff the passing case names the runner's verbose output prints before and after, since
  a listing of tests may name no table row; check the package of every touched test file; map each
  private call to its defining file.

## Keep an oracle's equality options from hiding its defect
`no-equivalence-that-erases-the-distinction`

- **Rule.** An equality, round-trip or order-invariance oracle uses no equivalence option (empty
  equal to absent, and the like) and excludes no field unless a probe shows the exclusion is
  needed. Any option or exclusion that erases the distinction the oracle guards turns that oracle
  blind to exactly its defect.
- **Why.** The round-trip oracle equated empty and absent and so hid null-versus-`[]` flips, and the
  order-invariance oracle excluded the naming hint, the very field the order-dependent hint bug
  lived in (dexpace/morphic#18, dexpace/morphic#375).
- **Probe.** For each option or ignored field in an oracle, remove it and rerun the corpus; then
  plant the flip the oracle guards (null against `[]`, a differing hint) and confirm the oracle goes
  red with the option in place.
