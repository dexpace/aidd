---
name: kotlin-java-interop
description: "Use when Java calls Kotlin or implements an interface Kotlin calls: a public declaration in a Kotlin library with Java users, a module mixing both languages, a `fun interface` or SPI a Java class implements, a name another language sees, an API dump, or a Java sample in a Kotlin project's docs. A codebase that is Kotlin throughout has no use for it."
---

# Kotlin that Java uses

What a Java caller or implementer meets of Kotlin code, beside
`aidd-jvm-kotlin:kotlin-designing-code`. The repository's own `CLAUDE.md`, `AGENTS.md` and skills
come first.

First settle whether any of this applies: `git ls-files '*.java'` lists Java in the repository, and
a published library has Java users unless its documentation says otherwise. With neither, stop here.

## What the repository supplies

- Whether Java callers are supported. Without a statement, a published JVM library's are, and an
  application's module's are only where Java sources call it.
- Its public-API dump and check, such as binary-compatibility-validator's `api/*.api` and
  `apiCheck`. Without one, read each changed public signature by `javap -public`.

## Before writing or approving

| The change has | Rule |
|---|---|
| a public declaration Java calls | `references/interop-rules.md#call-it-from-java`: `@JvmStatic` on a companion's function, `@JvmOverloads` for default arguments, `@JvmField` or `const` for a constant, `@JvmSynthetic` on `internal` ones |
| a checked exception escaping to Java | `references/interop-rules.md#throws-declared-for-java-callers` |
| a call into an interface Java may implement | `references/interop-rules.md#java-null-inside-the-release-scope` |
| a file, property or top-level function another language names | `references/interop-rules.md#kotlin-derived-names` |
| a suspend function Java should call | a second form returning a `CompletableFuture`, as a suspend function takes a `Continuation` from Java |
| a changed signature and an unchanged API dump | a dump that may not have been regenerated: change the signature on purpose and see the check fail |
| a Java sample in a document | `references/interop-rules.md#java-sample-in-a-java-source-set` |

## References

- `references/interop-rules.md`: Java callers, checked exceptions, null returns, derived names, Java
  samples.
