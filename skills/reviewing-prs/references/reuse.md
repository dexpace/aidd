# Reuse and maintainability

The angle that asks whether the change writes code someone else could maintain, as every line the
repository owns is one more to keep: anything the tree, the standard library or a library a module
already depends on holds, anything written twice, whether what needs no domain concept stays apart
from what does, and anything written in a module another already owns. It loads
`aidd:designing-code`, whose rules decide when sites share one implementation and where code lives.

1. Search for what each addition already has (`references/reuse.md#mechanism-exists`), and for a
   library that could own each piece that is not the repository's concern, where the module's
   dependencies admit one (`references/reuse.md#maintained-library-first`).
2. For each behaviour two sites share, such as the synchronous and asynchronous forms of a step or
   two backends, weigh one implementation
   (`aidd:designing-code/references/design-rules.md#share-only-what-means-the-same`), and for each
   reader a new caller reuses, whether its fallback suits that caller's decision
   (`aidd:designing-code/references/design-rules.md#fallback-suits-the-decision`).
3. Separate each domain-free piece from the domain code around it
   (`aidd:designing-code/references/design-rules.md#domain-free-code-lives-apart`), and hold each
   piece to the layer the repository's architecture gives it.

A finding names each copy or library, the one kept and where the shared form lives. The matrix is
each addition with what each search returned.

## A new helper, check, walk, algorithm or fixture may already exist
`mechanism-exists`

- **Rule.** For each helper, check, walk, algorithm, fixture or golden the change adds, search for
  one that already answers it: in the standard library and the module's dependencies, then in the
  tree, by the concept's vocabulary across sources and test data, by bodies alike
  once renamed (a syntax-tree scan or a duplicate-code linter), by comments saying "mirrors" or "as
  X does", and in the harness (`references/reuse.md#search-the-harness-and-tool-docs`). Search the
  change's own hunks against one another the same way. Each copy found is a finding: call the one,
  or say why the two stay apart.
- **Why.** A new census duplicated a golden file CI already held (dexpace/morphic#1005). Three
  hoisters differed in three inputs, so one issue's missing constraints were fixed in each
  (dexpace/morphic#147, dexpace/morphic#834).
- **Probe.** The report names each search and its hits.

## Search the harness for each addition, and a tool's own docs before judging its command
`search-the-harness-and-tool-docs`

- **Rule.** Search the repository's oracles and case generators for each addition, a rule or Probe
  a skill change adds included: a comparison a case axis could make is filed as that axis, not kept
  as prose. Before judging a command a rule prescribes, read its tool's own source or `--help`.
- **Why.** A PR held a lesson as rules asking for hand-written one-hop and two-hop reference twins,
  which a spelling oracle compares once the cases write them (dexpace/morphic#2372,
  dexpace/morphic#2379, dexpace/morphic#2404). A harness mode read as useless until its source
  showed it reports only what the records leave unexplained (dexpace/morphic#2405).
- **Probe.** `git grep -n -i '<concept>' -- <the harness's directories>` lists the oracles and case
  axes naming a concept, and the harness's `-h` what each mode reports.

## Let a maintained library own what is not the repository's to maintain
`maintained-library-first`

- **Rule.** For each piece the change writes that is not the repository's concern, such as a
  grammar, a codec or a file write, look for a maintained library owning it: the standard library,
  the language's extended libraries, the module's dependencies, then a new one. Adopt one a probe
  shows doing the job on every input the piece meets, whose license and upkeep fit, and which the
  layering admits. Pin each behaviour relied on with a test.
- **Why.** Hand-written pointer decoding gave way to a library's (dexpace/morphic#834) and a
  hand-written file replacement to a maintained one (dexpace/morphic#1009), while a parser
  library's unbounded recursion came back into the compiler (dexpace/morphic#558).
- **Probe.** The report names each library weighed, the hits of
  `gh issue list --state all --limit 1000 --search "<library>"`, and its probe.
