# Consistency

The angle that holds the change to the ways the codebase already has, its idioms, vocabulary and
meanings, so a reader who knows one part reads the next without relearning. It loads
`aidd:checking-style`, which says where the repository departs from its style guide, and
`aidd:designing-code`. Consistency is the last tiebreaker of the repository's style order: matching
the code around it never defends what is unclear or wrong there.

1. For each construct the change writes (an error, a report, a builder, an option, a walk, a
   limit's charge, a test, a doc comment), find how the nearest code writes the same thing, in its
   package first, and hold the change to that idiom
   (`references/consistency.md#match-the-codebase`).
2. Hold each name to the one its package and the repository's normative documents give the same
   concept (a second name is a finding), and to its near-synonyms and the names bound to the same
   function type in every package (`references/consistency.md#one-shape-one-name`). Hold each rule
   a change writes into a document to every statement of the same rule elsewhere in the documents,
   found by the construct's vocabulary (`git grep -n '<construct>' -- <documents>`); a
   disagreement is an `issue:`.
3. Hold each meaning to the codebase's: what null, empty and absent say, what a severity does to a
   run, which error a misuse raises, what a builder validates and when, how an identifier is
   derived.
4. Sweep every name the change renames or deletes
   (`references/consistency.md#renamed-names-leave-no-trace`,
   `references/consistency.md#pattern-rename-rewrites-prose`).
5. For each skill rule the change adds, moves or rewords, read its heading and key against its
   Rule's scope and find what routes a reader to it, and hold each `SKILL.md` topic line the change
   shortens to every rule its file holds
   (`aidd:curating-skills/references/rule-format.md#heading-matches-the-rule`,
   `aidd:curating-skills/references/rule-format.md#each-rule-is-routed`).

The matrix is each construct and name the change writes, with the example it was held to, and each
skill rule it adds, moves or rewords, with what routes to it.

## Match the form and the meaning the codebase gives a construct
`match-the-codebase`

- **Rule.** For each name and construct the change writes, find the codebase's own, in its package
  first, and match both its form (the grammar its neighbours' names take, such as an adjective or
  predicate for a boolean and a verb for a mutator) and its meaning, as a name copying a
  neighbour's form but not its meaning misleads the reader who knows the package. A departure
  better by the repository's style order is argued in the PR, and the sites still written the old
  way are filed.
- **Why.** A PR's first names broke the grammar their neighbours set, among them a boolean
  field named as a verb where the package's booleans are adjectives or predicates
  (dexpace/morphic#562).
- **Probe.** For each new name, grep the package's names of the same kind and compare their form.

## Give one shape one name across packages, and a recurring function type a named type
`one-shape-one-name`

- **Rule.** For each function type a change writes, list the names the module binds it to, and read
  each name it declares against its near-synonyms in every package: functions taking the same
  parameters, named with a word of its family. One shape under several names is a finding, unless
  its sites mean different things
  (`aidd:designing-code/references/design-rules.md#share-only-what-means-the-same`): it takes one
  name, and a function type written out at several sites a named type. Sites the change does not
  need are filed, not renamed.
- **Why.** One lookup's function type was written out 25 times, under five names; later work added
  five more, each new only in its own package, and every check stayed green (dexpace/morphic#2396).
- **Probe.** Rank the function types the sources write out, then list each one's names and
  near-synonyms (`lookup|resolve|find|get`, `read|reader`).

## Sweep every renamed or deleted name from the code, not from memory
`renamed-names-leave-no-trace`

- **Rule.** Build the rename map from the code with git's word diff,
  `git diff --word-diff --word-diff-regex='[A-Za-z_][A-Za-z0-9_]*' "$b"...HEAD -- <source files>`,
  which prints a renamed identifier as `[-old-]{+new+}` and a deleted one as `[-old-]`, fields,
  methods and locals included, where a grep for deleted declarations lists only those. Sweep each
  old name across comments, documents and test names as
  `aidd:verifying-changes/references/sweep-every-site.md#sweep-old-name-after-rename-or-delete`
  greps it; search single English words per directory where they no longer name an identifier.
  Also apply `references/consistency.md#pattern-rename-rewrites-prose`.
- **Why.** A rename left an old name in an untouched file (dexpace/morphic#1725,
  dexpace/morphic#1727); another left one across 85 lines in 49 files and 22 test names while a
  grep for deleted declarations matched nothing (dexpace/morphic#2130, dexpace/morphic#2146).
- **Probe.** The word diff over the change prints each renamed identifier, and that rule's grep
  leaves no hit naming one.

## Check pattern renames in comments and wording sweeps in identifiers
`pattern-rename-rewrites-prose`

- **Rule.** For a rename applied by pattern, map each changed comment line back through the reverse
  rename: a line that no longer reads as before is prose the rename rewrote, especially for
  English-word identifiers (`at`, `body`, `page`, `step`). A wording sweep also greps the
  identifier spelling (`git grep -niE 'media ?type'` finds `MediaType` too), not prose alone.
- **Why.** A pattern rename of `at` to `place` rewrote three comment lines ("ended place,"), and a
  case-sensitive prose sweep for "referent has" missed a test named with `ReferentHasIt`
  (dexpace/morphic#1665, dexpace/morphic#2146).
- **Probe.** Reverse-map changed comment lines of a pattern rename, and run
  `git grep -niE '<word1> ?<word2>'` for wording sweeps.
