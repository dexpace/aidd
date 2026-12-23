# What detekt leaves to review

The parts of a `kotlin` or `kotlin-jvm` rule that the build's tools do not hold, so review holds
them by `aidd:checking-style/references/enforcement.md#tool-holds-what-a-plant-fails`. A number
such as 10.6 is a rule of the `kotlin` guide, and one such as kotlin-jvm 8.10 a rule of the
`kotlin-jvm` guide. `<detekt config>` is the repository's detekt configuration file. A rule here
yields to the repository's own.

## Hold to their chapters in review the rules detekt's defaults keep off
`detekt-rules-off-in-review`

- **Rule.** Detekt's defaults keep off rules the guide's Enforcement lines name:
  `GlobalCoroutineUsage` (9.1), `DataClassShouldBeImmutable` (6.1), `OptionalUnit` (5.12),
  `BracesOnIfStatements` (1.9 names `MandatoryBracesIfStatements`, which detekt 1.23.6 no longer
  ships), `ForbiddenImport` (kotlin-jvm 5.3), and those that need types too
  (`references/tool-gaps.md#detekt-typed-rules-need-detektmain`). A line a change adds is held to
  each in review, unless the repository's configuration turns it on and a plant fails `<gate>`.
- **Why.** A build applied the detekt plugin on detekt's defaults, so none of them ran, and issues
  ask to turn them on (dexpace/java-sdk#511, dexpace/java-sdk#522).
- **Probe.** `grep -nE -A1 'GlobalCoroutineUsage:|DataClassShouldBeImmutable:|OptionalUnit:|BracesOnIfStatements:|ForbiddenImport:' <detekt config>`
  prints `active: true` under each rule the build holds.

## Run detekt with types on a change, or hold its typed rules in review
`detekt-typed-rules-need-detektmain`

- **Rule.** Detekt's Gradle plugin puts only its `detekt` task in `check`, which runs without type
  resolution, so no rule needing types fires there: `UnsafeCallOnNullableType` (3.2),
  `VarCouldBeVal` (4.1) and `HasPlatformType` (kotlin-jvm 1.6), on by default, and
  `NamedArguments` (5.4), `NestedScopeFunctions` (5.7), `ElseCaseInsteadOfExhaustiveWhen` (8.6) and
  `ForbiddenMethodCall` (9.13, kotlin-jvm 2.6, 6.3, 6.8), off. Where `<gate>` runs no `detektMain`,
  run `./gradlew :<module>:detektMain` on each module a change touches, reading findings on its
  lines only, and hold those lines in review to each typed rule the configuration leaves off.
- **Why.** A build applying the plugin ran only its untyped task, so the typed rules held nothing,
  and issues ask for them (dexpace/java-sdk#511, dexpace/java-sdk#522).
- **Probe.** A `!!` planted in a throwaway worktree passes `./gradlew :<module>:detekt` and fails
  `./gradlew :<module>:detektMain`.

## Count a function's lines as rule 1.5 does, whatever detekt's threshold
`function-length-sixty-in-review`

- **Rule.** Rules 1.5 and 5.1 cap a function at 60 lines through detekt's `LongMethod` at 60, its
  default. `LongMethod` counts lines of code alone, uncounting the blank and comment lines rule
  1.5's step 3 counts bar KDoc, reports only at its threshold and over, and a configuration may
  raise the threshold: hold a function a change adds or grows to 60 lines counted as rule 1.5
  counts, in review.
- **Why.** A configuration set the threshold to 80, so a 71-line function passed detekt while the
  org's Kotlin digest called the cap tool-enforced (dexpace/java-sdk#517).
- **Probe.** `grep -n -A2 'LongMethod:' <detekt config>` prints the threshold the build holds, a
  function planted in a throwaway worktree at one line of code past it failing
  `./gradlew :<module>:detekt`.

## Hold a public declaration's KDoc to rule 14.1 in review
`kdoc-in-review`

- **Rule.** Rule 14.1 gives every `public` symbol KDoc, through detekt's
  `UndocumentedPublicFunction` and `UndocumentedPublicClass` at error. Detekt ships those and
  `UndocumentedPublicProperty` off, so unless the repository's configuration turns them on, a
  public class, function or property a change adds without KDoc is held to the rule in review.
- **Why.** A build on detekt's defaults kept them off, and an issue asks to turn them on
  (dexpace/java-sdk#519).
- **Probe.** `grep -n -A1 'UndocumentedPublic' <detekt config>` prints `active: true` under each
  the build holds.

## Resolve each KDoc link in review where no Dokka run holds rule 14.9
`kdoc-links-resolved-in-review`

- **Rule.** Rule 14.9's Enforcement line has Dokka fail on an unresolved `[symbol]` link. Where no
  module applies Dokka nothing checks one, as the compiler ignores KDoc: each `[Name]` a change
  writes, and each left naming a declaration it renames or removes, is resolved in review, where
  `git grep -n -w '<Name>'` finds the declaration the code uses.
- **Why.** After a pagination change, KDoc still linked `[Page]` where `parse` returned `PageInfo`
  (dexpace/java-sdk#205, fixed by dexpace/java-sdk#207), and a KDoc linked a function nothing
  declares (dexpace/java-sdk#438); an issue asks to fail the build on one (dexpace/java-sdk#509).
- **Probe.** `git grep -n -i dokka -- '*.kts' '*.toml'` prints nothing where no module applies it.

## Hold a module whose build skips detekt to its rules in review
`detekt-skipped-modules-reviewed`

- **Rule.** Rule 1.1 has CI run detekt on every module. A line a change adds to a module whose
  `detekt` task the build disables is held in review to detekt's defaults as the repository's
  configuration amends them, or checked by running detekt in a throwaway worktree with the
  module's disable block removed, reading findings on the change's lines only. Detekt 1.23 crashes
  on a JDK 25 or later toolchain, so run it on an earlier JDK.
- **Why.** Modules disabled detekt unconditionally for that crash, so it skipped them on CI's
  JDK 21 too, where it runs (dexpace/java-sdk#106, dexpace/java-sdk#326).
- **Probe.** Each such module's task prints `SKIPPED` in
  `./gradlew :<module>:detekt --console=plain`.
