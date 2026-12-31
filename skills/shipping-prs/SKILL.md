---
name: shipping-prs
description: Use when committing, writing or editing a commit message or a pull request's title or body, pushing a branch, opening or updating a pull request, merging the default branch into a branch, or splitting a change into commits.
---

# Shipping a change

Get a finished change to review and merge without surprising anyone who reads or builds on it.
`main` names the default branch. The repository's own `CLAUDE.md`, `AGENTS.md`, contributing guide
and skills come first.

## What the repository supplies

Each has a default, so ask only where the default would be hard to undo:

- `<checks>`: its lint, build and test commands. Without them, what CI runs.
- Its message form. Without one, the form `git log` shows; without a pattern there, an imperative
  subject within 72 characters.
- Merge or rebase. Without a rule, merge `main` in, and rewrite only commits nobody else has.
- Its pull request template. Without one, Summary and Test plan.
- What breaks its API (`references/commits-and-prs.md#breaking-change-marked`).
- Whether a commit may carry an agent tool's attribution lines
  (`references/commits-and-prs.md#attribution-is-the-repositorys-call`).

## Before each commit

- Check `git branch --show-current`: on `main`, make a branch, unless the repository commits there.
- Gate the commit on each check's exit status, in one command
  (`references/commits-and-prs.md#gate-by-exit-status`).
- `git status --untracked-files=all` lists only what you meant to add
  (`references/commits-and-prs.md#commit-only-what-you-meant`): no scratch file, no secret, no path
  naming your machine.

## Before each push

1. Read your own diff as a reviewer would (`aidd:reviewing-prs`), once per pull request and again
   for a later change of behaviour.
2. State each limitation where it lives
   (`references/commits-and-prs.md#limitation-stated-where-it-lives`), and read each closing issue
   whole (`references/closing-issues.md#closing-issue-read-whole`).
3. Fetch, and look for a conflict:

   ```bash
   git fetch origin "+refs/heads/<base>:refs/remotes/origin/<base>" &&
     { git merge-tree --write-tree "origin/<base>" HEAD >/dev/null || echo "conflicts with <base>"; }
   ```

   A shallow clone needs `references/commits-and-prs.md#deepen-a-shallow-clone` first.
4. Push behind the checks: `<checks> && git push -u origin HEAD`. Then read CI on the pushed commit
   (`references/commits-and-prs.md#conflicting-pr-has-no-run`).

## Merging main in

Read `references/merging-main.md` before resolving a conflict, and rerun what the merge can break
(`references/merging-main.md#merge-main-first`).

## PR text

The body states the change as it now is (`references/commits-and-prs.md#body-states-the-head`), says
what breaks, and claims only what was run
(`references/commits-and-prs.md#gate-claim-on-final-tree`). Edit a posted body from its live copy
(`references/commits-and-prs.md#edit-pr-body-from-live-copy`).

Commands here use GitHub's `gh`; on another host, its own tool does the same steps. Where `gh pr`
and `gh issue` answer that GraphQL is not available, as in a cloud session, take each command's form
from `references/github-rest.md`: a field has another name there, and a wrong one prints an empty
line, not an error. Where the repository enables `dexpace-shipping-prs`, that skill adds a push
checklist and the rules for squash-merged stacks.

## References

- `references/commits-and-prs.md`: PR text, attribution, breaking changes, limitations, recorded
  decisions, commit contents, ignore rules, splitting commits, body edits, clones, CI.
- `references/closing-issues.md`: closing issues.
- `references/github-rest.md`: each `gh` command's REST form, its fields, and closing links.
- `references/merging-main.md`: merging `main` in and losing neither side.
