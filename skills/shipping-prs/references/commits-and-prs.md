# Commits and PR text

What a commit holds, what a pull request's text claims, and what git and GitHub do that surprises. A
rule here yields to the repository's own.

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
  limitation names, where a pull request's number prints `/pull/`.

## Claim a gate holds only for the tree it ran on
`gate-claim-on-final-tree`

- **Rule.** A PR body says a gate holds, such as coverage or a lint, only for a tree that gate ran
  on, locally or in CI: the exact tree pushed. A count the body keeps names its run.
- **Why.** One uncovered statement failed CI, and a pushed tree below the gate forced a follow-up
  commit and made the body's claim false (dexpace/morphic#22, dexpace/morphic#373).
- **Probe.** Match each gate claim in the PR body to a run on the head's commit:
  `gh run list --commit "$(git rev-parse HEAD)" --limit 20`.

## Follow the repository's rule on a tool's attribution lines
`attribution-is-the-repositorys-call`

- **Rule.** Whether a commit or PR carries the lines an agent tool adds (a `Co-Authored-By:` trailer
  naming a model, a session link, a generated-with footer) is the repository's rule, which overrides
  the tool's reminder, as the reminder defers to project instructions. Where the repository forbids
  them, grep each commit message and the body before the push for
  `co-auth[o]red-by:.*(cl[a]ude|anthr[o]pic|open[a]i|chatg[p]t|cop[i]lot|cur[s]or|gem[i]ni)|gene[r]ated (with|by)[^a-z0-9]{0,3}\[?(cl[a]ude|open[a]i|chatg[p]t|cop[i]lot|cur[s]or|gem[i]ni|cod[e]x)|cl[a]ude\.(ai|com)/`,
  and one a pushed commit holds is named in the PR's body, so that whoever merges can leave it out.
  With no rule, ask before the first commit.
- **Why.** A body ended with a generated-with line no PR below it in its stack carried, and its
  reviewer settled the clash unaided (dexpace/morphic#1387, dexpace/morphic#1557).
- **Probe.** The artifact grep with that pattern prints no hit but on a commit the body names.

## Leave a generated-with line the client appends to every write, and tell the maintainer
`client-appended-line-stays`

- **Rule.** Where the tool posting to GitHub appends a generated-with line to each body or comment
  it writes, that line stays, whatever
  `references/commits-and-prs.md#attribution-is-the-repositorys-call` finds: rewriting the body only
  appends it again. Tell the maintainer, who can delete it in the web interface. An edit of a
  fetched body drops the appended lines before its greps and its send, or they add up.
- **Why.** A body sent from a file the artifact grep found clean was stored ending in such a line,
  so the repository's rule could not be met (dexpace/morphic#2542).
- **Probe.** After a write, `diff` the body fetched back with the file sent: only the appended lines
  differ.

## Mark a change that breaks callers outside the repository
`breaking-change-marked`

- **Rule.** A change that breaks a caller or implementation outside the repository, even with
  nothing inside it affected, is marked as the repository marks one (`!` in a Conventional Commits
  title, a label, a changelog entry), explains the break in the commit body and says in the PR body
  who it breaks and what they do. What breaks is the repository's rule and its platform's, such as a
  removed or changed public declaration, or a method added to an interface others implement.
- **Why.** A function lost a parameter in a PR titled as a plain `fix` until review added `!`, in a
  package other code builds on (dexpace/morphic#551).
- **Probe.** The repository's API comparison between the merge base and the head, such as its
  public-API dump or a diff of exported declarations.

## Keep the diff to in-scope files and scratch notes out of the tree
`diff-contains-only-in-scope-files`

- **Rule.** Every changed path belongs to the PR's stated scope; planning documents and working
  notes are ignored before the first commit that would add them.
- **Why.** Plans and temporary rewrite notes were committed toward `main` (dexpace/morphic#5,
  dexpace/morphic#119).
- **Probe.** `git diff --stat origin/<base>...HEAD`, matching each path to the PR title, and
  `git diff --name-only --diff-filter=A origin/<base>...HEAD | grep -iE 'plan|notes|rewrite'`.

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
  see who else works on it. Fetch it with
  `gh api 'repos/{owner}/{repo}/pulls/<N>' --template '{{with .body}}{{.}}{{end}}'`, which adds no
  newline, and send it behind `references/commits-and-prs.md#send-only-what-the-fetch-produced` with
  `gh api -X PATCH 'repos/{owner}/{repo}/pulls/<N>' -F body=@<file>`, not `--input`, which sends the
  file as the request. Anchor a scripted edit on the text as written, line breaks included, and stop
  when an anchor is absent.
- **Why.** A body rebuilt from a stale draft erased another author's rewrite
  (dexpace/morphic#1143), and `gh pr edit` applied a body and never exited (dexpace/morphic#724).
  `--jq .body` appends a newline, so each edit added a blank line (dexpace/morphic#1143).
- **Probe.** Fetch it back the same way and `cmp` it with the file sent, bar the lines
  `references/commits-and-prs.md#client-appended-line-stays` names.

## State the head in a PR body, and each fix in its commit
`body-states-the-head`

- **Rule.** A PR body states the head: its summary, what was tested and what breaks as they now
  hold, rewritten in place when a commit changes what they say, and a sentence about CI as
  `references/commits-and-prs.md#ci-sentence-names-the-heads-run` says. What a review fixed is told
  in the commits that fixed it, never appended to the body as a log.
- **Why.** A body gained a paragraph per review round saying what it fixed, which each later
  round's reader re-read and re-checked against the tree (dexpace/morphic#1530).
- **Probe.** Read `gh pr view <N> --json body --jq .body`: each sentence holds of the head, and none
  tells what an earlier commit changed, bar one naming that commit.

## State CI's result in a body once the head's own run has concluded
`ci-sentence-names-the-heads-run`

- **Rule.** A body sentence about CI names the head and its run's conclusion, written once that run
  has concluded. An edit made as its push lands meets a run just started, so it states the local
  run alone, at its commit; the author comes back once the head's run has concluded and edits the
  sentence from the live copy (`references/commits-and-prs.md#edit-pr-body-from-live-copy`).
- **Why.** A body last edited 15 seconds after its head's run started still named the head before's
  run once the head's own had passed (dexpace/morphic#2518).
- **Probe.** The head by `gh api 'repos/{owner}/{repo}/pulls/<N>' --jq .head.sha`, its run by
  `gh run list --commit <head>`: each sentence about CI names that head and that conclusion.

## Send only a body the fetch produced
`send-only-what-the-fetch-produced`

- **Rule.** Gate a body's send on its fetch in one command, keeping the fetched copy to restore
  from: a failed fetch leaves an empty or partial file, and sending it replaces the description.
  `f=$(mktemp) && gh api 'repos/{owner}/{repo}/pulls/<N>' --template '{{with .body}}{{.}}{{end}}' > "$f" && test -s "$f" && cp "$f" "$f.orig" && <edit "$f"> && gh api -X PATCH 'repos/{owner}/{repo}/pulls/<N>' -F body=@"$f"`.
- **Why.** A timed-out fetch left an empty file that a send outside the `&&` chain put on a PR
  (dexpace/morphic#1322), and a fetch from a removed worktree wrote one (dexpace/morphic#1219).
- **Probe.** With `<N>` set to 0, the command stops at the fetch and sends nothing.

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
  base, which a shallow clone lacks where the fork point lies past its shallow boundary: the merge
  refuses "unrelated histories", and `merge-tree` exits 128, which a conflict check reads as a
  conflict. Where `git rev-parse --is-shallow-repository` prints `true`, run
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
- **Probe.** `gh pr view <N> --json mergeable,statusCheckRollup --jq '{m:.mergeable,n:(.statusCheckRollup|length)}'`,
  or over REST `mergeable` by `references/github-rest.md#gh-pr-fields-in-rest` and the checks by
  `references/github-rest.md#gh-checks-in-rest`.

## Read a CI job's log with `gh run view`, and check its exit and size
`read-a-ci-jobs-log`

- **Rule.** Read a job's log with `gh run view <run> --log --job <job>`, the job's id from
  `gh run view <run> --json jobs`. While the run goes on, only
  `gh api 'repos/{owner}/{repo}/actions/jobs/<job>/logs'` returns a finished job's log. Over a log
  holding escape sequences, gh 2.102.1 exits 1 there, writing nothing, without
  `--allow-escape-sequences`, a flag gh 2.89.0 refuses as unknown. Check each read's exit and size:
  a count over an empty file reads as a real zero.
- **Why.** The obvious command wrote 0 bytes to its file, and mid-run `gh run view` refused a
  finished job's log (dexpace/morphic#1602). gh 2.89.0 failed on the flag (dexpace/morphic#2543).
- **Probe.** `gh run view <run> --log --job <job> | wc -c` prints more than 0.

## Re-read the prose when a review changes the design
`reread-prose-after-a-redesign`

- **Rule.** After a review changes the design, re-read against the new design the whole doc comment
  of every function whose contract changed, the commit messages, the PR body from its first
  sentence, the normative rule for the behaviour, and the neighbours' cross-references around
  anything inserted. Read your own earlier rewrites as unreviewed.
- **Why.** A final round found five stale sentences the redesign never touched
  (dexpace/morphic#541); a fix left the normative rule stating the old bound
  (dexpace/morphic#1140).
- **Probe.** `git grep -n` each changed contract's old wording and number, and the issue a limit
  cites.
