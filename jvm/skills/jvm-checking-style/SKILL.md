---
name: jvm-checking-style
description: Use when checking Kotlin a change adds against the dexpace styleguide's kotlin and kotlin-jvm chapters, in a review's developer-experience or consistency angle, when editing a detekt or ktlint configuration, or when a Kotlin styleguide rule or the JVM build seems to disagree with the repository.
---

# Checking Kotlin against the styleguide

`aidd:checking-style` gives the procedure; this skill gives the `kotlin` and `kotlin-jvm` guides'
chapters by what a change adds, and what detekt leaves of a rule to review. The repository's own
`CLAUDE.md`, `AGENTS.md` and skills come first.

## What the repository supplies

- Its detekt and ktlint configuration and `<gate>`, which hold what a tool states. With detekt's
  and ktlint's Gradle plugins, a plant in one module is checked by
  `./gradlew :<module>:compileKotlin :<module>:ktlintCheck :<module>:detekt`.
- The modules whose build disables a check, the Kotlin rules its `CLAUDE.md` adds, and its
  departures, as `aidd:checking-style` asks.

## Chapters by what a change adds

Each chapter is a file of dexpace/styleguide, named from that repository's root. Read its rules'
bodies, not only their headings, by
`gh api -H 'Accept: application/vnd.github.raw' repos/dexpace/styleguide/contents/<chapter>`.

| The change adds | Chapters |
|---|---|
| any Kotlin | `kotlin/README.md`, `kotlin/01-formatting-and-tooling.md`, `kotlin/02-naming-conventions.md`, `kotlin/03-nullability.md`, `kotlin/04-variables-and-declarations.md`, `kotlin/05-functions.md`, `kotlin/07-kotlin-idioms.md`, `kotlin/08-error-handling.md`, `kotlin/14-documentation.md`, `kotlin-jvm/README.md` |
| a class, object, enum or sealed type | `kotlin/06-classes-and-data-modeling.md` |
| a public or protected declaration, builder or interface | `kotlin/10-api-design.md`, `kotlin-jvm/01-java-interop.md` |
| a lock, thread, executor, future, coroutine or `Flow` | `kotlin/09-concurrency.md`, `kotlin-jvm/02-jvm-concurrency.md` |
| a test | `kotlin/11-testing.md` |
| a package, file or module | `kotlin/12-module-organization.md` |
| a stream, body, connection, pool or `Closeable` | `kotlin/13-resource-management.md` |
| work on a path every request takes | `kotlin/15-performance.md`, `kotlin-jvm/07-jvm-performance.md` |
| a Spring or Ktor integration | `kotlin-jvm/03-jvm-frameworks.md` |
| persistence (JPA, SQL) | `kotlin-jvm/04-persistence.md` |
| JSON, or a time or date | `kotlin-jvm/05-serialization.md` |
| a log call or MDC key | `kotlin-jvm/06-logging.md` |
| a build file, dependency or JVM target | `kotlin-jvm/08-build-and-distribution.md` |

## What detekt leaves to review

- Rules its defaults keep off (`references/tool-gaps.md#detekt-rules-off-in-review`), and those
  needing types, which its `detekt` task never runs
  (`references/tool-gaps.md#detekt-typed-rules-need-detektmain`).
- A function's length, counted as rule 1.5 counts
  (`references/tool-gaps.md#function-length-sixty-in-review`).
- KDoc on a public declaration (`references/tool-gaps.md#kdoc-in-review`) and its links
  (`references/tool-gaps.md#kdoc-links-resolved-in-review`).
- A module whose build skips detekt (`references/tool-gaps.md#detekt-skipped-modules-reviewed`).

## References

- `references/tool-gaps.md`: what detekt's defaults, its untyped task, its line count, a missing
  Dokka run and a skipped module leave of a `kotlin` or `kotlin-jvm` rule to review.
