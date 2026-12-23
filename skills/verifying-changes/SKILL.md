---
name: verifying-changes
description: Use when writing or changing a test, a verifier, a lint or architecture-test rule, or a script a skill runs, fixing a defect, writing a doc comment or doc, editing a build script or quality gate, claiming that a test, check or fix catches or prevents something, comparing behaviour with the default branch, stating a count, a cost, or an every/never/only claim about the code, or before calling a change done.
---

# Verifying changes

A result holds only when something outside could disagree: a planted defect, a probe, a `main`
control, another order or thread. The repository's own `CLAUDE.md`, `AGENTS.md` and skills come
first.

Done means nothing left to find, shown by the round that ends the review
(`aidd:reviewing-prs/references/rounds.md#review-ends-with-nothing-left`). A defect `main` shares
inside the change's mechanism is fixed or filed
(`aidd:reviewing-prs/references/correctness.md#better-than-main`), and a fix goes to the type owning
the broken state (`references/sweep-every-site.md#fix-at-the-invariants-owner`). The platform's
`go-verifying-changes` or `jvm-verifying-changes` skill, where the repository enables one, adds its
toolchain's probes.

## What the repository supplies

- `<gate>`: the command CI runs.
- `<test one>`: its command running one test.
- `<differential>`: its tool comparing a base build and the head over a corpus, if any.
- `<harness>`: its runner of oracles over one input, printing what each declined, if any.

## Claim → probe

| Claim | Probe |
|---|---|
| test T catches defect D | plant D by `references/mutation.md#plant-in-a-throwaway-worktree`; the output names T failing, the mutant compiled, and the clean tree passes (`references/mutation.md#mutation-controls`) |
| this guard or branch matters | force each side (`cond \|\| true`, `cond && false`); a test reddens for each. Coverage cannot see a side holding no statement |
| order-independent | swap the declaration order; diff the outputs, and the diagnostics as a multiset (`references/differentials.md#two-order-diagnostics`) |
| no regression against main | each new probe fails on `main`, a build with the fix broken differs (`references/differentials.md#planted-control`), and `<differential>` runs against an unmerged base's head too |
| the fixture reaches the check | `<harness>` names what each oracle declined |
| a bound of N holds | lower it by one at each site; tests at N and N+1 notice |
| thread-safe | a test failing with the lock removed, at a measured rate (`references/mutation.md#kill-rate-for-a-scheduled-detector`) |
| cancellation honoured | `references/claims.md#cancellation-gaps` |
| no network reached | `references/claims.md#no-network-through-a-logging-proxy` |
| an input is lowered, dropped or refused | run that literal input; read the output and every diagnostic or exception |
| a count, size or cost | derive it with a command and name the revision |

## Habits

- Before trusting "identical" or "none found", print what ran
  (`references/differentials.md#validate-the-instrument-first`).
- Read every result line: an uncompiled mutant, an unrun test and another test's crash look like
  verdicts (`references/mutation.md#read-the-kill-in-the-output`).
- Iterate with `<test one>`; before finishing, run `<gate>` on the final head, or read CI's run
  there (`references/toolchain.md#build-before-done`).

## References

- `references/claims.md`: what comments, docs, commits and PR bodies claim.
- `references/derive-never-maintain.md`: counts, lists and copies that drift.
- `references/sweep-every-site.md`: every site and sentence a change touches.
- `references/tests-that-bite.md`: tests that fail when the code is wrong.
- `references/assertions-and-reach.md`: assertions, fixture reach, goldens, failures, stability,
  ordering and test rewrites.
- `references/checkers.md`: scanners, loaders and lint rules that reach what they claim.
- `references/mutation.md`: planting defects without fooling yourself.
- `references/differentials.md`: controls, corpus sweeps, generators and oracles.
- `references/toolchain.md`: the whole gate, long runs, load, disks, processes, ports and shell
  tools.
