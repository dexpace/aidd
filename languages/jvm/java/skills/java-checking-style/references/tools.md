# What Java's tools leave to review

Defaults that make a check look stricter than it is. A rule here yields to the repository's own.

## Turn on javac's lint, or read for what it would say
`javac-lint-is-off-by-default`

- **Rule.** javac reports raw types, unchecked calls and deprecated APIs as a `Note:` naming the
  file and nothing else, unless run with `-Xlint`. Where the build passes no `-Xlint:all`, run it
  once on each module the change touches and read the findings on the change's lines; propose it
  with `-Werror` for a build whose tree is clean.
- **Why.** A file with a raw `List`, an unchecked `add` and two deprecated calls compiled with four
  notes and exit 0; `-Xlint:all -Werror` named five lines and failed
  (https://docs.oracle.com/en/java/javase/21/docs/specs/man/javac.html).
- **Probe.** `git grep -n 'Xlint' -- '*.gradle' '*.gradle.kts' 'pom.xml' '**/pom.xml'` shows what the
  build passes.

## Fail Checkstyle on warnings where its rules are warnings
`checkstyle-check-passes-warnings`

- **Rule.** Checkstyle's bundled `google_checks.xml` reports each breach as a warning, while the
  Maven goal `checkstyle:check` fails on errors alone. A build using it sets
  `<violationSeverity>warning</violationSeverity>`, or its breaches are review's. Gradle's
  `checkstyleMain` prints warnings and passes, unless `maxWarnings = 0`.
- **Why.** A file with an unbraced `if` and wrong indentation gave
  `You have 0 Checkstyle violations`; with the severity set to warning, the same file gave 9 and
  failed the build (https://maven.apache.org/plugins/maven-checkstyle-plugin/check-mojo.html).
- **Probe.** `mvn checkstyle:check -Dcheckstyle.violationSeverity=warning` on a planted breach
  fails.
