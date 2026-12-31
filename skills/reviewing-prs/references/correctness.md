# Correctness

The angle to run first, as the rest weigh only correct options: whether every input gives the result
a consumer should get, on the head as it will merge. That result is the requirement of the
repository's specification where one exists, which `references/conformance.md` holds by ID. It loads
`aidd:verifying-changes`, the repository's own skill for the changed files' domain, and
`aidd:curating-skills` for a change to skills.

1. Read the diff before the PR body (`references/correctness.md#code-before-claims`).
2. For each result the change alters (a return value, an error, an output document, a report, what
   reaches a server, a log line, a metric), state the result a consumer should get on real input,
   then run a minimal input or a scratch test on `$main` and in the worktree, and read everything
   each run produces (`aidd:verifying-changes/references/differentials.md#main-control`), and the
   repository's reference input where it holds the construct. Where they differ, take
   `references/correctness.md#better-than-main`. Code no entry point runs yet is called on the
   values the committed fixtures hold, each class once.
3. Probe each invariant and convention the repository's `CLAUDE.md` states that the diff could
   reach, rather than reading for it. For each predicate deciding whether a new path applies, run
   the case it is for and the nearest case that must not take it.
4. Drive each changed behaviour through every path that reaches it: each entry point, the
   synchronous and asynchronous forms, each backend or adapter, and a caller in each language a
   public declaration serves.
5. Sweep every site of each changed mechanism
   (`aidd:verifying-changes/references/sweep-every-site.md#sweep-every-site-of-the-mechanism`), and
   fix a defect at the owner of the invariant it breaks
   (`aidd:verifying-changes/references/sweep-every-site.md#fix-at-the-invariants-owner`).
6. Take each rule below that names this kind of change: moved code
   (`references/correctness.md#moved-code-vs-rule`), a rewritten reader
   (`references/correctness.md#refactor-differential-fuzz`), a merge of `main`
   (`aidd:shipping-prs/references/merging-main.md#merged-code-meets-a-changed-type`), a CI or cache
   change (`references/ci-changes.md`) or a dependency update
   (`references/correctness.md#dependency-update-differential`).

A design document has no output to compare: take `references/design-documents.md`. A skill or
another document: run each command it prescribes and each claim it makes
(`references/claims-and-process.md`). The matrix is each altered result with the result due, its
requirement where one exists, and both trees' runs.

## Probe the code before the claims
`code-before-claims`

- **Rule.** Read the diff before the PR body, and before any suite runs: diff old against new
  semantics at every named bound, ask which input class the tests cannot contain (deep nesting,
  oversized input, aliasing), probe each new distinction on an input where what it compares ignores
  its property, and grep for mutable globals and layering breaks.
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
  agrees. Turn intended divergences into narrow, named exclusions
  (`references/correctness.md#differential-through-every-consumer`). Afterwards diff the shipped
  function bodies against the copies the harness ran.
- **Why.** A rewritten reader parts from the old one on inputs no table holds, since a table
  written beside the rewrite shares its blind spots; fuzzed pairs covered tens of millions of
  inputs per reader in a minute and made every intended divergence explicit (dexpace/morphic#510).
- **Probe.** The report names each pair, the inputs the fuzzer ran, and each exclusion with its
  reason.

## Compare a rewritten reader through every consumer of its output
`differential-through-every-consumer`

- **Rule.** Where an intended divergence moves
  `references/correctness.md#refactor-differential-fuzz`'s comparison past the rewritten function,
  to a result the divergence leaves alike, compare what every consumer of the function's output
  gives, never one consumer's result. For a function published to other repositories, their callers
  are one too: state the divergence as `references/correctness.md#better-than-main` states a change
  of output.
- **Why.** A sweep holding a rewritten word reader to `main`'s through one consumer stayed green
  while a check it also feeds missed 60 citations (dexpace/morphic#2609).
- **Probe.** Plant a divergence only a second consumer sees: the sweep reddens.

## Diff what a dependency update changes under the code calling it
`dependency-update-differential`

- **Rule.** For a dependency update, diff the old and new versions' sources from the package
  manager's cache, tests left out. For each change reaching code the repository calls, run the
  outputs it can alter built at both versions
  (`aidd:verifying-changes/references/differentials.md#argv-differential`). A difference no test
  pins is a finding, however green the gate.
- **Why.** An update of a flag library changed the help goldens, which CI caught, and a bad
  boolean's message from `invalid syntax` to `must be true or false`, which no test pins and only
  the command's output diffed across both builds showed (dexpace/morphic#1616,
  dexpace/morphic#1632).
- **Probe.** The report gives each changed file reaching the repository's calls beside its outputs'
  diff.
