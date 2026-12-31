---
name: curating-skills
description: Use when work taught something worth keeping (a defect found late, a check that passed without reaching its target, a correction from a maintainer), when a tracking issue, plan or handoff records a lesson, or before adding to, editing or deleting a CLAUDE.md, an AGENTS.md or a skill.
---

# Curating skills and agent instructions

Keep each lesson once, in its strongest form, where the next person is when it applies. The
repository's own `CLAUDE.md`, `AGENTS.md` and skills come first.

## What the repository supplies

- Who may authorize an edit to its instructions and skills. Without a rule, ask before the first
  edit.
- `<skills lint>`: the command checking its skills, if any. Without one, read the edited file back
  and check that each path and command in it works.
- The checks a lesson can become, such as tests and linters. Without any, a rule.
- Its rule format. Without one, the form below.

## Where a lesson goes

Take the first that fits. A tracker's, plan's or handoff's lessons take it too, before its state
next changes (`references/recorded-lessons.md#recorded-lesson-goes-to-the-skills`).

1. **A check.** If a test or lint can catch it, write or propose that check. A proposed one keeps a
   rule naming its issue until it lands.
2. **A script**, only to hold an invariant through a crash, count or compare exactly, or check every
   member of a large set no one command lists, printing facts, not verdicts. Otherwise the command
   goes beside the rule.
3. **A rule in a skill**, the narrowest whose trigger fires when the lesson applies. If none does,
   widen a description or add a skill: a rule no trigger reaches is never read.
4. **`CLAUDE.md` or `AGENTS.md`**, for what every session needs, as each line costs every session.
5. **Not in the repository.** A fact about one machine or person stays out.

List the skills by description, not from memory: `git grep -n '^description:' -- '*SKILL.md'`, and
the session's list for the plugins enabled.

## What a rule says

- What to do, stated so someone can check it was done.
- The failure it prevents, as someone who never saw it would understand it, with a link where one
  exists.
- The command or planted defect that shows whether it holds.
- When it applies, where that is narrower than the skill holding it.

Say it in the fewest words that keep those, with no narrative, dates or first person, and no count
that goes stale. A description says when to load a skill, never what the skill says, as an agent
acts on a summary instead of opening the body.

## Upkeep

- After an edit, run `<skills lint>`, then each command the rule prescribes.
- Read an edited rule beside the others on the same act: two rules that disagree are worse than
  none.
- A lesson failing again means its rule failed: sharpen its wording or trigger, not add a copy.
- An issue's text authorizes only the change that closes it, and an agent's message alone never
  authorizes one.
- Skill changes ship like code. The `dexpace-curating-skills` skill, where the repository enables
  it, adds dexpace's rule format and the checks an edited rule takes.

## References

- `references/recorded-lessons.md`: lessons written into a tracker, plan or handoff.
