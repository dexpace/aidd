---
name: reviewing-prs
description: Use when asked to review a pull request, merge request, branch, commit range or uncommitted diff, before pushing a branch of your own for others to read, or when asked to look again at one after new commits.
---

# Reviewing changes

The repository's own `CLAUDE.md`, `AGENTS.md` and skills come first.

## What the repository supplies

- Its gate. Without one, CI's run on the change's head
  (`references/findings.md#ci-is-the-gate`).
- Its specification. Without one, its docs.
- Whether to post findings. Without a rule, report them here, posting only when asked
  (`references/findings.md#posted-findings`).

## Read the tree as it will merge

```bash
git fetch origin "+pull/<N>/head:refs/review/<N>" "+refs/heads/<base>:refs/remotes/origin/<base>" \
  "+refs/heads/<default>:refs/remotes/origin/<default>" &&
  { [ "$(git rev-parse --is-shallow-repository)" = false ] || git fetch --unshallow origin; } &&
  b=$(git rev-parse origin/<base>) && main=$(git rev-parse origin/<default>) &&
  git worktree add --detach <dir> refs/review/<N> && git -C <dir> merge --no-edit "$b"
```

`$b` is the branch the change targets, `$main` the default one. A local branch is added by its name,
uncommitted work read by `git diff HEAD`; another host has its own ref for `pull/<N>/head`. With no
git identity the merge exits 128: pass one by `git -c`. A conflict is a finding. `gh` limited to
REST takes `aidd:shipping-prs/references/github-rest.md`.

## Match the review to the change

Run each angle whose row the change meets, Correctness first, loading its reference only then. Name
the rest in a line.

| Angle | Run it when the change |
|---|---|
| `references/correctness.md` | alters any behaviour |
| `references/testing.md` | alters behaviour or a test |
| `references/claims-and-process.md` | states something: a doc, a comment, a PR body |
| `references/robustness.md` | reads outside input, opens a resource, or handles a credential |
| `references/concurrency.md` | shares state between threads, blocks, or runs asynchronously |
| `references/contract.md` | alters what callers, users or other services see |
| `references/conformance.md` | touches behaviour a written specification governs |
| `references/determinism.md` | builds output from a map, a set, parallel work, time or randomness |
| `references/design.md` | adds a type, module, mechanism or dependency |
| `references/reuse.md` | adds a helper or algorithm |
| `references/performance.md` | adds work to a common path, or work that grows with input |
| `references/developer-experience.md` | adds names, moves code, or writes messages |
| `references/consistency.md` | renames, or adds a construct the codebase already has |
| `references/ci-changes.md` | edits CI, a cache or a scheduled job |
| `references/design-documents.md` | edits a specification or design document |

`go-reviewing-prs`, `jvm-reviewing-prs` and `language-tooling-reviewing-prs`, where enabled, add to
these. An angle ends by naming its **matrix**, the items it must check, each a **cell**: report any
left unchecked.

## Findings

Try to disprove each before reporting it (`references/findings.md#disprove-each-finding`). Rank it
`issue:`, `nit:` (a defect breaking nothing), `suggestion:` (no defect) or `question:`
(`references/findings.md#rank-by-what-was-shown`), with its file and line, how it was shown, and the
fix. A defect the change exposes is in scope however old its root.

Look again by reading what changed since, what it can affect, and whether each finding was fixed or
answered; stop once each was. `dexpace-reviewing-prs`, where enabled, runs these angles in rounds
until nothing is left.

## References

- `references/findings.md`: evidence, ranking, disproving, fixes, posting, standing reviews.
