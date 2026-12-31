# Commits and PR text, dexpace's way

What squash-merging a branch whose pushed commits are never rewritten asks of its subjects, bodies
and scope. `aidd:shipping-prs/references/commits-and-prs.md` holds the rules for any repository.

## Hold every commit subject, PR title and body to the message rules
`commit-and-pr-message-form`

- **Rule.** Every commit subject and the PR title are imperative Conventional Commits with no final
  period, within 72 characters counting the ` (#N)` a squash appends to the title and to a branch's
  one commit, which lands under its subject. A breaking commit carries `!` and explains the break
  in its body. No text carries session artifacts, nor attribution where the repository forbids it
  (`aidd:shipping-prs/references/commits-and-prs.md#attribution-is-the-repositorys-call`).
- **Why.** Over-length and prose subjects land by squash, unfixable without rewriting a pushed
  branch; a break the title alone marks is invisible in branch history (dexpace/morphic#834,
  dexpace/morphic#157). A one-commit branch landed at 73 characters (dexpace/morphic#1232).
- **Probe.** The push checklist; on an open PR,
  `python3.14 <skill-dir>/scripts/subjects.py --base origin/<base> --pushed origin/<branch> N "$(gh api 'repos/{owner}/{repo}/pulls/N' --jq .title)"`.

## Read a branch's own commits against the branch it targets
`own-commits-against-the-base`

- **Rule.** A branch's own subjects are those on its first-parent line that neither `origin/main`
  nor the branch it targets reaches, merges left out, as `subjects.py --base origin/<base>` reads
  them; the artifact grep reads every commit those two lack, merges included, as a default squash
  pastes them. A branch that left a stack also passes its former base's tip as a `--base`.
- **Why.** Reading `origin/main..HEAD`, the checklist flagged a base PR's subject under a stacked
  PR's number (dexpace/morphic#1332); a branch that left a stack read 55 commits as its own, of which
  7 were (dexpace/morphic#1351).
- **Probe.** `git rev-list --count --first-parent --no-merges HEAD --not origin/main origin/<base>`
  matches the count `subjects.py` prints.

## Refuse what lands or a push adds, and disclose a pushed subject breaking the rules
`pushed-subject-is-disclosed`

- **Rule.** The push checklist passes the branch as pushed, `subjects.py --pushed origin/<branch>`.
  `subjects.py` counts its commits as the branch's own, printing a finding on one as a
  `pushed commit`, and refuses only the title, what the push adds and a branch's one commit, whose
  subject lands until a second lands the title: a pushed commit is never rewritten. The body names
  each pushed commit printed.
- **Why.** Once a 73-character subject was pushed, the checklist refused every later push, so each
  round's fixes went up outside it, skipping the checks it gates (dexpace/morphic#1697).
- **Probe.** With a pushed subject over the cap and a later commit, `subjects.py --pushed` exits 0,
  printing a `pushed commit`; with that commit alone, it exits 1.

## Name a measured input by what it is, never by where it came from
`input-named-by-what-it-is`

- **Rule.** A PR's text and a commit message state an input they measure by what it is, such as
  the construct it writes or the API it describes, never by the third-party tool, repository or
  test suite it came from, nor by counts identifying one.
- **Why.** Test plans named another project's file, by repository and path, as a check's input, and
  the push checklist's greps passed them (dexpace/morphic#553, dexpace/morphic#1690).
- **Probe.** `gh api 'repos/{owner}/{repo}/pulls/N' --jq '.title, .body' | grep -nE 'https?://|[[:alnum:]_.-]+\.(ya?ml|json|proto|graphql)([^[:alnum:]]|$)'`
  lists each link and file named; read each for the source it identifies.

## Hold a commit body when it is pushed and the landing body at merge
`body-lands-at-merge`

- **Rule.** A commit body could land on `main` as written when it is pushed. A later commit making
  it stale is no finding, as a pushed branch is never rewritten and the body that lands is the one
  set at merge. A merge keeping the default paste edits a stale body out.
- **Why.** The repository's setting pasted every branch body while merges set their own, and a
  pushed body went stale, leaving a review to work out whether to report it (dexpace/morphic#1233).
- **Probe.** `git log -25 --first-parent --format=%b origin/main` shows the bodies merges set, and
  `gh api 'repos/{owner}/{repo}' --jq .squash_merge_commit_message` what an unedited squash pastes.

## Open a pull request without labels
`pr-takes-no-labels`

- **Rule.** `gh pr create` takes no `--label`, unless the repository labels pull requests: labels
  are an issue's, and a bot's dependency label is the one exception.
- **Why.** A labelled pull request shows in the label listings issue triage reads, and with no rule
  saying otherwise one was opened with an issue's labels (dexpace/morphic#1693).
- **Probe.** `gh pr list --state merged --limit 40 --json number,labels --jq '.[] | select(.labels | length > 0) | .number'`
  prints only a bot's.

## Settle a PR's scope before its second review round
`scope-settled-by-the-second-round`

- **Rule.** From a PR's second review round, an issue joins it only when its fix changes the PR's
  own mechanism, bar a stacked child's issues a landing PR carries
  (`aidd:shipping-prs/references/closing-issues.md#closing-keywords`). Any other goes in a PR of its
  own, reviewed alongside and converging on its own.
- **Why.** A PR took on six more issues during its review, and four of its seventh round's six
  findings sat in their content (dexpace/morphic#1532).
- **Probe.** For each issue a closing keyword names that the body as opened did not, the body names
  the change its fix makes to the PR's mechanism. The opening body is the `diff`
  `gh api graphql -f query='{repository(owner:"<owner>",name:"<repo>"){pullRequest(number:<N>){userContentEdits(last:1){nodes{diff}}}}}'`
  prints, or the body itself when it prints none.

## Keep in the change a reversal its own new check forces
`forced-reversal-stays-in-the-change`

- **Rule.** When a change's own new check or invariant forces a recorded decision to flip, and the
  record asks for no change of its own, the reversal stays in that change, not in a prerequisite PR,
  cited at the line it changes and in the PR body, each with a reason that holds on its own. Any
  other departure takes `aidd:shipping-prs/references/commits-and-prs.md#follow-recorded-decisions`.
- **Why.** A new reachability check forced a PR to move a construct out of the namespace an issue
  had recorded; a review asked for the reversal as a prerequisite PR, and the maintainer kept it in
  the change (dexpace/morphic#2149).
- **Probe.** `gh api 'repos/{owner}/{repo}/pulls/<N>' --jq .body | grep -n '#<decision>'` and
  `git grep -n '#<decision>'` each print the cited reversal.

## A sentence about an earlier tree names its commit
`earlier-tree-names-its-commit`

- **Rule.** A body sentence saying what a named commit's tree does under a named plant, as a Test
  plan's before and after does to show a test bites, holds of the head as a fact about that commit.
  One naming no commit, as "before X" does, names it or says what the head's tree shows.
- **Why.** "Before the severity assertion both stayed green" left a review to rank it or pass it,
  and 6 of 60 merged bodies held the form (dexpace/morphic#1514, dexpace/morphic#1595).
- **Probe.** For each such sentence, its plant rerun at the commit it names.

## Grep an edited body before its send
`grep-an-edited-body-before-its-send`

- **Rule.** An edited body's send runs behind the push checklist's greps over the edited file, added
  to the chain of
  `aidd:shipping-prs/references/commits-and-prs.md#send-only-what-the-fetch-produced` before its
  `gh api`, with the checklist's `art` and `ids` set:
  `! grep -niE "${art:?}" "$f" && ! grep -nE "${ids:?}" "$f"`, as an edit made once the push lands
  brings text the checklist never read.
- **Why.** The checklist grepped the body that the edit after the push replaced, so a sentence
  written for that push reached the live body unread (dexpace/morphic#1589).
- **Probe.** An edit adding a line the pattern holds stops the chain before its send.
