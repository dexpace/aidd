# Testing

The angle that attacks each function the change adds or alters with inputs meant to break it, and
each test with defects it should catch. It loads `aidd:verifying-changes`. A scratch test or an
input run in the review's worktree is a probe, and a plant goes in a throwaway worktree of its own
(`aidd:verifying-changes/references/mutation.md#plant-in-a-throwaway-worktree`); a package's whole
suite is CI's, bar one package's where a claim turns on it
(`references/claims-and-process.md#gate-claim-without-a-run`).

1. Cross each changed function with the input classes it can meet
   (`references/testing.md#function-by-input-class`), a path with each spelling of the working
   directory (`references/testing.md#path-by-working-directory-spelling`), at the edges the code
   transforms
   (`aidd:verifying-changes/references/tests-that-bite.md#inputs-at-the-edges-the-code-transforms`)
   and at each bound
   (`aidd:verifying-changes/references/tests-that-bite.md#boundary-cases-at-the-boundary`).
2. Plant defects past the PR's list (`references/testing.md#plant-beyond-the-listed-mutants`), by
   `aidd:verifying-changes/references/mutation.md`: in each input class a claim covers
   (`references/testing.md#plant-each-class-a-claim-covers`), in each member a change adds to a set
   an untouched test or comment claims of (`references/testing.md#claim-the-change-widens`), where
   only the callers a check leaves out reach
   (`aidd:verifying-changes/references/mutation.md#plant-past-the-included-callers`), in each caller
   of a helper a test holds through others
   (`aidd:verifying-changes/references/mutation.md#plant-a-bypass-in-each-caller`), on a run owning
   its cache (`aidd:verifying-changes/references/mutation.md#mutant-run-owns-its-cache`), each kill
   read against its plant (`aidd:verifying-changes/references/mutation.md#kill-reaches-the-plant`),
   and no plant run on output compiled before it
   (`aidd:verifying-changes/references/mutation.md#plant-without-stale-output`).
3. Hold each test the change adds or edits to what its name claims
   (`aidd:verifying-changes/references/assertions-and-reach.md#assertion-targets-what-the-name-names`),
   to the stage it must reach, as a transport test reaches the server
   (`aidd:verifying-changes/references/assertions-and-reach.md#fixture-still-reaches-its-stage`),
   to failing when the code is wrong
   (`aidd:verifying-changes/references/tests-that-bite.md#assertion-must-be-able-to-fail`), an
   absence read on its field
   (`aidd:verifying-changes/references/assertions-and-reach.md#absence-on-the-field`), a time
   limit's outcome raised through a seam
   (`aidd:verifying-changes/references/tests-that-bite.md#limit-outcome-through-a-seam`), an
   outcome no platform, privilege, thread schedule or test order can change
   (`aidd:verifying-changes/references/assertions-and-reach.md#environment-independent-tests`), and
   each table row setting up the state it can change
   (`aidd:verifying-changes/references/tests-that-bite.md#row-owns-its-state`).
4. For a check, a lint rule or a build target the change adds, plant what it must catch and what it
   must pass, by `aidd:verifying-changes/references/checkers.md`, among them
   `aidd:verifying-changes/references/checkers.md#gate-target-draws-a-plant` and
   `aidd:verifying-changes/references/checkers.md#lint-probe-lists-every-finding`; for one replacing
   another, take `references/testing.md#replacement-gate`.
5. For a reader, parser or grammar the change rewrites, fuzz it against the one it replaces
   (`references/correctness.md#refactor-differential-fuzz`).
6. Find each guard the change adds or alters that only unit tests reach
   (`references/testing.md#guard-only-unit-tests-reach`). Where the change adds one predicate at
   many sites, revert each site alone (`references/testing.md#redundant-guard`), prove any test
   duplication claim with the narrowest plant
   (`aidd:verifying-changes/references/tests-that-bite.md#narrow-plant-for-duplication`), and where
   a test stays green with either of two mechanisms removed, remove both
   (`references/testing.md#two-mechanisms-one-test`).
7. Tell a failure that is the machine's, a full disk, a removed cache, load or a stale tool, from
   the change's (`aidd:verifying-changes/references/toolchain.md#full-disk-reads-as-a-failure`,
   `aidd:verifying-changes/references/toolchain.md#gate-failure-under-load`).

When the review fixes, each gap becomes a test seen to fail on its planted defect. The matrix is the
function-by-class cells and the mutants planted, killed and judged equivalent, each with its reason.

## Attack each changed function with every input class it can meet
`function-by-input-class`

- **Rule.** Cross each function the change adds or alters with the input classes it can meet:
  empty, one and many; each limit at N-1, N and N+1; duplicates and the opposite order; deep,
  cyclic, wide and aliased shapes; escapes and invalid UTF-8; each callee's error; a cancelled or
  interrupted call; for a path, `references/testing.md#path-by-working-directory-spelling`. Run
  each cell as a probe, or settle it by a reason the report names, such as a type ruling the class
  out. A cell that misbehaves is a correctness finding; one the code takes its own path for needs a
  test failing when it breaks.
- **Why.** Every corpus missed two defects in moved readers, each shown by one input
  (dexpace/morphic#1016), and sampling rounds found what the first should have
  (dexpace/morphic#1402).
- **Probe.** Count the cells, and those a reason settled.

## Plant defects past the ones a PR lists
`plant-beyond-the-listed-mutants`

- **Rule.** Re-plant every mutation the PR lists, from its literal edits
  (`aidd:verifying-changes/references/claims.md#cite-a-plant-by-its-edit`) or, where it gives only a
  count and class, by `aidd:verifying-changes/references/mutation.md#rebuild-lost-plants`, then
  plant your own at each new branch, call and argument the list skips, past each member of a limit
  the change states (`aidd:verifying-changes/references/claims.md#comment-claims-held-by-test`) and
  in each class a claim covers (`references/testing.md#plant-each-class-a-claim-covers`), until
  `aidd:verifying-changes/references/mutation.md#plants-stop-at-a-held-grid`. A listed mutant
  reddening a test shows only that its own site is pinned.
- **Why.** Each mutant a PR listed reddened a test, while dropping an argument its new code passed
  reddened none (dexpace/morphic#1153). Another PR's listed mutants reddened tests too, while its
  new checks fired on text writing no reference (dexpace/morphic#1406).
- **Probe.** The report lists each listed mutant re-planted and each of its own, with the test each
  reddened or none.

## Plant in each input class a claim covers and its table leaves out
`plant-each-class-a-claim-covers`

- **Rule.** For a claim of every or no in a PR body, test name or comment, list the input classes it
  covers beside the rows its test's table holds, and plant a change scoped to each class with no
  row, such as a guard skipping only that class: every listed plant can redden while the claim
  fails for a class the table omits.
- **Why.** A body said a change adding a report on a union's branch over a loop now fails a test,
  while its table held a union only beside other keywords; a plant skipping two kinds of union drew
  the report and passed (dexpace/morphic#1514, dexpace/morphic#1594).
- **Probe.** Each class with no row names its plant and the test that reddened.

## Hold untouched tests and doc comments to a member added to their set
`claim-the-change-widens`

- **Rule.** Where a change adds a member to a set (a method on a type), hold each test name
  and doc comment on the set claiming something of every member, even untouched ones: plant in the
  new member a defect the claim covers (`references/testing.md#plant-each-class-a-claim-covers`)
  and watch a test redden.
- **Why.** A PR added two methods to a type documented as safe for concurrent use, and its first
  round, reading only tests it edited, never met the test asking every method that: an
  unsynchronized build passed the race detector until it asked both
  (dexpace/morphic#1354, dexpace/morphic#1623).
- **Probe.** In the set's package,
  `git grep -nE '<test declaration>.*((Every|Each|All|Any|No|Never|Only|Always)[A-Z_(]|[^[:alnum:]]([Ee]very|[Ee]ach|[Aa]ll|[Aa]ny|[Nn]o|[Nn]ever|[Oo]nly|[Aa]lways|[Cc]omplete)([^[:alnum:]]|[A-Z])|Complete)' -- <its test files>`,
  (`<test declaration>` as `func Test`, `fun`, `void` or `def test`) and
  `git grep -niE 'thread-safe|safe for concurrent|every (field|member|method)'` over its doc
  comments list candidates.

## Cross a function holding a path with each spelling of the working directory
`path-by-working-directory-spelling`

- **Rule.** A function the change adds or alters that stores or compares a path, a test helper's
  too, is probed from the working directory reached directly and through a symlink, with the path
  relative and absolute.
- **Why.** Two absolute references naming one file through a directory and a symlink to it each
  went unresolved from the other's directory (dexpace/morphic#1040), and a test helper failed run
  from a symlink to its tree (dexpace/morphic#1373, dexpace/morphic#1582).
- **Probe.** Each such function's probe from `cd <dir>` and from `cd <link to dir>`, both spellings
  of the path.

## Revert each rewritten site, and delete a guard no outcome needs
`redundant-guard`

- **Rule.** When a PR adds one predicate at many sites, revert each site to `main`'s spelling alone.
  For any guard (`references/testing.md#unreached-alternative-is-a-guard`) whose revert or mutant
  survives (`references/testing.md#guard-only-a-cost-test-notices`), or that
  `references/testing.md#guard-only-unit-tests-reach` finds, ask whether removing it changes an
  outcome (`references/testing.md#guard-judged-by-input-class`), the reader it falls through to
  included. Where one changes, even in the function's result before a later stage masks it, keep the
  guard, pinned directly. Where none can, a second reader makes the check: delete the guard, bar one
  `references/testing.md#guard-no-input-observes` or
  `references/testing.md#guard-a-binding-rule-requires` keeps, and let a test reaching the branch
  fail if that reader changes.
- **Why.** A choke point covered five survivors and a function's own grammar one
  (dexpace/morphic#1066, dexpace/morphic#1140). A null check before a null-safe library getter had
  nothing to pin, while the same check beside it kept a test from crashing (dexpace/morphic#742,
  dexpace/morphic#1189).

## Judge a guard redundant by an input of each class it or its reader tells apart
`guard-judged-by-input-class`

- **Rule.** Before deleting a guard by `references/testing.md#redundant-guard`, name the input
  classes its own condition picks out and those the reader it falls through to tells apart, such as
  each kind of value it judges, and run one input of each with the guard in place and removed. A
  class whose outcome moves keeps the guard, as does one only a later toolchain or library sends,
  commented by `references/testing.md#guard-no-input-observes`.
- **Why.** A guard its mutant left green was deleted, and a one-item list reaching the reader
  through a union then lost its finding until the guard came back (dexpace/morphic#2570).
- **Probe.** The report lists each class with its input and both outcomes, never a green suite.

## Keep a check another rule requires, though no outcome needs it
`guard-a-binding-rule-requires`

- **Rule.** `references/testing.md#redundant-guard` deletes no check that a rule of the repository
  requires of every function whatever the outcome, such as an error's check where every error is
  handled, or a limit on a loop, queue, retry, buffer or timeout where each is bounded. A survivor
  removing one is recorded as equivalent, with the rule that keeps it, only where no input class
  moves an outcome (`references/testing.md#guard-judged-by-input-class`). Where one does, as a limit
  no test reaches, a test is missing.
- **Why.** A parse error's check decided nothing the check beside it did not, and a limit capped a
  report read only at its start. Each removal passed every test, and the rule read as asking for
  their deletion (dexpace/morphic#2585).
- **Probe.** The report lists each such survivor beside the rule that keeps its check.

## Count an alternative a loop tries, or a default, that no input reaches as a guard
`unreached-alternative-is-a-guard`

- **Rule.** An entry of a list of alternatives tried in order, and a switch's or lookup's default,
  are guards to `references/testing.md#redundant-guard`: plant each one's removal, as coverage
  counts an entry run once its list is built. One left unreached because an earlier entry always
  answers first is deleted, or kept where `references/testing.md#guard-no-input-observes` or
  `references/testing.md#guard-a-binding-rule-requires` would. A table whose entries each draw a
  test row is reached.
- **Why.** A check tried two pairs of values in turn, and the first always answered: removing the
  second left every test green (dexpace/morphic#2589).
- **Probe.** The report lists each entry and default planted out, with its verdict.

## Count cost tests in a mutant's run, and keep a guard that only they notice
`guard-only-a-cost-test-notices`

- **Rule.** A revert or mutant survives only by passing the run
  `aidd:verifying-changes/references/mutation.md#mutation-survivor-scope` names, uncached, with a
  long timeout and never a filtered subset: cost is an outcome, so cost tests count. A guard whose
  removal only a cost test notices is an optimization: it stays, a comment at its line says so, and
  a test counting its work holds it. Without a cost test, grow its input one dimension at a time
  before deleting the guard.
- **Why.** Removing a guard that skips a flattening where nothing needs it failed only two scaling
  tests, whose allocations nearly quadrupled per doubling: validation turned quadratic
  (dexpace/morphic#2354, dexpace/morphic#2384).
- **Probe.** Plant the guard's removal and run the package's whole suite uncached: only cost tests
  fail.

## Read a cost-only mutant by a measure at two input sizes
`cost-move-by-a-measure`

- **Rule.** Measure a mutant changing no answer by the work it does, such as statements, allocations
  or bytes, never by time, at two sizes of each input dimension it touches. One moving concurrency,
  calls to another system or waiting is measured by the most in flight, the calls made or the delays
  asked for, summed. A move constant across both sizes and under 1% of the total leaves it
  equivalent, bar a limit's mutant, its reason naming the measure and the move, unless a cost test
  holds it (`references/testing.md#guard-only-a-cost-test-notices`); any other makes it observed.
  Where no measure fits, it is unsettled.
- **Why.** Three review rounds each settled one by hand (dexpace/morphic#2595). Cutting 8 workers to
  1 took eight times as long.
- **Probe.** Each cost-only equivalent listed names its measure, both sizes and the move.

## Find the guards only unit tests reach from the end-to-end suite's profile
`guard-only-unit-tests-reach`

- **Rule.** Each package's own coverage hides code only unit tests reach. Profile the end-to-end
  suite alone over every package it drives, list the changed files' unreached blocks, and plant
  each guard or branch: one whose plant leaves that suite green is reached by unit tests alone, so
  ask of it what `references/testing.md#redundant-guard` asks, cost tests included.
- **Why.** An end-to-end suite passed a crash planted in a nil guard, which only a unit test calling
  the function with nil failed on (dexpace/morphic#2385).
- **Probe.** The end-to-end profile lists the guard's block unreached, and its plant leaves that
  suite green while a unit test fails.

## Keep an unobserved guard that mirrors delivery or defends an unsent input class
`guard-no-input-observes`

- **Rule.** A guard whose removal no input observes stays, with a comment at its line saying why
  (`references/findings.md#oddity-needs-a-comment`), where it holds a consumer to the predicate
  another reader delivers by
  (`aidd:verifying-changes/references/derive-never-maintain.md#parallel-implementations-agree`), or
  keeps a function right over an input class no caller sends yet, which a direct call pins.
- **Why.** Forcing a guard open changed no output, but deleting it leaves consumption on one
  predicate and delivery on two, so a drift between them drops a value silently
  (dexpace/morphic#1689). A function over no branches would say every value a document writes
  (dexpace/morphic#1688, dexpace/morphic#1692).
- **Probe.** `git grep -nF '<predicate>('` for another reader gating the same data by it, and a
  direct call with the input class no caller sends.

## A test that two mechanisms each keep green proves neither
`two-mechanisms-one-test`

- **Rule.** When a test survives removing one mechanism and separately survives removing another,
  plant the pair. Where each has an input only it decides, plant that input and say in the test's
  doc which test holds each mechanism alone. Where neither has one,
  `references/testing.md#redundant-guard` decides: keep the one the code needs, and name the pair's
  plant in the comment on it.
- **Why.** A test survived removing a recorded hint, and separately survived restoring the old
  guess; only both removed turned it red (dexpace/morphic#553). For two guards no input separates,
  the two rules asked opposite things (dexpace/morphic#1610).
- **Probe.** For each mechanism, the input only it decides, or the reason none exists.

## A cheaper replacement must catch what the tool honours
`replacement-gate`

- **Rule.** Before accepting a grep or script in place of a linter, plant every spelling the tool
  honours, and require the new check to refuse a superset of what the old gate refused.
- **Why.** A grep for suppression comments missed spellings the linter it replaced honours
  (dexpace/morphic#836).
- **Probe.** Plant each suppression spelling the linter's own matcher accepts on a breach, in a
  module the linter runs on, beside one bare breach: the linter reports only the bare one, and the
  new check refuses every plant.
