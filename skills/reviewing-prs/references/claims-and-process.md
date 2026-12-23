# Claims and process

Whether every sentence the change writes is true on the final tree, and whether it ships by the
repository's rules. It loads `aidd:shipping-prs`.

1. **Claims.** Check every member of each claim class
   (`references/claims-and-process.md#sweep-each-claim-class`), counts by
   `aidd:verifying-changes/references/derive-never-maintain.md`, and a gate sentence at a head with
   no run by `references/claims-and-process.md#gate-claim-without-a-run`. Run each guarantee a doc
   comment states on the input that breaks it
   (`aidd:verifying-changes/references/claims.md#doc-names-every-outcome`), each command a document
   tells its reader to run, and each claim the PR body makes on the final tree
   (`aidd:verifying-changes/references/claims.md#pr-claims-match-evidence`).
2. **Process.** Hold the title, commits, body, scope and added complexity
   (`references/claims-and-process.md#added-complexity-removed-or-blocked`) to the repository's own
   rules, then `aidd:shipping-prs/references/commits-and-prs.md`, and closing keywords to
   `aidd:shipping-prs/references/closing-issues.md`. An edited body is sent only from its fetch
   (`aidd:shipping-prs/references/commits-and-prs.md#send-only-what-the-fetch-produced`).
3. **Closed issues.** Read each issue the PR closes whole against the diff, its state, comments and
   out-of-scope items included
   (`aidd:shipping-prs/references/closing-issues.md#closing-issue-read-whole`), its title and
   Direction against the head
   (`aidd:shipping-prs/references/closing-issues.md#closing-issue-met-at-its-site`), its
   reproduction run on the base and on the head
   (`aidd:shipping-prs/references/closing-issues.md#closing-issue-reproduction-reruns`), what in the
   tree still cites it
   (`aidd:shipping-prs/references/closing-issues.md#closing-issue-cited-in-the-tree`), and a sidebar
   link to it (`aidd:shipping-prs/references/closing-issues.md#closing-sidebar-link`).

The matrix is each claim class with the members checked, and each closed issue with its asks.

## Check every class of claim in full
`sweep-each-claim-class`

- **Rule.** Before the first finding, list the change's claim classes and check every member: each
  name against the tree, citation against the item it cites
  (`references/claims-and-process.md#citation-per-case`), no claim resting on another open PR's head
  (`gh pr view <N> --json state,headRefOid`), statement about `main`'s code or a library, quoted
  command run from the root, script run in each context (a subdirectory, each platform branch), body
  sentence on the final tree, normative sentence
  (`references/claims-and-process.md#normative-sentence-probed`), and rule or instruction edited,
  read beside the others on the same act. A class sampled is reported unreviewed, never clean.
- **Why.** A review took nine rounds, each sampling a class, as a misattribution sat unsampled
  (dexpace/morphic#1143). Whys pinned claims to moving open PRs (dexpace/morphic#1409,
  dexpace/morphic#1425).
- **Probe.** The report gives each class and the members checked; fewer than all is a review still
  open.

## Probe each sentence a change writes in a normative document
`normative-sentence-probed`

- **Rule.** Each sentence a change adds or edits in a specification the repository names, Status
  lines, a requirement's conformance clause and each limit included, is probed in the first round by
  an input run on the head, with `main` as control. One no run can show yet, as in a design document
  before its code exists, takes `references/design-documents.md#review-design-rules`.
- **Why.** A third round probed about 105 statements in its normative documents and found 13 false,
  11 in the documents and 2 in the code, after two rounds of code review had passed them, its
  reviewer finding no recipe for the work (dexpace/morphic#1940).
- **Probe.** The report gives each sentence its input and both trees' output, for every line
  `git diff -U0 "$b"...HEAD -- <normative documents> | grep '^+[^+]'` lists.

## Read a citation against every case the citing text sends to it
`citation-per-case`

- **Rule.** A rule that routes a set of cases to the entries it cites claims each case: check every
  case its scope reaches against the entry it is sent to, not only that the entry exists and reads
  as described. A widened or new scope is read case by case.
- **Why.** A rule widened to a new stage kept citing two entries that hold no case of that stage;
  the citations resolved, so the claim sweep passed it (dexpace/morphic#1441).
- **Probe.** For each case the scope reaches,
  `awk -v pat='<the case>' '/^\040?\040?\040?(\140\140\140|~~~)/{c=!c}!c&&/^#+ /{h=$0} $0 ~ pat {print FNR": "h}' <cited file>`
  prints the entry holding it, which must be the one the citing text sends it to.

## Remove added complexity in the change or name what blocks its removal
`added-complexity-removed-or-blocked`

- **Rule.** A copy, wrapper, seam or other complexity a change adds is removed in that change. A
  follow-up issue justifies keeping it only by naming what blocks removal now (an open issue, a
  report no code returns yet), and the PR body names that blocker beside the issue; a follow-up
  naming none is ranked an `issue:`.
- **Why.** A PR added three helpers and a later one recorded them without a blocker; a third
  removed one, replaced another with an extracted one and named the third's blocker
  (dexpace/morphic#1996, dexpace/morphic#2083, dexpace/morphic#2132, dexpace/morphic#2281).
- **Probe.** Inspect `git diff "$b"...HEAD` for added helpers mirroring another layer's decision,
  each beside the body's blocker.

## A gate sentence at a head with no CI run is unverified
`gate-claim-without-a-run`

- **Rule.** A body sentence saying a gate check passes, at a head with no CI run yet, as before the
  first push or a fix's push, is reported unverified with the commit it names, and read against CI's
  run once a push makes one. Its author runs it before writing it; a review does not rerun the gate
  (`references/findings.md#ci-is-the-gate`), but may run one package's tests or one target a
  sentence's claim turns on, as a probe.
- **Why.** `references/findings.md#ci-is-the-gate` forbade the run that executing every body
  sentence on the final tree asked for, at a review planned before any push (dexpace/morphic#1596).
- **Probe.** `gh run list --commit "$(git rev-parse <head>)"`, or the host's own list of runs,
  beside the commit each such sentence names.
