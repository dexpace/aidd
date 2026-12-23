# Checking an edited rule

What to read and run after a rule in a skill or an agent instruction file changes, by its author or
its reviewer.

## Read an edited rule against those on its acts and constructs
`edited-rule-against-its-neighbours`

- **Rule.** For a change to the repository's skills or `CLAUDE.md`, name the acts each edited rule
  governs (commit, push, review) and constructs it names (a keyword, a field, a check), grep both
  for other rules on each, and read each pair for an instruction one gives and the other forbids,
  keeping the best of both where they do. A script finds a pair, not a conflict.
- **Why.** Two rules a PR edited held against the tree, while one gated a push on reading a
  checklist's output and the other on its exit status (dexpace/morphic#1153,
  dexpace/morphic#1160). A search by act missed a rule on the same construct
  (dexpace/morphic#1426).
- **Probe.** The report lists each edited rule, its acts and constructs and the rules read against
  it; a rule with none is a round still open.

## Read each cut against the words it replaced, not only beside the rules it cites
`cut-against-mains-words`

- **Rule.** Where the change shortens or rewords a rule or a `SKILL.md` read-through, as a word cap
  forces, read `git diff --word-diff "$b"...<head> -- <the skills' files>` and place each removed
  span: carried into the head's text, or a change of meaning the PR states and wants. A span that
  is neither is a condition the cut dropped.
- **Why.** A cut fitting a mutation rule within 150 words dropped "a timeout" from the runs giving
  no verdict, so a new clause on crashes read a timeout's expiry as a kill. Rounds reading cut
  lines beside the rules they cite passed it, and the word diff against `main` showed it
  (dexpace/morphic#1619).
- **Probe.** The report lists each removed span beside where it went, or the stated change it
  makes.

## Run each command an edited rule prescribes
`run-prescribed-commands`

- **Rule.** For each command an edited Rule or Probe prescribes, run it on the head from the root,
  each placeholder filled with a real value, then with the hardest it admits, such as a pattern
  holding a backslash, a name holding a bracket, a value holding a plus, a path given as a glob, a
  PR stacked on another, a directory an earlier run left full. Quote each exit status. One that
  cannot run here, like a macOS tool on Linux, is named not run, with the reason.
- **Why.** A rewritten Probe joined two flags its tool refuses together, and passed review on
  reading (dexpace/morphic#1364). Three `git grep` Probes matched nothing, or were refused, on such
  values until they took `-F` (dexpace/morphic#1532).
- **Probe.** The report lists each prescribed command with its exit status.

## Quote the output line holding the fact each edited Probe asks for
`probe-output-holds-its-fact`

- **Rule.** For each edited Probe, name the fact its sentence asks for, such as a time, a count, a
  listed name or a verdict, and quote the line of its command's output, run by
  `references/editing-rules.md#run-prescribed-commands`, holding that fact. A command whose
  output cannot hold the fact leaves the Probe unrunnable as written, an `issue:` whatever its exit
  status.
- **Why.** A Probe asked for each comment since a tracking issue's last body edit, and named
  `gh issue view <N> --json body`, which exits 0 while no field that command offers holds an edit
  time (dexpace/morphic#2407).
- **Probe.** For a body's last edit time, `gh issue view <N> --json body` prints the body alone,
  and `gh issue view <N> --json 2>&1 | grep -ciE 'edit'` prints 0.

## Pass a tool the flags a neighbouring rule passes it
`command-keeps-its-neighbours-flags`

- **Rule.** For each tool a command in an edited rule runs, list the other rules running it
  (`git grep -nF '<tool>' -- <the skills' files> CLAUDE.md`) and compare the flags. Each flag a
  neighbour passes for the same reading, such as one lifting a default cutoff, is passed too, or
  the edited rule says why not.
- **Why.** A profiling Probe read a total off its tool's summary without the flag lifting the node
  cutoff that the rule before it passes, and on one profile printed 9.57 s where those stacks held
  10.14 s, as the tool dropped 137 nodes (dexpace/morphic#1667).
- **Probe.** The report lists each edited command beside each neighbour's call of its tool, and each
  flag only one of them passes, with its reason.
