---
name: java-designing-code
description: "Use when writing, restructuring or reviewing Java: a record or value class, an `equals` or `hashCode`, a map key, a collection taken from or handed to a caller, a stream collected to a map, a `switch` over an enum or sealed type, an `Optional`, a try-with-resources, text changed to another case or to bytes, or a date or time."
---

# Designing Java code

Java's own rules. `aidd:designing-code` and `aidd-jvm:jvm-designing-code`, for threads, futures,
timeouts and JVM targets, come first. The repository's own `CLAUDE.md`, `AGENTS.md` and skills come
first of all.

## What the repository supplies

- The Java release it compiles for. Without it stated, the build file's; offer no syntax newer than
  that: records need 16, sealed types 17, and patterns in `switch` 21.
- How it writes value types, such as records, Lombok, AutoValue or Immutables. Without a rule, what
  the package beside the change uses, else a record.
- How it marks nullness. Without annotations, say in the Javadoc which parameters and results may be
  null.

## Before writing

| Adding | Rule |
|---|---|
| a record or class holding a collection or an array | `references/design-rules.md#record-copies-what-it-is-given` |
| a collection returned to a caller | `references/design-rules.md#know-a-view-from-a-copy` |
| a comparison of boxed numbers, `BigDecimal`s or arrays | `references/design-rules.md#equality-means-the-value` |
| a key in a map, or a member of a set | `references/design-rules.md#hash-key-never-changes` |
| a stream collected to a map | `references/design-rules.md#to-map-names-its-duplicates` |
| a `switch` over an enum or a sealed type | `references/design-rules.md#switch-exhaustive-without-default` |
| an `Optional` | `references/design-rules.md#optional-only-returned` |
| a resource, or one wrapping another | `references/design-rules.md#resources-declared-one-each` |
| text changed to another case, formatted, or turned into bytes | `references/design-rules.md#locale-and-charset-named` |
| a date or time | `references/design-rules.md#moment-is-an-instant` |
| a record or class holding a secret | its `toString` overridden, as a record prints every component (`aidd:designing-code/references/boundaries.md#secrets-leave-only-through-a-redactor`) |

In a review, hold each line the change adds to the rows it meets.

## References

- `references/design-rules.md`: records, collections, equality, hash keys, `toMap`, `switch`,
  `Optional`, resources, locales and charsets, dates and times.
