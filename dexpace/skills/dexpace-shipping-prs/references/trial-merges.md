# Trial merges

Reading how a change meets the other open pull requests before either lands.

## Build a trial merge as a worktree of a commit of the merged tree
`trial-merge-by-commit-tree`

- **Rule.** Build a trial merge by commit, without copying the merge into a fresh repository:
  `t=$(git merge-tree --write-tree <head> <pr head>) && git worktree add --detach <dir> "$(git commit-tree "$t" -p <head> -p <pr head> -m trial)"`,
  which a conflict stops. A pair that must be read together though it conflicts is built with
  `git worktree add --detach <dir> <head> && git -C <dir> merge "$(git rev-parse <pr head>)"`, then
  resolved and committed in `<dir>`. Where git has no identity, take
  `references/trial-merges.md#trial-merge-without-an-identity`.
- **Why.** Copying 14 merges out by `git archive`, `git init` and `git add -A` took 47 minutes; this
  form trial-merged all 27 open PRs in about a minute (dexpace/morphic#1542).
- **Probe.** `git -C <dir> rev-list --parents -n1 HEAD` lists both heads.

## Give a trial merge's commits an identity where git has none
`trial-merge-without-an-identity`

- **Rule.** Where `git var GIT_COMMITTER_IDENT` fails, git writes no commit: run `commit-tree`, the
  `merge` of a conflicting pair and the commit resolving it each as
  `git -c user.name=trial -c user.email=trial@example.invalid ...`. Any identity serves a commit
  thrown away; a review's own merges take the one they will be pushed under
  (`aidd-dexpace:dexpace-reviewing-prs/references/rounds.md`).
- **Why.** With no identity configured, a review setup's merge exited 128 at
  `unable to auto-detect email address` (dexpace/morphic#2514), and `commit-tree` does the same.
- **Probe.** With `HOME` an empty directory and `GIT_CONFIG_NOSYSTEM=1`,
  `git -c user.useConfigOnly=true commit-tree` exits 128, and 0 with the `-c` pair.

## Confirm a trial merge by both its parents before reading a result
`trial-merge-happened`

- **Rule.** Build each trial merge by `references/trial-merges.md#trial-merge-by-commit-tree`, then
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
  `references/trial-merges.md#trial-merge-runs-its-checks` names, and reads its conflicts by
  `references/trial-merges.md#trial-merge-reads-what-the-head-adds`. `git merge-tree` reports
  conflicts, not failures, and GitHub's flag names no culprit.
- **Why.** A line every golden file gained merged cleanly with PRs adding goldens and failed on each
  (dexpace/morphic#1181, dexpace/morphic#1191); a check over every package did the same with a PR
  adding two (dexpace/morphic#1556).
- **Probe.** `git merge-tree --write-tree --name-only <head> <pr head>` per open PR.

## Run each kind's checks in the trial merge's own tree
`trial-merge-runs-its-checks`

- **Rule.** On each merged tree `references/trial-merges.md#trial-merge-happened` confirms, build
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
  `references/trial-merges.md#claim-on-the-other-heads-tree`.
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
  `references/trial-merges.md#read-a-joint-claims-apply`.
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
