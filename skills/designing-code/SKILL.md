---
name: designing-code
description: Use when writing or restructuring production code (a new type, method, module, helper, interface, option or parameter; a walk, index, cache or lookup; a value with a format or a state meaning none; a limit, or a map, buffer or loop remote input sizes; code mapping outside values, closing a resource, handling a failure or holding a secret), naming something, or before adding a script, CI step or custom check.
---

# Designing code

Correct comes first. Among correct options, code scales with its input, takes the next format,
target or caller without a rewrite, and stays simple. Lean functional: data in plain values,
behaviour in functions of explicit inputs returning results and diagnostics, a method only where a
type guards its state. The repository's own `CLAUDE.md`, `AGENTS.md` and skills come first; where
enabled, the language's own skill, such as `go-designing-code` or `java-designing-code`, adds rules,
as do `language-tooling-designing-code` for parsers and other format tools and
`http-clients-designing-code` for code sending HTTP requests.

## What the repository supplies

Read these in its `CLAUDE.md` or `<repository>-designing-code` skill:

- Its invariants and style section, which outrank this skill. Without them, follow what the
  code beside it does.
- Its own specification and glossary, for `references/design-rules.md#term-an-engineer-would-use`.
  Without them, that rule's other sources.
- Its caps on methods per type and function length, and the layering checks holding them. Without a
  cap, split a type when its methods stop reading the same state.

## Before writing

Before changing a layer an open decision or redesign may retire, read that issue
(`aidd:shipping-prs/references/commits-and-prs.md#follow-recorded-decisions`).

| Adding | Rule |
|---|---|
| any function | ask what would make it wrong, and refuse that at entry |
| work on a path every input takes | `aidd:reviewing-prs/references/performance.md#price-common-path` |
| a transform, check, step or helper | `references/design-rules.md#functional-core` |
| a name or a term | `references/design-rules.md#name-what-it-holds`, `references/design-rules.md#term-an-engineer-would-use`, `references/design-rules.md#one-sense-per-word` |
| a walk, index, lookup or cache over an input | `references/design-rules.md#read-once-per-run`, `references/deciding-once.md#remembered-reading-keys-what-it-reads` |
| a value with a format, or a state meaning none | `references/design-rules.md#type-the-form` |
| code in a layer several formats, targets or modules share | `references/design-rules.md#second-user`, `references/deciding-once.md#one-rule-one-implementation` |
| a wrapper, interface, option, parameter or branch | `references/design-rules.md#no-forwarding-layer`, `references/design-rules.md#no-declaration-without-a-production-caller` |
| a function another package calls back | `references/design-rules.md#function-crosses-for-a-reason` |
| a limit, or a map, buffer or loop remote input sizes | `references/design-rules.md#bound-the-product`, `references/design-rules.md#bound-maps-keyed-by-remote-input`, `references/design-rules.md#bound-what-callers-and-servers-size` |
| a shape a consumer will use | write the job it does and the fact about real input it rests on, and check that fact on real input before choosing |
| a rule or fact another module, phase or library already decides | `references/deciding-once.md#decide-once` |
| a helper or algorithm another site may hold | `references/design-rules.md#share-only-what-means-the-same`, `references/design-rules.md#fallback-suits-the-decision`, `references/design-rules.md#domain-free-code-lives-apart` |
| an adapter over a third-party client | `references/deciding-once.md#native-defaults-pinned`, `references/boundaries.md#failures-surface-as-the-declared-type` |
| a cleanup that can fail during a failure | raise the first, the second attached (`references/boundaries.md#secondary-failure-keeps-the-original`) |
| an outside value, I/O, a closeable, a credential or a secret | `references/boundaries.md` |
| a script, command, CI step or check | `references/design-rules.md#maintained-mechanism-first` |

## Already checked

Leave to the repository's checks what they hold, such as its caps, layering and formatting, and cost
claims to its measurements; proof to `aidd:verifying-changes`, and style to `aidd:checking-style`.

## References

- `references/design-rules.md`: functions, types, walks, forms, names, layers, seams, limits, reuse.
- `references/deciding-once.md`: facts, rules, cache keys, merged log keys, model checks, client
  defaults.
- `references/boundaries.md`: outside values, failures, closing, secrets.
