# The tracker

Which issues and open pull requests bear on a change, and how each is settled.

## Search the tracker for each construct a rule settles
`tracker-on-what-a-rule-settles`

- **Rule.** For each construct a change's rule decides, run
  `gh issue list --state all --limit 1000 --search "<construct>"`. Each open issue on it is closed
  by the change, cited as left open, or answered with why the change departs from it. A limitation
  the body states is searched on what it names
  (`aidd:shipping-prs/references/commits-and-prs.md#limitation-searched-on-what-it-names`).
- **Why.** A rule keyed a stream on a content lacking a field an open issue expects on each stream,
  and another rule left an issue on its construct unnamed; the PR named neither until a later
  revision, and no pass would have looked for them (dexpace/morphic#601, dexpace/morphic#630,
  dexpace/morphic#1167, dexpace/morphic#1170).
- **Probe.** The report lists each construct, the issues its search returned, and what the change
  does about each. Then `references/tracker.md#tracker-on-what-cites-a-closing-issue`.

## Search the tracker for what cites the PR or its closing issues
`tracker-on-what-cites-a-closing-issue`

- **Rule.** For each closing issue (keyword or sidebar link) and the PR's own number, run
  `gh issue list --state all --limit 1000 --search "#<N> in:body"`, and settle each open hit as
  `references/tracker.md#tracker-on-what-a-rule-settles` settles a construct's. Run it
  before judging universal body claims or calling a nearby defect unfiled.
- **Why.** A review called a nearby defect unfiled and passed a claim that a loop branch "is
  reported once", while two open issues held the defect and contradicted the claim, both citing the
  issue the PR closed; construct searches found them only with their words (dexpace/morphic#1514,
  dexpace/morphic#1566, dexpace/morphic#1570, dexpace/morphic#1669).
- **Probe.** Also run `gh pr list --state open --limit 1000 --search "#<N> in:body"`
  (`references/tracker.md#open-prs-citing-the-change`), listing each number, open hit
  and resolution.

## Also search open PRs that cite the PR or its closing issues
`open-prs-citing-the-change`

- **Rule.** For each closing issue and the PR's own number, run both
  `gh issue list --state all --limit 1000 --search "#<N> in:body"` and
  `gh pr list --state open --limit 1000 --search "#<N> in:body"`. Read each open PR's sentence about
  the change; where it states an interaction, rerun the change's stated measurements on the tree
  merged with that PR, and rank a contradiction an `issue:` naming what each merge order owes.
- **Why.** The issue search returned two issues while the PR search returned three open PRs, one of
  them stating a contradiction without a text conflict (dexpace/morphic#2277).
- **Probe.** Both commands for each number, with each open PR's interaction sentence beside its
  merged-tree check.

## Check a choice resting on an open issue against the open PRs settling it
`open-issue-against-open-prs`

- **Rule.** When a change rests on an open issue, list open PRs whose bodies reference or close it,
  stacked ones included, as `closingIssuesReferences` covers PRs into `main` alone:
  `gh pr list --state open --limit 1000 --search "#<N> in:body" --json number,baseRefName`.
  Read each one's answer before clearing the choice; a disagreement is an `issue:` naming what each
  merge order owes.
- **Why.** A PR kept a version while renaming two keys, citing an issue as open, while another PR
  closed that issue with the rule that such a rename moves the version, and the two merged without
  a conflict (dexpace/morphic#1327, dexpace/morphic#1351, dexpace/morphic#429).
- **Probe.** The search above, for each issue the change cites as open.
