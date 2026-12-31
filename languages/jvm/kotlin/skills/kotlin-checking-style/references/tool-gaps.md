# What detekt leaves to review

What a green detekt run does not say, for detekt 1.23. `<detekt config>` is the repository's detekt
configuration file. A rule here yields to the repository's own.

## Run detekt with types on a change, or hold its typed rules in review
`detekt-typed-rules-need-detektmain`

- **Rule.** Detekt's Gradle plugin puts only its `detekt` task in `check`, which runs without type
  resolution, so no rule needing types fires there: `UnsafeCallOnNullableType`, `VarCouldBeVal` and
  `HasPlatformType`, on by default, and `NamedArguments`, `NestedScopeFunctions`,
  `ElseCaseInsteadOfExhaustiveWhen` and `ForbiddenMethodCall`, off. Where `<gate>` runs no
  `detektMain`, run `./gradlew :<module>:detektMain` on each module a change touches, reading
  findings on its lines only, and hold those lines in review to each typed rule the configuration
  leaves off.
- **Why.** A build applying the plugin ran only its untyped task, so the typed rules held nothing,
  and issues ask for them (dexpace/java-sdk#511, dexpace/java-sdk#522).
- **Probe.** A `!!` planted in a throwaway worktree passes `./gradlew :<module>:detekt` and fails
  `./gradlew :<module>:detektMain`.

## Resolve each KDoc link in review where no Dokka run does
`kdoc-links-resolved-in-review`

- **Rule.** Dokka can fail on an unresolved `[symbol]` link. Where no module applies it nothing
  checks one, as the compiler ignores KDoc: each `[Name]` a change writes, and each left naming a
  declaration it renames or removes, is resolved in review, where `git grep -n -w '<Name>'` finds
  the declaration the code uses.
- **Why.** After a pagination change, KDoc still linked `[Page]` where `parse` returned `PageInfo`
  (dexpace/java-sdk#205, fixed by dexpace/java-sdk#207), and a KDoc linked a function nothing
  declares (dexpace/java-sdk#438); an issue asks to fail the build on one (dexpace/java-sdk#509).
- **Probe.** `git grep -n -i dokka -- '*.kts' '*.gradle' '*.toml' 'pom.xml' '**/pom.xml'` lists where
  Dokka is declared: with none, no module applies it.

## Hold a module whose build skips detekt to its rules in review
`detekt-skipped-modules-reviewed`

- **Rule.** A line a change adds to a module whose `detekt` task the build disables is held in
  review to detekt's defaults as the repository's configuration amends them, or checked by running
  detekt in a throwaway worktree with the module's disable block removed, reading findings on the
  change's lines only. Detekt 1.23 crashes on a JDK 25 or later toolchain, so run it on an earlier
  JDK.
- **Why.** Modules disabled detekt unconditionally for that crash, so it skipped them on CI's
  JDK 21 too, where it runs (dexpace/java-sdk#106, dexpace/java-sdk#326).
- **Probe.** Each such module's task prints `SKIPPED` in
  `./gradlew :<module>:detekt --console=plain`.

## Plant every suppression spelling detekt honours before trusting a replacement
`detekt-suppression-spellings`

- **Rule.** A grep or script replacing detekt's suppression handling
  (`aidd:reviewing-prs/references/testing.md#replacement-gate`) plants each spelling the pinned
  detekt-api's `isSuppressedBy` accepts, under `@Suppress` and `@SuppressWarnings`: the rule's id,
  `all` in any case, its rule set, `<RuleSet>.<Rule>`, `<RuleSet>:<Rule>`, each alias, each after a
  `detekt.` or `detekt:` prefix, quoted or in a raw string, in any argument, on each enclosing
  annotated element and the file. Plant each in a module detekt runs on
  (`references/tool-gaps.md#detekt-skipped-modules-reviewed`), beside one bare breach.
- **Why.** A grep for suppression comments missed spellings the linter it replaced honours
  (dexpace/morphic#836).
- **Probe.** `./gradlew :<module>:detekt` reports only the bare breach, and the new check refuses
  every plant.
