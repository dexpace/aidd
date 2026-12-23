# Which text governs

Which text of the dexpace styleguide a finding quotes.
`aidd:checking-style/references/enforcement.md` says what a tool holds and what review holds.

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
