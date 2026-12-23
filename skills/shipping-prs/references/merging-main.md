# Merging main into a branch

A branch that was right when its checks went green can be wrong once `main` moves, and a clean
merge says nothing about it. These rules are the ways a merge loses one side. `<checks>` are the
repository's build, lint and test commands.

## Merge main before each review round and rerun what it can break
`merge-main-first`

- **Rule.** Merge `origin/main` into the branch before a review round and before calling it ready, a
  stacked branch's base first (`references/merging-main.md#merge-the-base-first`), and run
  `<checks>` in full on the merge, the lint among them, before a branch stacked on it merges it in.
  Re-plant each mutation whose file the merge changed: a clean merge can fail to compile or lint
  where a rule one side adopted meets code the other added, or leave a test green for a mechanism
  it removed.
- **Why.** A stacked PR's dedup test stayed green with the dedup deleted (dexpace/morphic#565); a
  merge passing build, vet and test failed the lint at four sites, and the four branches stacked on
  it failed CI (dexpace/morphic#1437).
- **Probe.** `git merge --no-commit --no-ff origin/main`, then `<checks>` and the plants it leaves to
  rerun.

## Merge a stacked branch's base first, as a merge of its own
`merge-the-base-first`

- **Rule.** A stacked PR lands on its base, not on `main`. Merge `origin/<base>` before
  `origin/main`, each as its own merge so a defect shows against the merge causing it, and run on
  each what `references/merging-main.md#merge-main-first` names: the push checklist sees only a
  conflict. Where the base itself conflicts with `main`, merge the base alone and leave `main` to
  the base, checking `main` with a trial merge in a throwaway tree and saying so in the body.
- **Why.** A head green alone stopped compiling once merged with its base (dexpace/morphic#1183);
  a base conflicting with `main` in seven files would have dragged three other PRs into the child
  (dexpace/morphic#1887).
- **Probe.** `gh pr view <N> --json baseRefName --jq .baseRefName`, then
  `git merge --no-commit --no-ff origin/<base>` and the build before touching `main`.

## Measure a side branch's subjects before merging it into a PR branch
`measure-a-side-branch-before-merging-it`

- **Rule.** Before merging a side branch into a PR branch, run
  `python3.14 <skill-dir>/scripts/subjects.py --base <PR branch> N "<title>"` from the side branch,
  and reword over-length subjects there (`references/merging-main.md#reword-an-unpushed-commit`)
  before they reach the pushed branch. A one-commit side branch is measured with ` (#N)` appended,
  which a merged side commit never lands under, so judge its subject's length without it.
- **Why.** A 74-character subject reached a branch through a side-branch merge that
  `--first-parent` reads past (dexpace/morphic#1963).
- **Probe.** In a scratch clone, put an 82-character subject on a side branch: `subjects.py` exits 1
  from the side branch before the merge and exits 0 from the PR branch after.

## Reword an unpushed commit below the tip through `git filter-branch`
`reword-an-unpushed-commit`

- **Rule.** Note the head, write the message to a file and, with a clean tree, run
  `T=$(git rev-parse <commit>) M=<its absolute path> FILTER_BRANCH_SQUELCH_WARNING=1 git filter-branch --original refs/worktree/reword --msg-filter 'if [ "$GIT_COMMIT" = "$T" ]; then cat "$M"; else cat; fi' -- <its parent>..HEAD --not origin/main && git for-each-ref --format='delete %(refname)' refs/worktree/reword | git update-ref --stdin`
  (`references/merging-main.md#filter-branch-backup-per-worktree`), and rerun `subjects.py`.
- **Why.** `--amend` reaches only the tip and `rebase -i` needs an editor (dexpace/morphic#2357);
  `git rebase -r` dropped a fix inside a clean merge, exiting 0, and without `--not origin/main`
  the default branch's commits became the branch's own (dexpace/morphic#2379).
- **Probe.** With `t() { git log --topo-order --format=%T "<parent>..$1"; }`,
  `diff <(t <noted head>) <(t HEAD)` prints nothing and `git rev-list --count HEAD --not origin/main`
  holds.

## Keep a `filter-branch` backup in the worktree's own refs until the rewrite succeeds
`filter-branch-backup-per-worktree`

- **Rule.** Give `git filter-branch` `--original refs/worktree/<name>`, which no other worktree
  sees, and delete only that namespace, after `&&`, so a failed rewrite keeps its backup.
- **Why.** Worktrees share `refs/original`: another's backup there made a reword refuse, and a
  cleanup run after it with `;` deleted that backup (dexpace/morphic#2379).
- **Probe.** In a scratch repository with two worktrees,
  `git for-each-ref refs/original refs/worktree` in the second lists the same refs before and after
  a reword in the first.

## When a stacked base has landed, merge its final head first
`merge-a-landed-bases-final-head`

- **Rule.** Once a stacked PR's base squash-merges and the PR retargets to `main`, merging `main`
  conflicts wherever the branch holds the base's text merged earlier. Merge the base PR's final
  head (`git fetch origin +pull/<base PR>/head:<own ref>`), then `origin/main`, titled by
  `references/merging-main.md#merge-titled-for-the-branch`; where that still conflicts at the
  base's text, take the branch's side outside the files
  `git diff --name-only <squash> origin/main` lists and `main`'s inside them. With no base head,
  take `references/merging-main.md#replay-own-diff-onto-main`.
- **Why.** Merging `main` after a base squash-landed conflicted in 17 files, its final head in the 4
  real overlaps (dexpace/morphic#1332).
- **Probe.** `git merge-tree --write-tree --name-only <head> <squash>` beside it against the base's
  final head.

## Title each merge a branch carries for that branch
`merge-titled-for-the-branch`

- **Rule.** A merge a pushed branch carries is titled for what it merges and the branch's name, as
  `Merge branch 'main' into <branch>` or `Merge the final head of #<base PR> into <branch>`. A merge
  by commit, by a ref of one's own or in a detached worktree takes `-m`: untitled, it names that
  ref, or `HEAD` for the branch.
- **Why.** A review's setup made merges titled `Merge commit 'refs/...' into HEAD`, which its fixes
  would have pushed and a squash pasting every message would land (dexpace/morphic#1629).
- **Probe.** `git log --merges --format=%s "origin/<base>"..HEAD | grep -E "into HEAD$|'refs/"`
  prints nothing; the push checklist's `ids` grep matches `into HEAD`.

## Replay a branch's diff onto main off an unneeded or missing base
`replay-own-diff-onto-main`

- **Rule.** To move a PR off a base it does not need, or merge one whose base head is gone, replay
  its diff onto `main` unrewritten: `git merge --no-commit --no-ff origin/main`,
  `git restore --source=origin/main --staged --worktree .` from the root, then
  `git diff --binary <base tip> <old head> | git apply --3way`, taking `main`'s side on a line
  `git blame` at the base tip shows only the base wrote. Check what the PR closes against what only
  the base delivers, retarget it, and merge it into each PR stacked on it.
- **Why.** A PR left a stack it needed nothing from, and stopped closing an issue whose second ask
  only the base met (dexpace/morphic#1351).
- **Probe.** `git diff --stat origin/main HEAD` then lists every file the PR changes, no other.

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

## Read the normative text before changing a test the merge reddens
`norm-main-adopted`

- **Rule.** When a merge reddens a test another PR added, read that PR's normative text before
  touching the expectation: `main` may have adopted a rule the branch now breaks.
- **Why.** A rule reported one defect under two codes after `main` made one code the rule, and
  adding the second code to the test was the wrong fix (dexpace/morphic#549, dexpace/morphic#539).
- **Probe.** `git log origin/main -S'<test name>'` names the PR; read its normative text.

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

## Reread what the branch says about a PR the merge brought in
`reread-what-cites-a-merged-pr`

- **Rule.** After a merge, reread each sentence the branch adds that cites a PR the merge brought
  in, against that PR as it landed: the sentence was written against the PR as it was then.
- **Why.** A Why said two issues never appeared in a PR, true of the revision it quoted and false
  of the merge, which named both (dexpace/morphic#1169).
- **Probe.** `git diff origin/<base>...HEAD | grep -n '^+.*#<N>'` for each PR the merge brought in.

## Confirm a merge commit has both parents
`merge-commit-has-two-parents`

- **Rule.** Merge with `git merge --no-commit --no-ff`, create any branch before merging, and check
  the parents before pushing. Without `--no-commit` a merge that meets no conflict commits by
  itself, so fixups committed after it under a merge message make a single-parent commit; creating
  or switching a branch mid-merge drops the merge state. While the commit is local, redo the merge.
- **Why.** A branch created during a resolved but uncommitted merge recorded the merge with one
  parent (dexpace/morphic#724).
- **Probe.** `git rev-list --parents -n1 HEAD` lists the branch's head and `main`'s.

## Fold and compare against a recorded base, not a moving one
`recorded-base`

- **Rule.** `origin/main` is whatever any worktree of the repository fetched last. Fold commits onto
  the merge base recorded before anything moved, and compare with `main` in a detached worktree,
  never by stashing: the stash is shared by every worktree.
- **Why.** A fold onto a just-fetched `origin/main` reverted a landed PR in silence
  (dexpace/morphic#878); a pop applied another worktree's stash (dexpace/morphic#966).
- **Probe.** `git diff --stat origin/main...HEAD`, read from the merge base, lists only files the
  branch changed; a two-dot diff against `origin/main` also lists what `main` gained since.

## Build a trial merge as a worktree of a commit of the merged tree
`trial-merge-by-commit-tree`

- **Rule.** Build a trial merge by commit, without copying the merge into a fresh repository:
  `t=$(git merge-tree --write-tree <head> <pr head>) && git worktree add --detach <dir> "$(git commit-tree "$t" -p <head> -p <pr head> -m trial)"`,
  which a conflict stops. A pair that must be read together though it conflicts is built with
  `git worktree add --detach <dir> <head> && git -C <dir> merge "$(git rev-parse <pr head>)"`, then
  resolved and committed in `<dir>`.
- **Why.** Copying 14 merges out by `git archive`, `git init` and `git add -A` took 47 minutes; this
  form trial-merged all 27 open PRs in about a minute (dexpace/morphic#1542).
- **Probe.** `git -C <dir> rev-list --parents -n1 HEAD` lists both heads.

## Confirm a trial merge by both its parents before reading a result
`trial-merge-happened`

- **Rule.** Build each trial merge by `references/merging-main.md#trial-merge-by-commit-tree`, then
  confirm both parents from the worktree that built it,
  `test "$(git -C <dir> rev-parse HEAD^1 HEAD^2)" = "$(git rev-parse <head> <pr head>)"`, before
  reading a result: a failed step leaves `<dir>` missing, unmerged or holding an earlier merge.
  Remove `<dir>` once read.
- **Why.** A loop over the open PRs printed `ok` while every merge of another worktree's
  `FETCH_HEAD` had ended in `fatal` (dexpace/morphic#1210).
- **Probe.** The `test` above exits 0 for each tree read.

## Trial-merge the open PRs after a change they may not survive
`trial-merge-open-prs`

- **Rule.** A change that removes or renames a target, file or identifier other open PRs may name,
  alters what every file of a kind must hold, or adds a whole-tree check or cap, trial-merges each
  open PR before and after, runs on each merged tree what
  `references/merging-main.md#trial-merge-runs-its-checks` names, and reads its conflicts by
  `references/merging-main.md#trial-merge-reads-what-the-head-adds`. `git merge-tree` reports
  conflicts, not failures, and GitHub's flag names no culprit.
- **Why.** A line every golden file gained merged cleanly with PRs adding goldens and failed on each
  (dexpace/morphic#1181, dexpace/morphic#1191); a check over every package did the same with a PR
  adding two (dexpace/morphic#1556).
- **Probe.** `git merge-tree --write-tree --name-only <head> <pr head>` per open PR.

## Run each kind's checks in the trial merge's own tree
`trial-merge-runs-its-checks`

- **Rule.** On each merged tree `references/merging-main.md#trial-merge-happened` confirms, build
  and run there, never a binary built from another tree: `git grep` each removed name, and run the
  checks that read what the change touched, the skills' own checks for a skill edit. Two open PRs
  each within a shared cap, such as a skill's word count or a type's method count, can exceed it
  together, so count the net change on the merged tree.
- **Why.** A test binary built from one head flagged three open PRs, and rebuilt in a merged tree
  its test passed (dexpace/morphic#1556); two PRs each within a skill's word cap merged cleanly to
  512 words against 500 (dexpace/morphic#1219).
- **Probe.** Each result names the merged commit and the command run in it.

## Read a trial merge's conflicts against the open PR's own with main
`trial-merge-reads-what-the-head-adds`

- **Rule.** A PR drifted from `main` conflicts with any head, so only the files a head adds to the
  PR's conflicts with `main` are the change's. Where a conflict leaves no merged tree, search the
  PR's added lines for each removed name, `git diff "origin/main...<pr head>" | grep '^+'`, and
  report that no test ran on that merge; a claim needing a tree takes
  `references/merging-main.md#claim-on-the-other-heads-tree`.
- **Why.** Twelve of 26 open PRs conflicted with a head, each conflict their own with `main`, and
  none left a tree to test (dexpace/morphic#1583).
- **Probe.** With `c() { git merge-tree --write-tree --name-only "$1" "$2" | sed '1d;/^$/,$d' | sort; }`,
  `comm -23 <(c <head> <pr head>) <(c origin/main <pr head>)` prints what the head adds.

## Run a joint claim on the other PR's head where its own conflicts leave no tree
`claim-on-the-other-heads-tree`

- **Rule.** Where another PR's own conflicts with `main` leave no merged tree and a joint claim needs
  one, apply the head's diff to the files the claim reads onto that PR's head,
  `git diff --binary "origin/main...<head>" -- <files> | git apply --3way`, run the claim there and
  report the tree as that PR's head, not `main`. Read the apply by
  `references/merging-main.md#read-a-joint-claims-apply`.
- **Why.** A body stated a count with another PR merged in whose own conflicts left no tree, while
  its files applied cleanly to that PR's head (dexpace/morphic#2366).
- **Probe.** `git diff --name-only --diff-filter=U` after the apply lists what is left to resolve.

## Resolve a joint claim's apply only where mechanical, and read a silent failure
`read-a-joint-claims-apply`

- **Rule.** Where the apply leaves files `git diff --name-only --diff-filter=U` lists, resolve by hand
  those whose resolution is mechanical and run the claim, or `git reset -q --hard` and report that
  no test ran. Where it exits non-zero and nothing is unmerged, nothing applied, as when the tree
  lacks a file the diff touches: apply the other PR's files the claim reads onto the head instead,
  and report the tree as the head holding them.
- **Why.** An apply onto a head lacking three of its files exited 1 with an empty `git status`, and
  the lint passed on a tree holding none of the change (dexpace/morphic#2379).
- **Probe.** In a scratch repository, a two-file diff applied onto a commit deleting one exits 1,
  and `git status --porcelain` prints nothing.
