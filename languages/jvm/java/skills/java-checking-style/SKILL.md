---
name: java-checking-style
description: Use when checking the style of Java a change adds, in a review's developer-experience or consistency angle, when editing a Checkstyle, Spotless, Error Prone, SpotBugs, PMD or javac lint configuration, or when a Java linter passes code that looks wrong.
---

# Checking Java style

`aidd:checking-style` gives the procedure and says which style governs; this skill says what Java's
tools leave to review. The repository's own `CLAUDE.md`, `AGENTS.md` and skills come first.

## What the repository supplies

- Its formatter, such as google-java-format through Spotless. Without one, match the file, and never
  reformat a line the change leaves alone.
- Its linters and their configuration. Without one, javac's own lint
  (`references/tools.md#javac-lint-is-off-by-default`).
- Its style guide. Without one, the Google Java Style Guide for what the code beside the change does
  not settle, bar its two-space indent where the file uses four.

## What the tools leave to review

| Tool | Leaves |
|---|---|
| javac | everything but a note, unless its lint is on (`references/tools.md#javac-lint-is-off-by-default`) |
| Checkstyle | a warning, which its Maven goal passes (`references/tools.md#checkstyle-check-passes-warnings`) |
| any linter | generated sources, test sources and modules its configuration leaves out |
| all of them | whether a name says what the value is, whether Javadoc is true, and which exception a caller can act on |

Before leaving a rule to a tool, plant a breach
(`aidd:checking-style/references/enforcement.md#tool-holds-what-a-plant-fails`):
`./gradlew :<module>:check` or `mvn verify -pl <module> -am` fails on it. A `@SuppressWarnings` the
change adds covers the narrowest declaration that needs it and says why beside it.

## References

- `references/tools.md`: javac's lint, and Checkstyle's severities.
