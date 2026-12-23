---
name: kotlin-checking-style
description: Use when checking the style of Kotlin a change adds, in a review's developer-experience or consistency angle, when editing a detekt or ktlint configuration, when replacing a linter or its suppressions, or when detekt passes code that looks wrong.
---

# Checking Kotlin style

`aidd:checking-style` gives the procedure and says which style governs; this skill says what
Kotlin's tools leave to review. The repository's own `CLAUDE.md`, `AGENTS.md` and skills come first.

## What the repository supplies

- Its detekt and ktlint configuration. Without one, detekt's defaults and the compiler's warnings.
- Its style guide. Without one, the Kotlin coding conventions
  (https://kotlinlang.org/docs/coding-conventions.html) for what the code beside the change does not
  settle. For dexpace's own, `dexpace-checking-style` lists its Kotlin chapters.
- The modules whose build disables a check. Without a list, those whose build file does.

## Plant a breach

With the Gradle plugins of detekt and ktlint, a plant in one module is checked by
`./gradlew :<module>:compileKotlin :<module>:ktlintCheck :<module>:detekt`; under Maven, by
`mvn verify -pl <module> -am`.

## What the tools leave to review

- A rule detekt's configuration leaves off, which its defaults do for many:
  `grep -n -A1 '<Rule>:' <detekt config>` prints `active: true` for one it holds.
- Rules needing types, which the `detekt` task never runs
  (`references/tool-gaps.md#detekt-typed-rules-need-detektmain`).
- KDoc links, where no Dokka run resolves them
  (`references/tool-gaps.md#kdoc-links-resolved-in-review`).
- A module whose build skips detekt (`references/tool-gaps.md#detekt-skipped-modules-reviewed`).
- Whether a name says what the value is, and whether KDoc is true.

## References

- `references/tool-gaps.md`: typed rules, KDoc links, skipped modules, and detekt's suppressions.
