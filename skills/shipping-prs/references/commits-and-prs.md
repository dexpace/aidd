# Commits, PR text and scope

How to meet the repository's commit, PR and tracker rules where no gate step reads them. A rule
here yields to the repository's own.

## State a deliberate limitation at the code or rule that has it
`limitation-stated-where-it-lives`

- **Rule.** A limit left out of scope, a library limitation relied on, a known defect whose
  reproducer is removed, or a part of an issue declined is stated in a comment at the function or
  call that has it, or in the skill rule prescribing the mechanism, naming its tracking issue
  (`references/commits-and-prs.md#limitation-searched-on-what-it-names`), and in the PR body, in the
  same commit. A partly addressed issue is referenced, not closed.
- **Why.** Readers reach the code first; a limitation recorded only in a PR body, commit or tracker
  is invisible to whoever next edits that function (dexpace/morphic#239, dexpace/morphic#270).
- **Probe.** Quote, from where the Rule places it, the sentence stating each limitation the body or
  commits state; an issue number alone is none.

## Search the tracker on what a limitation names
`limitation-searched-on-what-it-names`

- **Rule.** Search for each limitation a body states on the tool or behaviour it names, not on the
  construct the change decides, and have it cite what turns up or say no issue exists. An issue it
  names takes `references/commits-and-prs.md#limitation-names-a-filed-issue`.
- **Why.** A gap in a command's output read as a decision while an open issue tracked it, which
  searches on the construct did not return (dexpace/morphic#1191).
- **Probe.** List each limitation beside its
  `gh issue list --state all --limit 1000 --search "<tool or behaviour>"`.

## Name a limitation's issue by a number the tracker holds
`limitation-names-a-filed-issue`

- **Rule.** Each issue a stated limitation names is `#` and digits, filed before the push. A
  placeholder for one still to file is filed first, and its number replaces it in the comment, the
  rule and the body.
- **Why.** A PR named `#NEW-CATCHALL` in a doc comment, a normative line and its body, and six days
  on no such issue existed, every check green (dexpace/morphic#1659).
- **Probe.** `gh issue view <N> --json url --jq .url` prints an `/issues/` URL for each issue a
  limitation names, where a pull request's number prints `/pull/`, and the push checklist's `ids`
  grep prints no `#` before capitals.

## Claim a gate holds only for the tree it ran on
`gate-claim-on-final-tree`

- **Rule.** A PR body says a gate holds, such as coverage or a lint, only for a tree that gate ran
  on, locally or in CI: the exact tree pushed. A count the body keeps names its run.
- **Why.** One uncovered statement failed CI, and a pushed tree below the gate forced a follow-up
  commit and made the body's claim false (dexpace/morphic#22, dexpace/morphic#373).
- **Probe.** Match each gate claim in the PR body to a run on the head's commit:
  `gh run list --commit "$(git rev-parse HEAD)" --limit 20`.

## Hold every commit subject, PR title and body to the message rules
`commit-and-pr-message-form`

- **Rule.** Every commit subject and the PR title are imperative Conventional Commits with no final
  period, within 72 characters counting the ` (#N)` a squash appends to the title and to a branch's
  one commit, which lands under its subject. A breaking commit carries `!` and explains the break
  in its body. No text carries session artifacts, nor attribution where the repository forbids it
  (`references/commits-and-prs.md#attribution-is-the-repositorys-call`).
- **Why.** Over-length and prose subjects land by squash, unfixable without rewriting a pushed
  branch; a break the title alone marks is invisible in branch history (dexpace/morphic#834,
  dexpace/morphic#157). A one-commit branch landed at 73 characters (dexpace/morphic#1232).
- **Probe.** The push checklist; on an open PR,
  `python3.14 <skill-dir>/scripts/subjects.py --base origin/<base> --pushed origin/<branch> N "$(gh pr view N --json title --jq .title)"`.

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

## Follow the repository's rule on a tool's attribution lines
`attribution-is-the-repositorys-call`

- **Rule.** Whether a commit or PR carries the lines an agent tool adds (a `Co-Authored-By:` trailer
  naming a model, a session link, a generated-with footer) is the repository's rule, which
  overrides the tool's reminder, as the reminder defers to project instructions. Where the
  repository forbids them, the push checklist also greps for
  `co-auth[o]red-by:.*(cl[a]ude|anthr[o]pic|open[a]i|chatg[p]t|cop[i]lot|cur[s]or|gem[i]ni)|gene[r]ated (with|by)[^a-z0-9]{0,3}\[?(cl[a]ude|open[a]i|chatg[p]t|cop[i]lot|cur[s]or|gem[i]ni|cod[e]x)|cl[a]ude\.(ai|com)/`,
  and one a pushed commit holds stays, its body named in the PR's, with the squash body set at
  merge. With no rule, ask before the first commit.
- **Why.** A body ended with a generated-with line no PR below it in its stack carried, and its
  reviewer settled the clash unaided (dexpace/morphic#1387, dexpace/morphic#1557).
- **Probe.** The artifact grep with that pattern prints no hit but on a commit the body names.

## Mark a change that breaks callers outside the repository
`breaking-change-marked`

- **Rule.** A change that breaks a caller or implementation outside the repository, even with
  nothing inside it affected, carries `!` in its title, explains the break in the commit body and
  has a Breaking section in the PR body. What breaks is the repository's rule and its platform's,
  such as a removed or changed public declaration, or a method added to an interface others
  implement.
- **Why.** A function lost a parameter in a PR titled as a plain `fix` until review added `!`, in a
  package other code builds on (dexpace/morphic#551).
- **Probe.** The repository's API comparison between the merge base and the head, such as its
  public-API dump or a diff of exported declarations.

## Name a measured input by what it is, never by where it came from
`input-named-by-what-it-is`

- **Rule.** A PR's text and a commit message state an input they measure by what it is, such as
  the construct it writes or the API it describes, never by the third-party tool, repository or
  test suite it came from, nor by counts identifying one.
- **Why.** Test plans named another project's file, by repository and path, as a check's input, and
  the push checklist's greps passed them (dexpace/morphic#553, dexpace/morphic#1690).
- **Probe.** `gh pr view N --json title,body --jq '.title, .body' | grep -nE 'https?://|[[:alnum:]_.-]+\.(ya?ml|json|proto|graphql)([^[:alnum:]]|$)'`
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

## Keep the diff to in-scope files and scratch notes out of the tree
`diff-contains-only-in-scope-files`

- **Rule.** Every changed path belongs to the PR's stated scope; planning documents and working
  notes are ignored before the first commit that would add them.
- **Why.** Plans and temporary rewrite notes were committed toward `main` (dexpace/morphic#5,
  dexpace/morphic#119).
- **Probe.** `git diff --stat origin/main...HEAD`, matching each path to the PR title, and
  `git diff --name-only --diff-filter=A origin/main...HEAD | grep -iE 'plan|notes|rewrite'`.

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
  (`references/closing-issues.md#closing-keywords`). Any other goes in a PR of its own, reviewed
  alongside and converging on its own.
- **Why.** A PR took on six more issues during its review, and four of its seventh round's six
  findings sat in their content (dexpace/morphic#1532).
- **Probe.** For each issue a closing keyword names that the body as opened did not, the body names
  the change its fix makes to the PR's mechanism. The opening body is the `diff`
  `gh api graphql -f query='{repository(owner:"<owner>",name:"<repo>"){pullRequest(number:<N>){userContentEdits(last:1){nodes{diff}}}}}'`
  prints, or the body itself when it prints none.

## Probe a change to an ignore rule at base and head
`ignore-rule-both-ways`

- **Rule.** Remove an ignore rule only after confirming local tools no longer generate those paths,
  and add one only after confirming it hides nothing meant to be committed.
- **Why.** A removed `.claude/` ignore entry had to be restored (dexpace/morphic#324), and an added
  one had to become `.claude/*` with an exception before the skills could be committed
  (dexpace/morphic#97, dexpace/morphic#1143).
- **Probe.** For a removed line, `git status --ignored` before and after. For an added one,
  `git add -A --dry-run` and `git check-ignore -v <path>` at base and head over planted paths, one a
  tool documents as committable among them.

## Check recorded decisions before changing code, pinning test controls or filing issues
`follow-recorded-decisions`

- **Rule.** Before changing or adding a line a decision may cover, search open and closed issues
  for the file, symbol or construct, and follow the decision or state the departure in code and PR
  body. Search too for each behaviour the PR's tests pin as correct or as a control, and read the
  normative documents before filing an issue questioning one.
- **Why.** Changes settled questions issues had framed (dexpace/morphic#404,
  dexpace/morphic#158); a test pinned as a control what an open issue called a defect
  (dexpace/morphic#542, dexpace/morphic#534).
- **Probe.** `gh issue list --state all --limit 1000 --search "<file, symbol or construct>"`; the
  PR body cites each hit.

## Keep in the change a reversal its own new check forces
`forced-reversal-stays-in-the-change`

- **Rule.** When a change's own new check or invariant forces a recorded decision to flip, and the
  record asks for no change of its own, the reversal stays in that change, not in a prerequisite
  PR, cited at the line it changes and in the PR body, each with a reason that holds on its own.
  Any other departure takes `references/commits-and-prs.md#follow-recorded-decisions`.
- **Why.** A new reachability check forced a PR to move a construct out of the namespace an issue
  had recorded; a review asked for the reversal as a prerequisite PR, and the maintainer kept it in
  the change (dexpace/morphic#2149).
- **Probe.** `gh pr view <N> --json body --jq .body | grep -n '#<decision>'` and
  `git grep -n '#<decision>'` each print the cited reversal.

## Commit only the files you meant to
`commit-only-what-you-meant`

- **Rule.** Build to `/dev/null` or a temporary path, keep probes and scratch files outside the
  tree, and read `git status --untracked-files=all` before committing. A new file a fuzzer or a
  golden update wrote when it failed is moved out unless it is a deliberate seed or golden.
- **Why.** A build wrote its binary into the working directory, one `git add -A` from a commit
  (dexpace/morphic#828).
- **Probe.** `git status --short --untracked-files=all` lists only the files the change meant.

## Gate a commit or push on each check's exit status
`gate-by-exit-status`

- **Rule.** A check meant to stop a commit or push gates it by its exit status, in one command:
  `check > log 2>&1 && git commit ...`. Never pipe a gating check into `tail` or `grep`, chain it
  with `;` or a newline, or print a length and commit on the same line: a pipeline's status is its
  last stage's, and a printed finding gates nothing. A check with hits to justify, such as an
  artifact grep, is read in full; the push runs behind the checks exiting non-zero on a hit.
- **Why.** Over-cap subjects and lint and architecture-test failures were committed past checks
  that printed them, one exiting 0 (dexpace/morphic#1007, dexpace/morphic#1046,
  dexpace/morphic#1402).
- **Probe.** Plant a failure the check must catch and run `<check> && echo pushed`: nothing prints.

## Build each commit of a split from whole file states, and test each
`split-into-tested-commits`

- **Rule.** When a finished diff becomes several commits, build each commit's tree from whole file
  states rather than hunk subsets, check that the last tree equals the working tree, and build and
  run the touched tests in a detached worktree of each commit. A test-first commit fails only as
  `aidd:verifying-changes/references/tests-that-bite.md#test-first-against-a-stand-in` allows.
- **Why.** Hunk subsets applied with `git apply --unidiff-zero` produced trees that did not parse
  (dexpace/morphic#948); a helper split from its caller failed a reachability test on two trees
  (dexpace/morphic#1141).
- **Probe.** `git worktree add --detach <dir> <commit>` for each commit, then the build and the
  tests there.

## Edit a posted PR body from its live copy
`edit-pr-body-from-live-copy`

- **Rule.** Build an edited body from the live one, not a local draft, after fetching the branch to
  see who else works on it. Fetch it with `gh pr view <N> --json body --template '{{.body}}'`,
  which adds no newline, and send it behind
  `references/commits-and-prs.md#send-only-what-the-fetch-produced` with
  `gh api -X PATCH 'repos/{owner}/{repo}/pulls/<N>' -F body=@<file>`, not `--input`, which sends
  the file as the request. Anchor a scripted edit on the text as written, line breaks included, and
  stop when an anchor is absent.
- **Why.** A body rebuilt from a stale draft erased another author's rewrite
  (dexpace/morphic#1143), and `gh pr edit` applied a body and never exited (dexpace/morphic#724).
  `--jq .body` appends a newline, so each edit added a blank line (dexpace/morphic#1143).
- **Probe.** Fetch it back the same way and `cmp` it with the file sent.

## State the head in a PR body, and each round's fixes in its commits
`body-states-the-head`

- **Rule.** A PR body states the head: its Summary and Test plan as they now hold, with Breaking
  when the title carries `!`, rewritten in place when a commit changes what they say. What a review
  round fixed is told in that round's commit messages, never appended to the body as a log of
  rounds.
- **Why.** A body gained a paragraph per review round saying what it fixed, which each later
  round's reader re-read and re-checked against the tree (dexpace/morphic#1530).
- **Probe.** Read `gh pr view <N> --json body --jq .body`: each sentence holds of the head, and none
  tells what a round or an earlier commit changed, bar what
  `references/commits-and-prs.md#earlier-tree-names-its-commit` allows.

## A sentence about an earlier tree names its commit
`earlier-tree-names-its-commit`

- **Rule.** A body sentence saying what a named commit's tree does under a named plant, as a Test
  plan's before and after does to show a test bites, holds of the head as a fact about that commit.
  One naming no commit, as "before X" does, names it or says what the head's tree shows.
- **Why.** "Before the severity assertion both stayed green" left a review to rank it or pass it,
  and 6 of 60 merged bodies held the form (dexpace/morphic#1514, dexpace/morphic#1595).
- **Probe.** For each such sentence, its plant rerun at the commit it names.

## Send only a body the fetch produced
`send-only-what-the-fetch-produced`

- **Rule.** Gate a body's send on its fetch in one command, keeping the fetched copy to restore
  from: a failed fetch leaves an empty or partial file, and sending it replaces the description.
  With the push checklist's `art` and `ids` set:
  `f=$(mktemp) && gh pr view <N> --json body --template '{{.body}}' > "$f" && test -s "$f" && cp "$f" "$f.orig" && <edit "$f"> && ! grep -niE "${art:?}" "$f" && ! grep -nE "${ids:?}" "$f" && gh api -X PATCH 'repos/{owner}/{repo}/pulls/<N>' -F body=@"$f"`.
- **Why.** A timed-out fetch left an empty file that a send outside the `&&` chain put on a PR
  (dexpace/morphic#1322), and a fetch from a removed worktree wrote one (dexpace/morphic#1219).
- **Probe.** With `<N>` set to 0, the command stops at the fetch and sends nothing.

## Grep an edited body before its send
`grep-an-edited-body-before-its-send`

- **Rule.** An edited body's send runs behind the push checklist's greps over the edited file, as
  `references/commits-and-prs.md#send-only-what-the-fetch-produced` chains them: an edit made once
  the push lands brings text the checklist never read.
- **Why.** The checklist grepped the body that the edit after the push replaced, so a sentence
  written for that push reached the live body unread (dexpace/morphic#1589).
- **Probe.** An edit adding a line the pattern holds stops the chain before its send.

## Fetch a branch into its remote-tracking ref by refspec
`fetch-into-the-tracking-ref`

- **Rule.** A command that fetches a branch and then reads `origin/<branch>` names that ref in a
  refspec, `git fetch origin "+refs/heads/<branch>:refs/remotes/origin/<branch>"`. A single-branch
  clone, which `git clone --depth 1` makes, fills only the refs its fetch refspec lists, so a branch
  fetched or pushed by name alone leaves `origin/<branch>` missing or stale. Such a fetch of the
  pushed branch gates nothing: before its first push it fails, and the read holds every commit.
- **Why.** In a `--depth 1` clone, `git fetch origin main "$base"` exited 0 and left
  `origin/$base` unresolved, so a review's setup stopped (dexpace/aidd#1).
- **Probe.** In a `--depth 1` clone,
  `git fetch -q origin <branch> && git rev-parse --verify -q origin/<branch>` prints nothing; with
  the refspec, it prints the branch's commit. A shallow clone also takes
  `references/commits-and-prs.md#deepen-a-shallow-clone`.

## Complete a shallow clone before a merge reads its history
`deepen-a-shallow-clone`

- **Rule.** A merge, `git merge-tree` or `--is-ancestor` check reads the commits back to the merge
  base, which a shallow clone lacks once `main` has moved past a branch's fork point by more than
  its depth: the merge refuses "unrelated histories", and `merge-tree` exits 128, which a conflict
  check reads as a conflict. Where `git rev-parse --is-shallow-repository` prints `true`, run
  `git fetch --unshallow origin` first, or where refused `git fetch --deepen=<n> origin` until
  `git merge-base <a> <b>` prints a commit.
- **Why.** In a `--depth 1` clone whose `main` had moved two commits past a PR's fork point, the
  review setup's merge exited 128 and the push checklist reported a false conflict with `main`
  (dexpace/aidd#1).
- **Probe.** In such a clone, `git merge-base origin/main origin/<branch>` exits 1, and prints the
  fork point after `git fetch --unshallow origin`.

## A conflicting PR gets no CI run
`conflicting-pr-has-no-run`

- **Rule.** After a push, read `mergeable` beside the checks: GitHub starts no `pull_request` run
  for a PR it cannot merge, so an empty check list with `CONFLICTING` is no run, and the next step
  is to merge `main`, not to wait. The newest run is then for an older commit, and says nothing of
  the head.
- **Why.** A wait for a PR's checks ran nine minutes after another PR landed a conflicting edit,
  with no run to wait for (dexpace/morphic#1210).
- **Probe.** `gh pr view <N> --json mergeable,statusCheckRollup --jq '{m:.mergeable,n:(.statusCheckRollup|length)}'`.

## Read a CI job's log with `gh run view`, and check its size
`read-a-ci-jobs-log`

- **Rule.** Read a job's log with `gh run view <run> --log --job <job>`, the job's id from
  `gh run view <run> --json jobs`, and check the size of what a redirect wrote: the REST read,
  `gh api 'repos/{owner}/{repo}/actions/jobs/<job>/logs'`, exits 1 and writes nothing without
  `--allow-escape-sequences`, so a count over its file reads as a real zero. While the run goes on,
  only that read, with the flag, returns a finished job's log.
- **Why.** The obvious command wrote 0 bytes to its file, and mid-run `gh run view` refused a
  finished job's log (dexpace/morphic#1602).
- **Probe.** `gh run view <run> --log --job <job> | wc -c` prints more than 0.

## Re-read the prose when a review round changes the design
`reread-prose-after-a-redesign`

- **Rule.** After a round changes the design, re-read against the new design the whole doc comment
  of every function whose contract changed, the commit messages, the PR body from its first
  sentence, the normative rule for the behaviour, and the neighbours' cross-references around
  anything inserted. Read your own earlier rewrites as unreviewed.
- **Why.** A final round found five stale sentences the redesign never touched
  (dexpace/morphic#541); a fix left the normative rule stating the old bound
  (dexpace/morphic#1140).
- **Probe.** `git grep -n` each changed contract's old wording and number, and the issue a limit
  cites.
