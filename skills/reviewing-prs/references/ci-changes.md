# CI, cache and scheduled-job changes

What a change to CI must show, since the pull request's own green run says little about the next
run, a cached one or a scheduled one.

## Simulate the runs a CI or cache change claims
`simulate-ci-runs`

- **Rule.** For a change to the CI workflows or to what the build caches, check each claim of what a
  run reuses, reruns or saves by simulating the runs: fresh clones, made with `git clone -n`, at one
  fixed path, the CI steps in order and a carried build cache, on base and head, quoting what the
  build reports as cached and reading which files each test opens, with a fixed environment. Steps
  reading a file's age take `references/ci-changes.md#age-based-step-at-mains-cadence`, jobs no pull
  request triggers `references/ci-changes.md#job-no-pull-request-triggers`.
- **Why.** Simulated runs found a test reading through `git` replay a stale pass once files were
  dated, the listing closing that gap with no test, and a CI step deleting nothing in its job
  (dexpace/morphic#1272, dexpace/morphic#1374).
- **Probe.** The report gives each claim beside its simulated runs' cached lines.

## Simulate a step that reads a file's age at the gap main's pushes keep
`age-based-step-at-mains-cadence`

- **Rule.** A step deciding by a file's age, such as a prune of the cache, is simulated at the gap
  between `main`'s pushes, from `git log --first-parent -40 --format=%ct "$main"`, as well as a
  long one, and each pull request's run reads a copy of the saved cache: a pull request never saves,
  and the build's own reads can move a live cache's times.
- **Why.** A prune by age, simulated three hours apart, kept the cache flat, and 40 minutes apart,
  near `main`'s median gap of 35, let it grow from 598 to 1280 MB, as the build tool moved an
  entry's time on a use only once it was over an hour old (dexpace/morphic#1373,
  dexpace/morphic#1559).
- **Probe.** The report gives each gap simulated beside the median measured.

## Read a real run for a job no pull request triggers
`job-no-pull-request-triggers`

- **Rule.** No pull request or simulation reaches a job only `schedule` or `workflow_dispatch`
  starts: a schedule runs the default branch's workflow, and a dispatch only a workflow the default
  branch holds. Say so, read a real run's log from a trial branch in its place
  (`gh run view <id> --log`) unless a step writes outside the run
  (`references/ci-changes.md#stub-a-job-that-writes-outside`), and hold each body sentence about the
  job to what predates that run.
- **Why.** A nightly job's PR cited a push run on a trial branch, and `gh run list` filtered to
  `--event schedule` printed none (dexpace/morphic#1382, dexpace/morphic#1606).
- **Probe.** `gh run view <id> --json event,headSha,headBranch`, beside the commits the branch
  gained after that run.

## Stub a job whose steps write outside the run instead of dispatching it
`stub-a-job-that-writes-outside`

- **Rule.** Do not dispatch a job for a review when any step writes outside the run (the issue
  tracker, a release, a cache). Extract its script and run it with the writing command stubbed, and
  state in the report which steps were simulated and which were read from a real run.
- **Why.** A PR added a nightly step and its tracker-writing report; its review ran the report
  script by hand with `gh` stubbed on four logs without touching the tracker (dexpace/morphic#1996,
  dexpace/morphic#2175).
- **Probe.** Extract the step's script from its workflow and run it with a stub `gh` printing its
  arguments on one log per outcome: each failure's reported title appears and no `gh` call reaches
  the tracker.
