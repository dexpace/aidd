# Correctness

The first angle, as the rest weigh only correct options: whether every input gives the result a
consumer should get, on the head as it will merge. That result is the requirement of the
repository's normative specification where one exists, which `references/conformance.md` holds by
ID. It loads `aidd:verifying-changes`, the repository's own skill for the changed files' domain,
and `aidd:curating-skills` for a change to skills.

1. Read the diff before the PR body (`references/correctness.md#code-before-claims`).
2. For each result the change alters (a return value, an error, an output document, a report, what
   reaches a server, a log line, a metric), state the result a consumer should get on real input,
   then run a minimal input or a scratch test on `$main` and in the worktree, and read everything
   each run produces (`aidd:verifying-changes/references/differentials.md#main-control`), and the
   repository's reference input where it holds the construct. Where they differ, take
   `references/correctness.md#better-than-main`. Code no entry point runs yet is called on the
   values the committed fixtures hold, each class once.
3. Probe each invariant and convention the repository's `CLAUDE.md` states that the diff could
   reach, rather than reading for it. Conformance, Fidelity, Determinism, Concurrency, Robustness
   and Contract take requirements, loss, order, threads, limits and what consumers read.
4. Drive each changed behaviour through every path that reaches it: each entry point, the
   synchronous and asynchronous forms, each backend or adapter, and a caller in each language a
   public declaration serves.
5. Sweep every site of each changed mechanism
   (`aidd:verifying-changes/references/sweep-every-site.md#sweep-every-site-of-the-mechanism`), and
   fix a defect at the owner of the invariant it breaks
   (`aidd:verifying-changes/references/sweep-every-site.md#fix-at-the-invariants-owner`).
6. Take each rule below that names this kind of change: moved code
   (`references/correctness.md#moved-code-vs-rule`), a rewritten reader
   (`references/correctness.md#refactor-differential-fuzz`), a moved report
   (`references/correctness.md#moved-report-order`), a query
   (`references/correctness.md#query-differential`), a generated sweep
   (`references/correctness.md#reroot-generated-sweep`), a merge of `main`
   (`references/correctness.md#ported-check-grammar`,
   `aidd:shipping-prs/references/merging-main.md#merged-code-meets-a-changed-type`), a CI or cache
   change (`references/correctness.md#simulate-ci-runs`) or a dependency update
   (`references/correctness.md#dependency-update-differential`).

A normative or design document has no output to compare: run its rules as a program
(`references/design.md#review-design-rules`). A skill or another document: run each command it
prescribes and each claim it makes (`references/claims-and-process.md`). The matrix is each
altered result with the result due, its requirement where one exists, and both trees' runs.

## Probe the code before the claims
`code-before-claims`

- **Rule.** Read the diff before the PR body, and in the first round, before any corpus or suite
  runs: diff old against new semantics at every named bound, ask which input class the tests cannot
  contain (deep nesting, oversized input, aliasing), probe each new distinction on an input where
  what it compares ignores its property, and grep for mutable globals and layering breaks.
- **Why.** Three rounds that took their agenda from the PR body found only body defects. A fourth
  that read the new file found two code defects in it (dexpace/morphic#340). A PR's suite passed
  while its new checks fired on text writing no reference (dexpace/morphic#1406).
- **Probe.** The report's first entries come from `git diff "$b"...HEAD` alone, each with the input
  class it names, and its findings on the PR body come after them.

## Never accept "as on main" inside the change's mechanism
`better-than-main`

- **Rule.** Where head and `main` differ, decide which is right on the specification's own terms,
  a normative requirement first. If `main` is right, fix the head; if neither is,
  build the right rule at its owner. A better behaviour that changes output is stated in the PR
  body: under Breaking, with a `!` title, where
  `aidd:shipping-prs/references/commits-and-prs.md#breaking-change-marked` makes it a break, else in
  its Summary. A defect `main` shares is fixed or filed, never a reason to stop.
- **Why.** A parity round copied a library defect and kept an order dependence "as on main"
  (dexpace/morphic#1016). Merged PRs tie the section to the `!`, so a `fix` changing an exit code
  states it in its Summary (dexpace/morphic#1181, dexpace/morphic#1186).
- **Probe.** For each difference, the report gives the input, both trees' results and the text
  deciding which is right.

## Hold a moved function's new tests to the rule that governs it
`moved-code-vs-rule`

- **Rule.** For each output a moved function's new characterization tests pin, compare it with the
  governing rule in the repository's normative documents, and probe it on `main` and on the head. A
  test pinning what the code did is no evidence the code did what the rule says.
- **Why.** A characterization test pinned a warning at the carrier against a rule that places it at
  the value's position (dexpace/morphic#1100).
- **Probe.** For each pinned output, the report quotes the rule beside both trees' results.

## Fuzz a rewritten reader against the one it replaces
`refactor-differential-fuzz`

- **Rule.** For a refactor that rewrites readers (parsers, splitters, containment tests), copy the
  old functions from `$main` beside the new ones in a scratch module and fuzz that each pair
  agrees. Turn intended divergences into narrow, named exclusions. Afterwards diff the shipped
  function bodies against the copies the harness ran.
- **Why.** A rewritten reader parts from the old one on inputs no table holds, since a table
  written beside the rewrite shares its blind spots; fuzzed pairs covered tens of millions of
  inputs per reader in a minute and made every intended divergence explicit (dexpace/morphic#510).
- **Probe.** The report names each pair, the inputs the fuzzer ran, and each exclusion with its
  reason.

## Diff the report order where a moved report meets another
`moved-report-order`

- **Rule.** Where a change moves where a report is raised, collected or deduplicated (a return up a
  frame, another phase, a new dedupe), name each report whose order beside it the move can change,
  generate the inputs raising both, each kind crossed with the constructs beside it at each
  position, and diff the reports in order on both builds. Where reports are output in the order
  raised, a moved order is a behaviour change the PR body states or the change fixes; no
  sorted-multiset comparison shows it, nor a corpus whose inputs never raise both.
- **Why.** Across a refactor, 1,044 of 6,370 generated inputs reported their findings in another
  order while every committed input stayed byte-equal (dexpace/morphic#2356).
- **Probe.** The count of generated inputs whose report order differs between the builds.

## Run a query command as a differential
`query-differential`

- **Rule.** For a change to a query command, one answering about a position or entity of its input,
  run it on both builds at every position each valid input defines, at each one's parent and at the
  root, and classify every difference against the ones the change intends.
- **Why.** A unit table covers only the cases its author thought of (dexpace/morphic#551).
- **Probe.** The report gives the positions run and each difference with its class.

## Re-root a generated sweep at every root the mechanism reaches
`reroot-generated-sweep`

- **Rule.** A generator that places every target under one root proves nothing about the others:
  rerun it under each root the mechanism reaches, such as a response body or a parameter beside a
  shared definition.
- **Why.** No variant was misnamed under one root, and 61 of 164 under another
  (dexpace/morphic#553). When two functions must agree on a name and share no code, they drift
  outside the swept domain.
- **Probe.** The report gives each root swept and its count of failures.

## Before removing a check after merging `main`, sweep with the base's generators
`ported-check-grammar`

- **Rule.** Removing a mechanism because the change makes it unnecessary holds only for the cases
  the change touched. After `git merge --no-commit --no-ff`, run the base's current generators over
  many seeds before committing the merge.
- **Why.** Evidence gathered on an older generator missed a stack overflow the base's grammar wrote
  (dexpace/morphic#566).
- **Probe.** The report names the generators and seeds run on the uncommitted merge.

## Simulate the runs a CI or cache change claims
`simulate-ci-runs`

- **Rule.** For a change to the CI workflows or to what the build caches, check each claim of
  what a run reuses, reruns or saves by simulating the runs: fresh clones (`git clone -n`,
  `references/rounds.md#clone-with-no-checkout`) at one fixed path, the CI steps in order and a
  carried build cache, on base and head, quoting what the build reports as cached and reading which
  files each test opens, with a fixed environment. Steps reading a file's age take
  `references/correctness.md#age-based-step-at-mains-cadence`, jobs no pull request triggers
  `references/correctness.md#job-no-pull-request-triggers`.
- **Why.** Simulated runs found a test reading through `git` replay a stale pass once files were
  dated, the listing closing that gap with no test, and a CI step deleting nothing in its job
  (dexpace/morphic#1272, dexpace/morphic#1374).
- **Probe.** The report gives each claim beside its simulated runs' cached lines.

## Simulate a step that reads a file's age at the gap main's pushes keep
`age-based-step-at-mains-cadence`

- **Rule.** A step deciding by a file's age, such as a prune of the cache, is simulated at the gap
  between `main`'s pushes, from `git log --first-parent -40 --format=%ct "$main"`, as well as a
  long one, and each pull request's run reads a copy of the saved cache: a pull request never saves,
  and the build's own reads can move a live cache's times.
- **Why.** A prune by age, simulated three hours apart, kept the cache flat, and 40 minutes apart,
  near `main`'s median gap of 35, let it grow from 598 to 1280 MB, as the build tool moved an
  entry's time on a use only once it was over an hour old (dexpace/morphic#1373,
  dexpace/morphic#1559).
- **Probe.** The report gives each gap simulated beside the median measured.

## Read a real run for a job no pull request triggers
`job-no-pull-request-triggers`

- **Rule.** No pull request or simulation reaches a job only `schedule` or `workflow_dispatch`
  starts: a schedule runs the default branch's workflow, and a dispatch only a workflow the default
  branch holds. Say so, read a real run's log from a trial branch in its place
  (`gh run view <id> --log`) unless a step writes outside the run
  (`references/correctness.md#stub-a-job-that-writes-outside`), and hold each body sentence about the
  job to what predates that run.
- **Why.** A nightly job's PR cited a push run on a trial branch, and `gh run list` filtered to
  `--event schedule` printed none (dexpace/morphic#1382, dexpace/morphic#1606).
- **Probe.** `gh run view <id> --json event,headSha,headBranch`, beside the commits the branch
  gained after that run.

## Stub a job whose steps write outside the run instead of dispatching it
`stub-a-job-that-writes-outside`

- **Rule.** Do not dispatch a job for a review when any step writes outside the run (the issue
  tracker, a release, a cache). Extract its script and run it with the writing command stubbed, and
  state in the report which steps were simulated and which were read from a real run.
- **Why.** A PR added a nightly step and its tracker-writing report; its review ran the report
  script by hand with `gh` stubbed on four logs without touching the tracker (dexpace/morphic#1996,
  dexpace/morphic#2175).
- **Probe.** Extract the step's script from its workflow and run it with a stub `gh` printing its
  arguments on one log per outcome: each failure's reported title appears and no `gh` call reaches
  the tracker.

## Diff what a dependency update changes under the code calling it
`dependency-update-differential`

- **Rule.** For a dependency update, diff the old and new versions' sources from the package
  manager's cache, tests left out. For each change reaching code the repository calls, run the
  outputs it can alter built at both versions
  (`aidd:verifying-changes/references/differentials.md#argv-differential`). A difference no test pins is a finding, however green the gate.
- **Why.** An update of a flag library changed the help goldens, which CI caught, and a bad
  boolean's message from `invalid syntax` to `must be true or false`, which no test pins and only
  the command's output diffed across both builds showed (dexpace/morphic#1616,
  dexpace/morphic#1632).
- **Probe.** The report gives each changed file reaching the repository's calls beside its outputs'
  diff.
