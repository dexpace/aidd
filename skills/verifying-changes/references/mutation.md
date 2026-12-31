# Planting defects

Plant a defect in a throwaway worktree, run the real test command there, and read its output
yourself. These rules are the ways that reading still lies. `<test one>` is the repository's command
running one test; the platform's `go-verifying-changes` or `jvm-verifying-changes` skill, where the
repository enables one, names its runner's lines and its ways to plant without writing the tree.

## Plant every temporary edit in a throwaway worktree
`plant-in-a-throwaway-worktree`

- **Rule.** Plant a mutant or instrumentation in a detached worktree, never in
  the tree you work in: `git add` new files, then
  `git worktree add --detach <dir> $(git stash create)`, which holds uncommitted work without
  touching the stash list. Restore it by `references/mutation.md#restore-however-the-run-ends`, and
  `git worktree remove --force <dir>` at the end, never `git worktree prune`, which drops every
  worktree whose directory is missing. A tool caching what it compiled takes
  `references/mutation.md#plant-without-stale-output`.
- **Why.** Restores in the working tree failed: a backup from the wrong copy (dexpace/morphic#591),
  one shared by two files (dexpace/morphic#566), a full disk (dexpace/morphic#1141,
  dexpace/morphic#1143), bytecode outliving a mutant (dexpace/morphic#1143), and a
  `git mv` plant surviving `checkout` (dexpace/morphic#1541).
- **Probe.** `git status --short` in your own tree lists only your changes, and
  `git worktree list` no longer names the throwaway.

## Restore a planted worktree whole, however its run ends
`restore-however-the-run-ends`

- **Rule.** Stop the run (`references/mutation.md#stop-a-plant-run`), then restore with
  `git -C <dir> checkout -qf --detach <its commit> && git -C <dir> clean -qffdx`, undoing a `git mv`
  or commit, ignored files too; `-e node_modules` keeps a folder installed before the first plant. A
  script does both in a `finally`, its `INT`, `TERM` and `HUP` handler ignoring all three before it
  raises, or in `bash` alone by `trap 'set +e; trap "" INT TERM HUP; <stop>; <restore>' EXIT`.
  Before each plant, `git -C <dir> status --short --ignored` prints only what was kept, or the loop
  ends.
- **Why.** A leftover ignored file failed the next run (dexpace/morphic#2543); a restore after the
  run left a timed-out plant (dexpace/morphic#2519).
- **Probe.** Send a runner `TERM` mid-test, twice, and let another end: that `status` is empty, and
  stays so past the test's end.

## Plant in an unpacked copy where the repository must stay unwritten and no overlay reaches
`plant-in-an-unpacked-copy`

- **Rule.** `git worktree add` writes metadata into the repository. Where that is ruled out and no
  overlay reaches the plant, unpack a copy with `git archive <head> | tar -x -C <dir>`, then
  `git init`, `git add -A` and a commit there (`git -c` gives an identity), since `git init` alone
  leaves `status` and `diff HEAD` nothing to compare. The copy holds no history, so it serves a
  plant alone; a review reading the branch's commits takes a `git clone -n`.
- **Why.** Reviews improvised this, one writing the metadata its round ruled out
  (dexpace/morphic#1233, dexpace/morphic#1235, dexpace/morphic#1238). In a copy, the subject check
  read only the copy's own commit, and the merge of `main` refused unrelated histories
  (dexpace/morphic#1537).
- **Probe.** Plant a line in the copy: `status` names one file.

## Check the tree holds one mutant before reading its verdict
`one-mutant-per-verdict`

- **Rule.** Before reading a mutant's verdict, check that the tree holds that mutant and nothing
  else: `git -C <dir> status --short` names only its file, and `git -C <dir> diff HEAD` shows its
  one change to a tracked file, since `git diff` alone hides a staged or untracked plant. A loop
  planting several runs the check every round and reads no verdict past a failed one. A plant
  removing a call removes the call: one discarding its result, error or exception still runs it.
- **Why.** A plant loop restored from a path it never wrote, so six mutants stacked, each reading as
  a kill, and every verdict after the first was void (dexpace/morphic#1153). A plant ignoring a
  call's error left the call running, and read as a hole in a PR's central claim
  (dexpace/morphic#1233).

## Give each plant run at the same time a copy of its own
`one-copy-per-concurrent-plant`

- **Rule.** Plants run at the same time each take a worktree or unpacked copy of their own, beside a
  build cache of their own (`references/mutation.md#mutant-run-owns-its-cache`), or go through a
  build-tool overlay that writes no tree, where one reaches.
  `references/mutation.md#one-mutant-per-verdict`'s check holds only in a copy no other worker
  writes: another worker can plant after it passes, and one worker's restore wipes another's plant
  mid-run.
- **Why.** In a scratch module, worker A checked its one plant, worker B planted in another file,
  and A's run failed both workers' tests (dexpace/morphic#2362).
- **Probe.** Plant in two files of one copy and run both tests: each fails, though the first plant's
  check named one file.

## Read a kill in the output, never in the exit status
`read-the-kill-in-the-output`

- **Rule.** A mutant is killed only where the output names a failing test (the runner's own failure
  line) and the mutant compiled. A compile or setup failure, a run matching no test, a unit failing
  with no test named (an exit from inside a test, the runner's own timeout), a run of no tests, a
  module that did not load, and what `references/mutation.md#run-a-limit-or-a-stray-panic-ended`
  names are no verdict. Adjust a mutant until it compiles.
- **Why.** Unused variables and imports turned mutants into build failures read as "not caught"
  (dexpace/morphic#321, dexpace/morphic#322) and as "killed" with no failure listed
  (dexpace/morphic#1100); a test-binary flag placed before the package failed setup
  (dexpace/morphic#1555).
- **Probe.** Plant an unused local: the run reports a compile failure and names no failing test.

## A run a limit or a stray panic ended is read by what it printed
`run-a-limit-or-a-stray-panic-ended`

- **Rule.** A run that names no failing test and exits 124, 137 or 143, the codes `timeout`, a
  `KILL` and a `TERM` give, or prints fewer results than units it ran, is no verdict: a limit ended
  it. A crash with no failing test above it, as one off the test's own thread prints, bar the
  runner's timeout, is a kill only where its stack passes through the plant, reported with its test
  unnamed.
- **Why.** A `timeout 5` on a hanging test exited 124 with no failure, a panic on another goroutine
  printed a package failure alone (dexpace/morphic#1585), and the runner's timeout held in its stack
  a function a plant only slowed.
- **Probe.** Plant a hang in a test: `timeout 5 <test one>; echo $?` prints 124 and no failure.

## Count a shared-state table row's kill only from the row run alone
`a-kill-in-a-row-run-alone`

- **Rule.** Where a table's rows share state, run each row a mutant fails on its own before counting
  it, through the runner's filter naming the row as verbose output spells it, its
  regular-expression characters escaped, in single quotes with a quote written `'\''`, and see the
  run start that row alone: a row failing only after another left state behind is fallout, not a
  kill. The shared state is reported too (`references/tests-that-bite.md#row-owns-its-state`).
- **Why.** A plant failed four rows of a flag-parsing table, and two passed alone, failing only on a
  file the first row left (dexpace/morphic#1538, dexpace/morphic#1516). A pattern in double quotes
  expanded a row's `$ref` to nothing and ran no test (dexpace/morphic#1532).
- **Probe.** Each row counted as a kill shows, from a run alone under the plant, the runner's line
  starting it.

## A mutant run owns its cache and stops before the disk fills
`mutant-run-owns-its-cache`

- **Rule.** Point each mutant worker at a copy and a build cache of its own
  (`references/mutation.md#one-copy-per-concurrent-plant`), the cache cleaned past a size, turn off
  the static checks the test command runs beside the tests, and check free disk before each verdict
  inside the planting loop, stopping under a floor. A mutant in a package others import rebuilds
  everything above it, and a full or shared cache turns verdicts into build failures.
- **Why.** 57 mutants grew a cache to 30 GB, leaving 250 MiB free (dexpace/morphic#1229), and 16 of
  20 mutants read as build failures while other work cleared the shared cache
  (dexpace/morphic#1333).
- **Probe.** `df -h` and `du -sh <cache>` before and after a batch.

## Stop a plant run by freezing and killing each of its processes
`stop-a-plant-run`

- **Rule.** Before the next restore, stop a plant run by
  `references/toolchain.md#list-a-run-by-descent`: a kill of the run's group alone misses each
  `timeout`, which moves itself and its command into a group of their own, leaving the test command
  building or testing the tree the restore is about to change.
- **Why.** A run's group killed, `timeout` and its `sleep` lived on; a kill of `timeout` ended both
  (dexpace/morphic#1603). A check by session took `setsid` and `ps -s`, which macOS lacks
  (dexpace/morphic#2301).
- **Probe.** `bash -c 'set -m; bash -c "timeout 25 sleep 24 & wait" & sleep 1; kill -- -$!; sleep 1; pgrep -lf "sleep 24"'`
  still lists `timeout` and `sleep` (on macOS, `gtimeout` from `coreutils`).

## A kill counts only from a test that reaches the plant
`kill-reaches-the-plant`

- **Rule.** A mutant reported killed by a test that cannot reach the planted line is no verdict
  until it reproduces, on a machine with free disk, by a test that does.
- **Why.** A mutant in a stability reader was reported killed by a test reading no stability while
  the disk sat near full; rerun with the disk free, a stability test killed it
  (dexpace/morphic#1229).
- **Probe.** Rerun the killing test alone on the mutant and on the clean tree, by `<test one>`: it
  fails on the first and passes on the second.

## Run a plant with no compiled output left from before it
`plant-without-stale-output`

- **Rule.** Where a tool caches what it compiled, start each plant's run with that cache empty or
  off (`references/mutation.md#mutation-controls`). In Python, use `python3 -B` in a copy holding no
  `__pycache__`: CPython keeps a cached `.pyc` while the source's recorded size and modification
  second match, so a plant the size of the last one, written within that second, is never read.
- **Why.** A plant a lint's tests kill read as surviving until it ran again with `-B`, which writes
  no `.pyc` for the next plant (dexpace/morphic#1522 at `29372a248`).
- **Probe.** In an empty directory, write `X = 1`, then `X = 2`, to module `m` within one second,
  running `python3 -c 'import m; print(m.X)'` after each: without `-B` both print 1, and so does
  `-B` while the first run's `__pycache__` remains.

## Plant where only the callers a check leaves out reach
`plant-past-the-included-callers`

- **Rule.** To test what a check leaves out, such as a list claimed to hold every package whose
  code runs concurrently, plant on a branch only the excluded callers take, found by
  `references/mutation.md#find-what-only-excluded-callers-reach`: the included set's run stays
  green while the excluded set's reports the plant. A plant at a function's entry measures its
  busiest caller, and is the control, not the evidence; a helper's other callers take
  `references/mutation.md#plant-a-bypass-in-each-caller`.
- **Why.** An increment at a validator's entry drew 291 race reports through the listed tests,
  while the same increment on branches only two excluded packages' own tests take drew none from
  the listed packages and 14 from those two (dexpace/morphic#1380).
- **Probe.** The included set's run exits 0, and the excluded set's reports the plant.

## Plant a bypass in each caller of a helper a test holds
`plant-a-bypass-in-each-caller`

- **Rule.** For a test holding a property of a helper several callers share, list the callers
  (`git grep -nF '<helper>(' -- <package>`), and in each the test does not run through, plant a
  bypass doing the helper's work without the property. A test fails for each, or that caller's
  property is unheld; a plant inside the helper holds only the callers the test runs through.
- **Why.** A test held a helper's sorted range over a map through one caller alone: another caller
  ranging the map itself passed every test, while 20 runs gave its diagnostics 5 orders
  (dexpace/morphic#1644).
- **Probe.** Each bypass beside the suite's result, and a run showing the bypass reaches the
  output, as the 20 runs did.

## Find what only the excluded callers reach from a coverage profile
`find-what-only-excluded-callers-reach`

- **Rule.** For `references/mutation.md#plant-past-the-included-callers`, profile the included set's
  run over the packages it plants in and list the blocks it leaves uncovered, as
  `aidd:reviewing-prs/references/testing.md#guard-only-unit-tests-reach` does for the end-to-end
  suite. As each package's own tests cover all of it, each is one only the excluded callers reach.
  A candidate is no result until its plant is measured both ways.
- **Why.** On a change excluding tests from the race run, a listed statement's plant drew race
  reports in every run of the excluded test alone and none under the exclusion, and another's drew
  none either way (dexpace/morphic#1311, dexpace/morphic#1551).
- **Probe.** Each candidate's plant, run with the excluded test alone and with the included set,
  each at `references/mutation.md#kill-rate-for-a-scheduled-detector`'s count.

## A plant a run's schedule decides needs a measured kill rate
`kill-rate-for-a-scheduled-detector`

- **Rule.** A plant a race detector or concurrent test catches only under one interleaving, such as
  a removed lock, gives no verdict in one run. Run it at least 10 times over every test its claim
  names, each an uncached process of its own, and report the rate. One caught in fewer than every
  run moves to a path more tests take, or its rate is the result.
- **Why.** A race in one function was reported in 3 of 14 runs, one on a path many tests take in 5
  of 5 (dexpace/morphic#1438).
- **Probe.** `for i in $(seq 10); do <those tests> 2>&1 | grep -q '<failure line>' && echo killed; done | grep -c killed`
  on the plant, and on the clean tree, which counts 0, as does a name matching no test.

## Rebuild a plant set nobody kept, rather than carrying its result over
`rebuild-lost-plants`

- **Rule.** Where a PR body cites plants only by count and class, and the script that made them is
  gone, rebuild a set from the conditions the change adds when a merge or a review asks for them
  again, and run it once before merge, even after a merge that touched only comments: a count
  carries nothing over.
- **Why.** A body cited 70 plants by class and the repository held none; a set rebuilt from the diff
  found a check no test held, which none of them had planted (dexpace/morphic#1191,
  dexpace/morphic#1216).
- **Probe.** Run
  `git grep -lF '<condition the change adds>' <head> -- '*.py' '*.sh' '*.txt' '*.patch' '*.diff' ':!<file the condition is in>'`
  to show whether a set survives; the report lists each condition the diff adds beside its plant.

## Rerun only the plants a merge or commit can have changed
`verdict-outlives-unchanged-files`

- **Rule.** A plant at hand keeps its verdict across a merge or commit changing neither the file it
  mutates, the test that killed it, the fixtures it reads nor what lies between them. Rerun the
  rest, and name each verdict's revision in the body. A set nobody kept has no verdicts
  (`references/mutation.md#rebuild-lost-plants`).
- **Why.** A merge that changed no generated output left 79 plants at 100 to 170 s each, about 3.5
  hours, where a diff left 23 (dexpace/morphic#1191, dexpace/morphic#1216). A diff of production
  files alone misses a merge removing the test that held a kill.
- **Probe.** For each verdict carried over,
  `git diff --stat <verdict's revision> <head> -- <paths>`, over those four, prints nothing, and
  `git ls-files --error-unmatch -- <paths>` exits 0 at the head, lest a path matching nothing pass.

## Require a clean baseline and a control that must survive
`mutation-controls`

- **Rule.** Run the test command on the clean worktree first, with whatever stops the runner
  answering from a cached result: it passes and runs a test. Run it bare, since a pipe or `;` hands
  back another command's status. Include a no-op control (a changed comment) that must survive.
  Keep probe programs outside the source tree.
- **Why.** A quoting slip made the test command match no packages, so every mutant read as killed,
  and a stray probe program in the worktree killed every mutant through an architecture test
  (dexpace/morphic#591); a run piped into `cat` exited 0 past a failing test
  (dexpace/morphic#1143).
- **Probe.** On the clean tree, `<test one>` exits 0 and its report counts more than zero tests and
  no failure; the control's run does too.

## A survivor of one package is not yet a gap
`mutation-survivor-scope`

- **Rule.** Before calling a survivor untested, run it over every package's or module's tests and
  ask whether anything can observe it. An unobservable mutant is equivalent
  (`references/mutation.md#equivalent-means-every-input`). An arm's removal alone does not make it
  so: plant a changed result too. A test that reads sources as text sees a plant in test code no
  other package compiles.
- **Why.** Two of three "untested" survivors were killed in another package, and the third was
  equivalent (dexpace/morphic#825). Two arms recorded equivalent by removal alone had results a
  test saw, and a helper's deleted marker call passed its own package and failed an architecture
  test (dexpace/morphic#1233).
- **Probe.** The whole suite, run on the mutant past a failing unit, lists each failure, each naming
  a package or module that observes the plant.

## Show a plant fires before reading its survival
`a-survivor-needs-a-plant-that-fires`

- **Rule.** Before reading a survivor as untested or equivalent, show the plant changes what it aims
  at: under the same condition, plant a failure any test reaching it must show, such as a panic, an
  `error("reached")` or a `raise`, and watch a test fail of it. A plant that never fires is no
  mutant, and its survival says nothing.
- **Why.** A plant meant to break a parameter's content tested `kinds[i-1]`, where the parameter sat
  at `kinds[i-2]`: it survived, and so did the same condition with a crash (dexpace/morphic#1538,
  dexpace/morphic#1518 at `beb3aa08`).
- **Probe.** Each survivor the report lists names the failing plant that fired at its condition.

## Equivalence is a claim about every input
`equivalent-means-every-input`

- **Rule.** Record a survivor as equivalent only with the reason no input can observe it. A green
  suite answers for the inputs it holds, so first run inputs across the construct's domain, in both
  orders where order could matter, and diff a build holding the mutant against a clean one. A
  mutant moving only a cost is judged by
  `aidd:reviewing-prs/references/testing.md#cost-move-by-a-measure`.
- **Why.** A guard's removal passed every test and was recorded as equivalent, while
  `{allOf: [{format: int32}, {type: integer}]}` then lowered to `any` and the swapped order to
  `integer` (dexpace/morphic#1254, dexpace/morphic#1269). Another's changed no output and made
  validation quadratic (dexpace/morphic#2384).
- **Probe.** Each equivalent the report lists states its reason, and names the inputs swept beside
  the diff that came back empty.

## A kill by a crash hides whether the pinning test pins
`mutation-crash-kill`

- **Rule.** When a mutant drops part of a key or identity, keep the data the reporting code reads
  and change only what is looked up. Then run the test written for that property alone, and read
  that it failed on its assertion, not on a crash before it.
- **Why.** A nil field crashed the test binary, so the test written for exactly that property never
  reported (dexpace/morphic#737). A kill can also come from parallel tests sharing a fixture rather
  than from the guard (dexpace/morphic#805).
- **Probe.** Read which test failed and why in its report, not only that the run failed.

## Mutate each arm, each overwrite and each early return
`mutation-per-arm`

- **Rule.** For a disjunction, mutate each arm on its own. For a loop that folds a flag over
  siblings, plant an overwrite (`x = f()`) and an early return, and order the fixture with the
  flagged sibling first and a clean one after it, at every level the loop runs.
- **Why.** The arm where normalisation differed had no test (dexpace/morphic#731). Four
  OR-accumulator mutants survived 100% coverage because every fixture had one sibling
  (dexpace/morphic#814).
- **Probe.** The report lists each arm and each loop plant beside the test that reddened under it.

## Stop planting a check once each form, route and limit holds
`plants-stop-at-a-held-grid`

- **Rule.** Plants across a check's forms, routes and limits may stop once every form and route has
  a plant a test holds, each form only one branch reads has its own, and each limit stated in its
  comments or PR has a plant widening the check past it, one per member the limit names
  (`references/claims.md#comment-claims-held-by-test`). A cell past that is reported unplanted with
  its reason, not ranked.
- **Why.** A fixture of 109 planted lines left its reviews no rule for enough, so one spent a pass
  on plants its author called possibly contrived, while a commit titled for what its check cannot
  see held only some of its stated limits (dexpace/morphic#1447, dexpace/morphic#1563,
  dexpace/morphic#1593).
- **Probe.** The report lists each form, route and limit beside the plant holding it, and each
  unplanted cell beside its reason.

## A guard moved to N callers needs N tests
`split-guard-per-site`

- **Rule.** When a refactor moves a check from a choke point to its callers, keep a choke point, or
  plant the dropped check at every caller and add a test wherever one survives. An effect turned
  into a return value is the same move: each return path must now deliver it.
- **Why.** Two of six copied checks survived every test; the shared guard had been tested through
  one site (dexpace/morphic#1088, dexpace/morphic#1140).
- **Probe.** `git grep -nF '<check>'` lists each caller now holding it; dropping it at each caller
  alone reddens a test.

## Mutate each table entry before tidying shared fixtures
`table-entry-before-tidying`

- **Rule.** Before cleaning up fixtures that a classification table (an ID class, a field kind)
  reads, give each entry its own case that plants a misclassification, and prove each plant fails
  exactly that case.
- **Why.** An entry can be guarded only by accident: an unrelated fixture that happened to fail.
  Tidying the fixture removes the guard without any test noticing (dexpace/morphic#544).
- **Probe.** Each entry's plant, run alone, fails the case named for that entry and no other.

## Plant a mismatched pair where one value widens to a set
`mismatched-pair-after-widening`

- **Rule.** When a change widens one value to a set, such as a parameter to the parameters, list the
  checks that read the old value, plant an input where they now read different members, and run it
  on `main` and the head: two checks that compared one value need no longer agree.
- **Why.** A change widened an architecture-test check from a helper's first parameter to all of
  them, and an input whose members differed passed on the head where `main` reported it, while all
  75 plants, each a matched pair, reddened (dexpace/morphic#1199).
- **Probe.** The mismatched input's verdict on both builds, side by side.
