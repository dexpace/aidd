---
name: shipping-prs
description: Use when committing, writing or editing a commit message or a pull request's title or body, pushing a branch, opening or updating a pull request, merging the default branch into a branch, or splitting a change into commits.
---

# Shipping a change

A pull request is squash-merged, landing under its title or its one commit's subject, and its
pushed branch is never rewritten. `main` names the default branch. The repository's own `CLAUDE.md`, `AGENTS.md` and skills come first.

## What the repository supplies

Read these in its `CLAUDE.md` or `<repository>-shipping-prs` skill:

- `<checks>`: its lint and gate commands.
- What breaks its API (`references/commits-and-prs.md#breaking-change-marked`).
- Its commit types and default branch, as `scripts/subjects.py`'s `--types` and `--main`.
- Whether a commit or PR may carry an agent tool's attribution lines
  (`references/commits-and-prs.md#attribution-is-the-repositorys-call`).

## Before each commit

- Work in your own worktree, checking `git branch --show-current`: others move a shared one's.
- Gate the commit on each check's exit status, in one command
  (`references/commits-and-prs.md#gate-by-exit-status`).
- `git status --untracked-files=all` lists only what you meant to add
  (`references/commits-and-prs.md#commit-only-what-you-meant`).

## Before the first push

Run the branch's first review round yourself (`aidd:reviewing-prs`); the opened PR's review is
its second.
Check `references/commits-and-prs.md#limitation-stated-where-it-lives`, and read each closing issue
whole (`references/closing-issues.md#closing-issue-read-whole`).

## Before each push

From the repository root, each fetch fills its tracking ref, deepening a shallow clone
(`references/commits-and-prs.md#fetch-into-the-tracking-ref`). N is the PR's number, or before it
opens one past `gh api 'repos/{owner}/{repo}/issues?state=all&per_page=1' --jq '.[0].number'`;
`<base>` is the branch it targets (`gh pr view N --json baseRefName --jq .baseRefName`).

```bash
art='scr[a]tchpad|sub[a]gent|coordi[n]ator|(the|this|your) bri[e]f([^a-z]|$)|remedi[a]tion|audit sw[e]ep|/h[o]me/[a-z]|/U[s]ers/[^/[:space:]]+/|/p[r]ivate/(tmp|var)'
ids='(^|[^A-Za-z0-9])[HM][0-9]{1,2}([^0-9A-Za-z]|$)|(^|[^A-Za-z0-9&])#[A-Z][A-Z0-9_-]+([^A-Za-z0-9]|$)|into[[:space:]]HEAD$'
git status --short --untracked-files=all
[ "$(git rev-parse --is-shallow-repository)" = false ] || git fetch -q --unshallow origin
git fetch origin "+refs/heads/main:refs/remotes/origin/main" "+refs/heads/<base>:refs/remotes/origin/<base>" && {
for b in main <base>; do git merge-tree --write-tree "origin/$b" HEAD >/dev/null || echo "conflicts with $b"; done
o=$(mktemp)
git log --format='@%h%n%B' HEAD --not "origin/<base>" origin/main | awk '/^@[0-9a-f]+$/{c=substr($(0),2);next}{print(c":"$(0))}' > "$o"
git diff "origin/<base>"...HEAD | grep '^+' >> "$o"
grep -niE "${art:?}" "$o"; grep -nE "${ids:?}" "$o"
}
```

`git status` is empty, as the push carries HEAD; judge each hit, and grep the PR's text alike
(`gh pr view N --json title,body --jq '.title, .body'`). Where the repository forbids attribution,
grep for it too. With every hit fixed or justified, push behind `<checks>` and the subject check
(`references/commits-and-prs.md#pushed-subject-is-disclosed`); `<title>` serves until the PR opens.

```bash
t=$(gh pr view N --json title --jq .title 2>/dev/null) || t="<title>"
h=$(gh pr view N --json headRefName --jq .headRefName 2>/dev/null) || h=$(git branch --show-current)
git fetch -q origin "+refs/heads/$h:refs/remotes/origin/$h" 2>/dev/null
<checks> &&
  python3.14 ${CLAUDE_SKILL_DIR}/scripts/subjects.py --base "origin/<base>" --pushed "origin/$h" N "$t" &&
  git push origin "HEAD:refs/heads/${h:?name the branch}"
```

Read CI by `references/commits-and-prs.md#conflicting-pr-has-no-run`.

## Merging main in

Merge a stacked branch's base, then `origin/main`; never rebase a pushed branch. Read
`references/merging-main.md` before resolving a conflict, and rerun what the merge can break
(`references/merging-main.md#merge-main-first`).

## PR text

Summary, Test plan, and Breaking when the title carries `!`
(`references/commits-and-prs.md#body-states-the-head`); no labels
(`references/commits-and-prs.md#pr-takes-no-labels`). Edit a posted body from its live copy
(`references/commits-and-prs.md#edit-pr-body-from-live-copy`).

## References

- `references/commits-and-prs.md`: commit and PR text, attribution, breaking changes, scope,
  limitations, recorded decisions, commit contents, `.gitignore`, splitting commits, body edits, CI.
- `references/closing-issues.md`: closing issues.
- `references/merging-main.md`: merging `main` in, side branches, rewording unpushed commits,
  recorded bases, trial merges, losing neither side.
