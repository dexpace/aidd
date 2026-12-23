# aidd

AI-driven development at dexpace: the agent skills and plugins dexpace repositories share, in one
place. aidd is the `dexpace` Claude Code plugin marketplace and ships Antigravity plugin manifests
alongside it.

## Plugins

| Plugin | Folder | For |
|---|---|---|
| `aidd` | the root | any language and any kind of project |
| `aidd-go` | `go/` | Go |
| `aidd-jvm` | `jvm/` | Java and Kotlin on the JVM |
| `dexpace-styleguide` | [dexpace/styleguide](https://github.com/dexpace/styleguide) | the per-language styleguides |

A plugin for one language or kind of project depends on the plugins it narrows, so `aidd-go`
brings `aidd` with it. The marketplace lists a plugin once it holds something:
`.claude-plugin/marketplace.json` is the current list, and `claude plugin details <plugin>@dexpace`
lists a plugin's skills and what each costs a session. A platform plugin's skills are the
`<platform>-` halves of the root's, such as `go-verifying-changes` beside `verifying-changes`.

## Install

For yourself, in Claude Code:

```
/plugin marketplace add dexpace/aidd
/plugin install aidd@dexpace
```

For everyone working in a repository, commit its `.claude/settings.json`:

```json
{
  "extraKnownMarketplaces": {
    "dexpace": { "source": { "source": "github", "repo": "dexpace/aidd" } }
  },
  "enabledPlugins": {
    "aidd@dexpace": true
  }
}
```

and add the plugins for its language beside `aidd`. A repository whose `.gitignore` reads
`.claude/*` also needs `!.claude/settings.json`.

In Antigravity:

```bash
agy plugin install https://github.com/dexpace/aidd
# Add platform plugins as needed:
agy plugin install https://github.com/dexpace/aidd/tree/main/go
```

## Using a skill

A skill loads when its description matches the work, or by name: `/aidd:shipping-prs`. Each one
says what it needs the repository to supply, such as its gate command, and the repository's own
`CLAUDE.md` and skills win wherever they say otherwise.

## Contributing

[`CLAUDE.md`](CLAUDE.md) holds the layout, where a skill goes, the rule format and the checks CI
runs.
