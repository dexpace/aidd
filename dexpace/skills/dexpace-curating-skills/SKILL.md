---
name: dexpace-curating-skills
description: Use when adding, editing, moving or reviewing a rule in a skill that follows dexpace's rule format (a heading, a stable key, then Rule, Why and Probe), in aidd or in a repository's own skills, or when deciding whether a lesson belongs in aidd.
---

# Curating skills in dexpace's rule format

What dexpace adds to `aidd:curating-skills`, which comes first: the form a rule takes, and how an
edit to one is checked. The repository's own `CLAUDE.md`, `AGENTS.md` and skills come first of all.

## What the repository supplies

- `<skills lint>`: the command checking its own skills. In aidd, the checks its `CLAUDE.md` lists.
  Without one, read the edited file back and check that each path and command in it works.

## Where a lesson goes

A lesson true of one repository stays in that repository's own skill, `<repository>-<skill>`. One
that holds in others goes to aidd (dexpace/aidd), in the folder aidd's `CLAUDE.md` picks, by a pull
request or an issue there.

## Rule format

```markdown
## <the rule in one line>
`<stable-key>`

- **Rule.** What to do, stated so it can be checked.
- **Why.** The failure it prevents, citing the issue or PR whose work showed it (owner/repo#N),
  which its record may not describe, or the https:// page stating the fact.
- **Probe.** The command or planted defect that shows whether it holds, unless the Rule is one.
```

Sizes, evidence, citations, headings and routing live in `references/rule-format.md`.

## After an edit

- Run `<skills lint>`, then each command the edited rule prescribes
  (`references/editing-rules.md#run-prescribed-commands`).
- Read the rule against its neighbours
  (`references/editing-rules.md#edited-rule-against-its-neighbours`), its heading against its scope
  (`references/rule-format.md#heading-matches-the-rule`), and what routes a reader to it
  (`references/rule-format.md#each-rule-is-routed`).
- After changing a Why, confirm each item it cites is the work its clause describes.

## References

- `references/rule-format.md`: size limits, evidence, citations, pinned revisions, headings,
  routing.
- `references/editing-rules.md`: neighbours, cuts, prescribed commands, Probe output and flags.
