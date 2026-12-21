# What holds a style rule

Rules for deciding whether a styleguide rule is a tool's or review's, and which text of it governs.
A rule here yields to the repository's own, and its departures govern a rule they name.

## Read the guide's chapters, not the styleguide plugin's digests
`chapters-not-digests`

- **Rule.** Check a change against the guide's chapters, never against a digest of them, such as
  the `go-styleguide`, `kotlin-styleguide` or `kotlin-jvm-styleguide` skill the styleguide's plugin
  ships. A digest drops a rule's body, where its exceptions are, and its Enforcement line, and in
  places says otherwise than the guide. Where a digest and a chapter disagree, the chapter governs,
  and the repository's departures govern both.
- **Why.** The Go digest bars recursion in library code where the guide's rule 5.15 and its
  deviations table allow it to an asserted bound, which a compiler reading nested documents relies
  on (dexpace/morphic#212); the Kotlin digest calls rule 1.5's 60-line cap tool-enforced where a
  build's detekt allowed 80 (dexpace/java-sdk#517).
- **Probe.** Each finding quotes a chapter's sentence under the rule's number, never a digest's
  line.

## Leave a rule to a tool only where a planted breach fails the build
`tool-holds-what-a-plant-fails`

- **Rule.** A rule whose Enforcement line names a tool is left to `<gate>` only where a breach
  planted at the rule's own limit, in a throwaway worktree, fails it: a 61-line function for a
  60-line cap. Where the plant passes, the rule is review's. Where the tools hold only some of the
  rule's cases, plant one of each, and review holds each case whose plant passes.
- **Why.** A 71-line function passed a build whose Enforcement line named detekt for a 60-line cap
  (dexpace/java-sdk#517), and a lint printed `0 issues` over 27 package-level shadowing sites of a
  rule whose builtin and import cases two linters held (dexpace/morphic#2033,
  dexpace/morphic#2034).
- **Probe.** `git worktree add <dir> HEAD`, the plant there, then `<gate>` run in `<dir>` exits
  nonzero.

## Hold the guide's value in review where the build loosens or leaves off its tool
`loosened-tool-left-to-review`

- **Rule.** Where the repository's configuration turns off, loosens, or skips for a module a check
  a rule's Enforcement line names, a line a change adds there is held to the guide's value in
  review, unless a departure adopts the looser one. A configuration calling itself permissive
  during adoption leaves the guide's value its target.
- **Why.** A detekt configuration "intentionally permissive during initial adoption" raised the
  function cap to 80 and turned off the generic-catch, KDoc and wildcard-import checks, each with
  an issue to tighten it (dexpace/java-sdk#517, dexpace/java-sdk#518, dexpace/java-sdk#519,
  dexpace/java-sdk#521), and modules skipped detekt altogether (dexpace/java-sdk#326).
- **Probe.** A breach planted at the guide's value, by
  `references/enforcement.md#tool-holds-what-a-plant-fails`, fails `<gate>`, or the departures name
  the looser value.

## Hold a new line to a rule the tree still breaks
`rules-the-tree-still-breaks`

- **Rule.** A line a change adds is held to each rule even where the tree breaks it elsewhere:
  surrounding code is no defence. Where the repository lists the rules its tree still breaks, each
  with its issue, a row leaves when its fix lands, and the list holds what someone met and filed,
  not every rule the tree breaks. A breach on a line the change leaves alone is filed, not reported.
- **Why.** Rules on a `cmp.Diff` failure's direction key and on a test double's behaviour prefix
  went unlisted until reviews raised them (dexpace/morphic#1192, dexpace/morphic#1208), then were
  filed (dexpace/morphic#1206, dexpace/morphic#1279).
- **Probe.** `gh issue list --state open --limit 1000 --search styleguide` lists what is filed; a
  breach on a line the change adds is a finding whatever it lists.
