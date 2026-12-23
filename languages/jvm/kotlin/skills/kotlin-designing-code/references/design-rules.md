# Kotlin design rules

Where Kotlin does other than it reads. `aidd-jvm:jvm-designing-code` holds what Java shares.

## Put in a data class's constructor only what its equality, copy and text should read
`data-class-reads-its-constructor`

- **Rule.** A data class generates `equals`, `hashCode`, `toString` and `copy` from its primary
  constructor's properties, private ones included, and from no other. A property that is part of the
  value goes there; one declared in the body is left out of equality and lost by `copy`. An array
  property is compared by identity, so take a `List` or write `equals`. Make each property a `val`.
- **Why.** Two values differing in a body property were equal, `copy()` dropped it, two values
  holding equal `ByteArray`s were not, and `toString` printed a `private val token`
  (https://kotlinlang.org/docs/data-classes.html).
- **Probe.** `git grep -n -A12 'data class' -- '*.kt'` shows each `var`, array and body property.

## Declare the type of a value that comes from Java
`platform-type-gets-a-declared-type`

- **Rule.** A value a Java call returns without a nullness annotation has a platform type, which the
  compiler lets through as nullable and not. Declare it where it enters: `val name: String? =` where
  the library can return null, `val name: String =` where its documentation rules null out, which
  fails there rather than later. A public function returning one declares its return type.
- **Why.** `val p = System.getProperty("absent")` held null with no warning and failed only when
  passed on; declared `String`, it failed at the call, naming it
  (https://kotlinlang.org/docs/java-interop.html).
- **Probe.** Run detekt's `HasPlatformType` with types, or list the change's calls into Java and
  read each inferred type.

## Attach a suppressed failure through Kotlin's extension, never the JDK member's reference
`add-suppressed-skips-self`

- **Rule.** Attach a secondary failure
  (`aidd:designing-code/references/boundaries.md#secondary-failure-keeps-the-original`) by calling
  `t.addSuppressed(x)`, Kotlin's extension that skips `x === t`, never through the reference
  `t::addSuppressed`, the JDK member that throws on self-suppression.
- **Why.** A retry step's `exception::addSuppressed` threw on a reused exception
  (dexpace/java-sdk#222, dexpace/java-sdk#508).
- **Probe.** `git grep -n '::addSuppressed' -- ':(glob)**/src/main/**'` lists none; a cleanup that
  throws the in-flight instance leaves the original surfacing.
