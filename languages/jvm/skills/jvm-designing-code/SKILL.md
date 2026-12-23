---
name: jvm-designing-code
description: "Use when writing or restructuring production Java or Kotlin on the JVM: a lock, a blocking call or interrupt, a timeout, a `CompletableFuture` or executor, a hand-written read loop over a stream or channel, a `ServiceLoader` provider, a dependency, a module or a JVM target."
---

# Designing JVM code

What Java and Kotlin share. `aidd:designing-code` comes first and its rules hold here; the
`java-designing-code` and `kotlin-designing-code` skills hold each language's own, where the
repository enables one. The repository's own `CLAUDE.md`, `AGENTS.md` and skills come first of all.

## What the repository supplies

- The oldest JDK each module runs on. Without it stated, the release or target its build file sets.
- Where blocking work runs. Without a rule, the framework's executor, else one the code creates and
  closes.
- Its lock convention. Without one, whatever the class beside the change uses, bar the row below on
  virtual threads.
- What it does with zero or several providers of a service. Without a rule, fail naming them.

## Before writing

| Adding | Rule |
|---|---|
| a lock or shared mutable state | hold no blocking call or callback under it; in code virtual threads run on JDK 21 to 23, a `ReentrantLock` in place of a monitor (`aidd-jvm:jvm-reviewing-prs/references/jvm-angles.md#list-each-monitor-the-change-takes`) |
| a blocking call | `references/design-rules.md#interrupt-or-timeout-by-flag`, `references/design-rules.md#interrupt-flag-only-restored` |
| a timeout, or a `Duration` converted to a number | `references/design-rules.md#short-timeout-rounds-up` |
| work handed to another thread | `references/design-rules.md#blocking-work-names-its-executor` |
| a method returning a `CompletableFuture` | `references/design-rules.md#cancel-reaches-the-work`; it fails through the future, throwing only for a caller's bad argument |
| a read loop over an `InputStream`, a channel or another source, or a call copying one | `references/design-rules.md#pump-rejects-zero-read`, `references/design-rules.md#library-copy-trusts-its-stream` |
| a failure raised while another is in flight | `aidd:designing-code/references/boundaries.md#secondary-failure-keeps-the-original` |
| a `Stream` over closeable resources | its release registered with `onClose` (`aidd:designing-code/references/boundaries.md#views-release-on-every-exit`) |
| `Duration` or `*Exact` arithmetic on a number from outside | `aidd:designing-code/references/boundaries.md#outside-numbers-cannot-overflow`: `Duration.ofMinutes`, `toNanos` and `multiplyExact` throw `ArithmeticException` |
| a module, or a newer JDK to build one | `aidd-jvm:jvm-reviewing-prs/references/jvm-angles.md#class-files-at-the-modules-target` |
| a dependency | its version where the build keeps them, such as a version catalog or `dependencyManagement` |

A row that does not match the change is skipped, with its rule left unread.

## References

- `references/design-rules.md`: read loops, interrupts, timeouts, executors, cancellation.
