# Rule format

A skill stays within these limits; in aidd, its `CLAUDE.md` ("Writing a skill") adds how a skill
names its own folder and how a script opens.

- A `SKILL.md` body stays within 500 words. A description stays within 500 characters and starts
  "Use when", saying when to load the skill, never what it does: an agent follows a summary, not
  the body. Other frontmatter follows `https://agentskills.io/specification`.
- A reference stays within 4,000 words; a full one takes a rule only by merging or removing one.
- Commands run from a fresh clone's root, where paths start, bar those inside the skill's folder.
- Scripts are executable Python 3.14, standard library only, each beside a `test_<name>.py`.

A rule stays within 150 words by `wc -w`, heading and key included, or becomes two, the first
citing the second. A cut made to fit the cap never drops a fact the rule's Probe needs or anything
a closing issue asked for, such as a platform's spelling, a step or an option.
`aidd:reviewing-prs/references/claims-and-process.md#cut-against-mains-words` checks a cut for
what `main`'s words held, and
`aidd:shipping-prs/references/closing-issues.md#closing-issue-met-at-its-site` for each step a
closing issue's Direction asks. No narrative, dates or first person, and no count a command beside
it does not derive, bar a Why's evidence, measured as the Probe asks.

That evidence is qualified, `owner/repo#N`, never a bare `#N`, which names an issue of whichever
repository runs the skill, so a rule keeps its evidence when it moves to aidd. It is pinned by an
issue, a merged PR or a revision (`references/rule-format.md#pin-a-revision-where-it-stays`), never
by a claim resting on an open PR's moving head. A Why may name an open PR as its evidence's source
when the pin is durable; the PR adding the citation is such a pin, merged by the time the citation
lands. `gh pr view <N> -R <owner>/<repo> --json state --jq .state` prints a cited PR's `OPEN`,
`CLOSED` or `MERGED`.

A rule in the same skill is cited as `references/<file>.md#<key>`, one in an aidd skill as
`<plugin>:<skill>/references/<file>.md#<key>`, a whole aidd skill as `<plugin>:<skill>`, and one in
the repository's own skills by its path from the root. An aidd skill cites only its own plugin and
those it narrows, and names a repository's own skill in prose alone.

## Pin a revision to `main` or to the PR whose head holds it
`pin-a-revision-where-it-stays`

- **Rule.** A revision a Why or Probe cites is on `main`, or is named with the PR whose head holds
  it (`owner/repo#N`'s `<sha>`): `pull/<N>/head` keeps any PR's head, squashed or open, while a
  branch moves.
- **Why.** Skills cited revisions of open and squashed PRs, such as dexpace/morphic#1340's
  `4cb221a80`, naming no PR holding them (dexpace/morphic#2379).
- **Probe.** In a complete clone
  (`aidd:shipping-prs/references/commits-and-prs.md#deepen-a-shallow-clone`),
  `git merge-base --is-ancestor <sha> origin/main; echo $?` prints 0 for a revision on `main`. Off
  it, `gh api 'repos/{owner}/{repo}/commits/<sha>/pulls' --jq '.[].number'` lists the PRs holding
  it, the cited one among them, and
  `git fetch -q origin pull/<N>/head && git merge-base --is-ancestor <sha> FETCH_HEAD; echo $?`
  prints 0. Either check prints 1 outside it and 128 for a hash the clone lacks; the API call exits
  1 for one GitHub lacks.

## Hold a rule's heading and key to its Rule's scope after every edit to either
`heading-matches-the-rule`

- **Rule.** After every edit to a rule's heading or key, or to its Rule, read the heading and key
  against the Rule's scope: who acts, when, and which cases. Neither may be narrower, sending a
  reader past the rule, or wider, sending one to it for a case it does not cover. No lint judges
  scope: author and reviewer read it.
- **Why.** Headings disagreed with their Rule in dexpace/morphic#1338, dexpace/morphic#1510 and
  dexpace/morphic#2379, which headed
  `aidd:planning-work/references/large-changes.md#re-search-the-tracker-before-the-build` for a
  design reviewed over days while its Rule asked before every build (dexpace/morphic#2402).
- **Probe.** `git diff -U20 origin/<base>...HEAD -- '*/references/*.md' | grep -E -A1 '^[-+ ](## |- \*\*Rule\.)'`
  prints each heading and key near a change beside its Rule's opening.

## Route each rule a change adds, moves or rewords, and keep each topic line it shortens whole
`each-rule-is-routed`

- **Rule.** Each rule a change adds, moves or rewords is reached by a citation, or by the topics
  its file's line in its `SKILL.md` gives (under References in most skills). A topic line a change
  shortens still covers every rule its file holds. A skills lint checks that each citation names a
  rule, not that each rule is named.
- **Why.** dexpace/morphic#2379 cut topics from three References lines whose files still held the
  rules, and added a rule to a verification skill cited from nowhere and outside its file's topics
  (dexpace/morphic#2406).
- **Probe.** For each such key, `git grep -n -F '#<key>'` lists its citations; with none, read its
  file's topic line. `grep -n '^## ' <file>` lists the rules a shortened line must still cover.
