---
name: dexpace-shipping-prs
description: "Use when committing, pushing, opening or merging in a repository that ships dexpace's way, beside aidd:shipping-prs: the push checklist, the subject a squash lands, stacked pull requests whose base moves or lands, rewording an unpushed commit, trial-merging open pull requests, or scope during review rounds."
---

# Shipping dexpace's way

What dexpace adds to `aidd:shipping-prs`, which comes first. A pull request is squash-merged,
landing under its title or its one commit's subject, and its pushed branch is never rewritten.
`main` names the default branch. The repository's own `CLAUDE.md`, `AGENTS.md` and skills come first
of all.

## What the repository supplies

- `<checks>`: its lint and gate commands. Without them, what CI runs.
- Its commit types and default branch, as `scripts/subjects.py`'s `--types` and `--main`. Without
  them, the script's nine types and `origin/main`.

## Before each push

From the repository root, each fetch fills its tracking ref, deepening a shallow clone
(`aidd:shipping-prs/references/commits-and-prs.md#fetch-into-the-tracking-ref`). N is the PR's
number, or before it opens one past
`gh api 'repos/{owner}/{repo}/issues?state=all&per_page=1' --jq '.[0].number'`;
`<base>` is the branch it targets (`gh api 'repos/{owner}/{repo}/pulls/N' --jq .base.ref`).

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
(`gh api 'repos/{owner}/{repo}/pulls/N' --jq '.title, .body'`). Where the repository forbids
attribution, grep for it too. With every hit fixed or justified, push behind `<checks>` and the
subject check (`references/commits-and-prs.md#pushed-subject-is-disclosed`); `<title>` serves until
the PR opens. Where the script's path below starts with a variable, write this skill's folder in its
place.

```bash
e=$(mktemp)
pr() {  # field, and its value where GitHub has no such pull request; empty on any other failure
  v=$(gh api 'repos/{owner}/{repo}/pulls/N' --jq "${1}" 2>"$e") ||
    if grep -q 'HTTP 404' "$e"; then v="${2}"; else cat "$e" >&2; v=; fi
  printf '%s\n' "$v"
}
t=$(pr .title "<title>")
h=$(pr .head.ref "$(git branch --show-current)")
git fetch -q origin "+refs/heads/$h:refs/remotes/origin/$h" 2>/dev/null
<checks> &&
  python3.14 ${CLAUDE_SKILL_DIR}/scripts/subjects.py --base "origin/<base>" --pushed "origin/$h" N "$t" &&
  git push origin "HEAD:refs/heads/${h:?name the branch}"
```

## Also

- Run the branch's first review round before its first push
  (`aidd-dexpace:dexpace-reviewing-prs`); the opened PR's review is its second.
- Work in a worktree of your own, as another session can move a shared one's branch.
- Merge a stacked branch's base, then `origin/main`; never rebase a pushed branch.
- The body holds Summary, Test plan and, where a break puts `!` in the title, Breaking.
- Open the PR without labels (`references/commits-and-prs.md#pr-takes-no-labels`), and settle its
  scope by the second review round
  (`references/commits-and-prs.md#scope-settled-by-the-second-round`).

## References

- `references/commits-and-prs.md`: subjects as they land, pushed subjects, commit and PR text,
  labels, scope during review, reversals.
- `references/merging-main.md`: side branches, rewording unpushed commits, recorded bases, stacked
  bases that landed, merge titles.
- `references/trial-merges.md`: building, checking and reading a trial merge with open PRs.
