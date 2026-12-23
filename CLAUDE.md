# CLAUDE.md

This file guides a coding agent working in this repository. Claude Code loads it by name, and
[`AGENTS.md`](AGENTS.md) sends every other agent here.

## What aidd is

aidd (AI-driven development) is the source of truth for the agent skills and plugins dexpace
repositories share. It is the `dexpace` Claude Code plugin marketplace: a repository enables the
plugins that fit it, and keeps in its own `.claude/skills` only what is true of it alone.

A skill lands here when it holds in more than one repository. The first skills came out of
`dexpace/morphic` and `dexpace/java-sdk`, which had grown the same skills apart.

## Layout

Every plugin folder has one shape: `.claude-plugin/plugin.json`, then `skills/`, `agents/`,
`commands/` and `hooks/`, an empty one held by a `.gitkeep`.

| Folder | Plugin | Holds what is true of |
|---|---|---|
| the root | `aidd` | any language, any kind of project |
| `<platform>/` | `aidd-<platform>` | one language or runtime (`go/`, `jvm/`) |
| `<domain>/` | `aidd-<domain>` | one kind of project, in any language (an API, a CLI, an SDK) |
| `<platform>/<domain>/` | `aidd-<platform>-<domain>` | both |

A plugin's name is `aidd` and its folder's path, each `/` a `-`. Its `plugin.json` lists in
`dependencies` the plugins it narrows (`aidd-go` lists `aidd`; `aidd-go-cli` would list `aidd`,
`aidd-go` and `aidd-cli`), which Claude Code installs and enables with it. A folder joins
`.claude-plugin/marketplace.json` once it holds a skill, agent, command or hook:
`scripts/marketplace.py` writes the local entries from the tree and keeps the others, such as
`dexpace-styleguide`, as written.

No `plugin.json` sets `version`, so each commit to `main` is a new version, which a repository
receives on `claude plugin update` or by auto-update. A `version` would freeze every repository on
it until someone bumped it.

`scripts/` holds this repository's own tooling, never a skill's.

## Where a skill goes

Take the first that fits.

1. **It names one repository's files, commands, invariants or history as its subject.** It stays in
   that repository.
2. **It holds in any language and any kind of project.** The root.
3. **It holds for one language or runtime.** That platform's folder.
4. **It holds for one kind of project.** That domain's folder, or `<platform>/<domain>/` when it
   holds for one language too.

A skill that is mostly general and partly specific is split: the general part here, the rest in the
narrower plugin or in the repository's own skill.

## The repository using a skill comes first

A skill here runs in another repository. Its own `CLAUDE.md`, `AGENTS.md` and skills override
what a skill here says, and a skill here names what it needs the repository to supply, such as its
gate command or its rule for a breaking change, under a heading **What the repository supplies**.
A repository keeps those answers, and where it departs from the skill, in a skill of its own named
`<repository>-<skill>`, such as `morphic-shipping-prs` beside `aidd:shipping-prs`.

A repository enables aidd in its committed `.claude/settings.json`:

```json
{
  "extraKnownMarketplaces": {
    "dexpace": { "source": { "source": "github", "repo": "dexpace/aidd" } }
  },
  "enabledPlugins": {
    "aidd@dexpace": true,
    "aidd-go@dexpace": true
  }
}
```

A repository whose `.gitignore` reads `.claude/*` needs `!.claude/settings.json` beside its
`!.claude/skills/` to commit it. Each person then trusts the folder once, and runs
`claude plugin install <plugin>@dexpace --scope project` for each plugin the file enables. A
marketplace `source` may pin a `ref` (a branch, tag or commit) where a repository wants to choose
when it moves. Claude Code reads plugins; an agent that does not, such as Antigravity, reads only
the repository's own skills until aidd can copy skills into one.

## Writing a skill

A skill is `skills/<name>/` in its plugin's folder: `SKILL.md`, and as it needs them
`references/*.md` and `scripts/*.py`.

- **Name.** Lowercase words joined by hyphens, the same as its folder, unique across every plugin
  here, and with no repository's prefix. An agent calls it `<plugin>:<name>`, as `aidd:shipping-prs`.
- **Frontmatter.** `name`, and a `description` within 500 characters that starts "Use when" and
  says when to load the skill, never what it does: an agent follows a summary, not the body. Any
  other field is one `https://agentskills.io/specification` defines.
- **Size.** A `SKILL.md` body stays within 500 words, a reference within 4,000 and a rule within
  150, heading and key included, or becomes two, the first citing the second.
- **Paths.** A path inside the skill's folder starts there (`references/claims.md`); any other path
  is in the repository using the skill, from its root. No path names one machine or person.
- **The skill's own folder.** A command runs from the repository's root, so it names a file of the
  skill through the skill's folder: `${CLAUDE_SKILL_DIR}` in `SKILL.md`, which Claude Code replaces
  with the folder when the skill loads, and `<skill-dir>` in a reference, which nothing replaces.
- **No one repository.** Write `<base>` for the branch a change targets and `{owner}/{repo}` where
  `gh api` fills them in. A repository's own command is something the skill says the repository
  supplies.
- **Scripts.** Executable Python 3.14, standard library only, opening with
  `#!/usr/bin/env python3.14` and a PEP 723 block, each beside a `test_<name>.py`, run as
  `python3.14 ${CLAUDE_SKILL_DIR}/scripts/<name>.py`.

### Rule format

A reference holds rules, each in this form:

```markdown
## <the rule in one line>
`<stable-key>`

- **Rule.** What to do, stated so it can be checked.
- **Why.** The failure it prevents, citing the issue or pull request whose work showed it.
- **Probe.** The command or planted defect that shows whether it holds, unless the Rule is one.
```

- **Evidence is qualified.** A Why cites `owner/repo#N`, never a bare `#N`, which would name an
  issue of whichever repository the skill runs in. A rule ported from a repository keeps its
  evidence there (`dexpace/morphic#1153`).
- **Citations.** A rule in the same skill is `references/<file>.md#<key>`; one in another skill is
  `<plugin>:<skill>/references/<file>.md#<key>`, and a whole skill is `<plugin>:<skill>`.
- **A plugin cites only what its users have.** Every repository enabling a plugin also enables the
  plugins it narrows, so a skill cites its own plugin and those alone: the root cites the root,
  `<platform>/` and `<domain>/` cite themselves and the root, and `<platform>/<domain>/` cites
  itself, `<platform>/`, `<domain>/` and the root.
- **No count a command does not derive**, bar a Why's evidence, and no narrative, dates or first
  person.

## Checks

Each runs from the repository root, and CI (`.github/workflows/ci.yml`) runs them all.

```bash
python3.14 scripts/skills_lint.py
python3.14 scripts/marketplace.py --check
python3.14 -m unittest discover -s scripts
python3.14 scripts/probes.py
claude plugin validate .
```

`tests/probes/<key>/` holds fixtures for the rule whose key is `<key>`: each `<case>/` is a small
tree, and `<case>.expected` beside it the lines the rule's Probe prints on it, in any order; by
convention `pass/` holds what the Probe must leave out, `pass.expected` empty, and `fail/` each case
it must list. `scripts/probes.py` reads the command from the reference, the first code span of the
rule's Probe, runs it in a fresh git repository holding each tree, and fails a case on a line
missing or extra or on anything written to stderr; `python3.14 scripts/probes.py <key>` runs one
rule's. A fix to a Probe that listed too much or too little adds the case it missed to the rule's
fixtures, creating them if the rule has none.

`python3.14 scripts/marketplace.py` rewrites the marketplace's local entries, and each skill's
scripts run their tests with `python3.14 -m unittest discover -s <plugin>/skills/<skill>/scripts`.
`claude plugin validate <plugin folder>` checks one plugin, and run on the root checks the
marketplace too. It warns that no version is set and that `CLAUDE.md` at the root is no plugin
context, both meant, so CI fails on any other warning instead of passing `--strict`.

## Commits

Changes follow `aidd:shipping-prs`, the skill this repository ships for the rest: Conventional
Commits, imperative, at most 72 characters, scoped to the skill or plugin a change touches
(`feat(shipping-prs): ...`, `ci: ...`), and no session artifacts in any text. A commit or PR may
carry the attribution lines an agent tool adds, as `aidd:shipping-prs` leaves to each repository.
Changes land on `main` by pull request once CI is in place.
