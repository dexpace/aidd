---
name: dexpace-reviewing-prs
description: "Use when a review runs in rounds until nothing is left to find, beside aidd:reviewing-prs: before a branch's first push or right after opening its pull request in a repository that reviews dexpace's way, for a second or later round, when delegating angles to other agents, or when asked for an exhaustive review."
---

# Reviewing in rounds

How dexpace runs the angles of `aidd:reviewing-prs`, which comes first: every angle, and those the
enabled platform and domain skills add, over the whole change rather than only the angles its table
matches, round after round, until one ends with nothing left. It is thorough and costs many times a
single pass, so use it where the repository asks for it or the person does. The repository's own
`CLAUDE.md`, `AGENTS.md` and skills come first of all.

A **cell** is one item an angle must check, such as a function crossed with an input class. An
angle's **matrix** is all its cells, each filled by a run or a reason, or named **unreached**. A
**reader** is an agent, or the main session, running angles.

## What the repository supplies

- `<workflow>`: the CI workflow whose run is the gate, by the name `gh run list --workflow` takes.
  Without one named, the workflow building and testing each pull request.
- `<compile>` and `<test one package>`: its fast build and one package's tests. Without them, the
  build tool's own: the whole tree for the first, the changed package for the second.

## Rounds

1. **Set up** the merged tree in a worktree of its own, by the commands opening
   `references/rounds.md`, and read CI's run (`references/rounds.md#gate-run-by-workflow`).
2. **Rounds one and two** run every angle over the whole change
   (`references/rounds.md#first-round-finds-everything`), the second by a fresh reader
   (`references/readers.md#fresh-reader-for-the-second-round`). Settle an angle that does not apply
   in a line saying why.
3. **Later rounds** read what moved (`references/later-rounds.md#later-rounds-read-what-moved`).
4. **Then** read the posted reviews
   (`aidd:reviewing-prs/references/findings.md#read-standing-reviews`) and search the tracker
   (`references/tracker.md`).
5. **Fixes**, on your own PR or when asked, are designed first
   (`aidd:reviewing-prs/references/findings.md#design-the-fix-first`), reviewed
   (`aidd:reviewing-prs/references/findings.md#review-own-fixes`) and pushed once a round, after
   `references/later-rounds.md#author-pass-before-hand-off`.
6. **Repeat** from the setup (`references/rounds.md#recheck-against-final-tree`) until
   `references/rounds.md#review-ends-with-nothing-left`.

One reader runs the angles in order unless asked to fan out
(`references/readers.md#fan-out-an-angle-to-a-reader`). The Claims and process angle also runs the
push checklist of `aidd-dexpace:dexpace-shipping-prs` without its push, its `--pushed` naming the
head the setup fetched, or `origin/<branch>` before the PR exists
(`aidd-dexpace:dexpace-shipping-prs/references/commits-and-prs.md#pushed-subject-is-disclosed`), and
`aidd-dexpace:dexpace-shipping-prs/references/trial-merges.md#trial-merge-open-prs`. A change to a
skill takes `aidd-dexpace:dexpace-curating-skills/references/editing-rules.md`,
`aidd-dexpace:dexpace-curating-skills/references/rule-format.md#heading-matches-the-rule` and
`aidd-dexpace:dexpace-curating-skills/references/rule-format.md#each-rule-is-routed`.

## Report

Report each matrix, each equivalent mutant's reason and the findings, ranked as
`aidd:reviewing-prs` ranks them, in the form `references/rounds.md` gives.

## References

- `references/rounds.md`: the setup, worktrees and refs, the gate's run, rechecking, and when a
  review ends.
- `references/later-rounds.md`: kept reports, narrowing, widening, repeated mechanisms, compacting.
- `references/readers.md`: fanning out, briefing, housing and auditing readers.
- `references/tracker.md`: issues and open PRs that bear on the change.
