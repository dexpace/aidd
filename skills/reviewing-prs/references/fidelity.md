# Fidelity

The angle for a change to code that reads a format, such as a parser, compiler, decoder or
deserializer: whether reading loses nothing. Each construct the change touches lands in the output
typed, or kept verbatim with the reason it has no typed home, at every position and in every
spelling the format allows, and each report is true for the input that drew it. It loads the
repository's own skill for the format. A change reading no format settles the angle in one line.

1. Diff each construct the change accepts (a keyword, a field, an element, an option) against the
   same input without it, with the constructs declared beside it, and read both the output and
   every report.
2. Place the construct at every position, and spell it every way the format allows: inline and by
   reference, through each indirection, at the root and nested. Measure a dialect's reading on real
   inputs of that dialect, not on ones written for the change.
3. Hold each construct kept verbatim to its reason and the typed home it lacks, each inference to a
   mark saying it was inferred and a policy that disables it, and presence apart from null, as the
   repository's invariants state them.
4. Read each report's location against the site that fired, each defect as reported once, and a
   construct kept whole as drawing the reports its translated twin does.
5. For a reader moved off a library, account for every report `main` gave
   (`references/fidelity.md#moved-reader-parity`); for a predicate choosing a new path, run its near
   miss (`references/fidelity.md#near-miss`); for re-attributed records, read the report given in
   their place (`references/fidelity.md#reattributed-failure-form`).

The matrix is each construct the change touches, by position and spelling, with what lands in the
output and what is reported.

## A PR that moves readers off a library inherits what the library skipped
`moved-reader-parity`

- **Rule.** Where `git diff "$b"...HEAD` replaces a library's reads with the repository's own
  reader, probe each moved reader with inputs the old reader never reached (references inside
  other documents, definitions behind chains, aliases, escapes), and account for every report
  `main` gave that the head drops.
- **Why.** Readers moved off a parser library followed references written inside another
  document, which the library never resolved, and lent facts from them; and they read a definition
  written as a string by its shape, reporting a reference to it unresolved while the output held
  its type. Every corpus missed both (dexpace/morphic#1016).
- **Probe.** The report lists each input class the old reader never reached, its output on both
  trees, and each report `main` gave beside the head's.

## Probe the near miss and the equivalence
`near-miss`

- **Rule.** For each predicate that decides whether a new path applies, run the issue's example plus
  a near miss from each class of construct it tells apart: for a JSON Schema, one per vocabulary
  (an identifier such as `$id`, an applicator, an assertion, an annotation) beside an extension
  keyword, naming the class each probes. For "A reads as B", run both spellings and diff them
  with identifiers and locations projected away, with `main` and a planted defect as controls.
- **Why.** An all-or-nothing guard falls back to the reported defect on the near miss while the
  surrounding code handles the construct partly, as a cycle guard skipped for any source that merely
  wrote `$id` did (dexpace/morphic#763), and a predicate probed with annotations and
  assertions alone missed that an `$id` beside a `$ref` moves its base (dexpace/morphic#1507).

## Check the failure form of every record a change re-attributes
`reattributed-failure-form`

- **Rule.** When a change re-attributes records (whose source a location names), also check the
  report given in place of each record when it fails. Give a table's fallback a value distinct from
  0 and from every real index.
- **Why.** A combined entry was credited to its keywords while the error reported in its place kept
  the old attribution, and with a fallback of 0, two planted mutants survived
  (dexpace/morphic#552).
- **Probe.** Make each re-attributed record fail, and read the location its report names.
