# Findings

What a finding rests on, how it is ranked and disproved, how a fix is chosen and checked, and what
is posted. Each angle's reference says what to look for. A limitation the change states is still an
`issue:` where a valid input shows the head worse than the base.

## Read the gate from CI, and run locally only what CI cannot
`ci-is-the-gate`

- **Rule.** The gate is the CI run on the head's commit, where the repository has CI. Never rerun
  it, nor re-check by eye what it enforces. Locally, run only what CI cannot: probes, one package's
  tests a claim turns on (`references/claims-and-process.md#gate-claim-without-a-run`), plants,
  differentials, measurements and what the repository runs outside CI. Report a running gate as
  running; a conflicting PR or an unpushed commit has none, which the report says
  (`aidd:shipping-prs/references/commits-and-prs.md#conflicting-pr-has-no-run`). Read job logs by
  `aidd:shipping-prs/references/commits-and-prs.md#read-a-ci-jobs-log`.
- **Why.** A local gate run failed on a stale linter, then stalled in coverage
  (dexpace/morphic#1286); a conflicting PR's empty check list read as pending
  (dexpace/morphic#1285).
- **Probe.** `gh pr view <N> --json headRefOid,mergeable`.

## Decide nothing on an assumption
`decide-on-evidence`

- **Rule.** Each decision a review makes or accepts (a finding, its rank, a cell settled by a
  reason, a fix, a design) rests on two pieces of evidence: the text of the vision it serves (the
  repository's `CLAUDE.md`, specification, design documents or a tracking issue's plan) and a run
  showing it holds (a minimal input, a test, a measurement). Measure each premise, and check a fact
  where it happens, not where it is configured; what lacks either is a `question:`.
- **Why.** A review ranked a pushed commit body as landing on `main` from the squash setting, while
  the last 25 merges had set their own (dexpace/morphic#1153), and a PR's rounds checked an
  architecture rule's completeness, never its fit with the code dexpace/morphic#704 plans
  (dexpace/morphic#1401).
- **Probe.** Each decision in the report cites its text and its run.

## Read the change deep, and the code living with it broad
`deep-and-broad`

- **Rule.** Deep: state each changed function's contract and the reason for each line, and test the
  PR's reasoning against the code, branch by branch. Broad: on the final tree, read each caller
  against the contract it now gets, each callee for the precondition the change relies on, often a
  comment saying "before" or "assumes", each site of the same mechanism, and each consumer of what
  it writes, in files the diff never touches too.
- **Why.** A new caller of a reader skipped the scan its comment said runs first, so a valid input
  drew a false error past every corpus (dexpace/morphic#1038), and a move broke comments in files it
  never touched (dexpace/morphic#1104).
- **Probe.** The report lists the callers, callees, sites and consumers read, and what each showed.

## Try to disprove a finding before reporting it
`disprove-each-finding`

- **Rule.** A finding rests on a rule and a fact, so attack both. Read the rule to its end for its
  scope and exceptions, in the repository's `CLAUDE.md`, specification or guides; look for a
  decision on the line where `references/findings.md#oddity-needs-a-comment` says one excuses it;
  weigh the PR's stated intent, read only now, after a blind first pass; and where a tool gave the
  count, sort its hits by what each one is before calling any a defect. Report what survives.
- **Why.** 298 functions a linter reported were filed as rule breaches, though the contributing
  guide exempts a table's case and none was a breach (dexpace/morphic#1178), and a row said nothing
  recorded a position that guide holds (dexpace/morphic#1173).
- **Probe.** For each finding, name the text that could have excused it and what sorted the tool's
  hits.

## Excuse an oddity only by a comment at its line
`oddity-needs-a-comment`

- **Rule.** A deliberate oddity, such as a policy or a choice resting on an open issue, is a finding
  unless a comment at its line says so, or, for a lint finding, its exclusion in the linter's
  configuration carries its reason beside it. A decision recorded only in the tracker, a PR body or
  a commit excuses nothing, as the next reader reaches the code first
  (`aidd:shipping-prs/references/commits-and-prs.md#limitation-stated-where-it-lives`).
- **Why.** A limitation recorded only in a PR body, a commit or the tracker was invisible to
  whoever next edited the function (dexpace/morphic#239, dexpace/morphic#270).
- **Probe.** For each oddity cleared, quote the comment at its line.

## Rank a finding by what was shown
`rank-by-what-was-shown`

- **Rule.** Nothing left to find sets what gets fixed, not what may be claimed. An `issue:` or
  `nit:` gives its command, on the input it depends on, and quotes the rule it breaks. What is
  likely but unshown is a `question:` saying what was tried, the home of low confidence with no
  score to argue over, and taste with no rule to quote is a `suggestion:`. A defect the change
  exposes stays in scope; one outside its mechanism is filed, not ranked.
- **Why.** A defect that shows on one input is real, as every corpus missed two
  (dexpace/morphic#1016), so a bar of certain findings alone would drop it, while a tool's count
  reported unsorted filed 298 false breaches (dexpace/morphic#1178).
- **Probe.** Each `issue:` and `nit:` in the report gives its command, its input and its quoted
  rule.

## Read the reviews already posted and PR comments once the angles are done
`read-standing-reviews`

- **Rule.** After the angles, not before (a list read first sets the agenda like a PR body), read
  the PR's reviews and comments with each review's commit or comment's time. Check each against the
  head: fixed ones stay silent, open ones enter the report, and declined ones are answered, not
  repeated (`references/findings.md#disprove-a-decline`).
- **Why.** A review requested changes while work continued unseen (dexpace/morphic#1169); a PR's
  conversation held three `nit:` findings review comments missed (dexpace/morphic#2179,
  dexpace/morphic#2379).
- **Probe.** `gh api --paginate 'repos/{owner}/{repo}/pulls/<N>/reviews' --jq '.[] | [.user.login, .state, .commit_id] | @tsv'`,
  `pulls/<N>/comments` (`[.user.login, .commit_id]`), and `issues/<N>/comments`
  (`[.user.login, .created_at]`).

## Disprove the fact a decline rests on, as a finding
`disprove-a-decline`

- **Rule.** A finding its author declined stays declined only once the fact the decline rests on is
  named and attacked as `references/findings.md#disprove-each-finding` attacks a finding: a comment
  calling a case unreachable is a claim to probe, not a reason.
- **Why.** A first review declined a check because a comment called the case "unreachable from a
  parsed document", and another PR's input reached it (dexpace/morphic#1515, dexpace/morphic#1508,
  dexpace/morphic#1538).
- **Probe.** For each decline the report answers, the fact it rests on and the run that tested it.

## Design a fix before writing it
`design-the-fix-first`

- **Rule.** Before writing a fix, a redesign or any edit a finding calls for, name the mechanism
  behind the finding and every site of it, and at least two candidates: the smallest change and the
  one at the owner of the broken invariant
  (`aidd:verifying-changes/references/sweep-every-site.md#fix-at-the-invariants-owner`). Check each
  against every requirement on the mechanism, a sibling document's included, and choose by the
  repository's order of qualities, correctness first, writing why it wins. Then see the test showing
  the defect fail, the fix make it pass, and the fix reverted make it fail again.
- **Why.** Three mechanisms a PR's rounds proposed in turn each passed a prototype of its own
  property and failed a requirement a sibling document states
  (dexpace/morphic#1329, dexpace/morphic#1402).
- **Probe.** The report gives each fix its candidates, why one won, and its fail, pass and fail
  runs.

## Review each fix before it leaves, and push them together
`review-own-fixes`

- **Rule.** Give each fix a review pushes, posts as a patch or offers as a suggestion each angle its
  own diff can affect, Developer experience included, sweep its mechanism, and reread what it adds
  as unreviewed (`aidd:shipping-prs/references/commits-and-prs.md#reread-prose-after-a-redesign`). A
  fix to a mechanism a design document specifies takes its row of
  `references/design-documents.md#design-review-matrix`. Push the fixes together, so that a reader
  meets them once, and review what they changed on the merged tree.
- **Why.** Later rounds found defects a PR's own fixes had added (dexpace/morphic#1143), and five
  nits in a posted redesign its author applied verbatim (dexpace/morphic#1411).
- **Probe.** Before pushing or posting, apply the fixes in a throwaway worktree, reading
  `git diff <the reviewed head>..HEAD` with those angles.

## Post a finding so that acting on it is safe
`posted-findings`

- **Rule.** When asked to post, write one comment per defect, naming the rule it breaks, and link
  code by full SHA, as a line on a moving branch drifts. Offer a committable suggestion only if it
  fixes the defect alone, passes the checks it touches and breaks no rule on the same act or
  construct: otherwise describe the fix.
- **Why.** A suggested Probe said to delete a hit in a commit body, which a pushed branch cannot do,
  and a suggested regex missed a generic no test row held (dexpace/morphic#1169).
- **Probe.** Apply each suggestion in a throwaway worktree, run the checks it touches, and give it
  `references/findings.md#review-own-fixes`.
