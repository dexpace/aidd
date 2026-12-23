---
name: jvm-designing-code
description: Use when writing or restructuring production Kotlin or Java on the JVM (a builder or value type, a member a Java caller uses, a call into an interface Java may implement, a lock, a blocking call or interrupt, a `CompletableFuture`, a read loop over a stream or `Source`, a suppressed failure, a `ServiceLoader` provider, a dependency, module or JVM target), or code holding a `Duration` or secret in a `data class`.
---

# Designing JVM code

The JVM half of `aidd:designing-code`, which comes first: its rules hold on the JVM, and this skill
adds the rules only the JVM has. The repository's own `CLAUDE.md`, `AGENTS.md` and skills come
first of all.

## What the repository supplies

Read these in its `CLAUDE.md` or `<repository>-designing-code` skill:

- Its bytecode target per module, its version catalog, and its public-API and binary-compatibility
  checks.
- Its builder and value-type convention, its lock convention, and its visibility rules, such as
  explicit API mode or one public entry point per adapter module.
- How it discovers a provider: whether an explicit install wins over `ServiceLoader`, and what zero
  or several providers do.
- Its own skill for changing the public API.
- A good example in its own code for each row below.

## Before writing

| Adding | Rule |
|---|---|
| a public model or value type | the repository's construction convention, else the styleguide's (default arguments, a builder for large configuration); a builder validates in `build()` (`references/design-rules.md#builder-rejects-unusable-settings`) |
| a member a Java caller uses | `@JvmStatic`, `@JvmOverloads`, `@JvmSynthetic internal`; `references/design-rules.md#throws-declared-for-java-callers` |
| a call into a `fun interface` or SPI a Java class may implement | `references/design-rules.md#java-null-inside-the-release-scope` |
| a lock or shared mutable state | the repository's lock convention; on a JDK before 24 a monitor (`synchronized`, `@Synchronized`, a default-mode `by lazy`) pins a blocked virtual thread's carrier (`aidd-jvm:jvm-reviewing-prs/references/jvm-angles.md#list-each-monitor-the-change-takes`) |
| a blocking call | `references/design-rules.md#interrupt-or-timeout-by-flag`, `references/design-rules.md#interrupt-flag-only-restored` |
| a method returning a `CompletableFuture` | `references/design-rules.md#cancel-reaches-the-work`; it fails through the future, throwing only for a caller's bad argument |
| a read loop over an `InputStream`, channel or `Source` | `references/design-rules.md#pump-rejects-zero-read` |
| a failure raised while another is in flight | `aidd:designing-code/references/boundaries.md#secondary-failure-keeps-the-original`, `references/design-rules.md#add-suppressed-skips-self` |
| a `Stream` over closeable resources | its release registered with `onClose` (`aidd:designing-code/references/boundaries.md#views-release-on-every-exit`) |
| a `Duration` or `*Exact` arithmetic over an outside number | `aidd:designing-code/references/boundaries.md#outside-numbers-cannot-overflow`: `Duration.ofMinutes`, `toNanos` and `multiplyExact` throw `ArithmeticException` |
| a `data class` or record holding a secret | its generated `toString` overridden (`aidd:designing-code/references/boundaries.md#secrets-leave-only-through-a-redactor`) |
| an SPI or `ServiceLoader` provider | the repository's discovery rule and public-API skill |
| a module on a newer JDK than a target the build pins elsewhere | `jvmToolchain`, the `java {}` block's source and target compatibility, and Kotlin's `jvmTarget` overridden together: a toolchain alone keeps the pinned target, emitting old bytecode that calls newer library symbols |
| a dependency | its version in the version catalog |

## Already checked

Leave to the repository's build what it enforces, such as formatting, explicit API, warnings as
errors, the public-API dump and a coverage floor, and binary compatibility to its public-API skill.

## References

- `references/design-rules.md`: builders, Java callers' checked exceptions and nulls, suppressed
  failures, read loops, interrupts and cancellation.
