# Review rounds

How a round runs and when the loop ends: where the review reads the change, what a decision rests
on, how a finding is ranked, a fix designed and checked, and what is posted. The angle references
say what a round attacks, `references/readers.md` who reads it, and `references/later-rounds.md`
what a round reads from the third on. The repository's own skills are read from `main` at the
commit the setup below pins, by `git show "$main":<path>` or
`git archive "$main" .claude/skills | tar -x -C <dir>`, whatever the head holds, unless the change
under review edits them or `main` lacks them, when the head's copy is what is reviewed.

Before any fetch: take the round's number from the rounds and heads kept in
`"$(git rev-parse --path-format=absolute --git-common-dir)/<repository>-review/<N>.md"`,
`<repository>` the repository's name, which the main session reads. Where it runs a second round's
angles itself, which must stay unanchored, it reads only each round's first line until they finish,
and a delegated reader gets only what `references/readers.md#fresh-reader-for-the-second-round`
allows. With no `origin`, or in a repository that must stay unwritten, take
`references/rounds.md#review-without-origin`; and where the PR's stacked base has landed, as
`gh pr view <base PR> --json state,mergedAt` shows while a `baseRefName` read before the retarget
still names the deleted branch, take
`aidd:shipping-prs/references/merging-main.md#merge-a-landed-bases-final-head`.

Before the PR exists, as before a branch's first push, the setup is the second block below:
`<base>` is the branch the PR will target, `<branch>` the branch, and `<N>` the number the push
checklist in `aidd:shipping-prs` derives, the report's file renamed should the PR open under
another. That round's fixes are committed on the branch in its own worktree and pushed from there,
not from the detached setup. Where the PR is open and a checkout holds unpushed work on it
(`references/rounds.md#branch-held-elsewhere`), the worktree is added at that checkout's `HEAD`,
the first `--is-ancestor` check still holding the fetched ref, and the gate cell stays unreached
until a push gives that head a run (`references/rounds.md#ci-is-the-gate`); where that work has
diverged from the PR's head, the round asks the branch's owner first.

Each round reviews the tree as it will land, in a throwaway worktree
(`references/rounds.md#review-head-in-own-ref`):

```bash
base=$(gh pr view <N> --json baseRefName --jq .baseRefName)
h=$(gh pr view <N> --json headRefName --jq .headRefName)
git fetch origin "+refs/heads/main:refs/remotes/origin/main" "+refs/heads/$base:refs/remotes/origin/$base" "+pull/<N>/head:refs/rv<session>/<N>" &&
  { [ "$(git rev-parse --is-shallow-repository)" = false ] || git fetch -q --unshallow origin; } &&
  main=$(git rev-parse origin/main) && b=$(git rev-parse "origin/$base") &&
  git worktree add --detach <dir> refs/rv<session>/<N> && cd <dir> &&
  git merge --no-edit -m "Merge branch '$base' into $h" "$b" &&
  git merge --no-edit -m "Merge branch 'main' into $h" "$main" &&
  git merge-base --is-ancestor refs/rv<session>/<N> HEAD && git merge-base --is-ancestor "$main" HEAD
```

Before the PR exists:

```bash
base=<base> h=<branch>
git fetch origin "+refs/heads/main:refs/remotes/origin/main" "+refs/heads/$base:refs/remotes/origin/$base" &&
  { [ "$(git rev-parse --is-shallow-repository)" = false ] || git fetch -q --unshallow origin; } &&
  main=$(git rev-parse origin/main) && b=$(git rev-parse "origin/$base") && head=$(git rev-parse "$h") &&
  git worktree add --detach <dir> "$head" && cd <dir> &&
  git merge --no-edit -m "Merge branch '$base' into $h" "$b" &&
  git merge --no-edit -m "Merge branch 'main' into $h" "$main" &&
  git merge-base --is-ancestor "$head" HEAD && git merge-base --is-ancestor "$main" HEAD
```

Each fetch fills the ref it names, as a single-branch clone fills no other
(`aidd:shipping-prs/references/commits-and-prs.md#fetch-into-the-tracking-ref`), and a shallow
clone is completed before a merge reads its history
(`aidd:shipping-prs/references/commits-and-prs.md#deepen-a-shallow-clone`). Each merge is
titled for the PR's branch, as the round's fixes push it there
(`aidd:shipping-prs/references/merging-main.md#merge-titled-for-the-branch`): untitled, a detached
merge reads `Merge commit '<sha>' into HEAD`.

A conflict the review can resolve mechanically is resolved in that worktree and reported as the
review's own resolution, so every angle reads `main`'s new commits beside the branch; one whose
resolution is a design choice is aborted and reported with what could not be checked. Either way
the conflict is an `issue:`. Read and run only against that tree or a copy of it: a plant, a trial
merge or a sweep takes a worktree or copy of its own, and nothing writes to the checkout you started
from. Every later read of `main` is `$main`, and of the base `$b`
(`references/rounds.md#pin-main-for-the-round`). A round's report names what it reviewed, the
merged commit among it, each delegated reader's minutes and tool calls from its hand-back, each
reader's skills (`references/readers.md#round-names-loaded-skills`), each angle's matrix, then the
findings ranked, and is kept by `references/later-rounds.md#keep-each-rounds-report`:

```text
Round <n>: head <sha>, base <sha>, main <sha>, merged <sha>
reader <minutes> minutes, <tool calls> tool calls
skills <reader>: <each skill it loaded>
<angle>: <cells run> run, <cells settled> settled (<reason each>), findings <refs>
unreached <cells>; reopened <cells>, each with what its clearance lacked
narrowed: <round before>, <its findings>, <each commit since, its finding, why it acts as before>
<rank> <angle> <file>:<line> <rule broken> <command> <output> <smallest fix>
```

## Build the review from a ref no other fetch replaces
`review-head-in-own-ref`

- **Rule.** Add the worktree from the PR's head fetched into a ref only your session names, or where
  the setup says for unpushed work, never from `FETCH_HEAD`, which another fetch replaces. Before
  any merge its `HEAD` is the commit it was added from, and after the merges both `--is-ancestor`
  checks exit 0. "Already up to date" from both merges marks a wrong fetch only when the first
  check fails, as a head holding `main` prints it too.
- **Why.** A worktree added at `FETCH_HEAD` after the PR's fetch held `main`'s head, so merging
  `main` printed "Already up to date" (dexpace/morphic#1464); a correct no-op printed the same and
  failed a check by both parents (dexpace/morphic#1605).
- **Probe.** `git rev-parse HEAD` in the worktree, beside
  `gh pr view <N> --json headRefOid --jq .headRefOid`, or the setup's commit.

## Pin main's and the base's commits, as every worktree shares their refs
`pin-main-for-the-round`

- **Rule.** A remote-tracking ref, as `refs/remotes/origin/main`, is one across a repository's
  worktrees, so another session's fetch moves it and its deletion fails a read. The setup pins
  `main` as `$main` and the base as `$b`, which every later read of the round takes and the
  report's first line names. Where other sessions share the repository and a tool reads
  `origin/main` itself, as the subject check of `aidd:shipping-prs` does, review in the clone
  `references/rounds.md#review-without-origin` makes.
- **Why.** A fetch in one worktree moved `origin/main` in another, and a deletion there failed a
  setup's merge (dexpace/morphic#1590); the subject
  check exits 2 on `main` under another name (dexpace/morphic#1403).
- **Probe.** After the setup in a scratch clone, delete `refs/remotes/origin/main` from a second
  worktree, and rerun the merges and checks on `$main`: each exits 0.

## Review with no `origin`, or in a repository you must not write to
`review-without-origin`

- **Rule.** With no `origin`, fetch `main` by URL as the remote-tracking branch `origin/main`, the
  name the setup and the subject check read, and `pull/<N>/head` into your own
  ref, and set `GH_REPO=<owner>/<repo>`, which `gh` and its `{owner}/{repo}` placeholders read
  without a remote. Where the repository must stay unwritten, review and plant in a local clone
  with history (`references/rounds.md#clone-with-no-checkout`): `git clone -n <repo> <dir>`,
  `git -C <dir> update-ref refs/remotes/origin/main <main-sha>`, then
  `git -C <dir> switch --detach <head-sha>`.
- **Why.** Three reviews improvised these, one writing metadata its round ruled out
  (dexpace/morphic#1233, dexpace/morphic#1235, dexpace/morphic#1238). The subject check exits 2
  when `main` sits in a ref of another name (dexpace/morphic#1403). With no remote, `gh` found no
  repository; an unpacked copy, no history (dexpace/morphic#1537).
- **Probe.** In a new `git init`, run both fetches, then `git for-each-ref`.

## Clone with no checkout a switch would keep
`clone-with-no-checkout`

- **Rule.** A clone that goes on to another commit, for a review or a simulated run, is made with
  `git clone -n`: a first checkout converts line endings by the attributes of the branch it starts
  on, and a switch to a commit holding the same blob keeps the conversion, which `git status` need
  not show.
- **Why.** With `eol=crlf` asked for a test fixture on the starting branch alone, a clone switched
  to `main` held the fixture converted, `git status` empty and the test reading it failing, where a
  `-n` clone passed (dexpace/morphic#1599).
- **Probe.** In a scratch repository whose starting branch alone sets `eol=crlf` for a file, clone
  it and switch to a commit holding the same blob, then `cmp` that file against the same file in a
  `-n` clone switched there.

## Read any other checkout's work on the PR before reviewing
`branch-held-elsewhere`

- **Rule.** Before the setup, read `git worktree list` for each checkout holding work on the PR: one
  on its branch, or one where you or its author keep it under another name. Where one holds commits
  the PR's head lacks, as `git -C <dir> log --oneline <PR head>..HEAD` lists, read them before
  reviewing and ask who owns the branch before pushing; before each push,
  `git merge-base --is-ancestor origin/<branch> HEAD`, in a complete clone
  (`aidd:shipping-prs/references/commits-and-prs.md#deepen-a-shallow-clone`), confirms nothing
  moved the remote meanwhile.
- **Why.** A second worktree on a PR's branch held eight unpushed commits fixing three inputs whose
  cost grew with the square of their size, which the setup never led to (dexpace/morphic#1269); a
  check by branch name alone missed work kept under another (dexpace/java-sdk#551).
- **Probe.** `git worktree list`, read before the setup.

## Read the gate from CI, and run locally only what CI cannot
`ci-is-the-gate`

- **Rule.** The gate is the CI run of `<workflow>`, read at its commit by
  `references/rounds.md#gate-run-by-workflow`. Never rerun it, nor re-check by eye what it
  enforces. For a head behind `main`, list `main`'s commits touching its files
  (`references/rounds.md#recheck-reads-mains-added-lines`), run `<compile>` on the merged tree, and
  name merging `main` next. Locally, run only what CI cannot: probes, one package's tests a claim
  turns on (`references/claims-and-process.md#gate-claim-without-a-run`), plants, differentials,
  measurements and what the repository runs outside CI. Report a running
  gate, never wait on it; a conflicting PR or an unpushed commit has none, its cell unreached
  (`aidd:shipping-prs/references/commits-and-prs.md#conflicting-pr-has-no-run`). Read job logs by
  `aidd:shipping-prs/references/commits-and-prs.md#read-a-ci-jobs-log`.
- **Why.** A local gate run failed on a stale linter, then stalled in coverage
  (dexpace/morphic#1286); a conflicting PR's empty check list read as pending
  (dexpace/morphic#1285).
- **Probe.** `gh pr view <N> --json headRefOid,mergeable`.

## Read the gate's run by its workflow, not the PR's checks
`gate-run-by-workflow`

- **Rule.** Read a commit's gate run from its workflow,
  `gh run list --commit "$(git rev-parse <head>)" --workflow <workflow> --event pull_request --limit 100 --json databaseId,status,conclusion`,
  which prints `[]` where none has started: a PR's checks hold other workflows, such as a code
  scanner's. A run can start minutes late or never, so report `[]` as no run yet with the time read
  (`references/rounds.md#gate-run-needs-a-full-sha`).
- **Why.** At one head of dexpace/morphic#1619 the PR's checks held a code scanner's run alone,
  read as the gate still running, while this command printed `[]`, though both neighbouring commits
  had runs; at another it printed `[]` until the gate started, nearly three minutes after the
  scanner, after a review called the run missing.
- **Probe.** The command at the head, beside `gh pr view <N> --json headRefOid,statusCheckRollup`.

## Pass a full SHA and `--event pull_request` to `gh run list --commit`
`gate-run-needs-a-full-sha`

- **Rule.** `gh run list --commit` matches full SHAs only: pass `"$(git rev-parse <head>)"`, and
  `--event pull_request`, as without it a `main` commit lists its scheduled runs beside its push
  run. `[]` means no run only for a full SHA. Apply equally to
  `references/claims-and-process.md#gate-claim-without-a-run`.
- **Why.** A PR's short SHAs printed `[]` while runs existed (dexpace/morphic#1740,
  dexpace/morphic#1761), and a `main` commit listed without `--event` showed two `schedule` runs
  beside its `push` run.
- **Probe.** On a PR head, `references/rounds.md#gate-run-by-workflow`'s command prints `[]` with a
  short SHA and the run with `"$(git rev-parse <short>)"`; on a `main` commit, leaving out
  `--event` lists `schedule` beside `push`.

## Decide nothing on an assumption
`decide-on-evidence`

- **Rule.** Each decision a review makes or accepts (a finding, its rank, a cell settled by a
  reason, a fix, a design) rests on two pieces of evidence: the text of the vision it serves (the
  repository's `CLAUDE.md`, normative documents, record of prior art, a tracking issue's plan) and a
  run showing it holds (a minimal input, a test, a measurement). Measure each premise, and check
  a fact where it happens, not where it is configured; what lacks either is a `question:`.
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
  scope and exceptions, in the repository's `CLAUDE.md`, normative documents or guides; look for a
  decision on the line where `references/rounds.md#oddity-needs-a-comment` says one excuses it; weigh the PR's stated intent, read only now, after a blind first pass; and
  where a tool gave the count, sort its hits by what each one is before calling any a defect.
  Report what survives.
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
  repeated (`references/rounds.md#disprove-a-decline`).
- **Why.** A review requested changes while work continued unseen (dexpace/morphic#1169); a PR's
  conversation held three `nit:` findings review comments missed (dexpace/morphic#2179,
  dexpace/morphic#2379).
- **Probe.** `gh api --paginate 'repos/{owner}/{repo}/pulls/<N>/reviews' --jq '.[] | [.user.login, .state, .commit_id] | @tsv'`,
  `pulls/<N>/comments` (`[.user.login, .commit_id]`), and `issues/<N>/comments`
  (`[.user.login, .created_at]`).

## Disprove the fact a decline rests on, as a finding
`disprove-a-decline`

- **Rule.** A finding its author declined stays declined only once the fact the decline rests on is
  named and attacked as `references/rounds.md#disprove-each-finding` attacks a finding: a comment
  calling a case unreachable is a claim to probe, not a reason.
- **Why.** A first review declined a check because a comment called the case "unreachable from a
  parsed document", and another PR's input reached it (dexpace/morphic#1515, dexpace/morphic#1508,
  dexpace/morphic#1538).
- **Probe.** For each decline the report answers, the fact it rests on and the run that tested it.

## Design a fix before writing it
`design-the-fix-first`

- **Rule.** Before writing a fix, a redesign or any edit a finding calls for, name the mechanism
  behind the finding and every site of it, and at least two candidates
  (`references/later-rounds.md#question-the-fixed-text-first`): the smallest change and the one at
  the owner of the broken invariant
  (`aidd:verifying-changes/references/sweep-every-site.md#fix-at-the-invariants-owner`). Check each
  against every requirement on the mechanism, a sibling document's included, and choose by the
  repository's order of qualities, correctness first, writing why it wins. Then
  see the test showing the defect fail, the fix make it pass, and the fix reverted make it fail
  again.
- **Why.** Three mechanisms a PR's rounds proposed in turn each passed a prototype of its own
  property and failed a requirement a sibling document states
  (dexpace/morphic#1329, dexpace/morphic#1402).
- **Probe.** The round's report gives each fix its candidates, why one won, and its fail, pass and
  fail runs.

## Review each fix before it leaves, and push the round's once
`review-own-fixes`

- **Rule.** Give each fix a review pushes, posts as a patch or offers as a suggestion each angle its
  own diff can affect, Developer experience included, sweep its mechanism, and reread what it adds
  as unreviewed (`aidd:shipping-prs/references/commits-and-prs.md#reread-prose-after-a-redesign`).
  A fix to a mechanism a design document specifies takes its row of
  `references/design.md#design-review-matrix`. Push a round's fixes on an open PR once, after
  `references/later-rounds.md#author-pass-before-hand-off`, by the push checklist from the
  detached setup, with its merges
  (`aidd:shipping-prs/references/merging-main.md#merge-main-first`); from the base's merge alone
  where the base conflicts with `main`
  (`aidd:shipping-prs/references/merging-main.md#merge-the-base-first`). Then rerun the setup.
- **Why.** Later rounds found defects a PR's own fixes had added (dexpace/morphic#1143), and five
  nits in a posted redesign its author applied verbatim (dexpace/morphic#1411).
- **Probe.** Before pushing or posting, apply the fixes in a throwaway worktree, reading
  `git diff <round's base>..HEAD` with those angles.

## Recheck the merged tree after fixes land or `main` or the base merges in
`recheck-against-final-tree`

- **Rule.** After review fixes land, short of
  `references/later-rounds.md#nit-round-checks-its-fixes`, or `main` or the base merges in, review
  the tree as it will merge: rerun each probe the body or comments cite and each sweep the branch
  needs, re-diff `main`'s changes to touched files, grep its added lines for a meaning the branch
  changes (`references/rounds.md#recheck-reads-mains-added-lines`), and look for helpers `main`
  renamed, cross-side interactions and normative text `main` moved.
- **Why.** Merges dropped `main`'s wider change in a conflict, left comments asserting behaviour
  `main` changed, and bodies stating facts a later commit falsified (dexpace/morphic#837,
  dexpace/morphic#382); a merge base read after the merge was `main`
  (dexpace/morphic#1613).
- **Probe.** `git diff "$(git merge-base <merge>^1 "$main")" "$main" -- <files the branch touches>`,
  `<merge>` the merge of `main`: each hunk survives; each command the body quotes, rerun, matches.

## Grep main's added lines for a changed meaning
`recheck-reads-mains-added-lines`

- **Rule.** Where a branch changes a meaning (a field's, a default's, a code's, an exception's),
  also scan `main`'s added lines since the pre-merge base (`<pre>` is `<merge>^1` after a merge,
  else `<head>`):
  `git diff "$(git merge-base <pre> "$main")" "$main" | awk -v pat='<field>|<old value>' '/^diff --git/{f=$4; h=0} /^@@/{h=1} h && /^\+/ && $0 ~ pat {print f": "$0}'`.
  Read each hit against the new meaning.
- **Why.** A PR touched none of another's files while `main`'s added lines held 41 hits of the
  renamed concept, a normative document among them (dexpace/morphic#1783, dexpace/morphic#1784,
  dexpace/morphic#1794).
- **Probe.** Run the command beside the touched-files diff and classify each hit.

## Find everything in the first round, and confirm the fixes in the second
`first-round-finds-everything`

- **Rule.** The first round runs every angle over the whole change, fills every cell of each
  angle's matrix however many findings come first, and keeps its probes in a script outside the
  tree; the second reruns it while a fresh reader runs every angle again
  (`references/readers.md#fresh-reader-for-the-second-round`), and the review ends by
  `references/rounds.md#review-ends-with-nothing-left`. A defect the second finds in what the
  first reviewed is a miss: name the cell or rule that should have held it, and sharpen that angle
  by `aidd:curating-skills`. One a fix added is a miss of
  `references/rounds.md#design-the-fix-first`; many send it back to Design.
- **Why.** A PR's review took eight rounds, each finding what the first should have, as each sampled
  what it checked (dexpace/morphic#1329, dexpace/morphic#1402).
- **Probe.** The report gives each round's matrices in full, and each miss its cell.

## End a review only on a round with no `issue:`, `nit:` or open cell
`review-ends-with-nothing-left`

- **Rule.** A cell a round's budget leaves is named unreached, never reported clean. The review
  ends on a round with no `issue:` or `nit:` and no cell unreached or reopened
  (`references/readers.md#audit-what-a-reader-cleared`,
  `references/rounds.md#unfinished-run-leaves-its-cell-unreached`); after any other, the next round
  runs from the setup (settling repeat mechanisms by
  `references/later-rounds.md#mechanism-found-twice-gets-a-sweep`), and from the third round reads
  what `references/later-rounds.md#later-rounds-read-what-moved` or
  `references/later-rounds.md#nit-round-checks-its-fixes` says.
- **Why.** A round listed beside its findings the prescribed commands it had not run; under a bar of
  no `issue:` or `nit:` alone, that list beside no findings would have ended the review
  (dexpace/morphic#1522).
- **Probe.** The last round's report names no cell unreached or reopened.

## Unfinished gate or local runs leave their cell unreached
`unfinished-run-leaves-its-cell-unreached`

- **Rule.** The head's gate run is a cell; an unfinished CI or local run
  (`aidd:verifying-changes/references/toolchain.md#run-long-commands-in-the-background`) leaves its
  cell unreached,
  so the review has not ended. Read once at setup or hand-off with `--event pull_request`, never
  polling or waiting (`gh run watch`, `gh event listen`). Red is an `issue:`. Hand off running as
  `gate cell unreached: run <id> in progress` (local: unfinished, how far it got).
- **Why.** A gate run failed coverage while handed off running (dexpace/morphic#1977,
  dexpace/morphic#1981); a review stalled on local waits (dexpace/morphic#2201).
- **Probe.** `references/rounds.md#gate-run-by-workflow`'s command, at the head, in the report.

## Post a finding so that acting on it is safe
`posted-findings`

- **Rule.** When asked to post, write one comment per defect, naming the rule it breaks, and link
  code by full SHA, as a line on a moving branch drifts. Offer a committable suggestion only if it
  fixes the defect alone, passes the checks it touches and breaks no rule on the same act or
  construct: otherwise describe the fix.
- **Why.** A suggested Probe said to delete a hit in a commit body, which a pushed branch cannot do,
  and a suggested regex missed a generic no test row held (dexpace/morphic#1169).
- **Probe.** Apply each suggestion in a throwaway worktree, run the checks it touches, and give it
  `references/rounds.md#review-own-fixes`.
