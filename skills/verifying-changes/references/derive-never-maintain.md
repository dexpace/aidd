# Derive, never maintain

A hand-kept copy of a count, list or fact drifts silently; derive it from its source and hold the
two together both ways.

## Keep hand-maintained counts and issue states out of prose
`no-maintained-counts-or-state-in-prose`

- **Rule.** A comment or doc states no count of fields, cases, packages, modules or rules, and no
  issue's open or closed state, unless a command beside it derives the number or a revision pins
  it. Name members or mechanisms instead, putting no count beside the list it counts. For a
  code-defined set, state what decides membership, not a copy.
- **Why.** Each such count went stale silently ("thirteen" internal packages when there were
  fourteen, "one of the two" policies after a third merged), and no test reads prose
  (dexpace/morphic#301, dexpace/morphic#119).
- **Probe.** `git diff origin/<base>...HEAD | grep -niE '^\+(.*[^[:alnum:]_])?(one|two|three|four|five|six|seven|eight|nine|ten|eleven|twelve|thirteen|fourteen|fifteen|sixteen|seventeen|eighteen|nineteen|twenty|thirty|forty|fifty|hundred|[0-9]+)([^[:alnum:]_]|$)'`
  over comments and docs; derive or delete each hit. With `(^|[^[:alnum:]_])` for the `^\+` prefix,
  run it over `git log --format=%B origin/<base>..HEAD` for what a default squash pastes: fix false
  counts in the squash body at merge (dexpace/morphic#1162).

## Derive a list that mirrors code, or hold it to the code both ways
`derive-lists-from-their-source`

- **Rule.** A hand-written list of fields, steps, packages, kinds or keys mirroring a type graph, a
  writer or the tree is derived from it (reflection, the writer's own result; for pins, `references/tests-that-bite.md#pin-hashes-what-is-derived`) or held to it by a
  test failing both ways. A completeness test reads declarations, a test claiming "the only X"
  enumerates every X, and a parse discovering targets cross-checks an independent count.
- **Why.** A hand-written reference-field list drifted behind the model it mirrored, and a
  predicate restated a writer's construct list without parameters, leaving new members unchecked (dexpace/morphic#119, dexpace/morphic#382). An enum's parser
  restates each constant in a `when` (dexpace/java-sdk#358).
- **Probe.** Add a member to the source without touching the list and confirm a test reddens; remove
  one from the list and confirm the same.

## Derive inventories in docs from the tree
`derive-inventories-from-the-tree`

- **Rule.** Prose listing packages, modules, docs, import edges, allowlists, oracle stages or
  implemented features is derived from the tree, the build's module list, an architecture test's
  rules or the checker's body, marks planned items as planned, and is fixed in the same change that
  moves what it lists, in every document that states it.
- **Why.** Layout prose omitted real packages and listed unbuilt passes as present, the layout
  tables in three documents drifted apart, and a pre-flight list omitted the coverage gate
  (dexpace/morphic#301, dexpace/morphic#837, dexpace/morphic#227).
- **Probe.** Diff each list against `git ls-files '<source glob>' | xargs -n1 dirname | sort -u`,
  `git ls-files 'docs/*.md'`, the build's module list and the rules the checker holds.

## Make two implementations that must agree share one source
`parallel-implementations-agree`

- **Rule.** When a parser, derivation
  (`references/derive-never-maintain.md#keys-canonical-single-derivation`), seed list or validity
  rule exists twice, compute it once in a shared helper; a second reading in production takes
  `aidd:designing-code/references/deciding-once.md#decide-once`, and a checking reading takes
  `references/derive-never-maintain.md#table-only-for-a-checking-reading`. When the writer starts
  refusing an input, the checker refuses it in the same change. A guard sharing a deliverer's
  predicate stays (`aidd:reviewing-prs/references/testing.md#guard-no-input-observes`).
- **Why.** A lone `/` read as a token by one walk and as the root by another, and a verifier
  accepted strings the encoder refuses (dexpace/morphic#362, dexpace/morphic#508). A verifier and a
  pass each kept a copy of the reference visitor, in step by hand (dexpace/morphic#1133).
- **Probe.** Run both over empty, lone-separator, missing-leading-separator and length-bound inputs
  and diff; feed the writer's refused inputs to the checker.

## Keep a shared test table only for a reading meant to check another
`table-only-for-a-checking-reading`

- **Rule.** A shared edge-case table is the remedy only for a reading meant to check another (a
  verifier and its writer, an oracle and the code it judges). State that role in a comment at the
  second reading. Any other second reading in production takes
  `aidd:designing-code/references/deciding-once.md#decide-once`.
- **Why.** Holding production copies to tests let them drift: one change deleted a cycle pre-scan,
  another three schema predictions, and one predicate drifted thrice (dexpace/morphic#1016,
  dexpace/morphic#2132, dexpace/morphic#138, dexpace/morphic#1053, dexpace/morphic#2009,
  dexpace/morphic#2280).
- **Probe.** Check each second reading's comment names a checking role; remove any other copy.

## Point at the one definition instead of restating it
`single-source-no-restatement`

- **Rule.** A fact with one definition (a version in the build's version file, a requirement in a
  normative document, a coverage result, a rationale beside its mechanism) is linked, generated or
  referenced, never copied. The same sentence twice in one comment is also a defect.
- **Why.** A README's language version and badge disagreed with the file they copied, a hard-coded
  100% badge could never go red, and duplicated rationales diverged between files
  (dexpace/morphic#760, dexpace/morphic#324); example builds restated the group and version a
  properties file sets (dexpace/java-sdk#437).
- **Probe.** For each version, metric or rationale the diff adds, `git grep` the same fact elsewhere
  and replace the copy with a pointer.

## Derive lookup keys and IDs canonically, through the same function the definition used
`keys-canonical-single-derivation`

- **Rule.** A key or ID that must match a definition is computed through the one function that
  minted it, from the identifier the target actually stores, after normalising every equivalent
  spelling (escapes, percent-encoding); grouping must use every identity an item can carry.
- **Why.** Raw pointer spellings, a shortcut ID for empty names, or IDs re-derived from a composed
  pointer produced keys matching no interned node, leaving dangling references
  (dexpace/morphic#22).
- **Probe.** Feed equivalent spellings (an escaped and an unescaped character, a percent-encoded
  one, an empty component, a referenced and an inline definition) and assert they resolve to the
  same ID; run the repository's dangling-reference check over each; grep for a second derivation of
  the same ID kind.
