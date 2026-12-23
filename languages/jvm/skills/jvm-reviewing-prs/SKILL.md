---
name: jvm-reviewing-prs
description: "Use when reviewing a pull request, branch or commit range that changes Java, Kotlin or a JVM build, beside aidd:reviewing-prs: a lock or monitor, a blocking call or interrupt, a future or async adapter, a timeout, a JVM target, a public API, a ServiceLoader registration, or a Gradle or Maven build file."
---

# Reviewing JVM changes

What the angles of `aidd:reviewing-prs`, which comes first, run on Java and Kotlin alike. The
language's own rules are in `java-designing-code` or `kotlin-designing-code`, where the repository
enables one: hold the change to them under Correctness and Design. The repository's own `CLAUDE.md`,
`AGENTS.md` and skills come first of all.

## What the repository supplies

- Which modules run on virtual threads. Without a list, those whose build or framework configuration
  turns them on.
- Its public-API check, such as `apiCheck`, Revapi or japicmp. Without one, read the diff's removed
  and changed public declarations, where other repositories use the module.
- The modules its linters skip. Without a list, those whose build file disables one.

## Angle → on the JVM

| Angle | On the JVM |
|---|---|
| Concurrency | each monitor (`references/jvm-angles.md#list-each-monitor-the-change-takes`); each blocking call interrupted (`references/jvm-angles.md#interrupt-each-blocking-call`); each returned future cancelled (`aidd-jvm:jvm-designing-code/references/design-rules.md#cancel-reaches-the-work`); each task's executor (`aidd-jvm:jvm-designing-code/references/design-rules.md#blocking-work-names-its-executor`); MDC and `ThreadLocal` values followed across each executor hop |
| Contract, for a module others depend on | the API check's diff, each removed line read by class, name and descriptor; an abstract member a published interface gains, which an implementer compiled before meets as `AbstractMethodError`; targets (`references/jvm-angles.md#class-files-at-the-modules-target`) |
| Contract, services | each `META-INF/services` file or `provides` clause naming a class `ServiceLoader` can construct, and kept by any shrink rules the module publishes |
| Robustness | each `AutoCloseable` the change opens closed on every path, one handed to the caller excepted; each timeout (`aidd-jvm:jvm-designing-code/references/design-rules.md#short-timeout-rounds-up`) |
| Testing | each new test found in the run's report (`aidd-jvm:jvm-verifying-changes/references/tests-that-bite.md#new-test-appears-in-the-report`) |

Run one module's tests as a probe by the command `aidd-jvm:jvm-verifying-changes` gives for its
build tool, never the whole build CI runs.

## References

- `references/jvm-angles.md`: monitors, interrupts, class files and targets.
