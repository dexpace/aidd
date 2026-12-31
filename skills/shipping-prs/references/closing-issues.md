# Closing issues

Which issues a pull request closes, and how to show each is finished before a report says it is.

## Close only the issues the PR finishes, one keyword each
`closing-keywords`

- **Rule.** On merge, GitHub closes each issue that `close`, `fix` or `resolve`, in any tense and
  case, colon or not, precedes as `#N` or `<owner>/<repo>#N` anywhere in the body
  (`references/closing-issues.md#negated-keyword-still-closes`), and a keyword reaches only the
  reference after it. Write one `Closes #N` line per finished issue, narrate other work with other
  verbs ("landed"), and give a stack landing through one PR every child's `Closes #N`: a keyword
  links only in a PR based on the default branch. A sidebar link closes one too
  (`references/closing-issues.md#closing-sidebar-link`).
- **Why.** "closed" written about another PR made a PR claim that PR's issue; a list after one
  keyword closes its first alone; a stack left its issues open (dexpace/morphic#948,
  dexpace/morphic#1016, dexpace/morphic#464).
- **Probe.** Read each (`references/closing-issues.md#closing-issue-read-whole`), and compare the
  numbers by `references/closing-issues.md#closing-sidebar-link`.

## A negated closing keyword still closes the issue
`negated-keyword-still-closes`

- **Rule.** A closing keyword closes `#N` however the sentence around it reads: a negation such as
  "not closed: #N" or "not fixed by this: #N" still closes `#N`. Name an issue left open with
  another word ("left open", "related").
- **Why.** A first body wrote `closed: #1368` inside a negation (dexpace/morphic#1902).
- **Probe.** Run `references/closing-issues.md#closing-sidebar-link`'s regex on the body and verify
  `gh pr view <N> --json closingIssuesReferences` lists no unintended issue.

## Unlink from the sidebar an issue the PR does not finish
`closing-sidebar-link`

- **Rule.** An issue linked in the PR's Development sidebar closes on merge with no keyword in the
  body. A partly addressed issue is unlinked there as well as left without a keyword.
- **Why.** A body only referenced an issue whose second half it left open, while a sidebar link
  would have closed it on merge (dexpace/morphic#1658).
- **Probe.** Seconds after each body edit, as the field lags, compare
  `gh pr view <N> --json closingIssuesReferences` with the body's:
  `grep -noiE '(^|[^[:alnum:]_])(close[sd]?|fix(e[sd])?|resolve[sd]?):? +([[:alnum:]_.-]+/[[:alnum:]_.-]+)?#[0-9]+'`.
  A number only the first lists is a sidebar link, removed or given a `Closes` line. Over REST,
  take `references/github-rest.md#gh-closing-links-in-rest`.

## Read each issue a PR closes whole, and again before saying it closes
`closing-issue-read-whole`

- **Rule.** For each closing issue (keyword or sidebar link,
  `references/closing-issues.md#closing-keywords`), read
  `gh issue view <number or URL> --json state,stateReason,body,comments,updatedAt` when the PR opens
  and again before a report says it closes. A closed issue's closing comment is a recorded decision,
  its reference leaving the body; a comment or body edit is part of the ask; each `## Out of scope`
  item or deferred alternative (`references/closing-issues.md#closing-issue-open-questions`) naming
  pending work goes to an open issue, stated where
  `references/commits-and-prs.md#limitation-stated-where-it-lives` places it.
- **Why.** A PR kept `Closes` for an issue closed as not planned, and missed asks in eight issues'
  comments or later edits; closing another would have stated an out-of-scope case nowhere
  (dexpace/morphic#1210, dexpace/morphic#1435).
- **Probe.** The report gives each closing issue's `updatedAt` as last read, none newer, then
  `references/closing-issues.md#closing-issue-met-at-its-site`.

## Carry every question a closing issue leaves for its own decision
`closing-issue-open-questions`

- **Rule.** A question a closing issue leaves for a decision of its own is carried like an
  `## Out of scope` item, to an open issue or the PR's own text, stated where
  `references/commits-and-prs.md#limitation-stated-where-it-lives` places it.
- **Why.** A PR closed an issue while dropping its open question ("wants its own decision"), which a
  second review round caught (dexpace/morphic#1717). Items phrased as "whether", "a separate
  question" or "filed beside this" passed a narrower grep (dexpace/morphic#2352), as did an
  alternative left "for that issue to weigh" (dexpace/morphic#2363).
- **Probe.** Read the issue's `## Out of scope` and `## Direction` sections whole, and
  `gh issue view <N> --json body,comments --jq '.body, .comments[].body' | grep -niE 'decision|decide|whether|own issue|separate|left open|later|beside|apart|alternative|weigh'`;
  each item and hit is matched to an open issue or the PR text.

## Hold a closing issue's title and Direction to the head
`closing-issue-met-at-its-site`

- **Rule.** Before a report says a PR closes an issue, read its title against the site it names on
  the head, where a defect it states must now be false, shown by its reproduction where it gives
  one (`references/closing-issues.md#closing-issue-reproduction-reruns`), an imperative done and a
  question answered, and match each step of its Direction to the line meeting it, or say in the
  body why none does.
- **Why.** A PR closed six issues while the rule each named, in its title or its Direction, read as
  before, the fix sitting in a new rule the old one never cited, and dropped one issue's step
  (dexpace/morphic#1522).
- **Probe.** For each closing issue, quote the site its title names, as it reads at the head. Then
  `references/closing-issues.md#closing-issue-cited-in-the-tree`.

## Rewrite what calls a closing issue open or shows its old behaviour
`closing-issue-cited-in-the-tree`

- **Rule.** For each issue the PR closes, `git grep` the head for its number and for the input its
  reproduction writes, and read each hit. A sentence calling the issue open, planned or pending, or
  taking its input as an example of the old behaviour, is rewritten on the branch; a test or
  comment citing it as the reason for a fix stays.
- **Why.** After a round read each closing issue at its site, three documents still called closed
  issues open, one stating a rule the new field contradicted; another PR kept two examples quoting
  a closed issue's input, which no number found (dexpace/morphic#1642).
- **Probe.** Over the closing issues' numbers, `git grep -nE '(#|issues/)(<N>|<M>)([^0-9]|$)'`,
  then `git grep -nF '<a line of each reproduction>'`.

## Rerun a closing issue's reproduction on the base and on the head
`closing-issue-reproduction-reruns`

- **Rule.** Where an issue a PR closes reproduces its defect, by a script, an input or a command
  with its output, run it on the PR's base and on its head: the defect shows on the base and not on
  the head, or the report says why not. Reading the site its title names clears a fix made at one
  site of the mechanism while another beside it keeps the defect.
- **Why.** A review setup read as meeting an issue's title while its first merge still used the old
  ref, and the issue's reproduction failed that merge as it failed the base's
  (dexpace/morphic#1627).
- **Probe.** The report quotes each reproduction's output on the base and on the head
  (`references/closing-issues.md#closing-issue-fixed-upstream`).

## Close an issue only when this PR's own diff holds the fix
`closing-issue-fixed-upstream`

- **Rule.** Where a merge into the base, or a stacked base, already fixed an issue listed to close,
  the PR closes it only if its own diff holds the fix. Otherwise drop its `Closes` line, close the
  issue citing the PR that fixed it, and name that PR in the body; the base's reproduction then
  shows the fix, and the report says so.
- **Why.** A PR carried `Closes` lines for three issues after upstream PRs had already landed those
  fixes (dexpace/morphic#2129).
- **Probe.** Run the issue's reproduction on the base; if the defect is already gone there, check
  `git log` for the commit that fixed it.
