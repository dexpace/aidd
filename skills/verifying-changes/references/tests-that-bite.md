# Tests that bite

A test proves nothing until the defect it names has been planted and it went red. Coverage reached
is not behaviour held. `references/mutation.md` plants the defect; this file is for what a test must
hold so that the plant has something to redden.

## Show every guard and branch is load-bearing by breaking it
`every-guard-has-a-reddening-test`

- **Rule.** For each guard, skip, decoder check, refusal path or edge branch a change adds, moves or
  keeps, break it (`cond || true`, a looser condition, an early return) and require a test in the
  owning package to redden. Coverage proves reachability, not
  holding, and cannot see an untaken guard. A guard pinned in one check does not pin its siblings.
  If no fixture can reach a guard, as
  `aidd:reviewing-prs/references/testing.md#guard-only-unit-tests-reach` finds, say so beside it.
- **Why.** A package read 100% while an option dropping a required field on encode passed and a
  decoder guard loosened to a length check passed; no test took a guard's false side; a pure filter
  survived "always true" (dexpace/morphic#92, dexpace/morphic#264, dexpace/morphic#524,
  dexpace/morphic#566).
- **Probe.** Before a refactor moves code, plant a mutation per edge branch, and again after.

## Prove a test duplicates another with the narrowest plant it holds
`narrow-plant-for-duplication`

- **Rule.** Probe a claim a test duplicates another with the narrowest defect the test claims to
  hold (one comparison, one side of one guard, one dropped tie-break): the test duplicates another
  only when another test reddens under that same narrow plant. A broad plant breaking a whole
  mechanism reddens every test touching it and serves only the opposite claim, that a test reaches
  the mechanism at all.
- **Why.** At dexpace/morphic#2354's `cf8eb74e0`, making a comparator always return `-1` failed
  seven tests in its package, making one look a duplicate of five others; dropping only its ID
  tie-break failed two and left those five green (dexpace/morphic#2430).
- **Probe.** Run the narrow plant and list its failing tests: another test appears beside the one
  called redundant.

## Include the inputs a plausible wrong implementation mishandles
`inputs-at-the-edges-the-code-transforms`

- **Rule.** A table, property or fuzz test holds inputs at the representation's edges and in the
  classes a naive version gets wrong: characters needing escape, numbers a float or a machine
  integer cannot hold, invalid UTF-8, wrong-case or substring matches, partial overlaps, both edges
  of each range and just past them, one name in both positions, inputs a wrong
  collation sorts differently, the exact shape from the issue, and the seed that broke the property.
  Where two readers must agree, diff them over a generated space.
- **Why.** Removing escaping, bounding an index check by an integer parse, widening an acceptor or
  intersecting to one side all left suites green, with no row where the implementations diverge
  (dexpace/morphic#801, dexpace/morphic#834).
- **Probe.** Swap in the naive version (a substring match, an integer parse) and add edge rows
  until it reddens.

## Test a cut at every alignment
`cut-every-alignment`

- **Rule.** For code that cuts text on a boundary, put the bound at each byte of a multi-byte
  character (pad 0 to 3 bytes before a 4-byte one), and add a run of continuation bytes for the
  start-of-text guard.
- **Why.** Four green tests put the bound one byte into a character, so a loop turned into one step
  and a dropped `n > 0` both survived (dexpace/morphic#1130).
- **Probe.** In the cut's boundary loop, plant the loop as a single step, then drop its start-of-text
  guard; each must redden a case.

## Give every member of a family its own reddening case
`one-reddening-case-per-member`

- **Rule.** When code handles a family (routes sharing a loop, kinds through one dispatch arm, rows
  of a table, call sites of a helper, conditions of a predicate, exemptions of a check), each member
  needs a case that fails when that member alone is mutated (and before tidying shared fixtures,
  take `references/mutation.md#table-entry-before-tidying`). Coverage from a shared fixture or the
  real tree is not enough.
- **Why.** Webhook callbacks, object kinds through a generic arm and ID classification rows all
  passed when removed, because one member of each family was tested (dexpace/morphic#567,
  dexpace/morphic#834).
- **Probe.** List the members by grep, mutate each alone (skip the route, drop the clause, pass no
  argument at that site) and run the package's own tests.

## Build a negative fixture that only the guard decides
`negative-fixture-isolates-the-guard`

- **Rule.** A guard's case needs an input the code would mishandle without it: a value of the very
  type the guard checks, not one an earlier check refuses; a callee that does not tolerate the
  input; a document truly over budget; an outcome that differs between the buggy and the fixed
  code. A case both readings answer alike guards nothing.
- **Why.** A nil-guard test planted a nil that failed a type assertion first, and a budget test's
  fixture fit the remaining budget, so deleting either guard left the suite green
  (dexpace/morphic#360, dexpace/morphic#567).
- **Probe.** Delete the guard; if the case stays green, find why the input never needed it (tolerant
  callee, earlier failure, fits the budget) and redesign it.

## Revert the fix; a committed fixture must redden
`fix-must-move-a-golden`

- **Rule.** A fix whose regeneration changes no golden, or whose revert leaves every oracle green,
  shows the corpus lacks the shape it changes. Add a committed fixture with that exact shape, one
  where old and new behaviour disagree, and confirm the revert reddens it.
- **Why.** Defects in encoded fragments, constraints beside verbatim unions and outside references
  to inline positions survived because no committed input held the shape (dexpace/morphic#363,
  dexpace/morphic#119).
- **Probe.** Revert the fix's code and keep its tests and fixtures, in a detached worktree of the
  head removed after:
  `git diff <merge-base> HEAD -- ':(exclude,glob)<test file glob>' ':(exclude,glob)<fixture glob>' | git apply -R`.
  Run the whole suite; once a fixture reddens, check the golden diff is exactly the fix's effect.

## A fix in test code leaves a golden's revert empty
`test-only-fix-reverts-by-hand`

- **Rule.** The revert in `references/tests-that-bite.md#fix-must-move-a-golden` leaves test files
  alone, so for a fix in test code it is empty, which is no pass: undo the fix's hunks by hand, keep
  the assertions, and confirm a test reddens.
- **Why.** Putting an oracle's reader back on the default HTTP client left every test green until a
  test for it was added, with the revert printing nothing (dexpace/morphic#1235).

## Give competing sources distinct values
`distinct-values-for-competing-sources`

- **Rule.** When the result depends on which of two sources, sides, arms or rules wins, make them
  disagree: set the attribute on both sides with distinct values, set one of a symmetric pair alone,
  set a keyword without its companion, and make two orders contend for one node (for retry I/O and
  library mirrors, take `references/differentials.md#flaky-io` and
  `references/differentials.md#ask-the-library`). With equal or co-set values every reading passes.
- **Why.** Swapped exclusive bounds and a wrong reply channel passed, because fixtures set both
  bounds together and answered on the channel the operation binds (dexpace/morphic#274,
  dexpace/morphic#311).
- **Probe.** Plant the swap (min for max, reply for operation channel, overlay order reversed) and
  require red.

## Check an expected value outside the code before pinning it
`expected-value-is-not-the-bug`

- **Rule.** Take an expected output, count or grammar from a source that cannot drift with the code:
  the specification, the library's behaviour, the raw input, the next stage's parser. Run a "clean"
  fixture under the bounds the code enforces, confirm a "nothing to keep" input has nothing, and
  classify a new oracle's failures against the reference's raw output. An expectation restated from
  the same table agrees with the implementation when both are wrong.
- **Why.** Tests pinned a memory-exhausting fan-out as clean, YAML with an alias above its anchor as
  correct, and the loss of a summary as silence, so each guarded the bug (dexpace/morphic#99,
  dexpace/morphic#243).
- **Probe.** Run each expected-clean fixture under time and memory caps, feed expected output to the
  next parser, and grep the input for what the expected output omits.

## Check that the assertion itself can fail
`assertion-must-be-able-to-fail`

- **Rule.** An assertion is vacuous when its form cannot fail: a selector matching every map, a
  predicate wrong on zero matches, an equality between values of different types, a bound a derived
  set can never exceed, a completeness grid counting deduplicated sets where the fixture builds
  occurrences. Test a checker on its degenerate inputs before trusting it. After retyping a field,
  and after each merge of `main` into that branch, find assertions whose sides differ in type with
  a type-checker scan: grep cannot see types.
- **Why.** An assertion library compares dynamic types, so once a field changed type, `Equal` with a
  string always failed and `NotEqual` always passed; a bare selector admitted any carrier
  (dexpace/morphic#549, dexpace/morphic#345).
- **Probe.** Feed each helper its zero-match, all-match and wrong-type inputs; remove one grid cell
  and see completeness report it.

## Pin each bound at the limit and one past it, at every site
`boundary-cases-at-the-boundary`

- **Rule.** A cap, depth bound, budget or threshold needs cases at the limit, one below and one
  above, comparing the whole output and asserting the charged amount where a bound charges. Assert
  that the production constructor wires the constant. Plant "lowered by one" at each site
  separately (`references/tests-that-bite.md#lower-a-bound-where-it-applies`), on the arithmetic
  rather than through a type that clamps it. Name in the PR any constant past test scale.
- **Why.** Off-by-one mutants passed tests placed a level past the bound; ten bound sites survived
  on `main` because their tests used budgets far from the edge; a limit constructor clamps -1 to
  zero, so planting through it changed nothing (dexpace/morphic#340, dexpace/morphic#1140).

## Plant a bound lowered by one where it is applied, never where it is declared
`lower-a-bound-where-it-applies`

- **Rule.** Plant "lowered by one" where the bound is applied, never at its declaration: a test
  sizing its input and its expectation from the constant moves with that plant and stays green. A
  test asserting the bound's value as a literal catches a changed constant, which one reading the
  constant cannot. Where the bound is slack, plant also at the tightest value that still holds.
- **Why.** A limit on listed lines, lowered where it was declared, passed the test reading it, and
  lowered in the call applying it failed; a slack bound of 256 passed at 255
  (dexpace/morphic#2474).
- **Probe.** Lower the constant, then restore it and lower its use: a test that holds the bound
  fails on the second, whatever it does on the first.

## Raise a time limit's outcome through a seam, not a real timeout
`limit-outcome-through-a-seam`

- **Rule.** A test of what follows a time limit raises the limit's outcome itself, through a seam or
  a patched call, and leaves a real limit to a test asserting only that the limit fired. A real
  limit raced against a child starting passes or fails by the machine's load.
- **Why.** A test giving a stub one second to start, print and sleep passed alone and failed seven
  of eight runs with copies of the suite running beside it (dexpace/morphic#1210).
- **Probe.** Run the suite in six concurrent copies; each passes.

## Give each table row the state it can change
`row-owns-its-state`

- **Rule.** What a row can change, such as a working directory or a file, is set up in the row, not
  the parent test, so a failure names the row that broke, not every row after it. A review meeting
  that fallout reports the test, beside counting kills by
  `references/mutation.md#a-kill-in-a-row-run-alone`.
- **Why.** A flag-parsing table shared one temporary directory across its 21 rows, and a plant only
  its first row reaches failed all 21; with a directory per row, it failed one
  (dexpace/morphic#1622, dexpace/morphic#1516).
- **Probe.** In a sequential table, plant a defect only the first row reaches that changes what the
  Rule names and lets every later row run, then count the failing rows in the verbose output: one.

## Test a copy, or a read its owner hands out, by writing after taking it
`write-after-the-copy-or-read`

- **Rule.** Test a copy by writing into it (append, set a key) and asserting the
  original unchanged, and a read its owner hands out by keeping it across the owner's later writes,
  before and after the first. On a copier that fills a whole value before refilling its reference
  fields, plant skipping a refill as well as zeroing a field
  (`references/tests-that-bite.md#require-the-copy-before-writing-it`).
- **Why.** A copier prefilled the whole value, so a mutant skipping an empty map left the copy
  sharing the original's, past a test of the copy's values (dexpace/morphic#1097); a
  group read stayed stable until its slice was compacted in place, then skipped an element, past a
  random test comparing each read at once (dexpace/morphic#1145).
- **Probe.** The planted skipped refill reddens the test writing into the copy.

## Require a copy's contents before writing into it
`require-the-copy-before-writing-it`

- **Rule.** A test that writes into a copy or a handed-out read first checks its contents with a
  fatal assertion, so a plant zeroing a map or a reference fails on that check: written into, the
  zeroed field crashes, which can end the whole test process and leave every test after it
  unreported.
- **Why.** A zeroed field planted in a table's row copy panicked two tests writing into the copies
  they took, and the lookup tests reported nothing (dexpace/morphic#2241, dexpace/morphic#2305).
- **Probe.** Plant the zeroing on the copier: the run lists a failure for each copy test and no
  crash.

## Run several operations between checks in a random test of deferred work
`random-test-leaves-state-pending`

- **Rule.** Where the code defers work (pending removals, caches, dirty flags), a random or model
  test runs several operations between its oracle's checks and observes some mid-operation: a check
  reading through the path that settles the state settles it every step. Plant a defect that needs
  the pending state, and see the random test alone redden.
- **Why.** An editor's random test compared every read after each edit, so no removal was pending
  when the next update ran, and three planted defects passed it; one to three edits between checks
  killed all three (dexpace/morphic#1145).
- **Probe.** The plant, run against the random test alone.

## Test an API not built yet against a stub that builds
`test-first-against-a-stand-in`

- **Rule.** Declare the planned signature first, as a stub that builds and returns zero values or an
  error saying it is not built, so the tests' red names each failing test, not a build failure
  (`references/mutation.md#read-the-kill-in-the-output`). Until its caller lands, it takes whatever
  the repository's dead-code check asks of code only tests call. The stub and its tests may be one
  commit that builds with only those tests failing, pushed only with the commit filling it, never
  merged unfilled.
- **Why.** A builder given a plan naming an unbuilt API settled alone where its tests live, what
  they build against and what counts as red (dexpace/morphic#2364).
- **Probe.** At the stub's commit, the build and static checks pass and running those tests reports
  a failure naming each, no build failure; at the fill's, they pass.

## Assert the close count on every failure, cancel and race path a test drives
`failure-path-tests-count-closes`

- **Rule.** A test driving a failure, cancel or completion-race path asserts each resource produced
  on it (a response, a stream, a connection) was closed exactly once, through a fake counting
  `close()`; one asserting only that nothing threw stays green with the close deleted. Delete the
  close and require the test to redden.
- **Why.** Deleting a paginator's close on a parse failure would have left the build green until a
  test was added (dexpace/java-sdk#206, dexpace/java-sdk#207); the race that leaks a response runs
  in a test that checks no close (dexpace/java-sdk#270).
- **Probe.** Replace the close on the path with a call that does nothing (`response.hashCode()`):
  the path's tests fail.

## Test each value of each input a decision change reads
`each-axis-the-change-reads`

- **Rule.** A change to a decision reading several inputs, such as retry eligibility or redirect
  handling, gets a case per value of each input it reads, not only the one its PR names: for a
  retry, body absent, replayable and one-shot, crossed with idempotent and non-idempotent methods;
  for a redirect, host as name, IPv4 and bracketed IPv6, with and without userinfo and port, each
  redirect status and each target scheme.
- **Why.** A change stopped retrying a body-less POST but tested only the body axis, and rebuilt
  userinfo stripping textually but tested only percent-encoding, not an IPv6 host
  (dexpace/java-sdk#13, dexpace/java-sdk#17, dexpace/java-sdk#20).
- **Probe.** Plant a defect on one value of an axis the PR does not name (strip an IPv6 host's
  brackets, retry every method): a case for that value alone fails.

## Delete a branch that changes no result instead of testing it for coverage
`unreachable-branch-deleted-not-covered`

- **Rule.** Before writing a test to reach a fallback, catch or guard, name an input through the
  public API that takes it and changes the result. Where no input changes the result, delete the
  branch, bar one `aidd:reviewing-prs/references/testing.md#guard-no-input-observes` or
  `aidd:reviewing-prs/references/testing.md#guard-a-binding-rule-requires` keeps: a coverage floor
  is met by behaviour, not by visiting lines no caller reaches.
- **Why.** A test reached a fallback formatter that throws whenever the primary throws, "for
  coverage"; a handler closed a response its caller never passes on failure; a buffer's grow kept
  an arm its one caller never took (dexpace/java-sdk#379, dexpace/java-sdk#389,
  dexpace/java-sdk#176, dexpace/java-sdk#190).
- **Probe.** Replace the branch with its main path: every test stays green, and the inputs at the
  edges of its domain give the same result or error as before.

## Test an I/O behaviour on each implementation users get, past the default, at the wire
`transport-test-at-the-wire`

- **Rule.** A test of a transport or other I/O behaviour runs against each implementation the API
  hands its users, built as users build it, not only one the test passes in; pushes the setting
  under test past the underlying library's default; and asserts what the other side records
  (framing headers, request count) or the native call's state, not only body bytes or a future's
  state.
- **Why.** A streaming-upload test compared digests while a 100 KiB upload went chunked; a timeout
  test's delay sat inside the library's default read timeout; a send-once test used a caller-built
  client, leaving the managed client's re-send untested (dexpace/java-sdk#241,
  dexpace/java-sdk#141, dexpace/java-sdk#275, dexpace/java-sdk#335).
- **Probe.** The digest-comparing test passes while one asserting the upload's `Content-Length`
  against what the server recorded fails.

## Test a library adapter on each route the library takes into it
`adapter-tested-on-every-library-route`

- **Rule.** Tests of an adapter to a library cover each path the library takes into it, not only
  the author's: for a (de)serializer, a missing key, polymorphic content, containers, property
  annotations and unwrapping; for a transport, each method or body shape the library treats
  specially.
- **Why.** A tri-state wrapper read a missing creator key as null, so a PATCH round trip cleared the
  field; a polymorphic value lost its type id; a transport library rejected the body-less `POST`
  the SDK's model allows (dexpace/java-sdk#269, dexpace/java-sdk#272, dexpace/java-sdk#21,
  dexpace/java-sdk#82).
- **Probe.** List the library's entry points into the adapter from its interface or documentation,
  and run a case per entry point; a case only the author's route reaches covers none of the others.

## Test a parser or renderer at each spelling its grammar allows or forbids
`header-grammar-every-spelling`

- **Rule.** A change to a parser or renderer of a standard grammar, such as an HTTP header field,
  tests each spelling the grammar allows and each it forbids: in a list, empty elements (`a,,b`),
  optional whitespace around separators and around `=`, quoted-pair escapes, a token opening with a
  symbol the grammar admits, one list split across repeated fields, which a consumer reads joined,
  and a stray token where the grammar ends. A rendered value parses back equal.
- **Why.** A stray trailing token parsed as a second challenge; a challenge on a second
  `WWW-Authenticate` line never evicted a revoked token; `,,` dropped a parameter
  (dexpace/java-sdk#111, dexpace/java-sdk#199, dexpace/java-sdk#239, dexpace/java-sdk#286).
- **Probe.** Parse `Digest realm="x",, nonce="abc"` and `Negotiate /w8AAA==`: each yields the
  scheme and parameters its grammar gives.

## Bound every wait in a test with a generous failsafe, and order threads by a latch
`bounded-test-waits`

- **Rule.** A test waits on another thread or a future with a wait bounded by a generous failsafe
  the repository names, never an unbounded wait nor a tight deadline, and orders itself against
  another thread with a latch or barrier, never a sleep.
- **Why.** An unbounded wait hung until the runner's timeout; 2 s failsafes flaked under parallel
  builds until raised to 30 s; a sleep-ordered cancellation test became a latch
  (dexpace/java-sdk#103).
- **Probe.** A planted hang fails within the failsafe, not at the runner's timeout; a grep of the
  tests for unbounded waits and sleeps lists none.
