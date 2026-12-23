# JVM doc claims

How a doc's sample is checked on the JVM. The rule narrows
`aidd:verifying-changes/references/claims.md#doc-code-obeys-own-rules`.

## Compile a Java sample through the task that compiles Java
`java-sample-in-a-java-source-set`

- **Rule.** A Java code block in a doc is checked by putting it in `<module>/src/test/java` in a
  throwaway worktree and running `./gradlew :<module>:testClasses` with the module's lint tasks:
  `compileTestKotlin` compiles no Java, so a run of it alone passes a Java sample that does not
  compile.
- **Why.** Exemplars that do not compile or use the forms the guide bans teach the wrong thing
  (dexpace/morphic#760, dexpace/morphic#315).
- **Probe.** A planted type error in the sample fails `:<module>:compileTestJava`, which
  `testClasses` runs, and passes `:<module>:compileTestKotlin`.
