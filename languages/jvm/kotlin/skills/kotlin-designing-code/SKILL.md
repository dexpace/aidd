---
name: kotlin-designing-code
description: "Use when writing, restructuring or reviewing Kotlin: a data class, a value a Java library returns, a suspend function, a coroutine scope, launch or async, a runCatching or broad catch around suspending code, a blocking call from a coroutine, a lazy property, or a failure attached to another."
---

# Designing Kotlin code

Kotlin's own rules. `aidd:designing-code` and `aidd-jvm:jvm-designing-code`, for threads, futures,
timeouts and JVM targets, come first. Where Java calls the Kotlin, or implements an interface it
calls, `aidd-jvm-kotlin:kotlin-java-interop` adds more; a codebase that is Kotlin throughout skips
it. The repository's own `CLAUDE.md`, `AGENTS.md` and skills come first of all.

## What the repository supplies

- How it builds a value with many settings. Without a rule, default arguments and named parameters.
- Its coroutine scopes and dispatchers, such as a framework's request scope or an injected
  dispatcher. Without them, the caller's scope and `Dispatchers.IO` for blocking work.
- Whether it runs in explicit API mode. Without it, mark `internal` or `private` what no other
  module needs.

## Before writing

| Adding | Rule |
|---|---|
| a data class | `references/design-rules.md#data-class-reads-its-constructor` |
| a data class holding a secret | its `toString` overridden, a private property being printed too (`aidd:designing-code/references/boundaries.md#secrets-leave-only-through-a-redactor`) |
| a data class holding a collection from a caller | a copy, `items.toList()`, as a `List` may be a caller's mutable one |
| a value a Java library returns | `references/design-rules.md#platform-type-gets-a-declared-type` |
| a `catch` or `runCatching` around suspending code | `references/coroutines.md#cancellation-is-rethrown` |
| a blocking call in a suspend function | `references/coroutines.md#blocking-call-is-interruptible` |
| a `launch`, an `async` or a scope | `references/coroutines.md#scope-is-cancelled-by-its-owner` |
| a `lazy` property | `LazyThreadSafetyMode.NONE` where one thread reads it; the default takes a monitor (`aidd-jvm:jvm-reviewing-prs/references/jvm-angles.md#list-each-monitor-the-change-takes`) |
| a failure attached to another | `references/design-rules.md#add-suppressed-skips-self` |
| a `when` over the repository's own enum or sealed type | every case and no `else`, so that a new one fails to compile |

In a review, hold each line the change adds to the rows it meets.

## References

- `references/design-rules.md`: data classes, platform types, suppressed failures.
- `references/coroutines.md`: cancellation, blocking calls and scopes. Code with no coroutine skips
  it.
