# GitHub over REST

What to run where `gh` reaches GitHub's REST API alone, as in a Claude Code cloud session: there
`gh pr`, `gh issue` and `gh label list` answer HTTP 403, `GitHub GraphQL is not available`, while
`gh api` and `gh run` work. A path below that starts at `issues`, `pulls`, `commits` or `labels`
follows `repos/{owner}/{repo}/`, which `gh` fills in as written; quote the whole path, as `&` ends a
shell command. A search query names the repository itself.

## Read and search through `gh api` where `gh pr` and `gh issue` are refused
`gh-porcelain-rest-forms`

- **Rule.** Read `gh pr view <N>` as `gh api 'repos/{owner}/{repo}/pulls/<N>'`, and
  `gh issue view <N>` as `issues/<N>` with its `issues/<N>/comments?per_page=100&page=<n>`. Search
  by
  `gh api -X GET search/issues -f q='repo:<owner>/<repo> is:issue <terms>' -f per_page=100 -f page=<n>`,
  the query holding `is:issue` or `is:pull-request`, and `state:open` for `--state open`. Page each
  until one holds fewer than 100. A field goes by `references/github-rest.md#gh-pr-fields-in-rest`,
  a list or write by `references/github-rest.md#gh-porcelain-rest-lists-and-writes`.
- **Why.** A session met the refusal with no form to use, and HTTP 422 searching without `is:issue`
  (dexpace/morphic#2557); an unpaged read stops at 30 (dexpace/morphic#2543).
- **Probe.** The search without `is:issue` exits 1 on HTTP 422; with it, `--jq .total_count` prints
  a number.

## Read each REST field by its own name, as a wrong one prints an empty line
`gh-pr-fields-in-rest`

- **Rule.** REST names fields apart from `--json`, and a name it lacks prints an empty line and
  exits 0. On `pulls/<N>`: `headRefOid` is `.head.sha`, `headRefName` `.head.ref`, `baseRefName`
  `.base.ref`, `mergedAt` `.merged_at`; `mergeable` is `true`, `false` for a conflict, or `null`
  while GitHub computes it and once merged. On `issues/<N>`, `stateReason` is `.state_reason`. On
  either, `url` is `.html_url`, `updatedAt` `.updated_at`, and `state` `open` or `closed`, a merged
  pull request being closed with `.merged_at` set. A search's items hold no `.head` or `.base`: read
  them from `pulls/<N>`.
- **Why.** `--jq .headRefOid` printed an empty line and exited 0, and a merged pull request's
  `.state` read `closed` (dexpace/morphic#2543).
- **Probe.** `gh api 'repos/{owner}/{repo}/pulls/<N>' --jq '[.headRefOid, .head.sha] | @tsv'` prints
  the hash alone, after a tab.

## Read a commit's checks over REST from its check runs and its statuses together
`gh-checks-in-rest`

- **Rule.** `statusCheckRollup` is two REST reads: `commits/<sha>/check-runs?per_page=100`, and
  `commits/<sha>/status`, which holds what a CI service posts as a commit status. Count the second
  by `.total_count`: its `.state` reads `pending` where there is no status at all.
- **Why.** The first alone counts nothing for a repository whose CI posts statuses, which reads as
  no run (https://docs.github.com/en/rest/commits/statuses).
- **Probe.** `gh api 'repos/{owner}/{repo}/commits/<sha>/status' --jq '[.state, .total_count] | @tsv'`
  prints `pending` beside 0 where only check runs exist.

## Read a closing link over REST by keyword, and a sidebar link by its event
`gh-closing-links-in-rest`

- **Rule.** `closingIssuesReferences` has no REST form. Count a body's closing issues by the grep of
  `references/closing-issues.md#closing-sidebar-link`, and find a sidebar link as a `connected`
  event, its `.subject.number` the issue, with no later `disconnected` one in
  `issues/<N>/timeline?per_page=100&page=<n>`.
- **Why.** A pull request's keyword links made no timeline event, so neither read stands for the
  other (dexpace/morphic#2543).
- **Probe.** `gh api 'repos/{owner}/{repo}/issues/<N>/timeline?per_page=100' --jq '.[].event'` lists
  `connected` for a sidebar link, and nothing for a keyword.

## List and write through `gh api`, filtering merged pull requests yourself
`gh-porcelain-rest-lists-and-writes`

- **Rule.** `gh issue list` is `issues?state=<s>&per_page=100&page=<n>`, which holds pull requests
  too, marked `pull_request`; `gh pr list` is `pulls?...` alike, and `gh label list`
  `labels?per_page=100`. `state=merged` is no REST value and is ignored: read `state=closed` and
  keep those whose `.merged_at` is set. `gh issue create` and `gh pr create` POST to `issues` and
  `pulls`, and an edit PATCHes `issues/<N>` or `pulls/<N>`, a body read by `-F body=@<file>`.
- **Why.** The reads had forms and the lists, labels and writes the skills prescribe had none
  (dexpace/morphic#2557); a `state=merged` list held open pull requests (dexpace/morphic#2543).
- **Probe.** `gh api 'repos/{owner}/{repo}/pulls?state=merged' --jq '.[].state'` prints `open` or
  nothing, never a merged one.
