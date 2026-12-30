# aidd

Agent skills for designing, verifying, reviewing and shipping code, in any language and any kind of
project. aidd (AI-driven development) is published by dexpace as the `dexpace` Claude Code plugin
marketplace, and as Antigravity plugins: enable the plugins that fit your work, and your
repository's own rules win wherever they say otherwise.

## Plugins

| Plugin | Folder | For |
|---|---|---|
| `aidd` | the root | any language and any kind of project |
| `aidd-go` | `languages/go/` | Go |
| `aidd-jvm` | `languages/jvm/` | what Java and Kotlin share: threads, futures, class files, Gradle and Maven |
| `aidd-jvm-java` | `languages/jvm/java/` | Java |
| `aidd-jvm-kotlin` | `languages/jvm/kotlin/` | Kotlin on the JVM, and Kotlin called from Java |
| `aidd-jvm-http-clients` | `languages/jvm/http-clients/` | wrapping an HTTP client on the JVM, as an SDK does |
| `aidd-language-tooling` | `domains/language-tooling/` | building compilers, parsers, code generators, schema tools or linters, in any language |
| `aidd-http-clients` | `domains/http-clients/` | code that sends HTTP requests, in any language |
| `aidd-dexpace` | `dexpace/` | dexpace's own way of working: review in rounds, squash-merged stacks, its styleguide and rule format |
| `dexpace-styleguide` | [dexpace/styleguide](https://github.com/dexpace/styleguide) | the per-language styleguides |

A plugin for one language or kind of project depends on the plugins it narrows, so `aidd-go`
brings `aidd` with it. The marketplace lists a plugin once it holds something:
`.claude-plugin/marketplace.json` is the current list, and `claude plugin details <plugin>@dexpace`
lists a plugin's skills and what each costs a session. A narrower plugin's skills are the halves of
the root's that hold there alone, under its folder's name, such as `go-verifying-changes` beside
`verifying-changes`.

Most people want the plugin for their language, which installs what it rests on: `aidd-jvm-java`
brings `aidd-jvm` and `aidd`. `aidd-dexpace` is how one team works: enable it if you want its
exhaustive reviews, and leave it off otherwise.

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

and add the plugins for its language and kind of project beside `aidd`. A repository whose
`.gitignore` reads `.claude/*` also needs `!.claude/settings.json`.

The file turns the plugins on and installs none of them. In each clone, each person trusts the
folder once, then runs this for each plugin the file enables:

```bash
claude plugin install aidd@dexpace --scope project
```

An Anthropic-hosted cloud session adds no marketplace a repository declares. To use the plugins
there, each person adds this marketplace and the plugins to their claude.ai account, at
https://claude.ai/customize/plugins, and starts a new session.

In Antigravity:

```bash
agy plugin install https://github.com/dexpace/aidd
agy plugin install https://github.com/dexpace/aidd/tree/main/languages/go
```

Antigravity installs no dependencies, so install each plugin a narrower one rests on too, by its
folder in the table above: `aidd-jvm-java` needs `languages/jvm` and the root beside
`languages/jvm/java`. Run the same command again to update.

## Using a skill

A skill loads when its description matches the work, or by name: `/aidd:shipping-prs`. The root
skills need no setup: each lists what a repository can supply, such as its gate command, and what it
does without it. To set one, say it in your repository's `CLAUDE.md`, or in its `AGENTS.md` for
Antigravity, which does not read `CLAUDE.md`.

## Contributing

[`CLAUDE.md`](CLAUDE.md) holds the layout, where a skill goes, the rule format and the checks CI
runs.

## License

[MIT](LICENSE).
