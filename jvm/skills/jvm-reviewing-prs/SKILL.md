---
name: jvm-reviewing-prs
description: "Use when reviewing a pull request, branch or commit range that changes Kotlin, Java or a Gradle build on the JVM, beside aidd:reviewing-prs: a lock, monitor or lazy, a blocking call or interrupt, a future or async adapter, a public declaration a Java caller uses, an API dump, a JVM target, a ServiceLoader registration or shrink rule, a name Kotlin derives, or a replaced linter."
---

# Reviewing JVM changes

The JVM half of `aidd:reviewing-prs`, which comes first: its angles and rounds hold on the JVM, and
this skill gives what each angle runs on Kotlin, Java and Gradle. The repository's own `CLAUDE.md`,
`AGENTS.md` and skills come first of all.

## What the repository supplies

Read these in its `CLAUDE.md` or `<repository>-reviewing-prs` skill:

- Its bytecode target per module, and the modules that run on virtual threads.
- Its lock convention, such as a `ReentrantLock` taken by `withLock` in place of any monitor.
- Its public-API dump and check, such as binary-compatibility-validator's `api/*.api` and
  `apiCheck`, and its own skill for changing the public API.
- Its transports and async adapters, each a path Correctness and Concurrency drive.
- Its consumer shrink rules and the check running them under R8, where it publishes some.
- The modules its linters skip.

## Angle → on the JVM

| Angle | On the JVM |
|---|---|
| Concurrency | each monitor (`references/jvm-angles.md#list-each-monitor-the-change-takes`); each blocking call interrupted (`references/jvm-angles.md#interrupt-each-blocking-call`); each future cancelled (`references/jvm-angles.md#cancel-each-future-both-ways`); MDC and `ThreadLocal` values followed across each executor hop |
| Contract | each module's API dump diffed, each removed line read by class, name and descriptor by the repository's public-API skill; an abstract member a published interface gains, which an implementer compiled before meets as `AbstractMethodError`; Java callers (`references/jvm-angles.md#call-it-from-java`); targets (`references/jvm-angles.md#class-files-at-the-modules-target`) |
| Contract, services | each `META-INF/services` file naming a public class with a public no-argument constructor, and each class reached by reflection or `ServiceLoader` kept by the module's consumer shrink rules |
| Robustness | each `Closeable` the change opens closed by `use` on every path, a body handed to the caller excepted |
| Design | the names Kotlin derives (`references/jvm-angles.md#kotlin-derived-names`) |
| Testing | a replaced detekt check (`references/jvm-angles.md#detekt-suppression-spellings`); a module detekt skips, read by hand (`aidd-jvm:jvm-checking-style/references/tool-gaps.md#detekt-skipped-modules-reviewed`) |

## Habits

- Run one module's tests as a probe with `./gradlew :<module>:test --tests '<class>.<method>'`,
  never the whole build CI runs.
- Read an unchanged API dump beside a changed signature as a regeneration that may not have run:
  change the signature on purpose and see the check go red.

## References

- `references/jvm-angles.md`: monitors, interrupts, cancellation, Java callers, class-file targets,
  the names Kotlin derives, detekt's suppressions.
