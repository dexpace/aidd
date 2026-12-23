# Design

The angle that attacks the change's mechanism and pushes for a better one where one exists. It loads
`aidd:designing-code`, whose criteria it applies, weighed only among correct options:

- **Scales** with the input: each walk reads once per run
  (`aidd:designing-code/references/design-rules.md#read-once-per-run`), and each limit bounds what
  the work grows with (`aidd:designing-code/references/design-rules.md#bound-the-product`).
- **Extends** to the next format, target, backend or adapter without a rewrite. Future-proof means
  fitting the work the repository's documents and tracking issues plan, never a seam with no user
  (`aidd:designing-code/references/design-rules.md#second-user`).
- **Simplest**: functions of explicit inputs
  (`aidd:designing-code/references/design-rules.md#functional-core`), no layer that only forwards
  (`aidd:designing-code/references/design-rules.md#no-forwarding-layer`), and each fix at the owner
  of the invariant it restores
  (`aidd:verifying-changes/references/sweep-every-site.md#fix-at-the-invariants-owner`).
- **Maintainable**: a maintained tool's or library's feature before a hand-rolled mechanism, where
  the module's dependencies admit one
  (`aidd:designing-code/references/design-rules.md#maintained-mechanism-first`).
- **Not a rejected simplification**: the repository's record of prior art lists those that failed
  elsewhere.
- **No decision settled as a side effect**: an open decision or redesign is taken in its issue, not
  by a change reaching the code it covers
  (`aidd:shipping-prs/references/commits-and-prs.md#follow-recorded-decisions`).

1. Name what the change must deliver, and weigh it against its alternatives
   (`references/design.md#weigh-against-alternatives`).
2. Hold each new type, function, package and module to the rules of `aidd:designing-code` it meets.
3. Where the change touches two parallel layers, such as the synchronous and asynchronous forms or
   two backends, read whether the mechanism is written once or twice, and why.
4. A mechanism that sends or reads a wire format takes
   `references/design.md#wire-rule-through-every-library` and
   `references/design.md#wire-rule-read-back`; one other tools derive names from,
   `references/design.md#toolchain-derived-names`; one resting on a filesystem,
   `references/design.md#filesystem-rule-against-each-volume`; and a design document,
   `references/design-documents.md`.

A finding attaches the better design's prototype and what it measured. One replacing the mechanism
does not end the review, as the other angles' findings on the current code say what the replacement
must also get right. The matrix is each alternative with what it keeps, its cost and the run
measuring it.

## Weigh a change's design against the alternatives it gave up
`weigh-against-alternatives`

- **Rule.** Before judging a mechanism's details, name what the change must deliver (a defect
  fixed, sites covered, regressions guarded) and its alternatives: the issue's proposals, a
  narrower scope and no mechanism. Probe or prototype each on `main` for what it keeps, and weigh
  lines, scope, reliance on undocumented behaviour and the planned work it constrains
  (`gh issue list --state all --limit 1000 --search "<the mechanism's vocabulary>"`). One keeping
  as much at a measured lower cost is a finding, its prototype attached.
- **Why.** Rounds checked an architecture rule's completeness while the tree built
  commands in two forms and planned work would trip it; none asked what its breadth bought
  (dexpace/morphic#1233, dexpace/morphic#1401, dexpace/morphic#704).
- **Probe.** The report lists each alternative, what it keeps, its cost and the run measuring it;
  a mechanism weighed against none is unreviewed.

## Cross filesystem rules against volume semantics and host APIs
`filesystem-rule-against-each-volume`

- **Rule.** Cross a document stating path or filesystem rules with volume semantics (case-folding or
  not; normalization-folding as APFS, or not, as ext4) and with the documentation of each
  filesystem API it names or relies on, against every step that calls it.
- **Why.** NFC and NFD spellings name one directory on APFS and two on ext4, and the root-scoped
  file API a design relied on had a remove with no directory remove, followed symbolic links, and
  had a helper place temporary files at the root (dexpace/morphic#2267, dexpace/morphic#2274).
- **Probe.** Read the API's documentation for each operation a step needs, and create an NFC/NFD
  pair on each supported volume, comparing whether the two name one file.

## Send each specially treated wire character through every library that sends it
`wire-rule-through-every-library`

- **Rule.** For a requirement or document stating what code sends, list the classes each location's
  grammar treats specially: each delimiter, leading and trailing whitespace, an empty element, `.`
  and `..` segments, and characters past ASCII. Send each through every client library or
  transport the code sends by, against a listener printing the raw request, as a test server may
  trim what it records, holding each line to the text; for the receiving side, take
  `references/design.md#wire-rule-read-back`.
- **Why.** A raw listener found four sending defects across three HTTP clients: trimmed header
  ends, `..` normalized, `?#` under a reserved-character option, and one client refusing `[`
  (dexpace/morphic#1743, dexpace/morphic#1757).
- **Probe.** Place each library's raw request line and headers beside the text's rules; a class
  with no line is unreached.

## Read each specially treated wire class back through every library
`wire-rule-read-back`

- **Rule.** For a requirement or document stating what code reads, send each special class
  (header-name case, `charset`, a byte-order mark, empty elements, multi-value headers) through
  every server and client reader the code uses, holding each decoded value to the text. Read every
  section of a standard the text cites whole, beside its neighbours.
- **Why.** Probing readers found three divergences (header-name case, an ISO-8859-1 `charset`, a
  UTF-8 byte-order mark), and reading cited sections whole found split-after-decode and
  `Set-Cookie` joining (dexpace/morphic#1743, dexpace/morphic#1757).
- **Probe.** List each reader's decoded value beside the text's rule, and each cited section read
  whole.

## Include every name a target's toolchain derives in naming reviews
`toolchain-derived-names`

- **Rule.** A naming rule's consumers include each name a target's toolchain derives from the names
  it governs: per declaration, each export the toolchain writes for another language and each
  accessor it generates; per source file, a class or module it names after the file, a file holding
  only an alias included. Compile a declaration of each role holding the rule's case through each
  target's toolchain and read what it exports.
- **Why.** Two values distinct in the source exported to one name and a suffixed twin in a second
  language, and a file holding only a type alias generated a duplicate class named after its file
  (dexpace/morphic#1758, dexpace/morphic#1502, dexpace/morphic#1766).
- **Probe.** The report lists each derived name the toolchains wrote, beside the rule's case.
