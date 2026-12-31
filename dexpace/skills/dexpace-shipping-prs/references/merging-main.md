# Stacks, side branches and rewrites

Keeping a branch whole when pushed history is never rewritten and its base lands by squash.
`aidd:shipping-prs/references/merging-main.md` holds how any merge loses one side, and what to pass
where git has no identity.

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

## Reread what the branch says about a PR the merge brought in
`reread-what-cites-a-merged-pr`

- **Rule.** After a merge, reread each sentence the branch adds that cites a PR the merge brought
  in, against that PR as it landed: the sentence was written against the PR as it was then.
- **Why.** A Why said two issues never appeared in a PR, true of the revision it quoted and false
  of the merge, which named both (dexpace/morphic#1169).
- **Probe.** `git diff origin/<base>...HEAD | grep -n '^+.*#<N>'` for each PR the merge brought in.

## Fold and compare against a recorded base, not a moving one
`recorded-base`

- **Rule.** `origin/main` is whatever any worktree of the repository fetched last. Fold commits onto
  the merge base recorded before anything moved, and compare with `main` in a detached worktree,
  never by stashing: the stash is shared by every worktree.
- **Why.** A fold onto a just-fetched `origin/main` reverted a landed PR in silence
  (dexpace/morphic#878); a pop applied another worktree's stash (dexpace/morphic#966).
- **Probe.** `git diff --stat origin/main...HEAD`, read from the merge base, lists only files the
  branch changed; a two-dot diff against `origin/main` also lists what `main` gained since.
