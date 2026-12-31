# CLAUDE.md

This file guides a coding agent working in this repository. Claude Code loads it by name, and
[`AGENTS.md`](AGENTS.md) sends every other agent here.

## What aidd is

aidd (AI-driven development) is a set of agent skills and plugins for any developer, and the source
of truth for those dexpace repositories share. It is the `dexpace` Claude Code plugin marketplace: a
repository enables the plugins that fit it, and keeps in its own `.claude/skills` only what is true
of it alone. Someone who has never heard of dexpace can enable any plugin but `aidd-dexpace` and
find nothing in it that assumes dexpace.

A skill lands here when it holds in more than one repository. The first skills came out of
`dexpace/morphic` and `dexpace/java-sdk`, which had grown the same skills apart.

## Layout

Every plugin folder has one shape: `.claude-plugin/plugin.json`, `.antigravity-plugin/plugin.json`,
then `skills/`, `agents/`, `commands/` and `hooks/`, an empty one held by a `.gitkeep`.

| Folder | Plugin | Holds what is true of |
|---|---|---|
| the root | `aidd` | any language, any kind of project |
| `languages/<language>/` | `aidd-<language>` | one language (`go/`), or a runtime several languages share (`jvm/`) |
| `languages/<runtime>/<language>/` | `aidd-<runtime>-<language>` | one language of that runtime (`jvm/java/`, `jvm/kotlin/`) |
| `domains/<domain>/` | `aidd-<domain>` | one kind of project, in any language (`language-tooling/`, `http-clients/`, a CLI) |
| `languages/<language>/<domain>/` | `aidd-<language>-<domain>` | one kind of project in one language or runtime (`jvm/http-clients/`) |
| `dexpace/` | `aidd-dexpace` | how dexpace works: review rounds, squash and stack mechanics, its styleguide, its rule format |

`languages/` and `domains/` only group plugins: neither is one, and neither holds a skill. What
every language shares goes in the root, which is for any language already; a plugin at `languages/`
would be installed with each language below it.

A plugin's name is `aidd` and its folder's path below its group, each `/` a `-`. Its
`.claude-plugin/plugin.json` lists in `dependencies` the plugins it narrows (`aidd-go` lists `aidd`;
`aidd-go-cli` would list `aidd`, `aidd-go` and `aidd-cli`), which Claude Code installs and enables
with it. A folder joins `.claude-plugin/marketplace.json` once it holds a skill, agent, command or
hook: `scripts/marketplace.py` writes the local entries from the tree and keeps the others, such as
`dexpace-styleguide`, as written.

A plugin's `.antigravity-plugin/plugin.json` repeats each field of its `.claude-plugin/plugin.json`
but `dependencies`, which Antigravity does not have, and adds `$schema` and `displayName`.

Each `plugin.json`, of either kind, sets `license` to `MIT`, as an installed plugin's folder leaves
the root's [`LICENSE`](LICENSE) behind.

No `plugin.json` sets `version`, so in Claude Code each commit to `main` is a new version, which a
repository receives on `claude plugin update` or by auto-update. A `version` would freeze every
repository on it until someone bumped it.

`scripts/` holds this repository's own tooling, never a skill's, `tests/probes/` the fixtures
`scripts/probes.py` runs, and `evals/` the tasks `scripts/run_evals.py` gives an agent. `.agents/`
sets Antigravity up to work on this repository: `skills.json` registers `skills/` and
`dexpace/skills/`, which work here follows, and `environment.json` runs `setup.sh`, which installs
what the checks need, in a remote environment.

## Where a skill goes

Take the first that fits.

1. **It names one repository's files, commands, invariants or history as its subject.** It stays in
   that repository.
2. **It says how dexpace chose to work, where another team could rightly choose otherwise.** A merge
   strategy, a label policy, a number of review rounds, a style guide: `dexpace/`.
3. **It holds for one language or runtime.** Its folder in `languages/`, the runtime's when each of
   its languages would use it.
4. **It holds for one kind of project.** Its folder in `domains/`, or
   `languages/<language>/<domain>/` when it holds for one language too.
5. **It holds in any language and any kind of project.** The root.

The root comes last because a lesson always looks general to whoever just learned it. Before a rule
goes there, name two projects unlike the one it came from, such as a web service and a mobile app,
and say what each would do with it. A rule that needs its example changed to fit them is reworded
first; one that leaves either with nothing to do goes to a narrower folder.

A skill that is mostly general and partly specific is split: the general part here, the rest in the
narrower plugin or in the repository's own skill.

## The repository using a skill comes first

A skill here runs in another repository. Its own `CLAUDE.md`, `AGENTS.md` and skills override
what a skill here says, and a skill here names what it needs the repository to supply, such as its
gate command or its rule for a breaking change, under a heading **What the repository supplies**.
Each item there says what to do when the repository supplies nothing, so that a skill works in a
repository that has never heard of it.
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
`claude plugin install <plugin>@dexpace --scope project` for each plugin the file enables. An
Anthropic-hosted cloud session adds no marketplace a repository declares, so there each person adds
the marketplace and the plugins to their claude.ai account instead. A marketplace `source` may pin a
`ref` (a branch, tag or commit) where a repository wants to choose when it moves.

In Antigravity each person installs `https://github.com/dexpace/aidd` for the root, and
`https://github.com/dexpace/aidd/tree/main/<plugin folder>` for any other, with
`agy plugin install <url>`. A plugin there cannot name dependencies, so they install each plugin it
narrows too, and they run the command again to take a later commit, as `agy plugin` has no update
command. Any other agent reads only the repository's own skills until aidd can copy skills into one.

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
  Antigravity documents no such variable, so a `SKILL.md` using the first says to write the folder
  in its place.
- **No one repository.** Write `<base>` for the branch a change targets and `{owner}/{repo}` where
  `gh api` fills them in. A repository's own command is something the skill says the repository
  supplies. The lint refuses a dexpace repository named outside `dexpace/` but as
  evidence.
- **Effort fits the change.** A skill says what a small change may skip, and a reference that holds
  only for some changes says which, so that nothing loads it for the others.
- **Words a newcomer knows.** A term of art, such as *plant* or *oracle*, is defined in the
  `SKILL.md` that uses it.
- **Scripts.** Executable Python 3.14, standard library only, opening with
  `#!/usr/bin/env python3.14` and a PEP 723 block, each beside a `test_<name>.py`, run as
  `python3.14 ${CLAUDE_SKILL_DIR}/scripts/<name>.py`.

### Rule format

A reference holds rules, each in this form:

```markdown
## <the rule in one line>
`<stable-key>`

- **Rule.** What to do, stated so it can be checked.
- **Why.** The failure it prevents, citing the issue or pull request whose work showed it, or the
  document that states the fact.
- **Probe.** The command or planted defect that shows whether it holds, unless the Rule is one.
```

- **Evidence is qualified.** A Why cites `owner/repo#N`, never a bare `#N`, which would name an
  issue of whichever repository the skill runs in. A rule ported from a repository keeps its
  evidence there (`dexpace/morphic#1153`). A rule resting on what a language, library or tool does
  links the page that says so, by `https://`, and is run before it lands: the Why says what the run
  showed.
- **Citations.** A rule in the same skill is `references/<file>.md#<key>`; one in another skill is
  `<plugin>:<skill>/references/<file>.md#<key>`, and a whole skill is `<plugin>:<skill>`.
- **A plugin cites only what its users have.** Every repository enabling a plugin also enables the
  plugins it narrows, so a skill cites its own plugin and those alone: the root cites the root,
  `aidd-go` and `aidd-cli` cite themselves and the root, and `aidd-go-cli` cites itself, `aidd-go`,
  `aidd-cli` and the root. Any other skill it names bare, as `go-designing-code`, where the
  repository enables it, and a repository's own as `<repository>-<skill>`.
- **No count a command does not derive**, bar a Why's evidence, and no narrative, dates or first
  person.

## Checks

Each runs from the repository root, and CI (`.github/workflows/ci.yml`) runs them all. The evals
need Go.

```bash
python3.14 scripts/skills_lint.py
python3.14 scripts/marketplace.py --check
python3.14 -m unittest discover -s scripts
python3.14 scripts/probes.py
python3.14 scripts/run_evals.py --controls
claude plugin validate .
agy plugin validate .
```

`tests/probes/<key>/` holds fixtures for the rule whose key is `<key>`: each `<case>/` is a small
tree, and `<case>.expected` beside it the lines the rule's Probe prints on it, in any order; by
convention `pass/` holds what the Probe must leave out, `pass.expected` empty, and `fail/` each case
it must list. At least one case expects a line. `scripts/probes.py` reads the command from the
reference, the first code span of the rule's Probe, runs it in a fresh git repository holding each
tree, and fails a case on a line missing or extra or on anything written to stderr;
`python3.14 scripts/probes.py <key>` runs one rule's. A fix to a Probe that listed too much or too
little adds the case it missed to the rule's fixtures, creating them if the rule has none. A Probe
whose first code span is no whole command, or holds a placeholder such as `<base>`, takes none.

`evals/<case>/` holds a task whose first attempt a review has found wrong, and what it takes to be
right. `python3.14 scripts/run_evals.py <case>` gives it to an agent with the plugins `prompt.md`
names and to one without them, three times each, and judges the files each leaves by `check/`,
hidden from both. Each run costs plan usage or money, up to `--max-cost-usd` for the whole command,
so CI runs `--controls` alone, which calls no model: `controls/good/`, a right solution, holds every
check, and each `controls/bad/*.patch`, which breaks it in one way, fails the checks its first lines
name and no other. Every check of the case has a patch that fails it; the three the script makes of
any Go case are shown to fail by its own tests. The prompt asks as a person would, naming no skill
and no trap, and an example it gives shows the defect. A review finding that a rule should have
prevented becomes a case, or a check in one, and a change to a skill is measured before and after on
the cases it should move, with `--remind` where the model loads no skill unasked. Read what a run
wrote, which `--keep` leaves, before believing a miss, as a check can be wrong too; `--judge` then
judges it again by the corrected check, for nothing. A few runs show only a large difference.

`python3.14 scripts/marketplace.py` rewrites the marketplace's local entries, and each skill's
scripts run their tests with `python3.14 -m unittest discover -s <plugin>/skills/<skill>/scripts`.
`claude plugin validate <plugin folder>` checks one plugin, and run on the root checks the
marketplace too. It warns that no version is set and that `CLAUDE.md` at the root is no plugin
context, both meant, so CI fails on any other warning instead of passing `--strict`.
`agy plugin validate <plugin folder>` checks one plugin's Antigravity manifest and content. It warns
that no version is set, of `AGENTS.md` at the root and of `commands/`, an empty one of which Claude
Code's layout keeps, so CI fails on any other finding above a note.

## Commits

Changes follow `aidd:shipping-prs` and `aidd-dexpace:dexpace-shipping-prs`, and an edited rule
`aidd-dexpace:dexpace-curating-skills`, the skills this repository ships for the rest: Conventional
Commits, imperative, at most 72 characters, scoped to the skill or plugin a change touches
(`feat(shipping-prs): ...`, `ci: ...`), and no session artifacts in any text. A commit or PR may
carry the attribution lines an agent tool adds, as `aidd:shipping-prs` leaves to each repository.
Changes land on `main` by pull request once CI is in place.
