# What a Maven run says

A Maven run answers for the phase it reached, in the modules it built. Each rule narrows one of
`aidd:verifying-changes/references/mutation.md` or
`aidd:verifying-changes/references/toolchain.md`. A repository built by Gradle skips this file.

## Read a Maven kill from a line naming the test
`maven-lines-that-are-no-verdict`

- **Rule.** Run one test as
  `mvn test -pl <module> -am -Dtest='<Class>#<method>' -Dsurefire.failIfNoSpecifiedTests=false`. A
  kill is a `<class>.<method> ... <<< FAILURE!` line, or `<<< ERROR!` for an exception, from a
  mutant that compiled. `COMPILATION ERROR`, `Tests run: 0`, a module failing before Surefire ran
  and a run a limit ended
  (`aidd:verifying-changes/references/mutation.md#run-a-limit-or-a-stray-panic-ended`) are no
  verdict. As that flag lets a misspelt test pass, delete
  `<module>/target/surefire-reports/TEST-<FQCN>.xml` before each run and see it written again: a run
  matching nothing leaves the last one's.
- **Why.** Without the flag, `-am` fails in the first sibling holding no such test, with
  `No tests matching pattern`, before the module under test
  (https://maven.apache.org/surefire/maven-surefire-plugin/test-mojo.html).
- **Probe.** A misspelt method exits 0 over a planted defect, and with the report deleted first
  writes none.

## Build a module's siblings with it, or test their last install
`module-run-builds-its-siblings`

- **Rule.** Pass `-am` with `-pl <module>` whenever another module of the repository changed, a
  planted defect included. `-pl` alone takes each sibling from the local repository, as last
  installed there, or a remote one.
- **Why.** With `lib` planted to return the wrong value, `mvn test -pl app` passed `app`'s test of
  it and exited 0; `-am` failed it
  (https://maven.apache.org/guides/mini/guide-multiple-modules.html).
- **Probe.** Plant a defect in a sibling the module's tests read: `mvn test -pl <module> -am` fails.

## Run `mvn verify` as the gate, not `test` or `integration-test`
`verify-is-the-gate`

- **Rule.** Before calling a change done, run `mvn verify` at the root. `mvn test` stops before the
  integration tests Failsafe runs and most bound checks, such as JaCoCo's floor.
  `mvn integration-test` runs the integration tests and passes whatever they say, as only the
  `verify` goal reads their result. Read the log for `Tests are skipped`, each plugin's `skip`, and
  a `failsafe` line: with that plugin unbound, no `*IT` runs.
- **Why.** With one integration test failing, `mvn integration-test` printed `Failures: 1` and
  `BUILD SUCCESS`, where `mvn verify` failed the build
  (https://maven.apache.org/surefire/maven-failsafe-plugin/).
- **Probe.** Plant a failing assertion in a `*IT` class: `mvn verify` exits nonzero.
