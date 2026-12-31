---
name: verifying-changes
description: Use when writing or changing a test, a verifier, a lint or architecture-test rule, or a script a skill runs, fixing a defect, writing a doc comment or doc, editing a build script or quality gate, claiming that a test, check or fix catches or prevents something, comparing behaviour with the default branch, stating a count, a cost, or an every/never/only claim about the code, or before calling a change done.
---

# Verifying changes

A result holds only when something outside could disagree: a planted defect, a probe, a run of
`main`, the default branch, another order or thread. The repository's own `CLAUDE.md`, `AGENTS.md`
and skills come first; where it enables them, `go-verifying-changes`, `jvm-verifying-changes` and
`language-tooling-verifying-changes` add their own probes.

## Terms

To **plant** is to put a defect in on purpose, to see whether a test notices (mutation testing). The
planted build is a **mutant**, which a failing test **kills**; otherwise it **survives**. A
**control** is a run whose answer is known beforehand, an **oracle** decides whether an output is
right, and a **golden** is a committed expected output.

## What the repository supplies

- `<gate>`: the command CI runs. Without one named, what CI's configuration runs.
- `<test one>`: its command running one test. Without one, the runner's filter.
- `<differential>`: its tool comparing two builds over many inputs. Without one, `diff` both builds'
  outputs on the changed input.

## How much to verify

| The change | Verify |
|---|---|
| only prose | each claim and command it states |
| a fix | the same defect in every file and spelling, fixed at the state's owner (`references/sweep-every-site.md#fix-at-the-invariants-owner`) or named as left (`references/sweep-every-site.md#sweep-every-site-of-the-mechanism`) |
| behaviour | a test that fails without it, a plant per new branch, then `<gate>` |
| shared, concurrent, security or money code | the same, and each row below it touches |

## Claim → probe

| Claim | Probe |
|---|---|
| test T catches defect D | plant D by `references/mutation.md#plant-in-a-throwaway-worktree`; the output names T failing, the mutant compiled, and the clean tree passes (`references/mutation.md#mutation-controls`) |
| this guard or branch matters | force each side (`cond \|\| true`, `cond && false`); a test fails for each |
| no regression against main | each new probe fails on `main` (`references/differentials.md#main-control`), and a build with the fix broken differs (`references/differentials.md#planted-control`) |
| a bound of N holds | lower it by one at each site; tests at N and N+1 notice |
| thread-safe | a test failing with the lock removed, at a measured rate (`references/mutation.md#kill-rate-for-a-scheduled-detector`) |
| cancellation honoured | `references/claims.md#cancellation-gaps` |
| no network reached | `references/claims.md#no-network-through-a-logging-proxy` |
| an input is accepted or refused | run that literal input, reading the output and every error |
| a count, size or cost | derive it by a command, naming the revision |
| done | `references/toolchain.md#build-before-done` |

Before trusting "identical" or "none found", print what ran
(`references/differentials.md#validate-the-instrument-first`).

## References

- `references/claims.md`: what comments, docs, commits and PR bodies claim.
- `references/derive-never-maintain.md`: counts, lists and copies that drift.
- `references/sweep-every-site.md`: every site and sentence a change touches.
- `references/tests-that-bite.md`: tests that fail when the code is wrong.
- `references/assertions-and-reach.md`: assertions, fixture reach, goldens, stability, rewrites.
- `references/checkers.md`: scanners, loaders and lint rules.
- `references/mutation.md`: planting without fooling yourself.
- `references/differentials.md`: comparing builds, and controls.
- `references/toolchain.md`: gates, long runs, load, disks, processes and shell tools.
