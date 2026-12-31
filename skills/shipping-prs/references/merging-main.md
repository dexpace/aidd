# Merging main into a branch

A branch that was right when its checks went green can be wrong once `main` moves, and a clean merge
says nothing about it. These rules are the ways a merge loses one side, and a rebase loses it the
same ways. `<checks>` are the repository's build, lint and test commands. Where
`git var GIT_COMMITTER_IDENT` fails, git has no identity: each merge here exits 128, `--no-commit`
or not, leaving the branch unmerged, and so does the commit ending one. Give each one by
`git -c user.name=<name> -c user.email=<email>`.

## Merge main before each review and rerun what it can break
`merge-main-first`

- **Rule.** Merge `origin/main` into the branch before asking for a review and before calling it
  ready, a stacked branch's base first (`references/merging-main.md#merge-the-base-first`), and run
  `<checks>` in full on the merge, the lint among them, before a branch stacked on it merges it in.
  Re-plant each mutation whose file the merge changed: a clean merge can fail to compile or lint
  where a rule one side adopted meets code the other added, or leave a test green for a mechanism it
  removed.
- **Why.** A stacked PR's dedup test stayed green with the dedup deleted (dexpace/morphic#565); a
  merge passing build, vet and test failed the lint at four sites, and the four branches stacked on
  it failed CI (dexpace/morphic#1437).
- **Probe.** `git merge --no-commit --no-ff origin/main`, then `<checks>` and the plants it leaves
  to rerun.

## Merge a stacked branch's base first, as a merge of its own
`merge-the-base-first`

- **Rule.** A stacked PR lands on its base, not on `main`. Merge `origin/<base>` before
  `origin/main`, each as its own merge so a defect shows against the merge causing it, and run on
  each what `references/merging-main.md#merge-main-first` names: `git merge-tree` sees only a
  conflict. Where the base itself conflicts with `main`, merge the base alone and leave `main` to
  the base, checking `main` with a trial merge in a throwaway tree and saying so in the body.
- **Why.** A head green alone stopped compiling once merged with its base (dexpace/morphic#1183);
  a base conflicting with `main` in seven files would have dragged three other PRs into the child
  (dexpace/morphic#1887).
- **Probe.** `gh pr view <N> --json baseRefName --jq .baseRefName`, then
  `git merge --no-commit --no-ff origin/<base>` and the build before touching `main`.

## Find out what a grown parameter carries before filling it in
`grown-parameter-carries-something`

- **Rule.** When a conflict comes from a signature growing a parameter on `main`, find what the
  parameter carries and who else passes it before choosing a value; then mutate the resolution and
  confirm a test reddens.
- **Why.** Passing a null for a new parameter compiled and passed the suite while it dropped data
  the output still said was kept (dexpace/morphic#363).
- **Probe.** `git grep -n '<callee>(' origin/main` for every caller and what each passes.

## Sweep what main added against a type the branch changed
`merged-code-meets-a-changed-type`

- **Rule.** A type change that keeps compiling draws no conflict, so code `main` added meets it only
  in the merge. After each merge, rerun on the merged tree the sweep each type change of the branch
  calls for, such as every comparison of a field the branch turned into a reference.
- **Why.** A merge brought in a comparison of two references whose field the branch had made a
  pointer, comparing identity where it meant value; build, vet, architecture tests and goldens
  passed the merge (dexpace/morphic#1677).
- **Probe.** `git diff origin/<base>...HEAD` lists each type the branch changed; grep the merged
  tree's new lines for each.

## Read why a test was added before changing one the merge reddens
`norm-main-adopted`

- **Rule.** When a merge reddens a test another PR added, read that PR's description and the docs it
  changed before touching the expectation: `main` may have adopted a rule the branch now breaks.
- **Why.** A rule reported one defect under two codes after `main` made one code the rule, and
  adding the second code to the test was the wrong fix (dexpace/morphic#549, dexpace/morphic#539).
- **Probe.** `git log origin/main -S'<test name>'` names the PR; read what it says of the rule.

## Reuse what main landed for the concept the branch adds
`main-landed-the-concept`

- **Rule.** After a merge, search the helpers and predicates the landed PRs added for the concept
  the branch adds, and reuse one rather than keep a second spelling of it.
- **Why.** A branch kept its own predicate beside one `main` had landed for the same concept, which
  also covered a case the branch's missed (dexpace/morphic#551).
- **Probe.** `git diff <merge-base> origin/main | grep '^+'`, then grep the result for the concept's
  vocabulary.

## Read what main wrote into a conflict before dropping it
`read-the-side-you-discard`

- **Rule.** In each conflict, read `main`'s side before discarding it: it can hold the evidence
  against the branch's premise. Diff a base PR's squash against the commit a stacked branch was
  built on.
- **Why.** The side a stacked PR's conflict would have dropped held a comment, written in the base
  PR's later rounds, refuting the claim the branch deleted a test row for (dexpace/morphic#554).
- **Probe.** `git diff <merge-base> origin/main -- <conflicted file>` before resolving.

## Carry main's intent, not only its hunks
`replay-intent-not-hunks`

- **Rule.** For every conflicted file, read `main`'s whole patch for it and decide per hunk whether
  it is mechanical or a change of behaviour to carry over; a rejected hunk means the branch deleted
  that code, not that `main`'s change does not apply. Where `main` landed an overlapping design,
  take `main`'s design, and say in the merge and PR bodies wherever the branch departs from it.
- **Why.** A merge kept the branch's rewritten test and dropped the widening `main` had made to it,
  and the merge compiled and passed (dexpace/morphic#837); a branch merging two landed designs took
  both rather than its own (dexpace/morphic#1034).
- **Probe.** `git diff <merge-base> origin/main -- <file>` for each conflicted file.

## Confirm a merge commit has both parents
`merge-commit-has-two-parents`

- **Rule.** Merge with `git merge --no-commit --no-ff`, create any branch before merging, and check
  the parents before pushing. Without `--no-commit` a merge that meets no conflict commits by
  itself, so fixups committed after it under a merge message make a single-parent commit; creating
  or switching a branch mid-merge drops the merge state. While the commit is local, redo the merge.
- **Why.** A branch created during a resolved but uncommitted merge recorded the merge with one
  parent (dexpace/morphic#724).
- **Probe.** `git rev-list --parents -n1 HEAD` lists the branch's head and `main`'s.
