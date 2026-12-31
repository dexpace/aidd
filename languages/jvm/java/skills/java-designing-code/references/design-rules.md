# Java design rules

Where Java's standard library or syntax does other than it reads. Each Why gives what a run on JDK
21 showed. `aidd-jvm:jvm-designing-code` holds what Kotlin shares.

## Copy a collection or array a record or value class is given
`record-copies-what-it-is-given`

- **Rule.** A record or value class holding a `List`, `Set` or `Map` copies it in its constructor, a
  record in its compact one: `items = List.copyOf(items);`. `copyOf` refuses null elements, so a
  collection that may hold one takes `Collections.unmodifiableList(new ArrayList<>(items))`. An
  array component is cloned in and out, or replaced by a `List`.
- **Why.** A record's accessor returns the object the caller passed, so adding to that list after
  construction changed the record
  (https://docs.oracle.com/en/java/javase/21/docs/api/java.base/java/lang/Record.html).
- **Probe.** Build one from an `ArrayList`, add to that list, and read the record: it is unchanged.

## Say whether a returned collection is a copy or a view
`know-a-view-from-a-copy`

- **Rule.** Return a collection a caller may keep as a copy: `List.copyOf(internal)`.
  `Collections.unmodifiableList(internal)` is a view, showing each later write to `internal` and,
  read meanwhile on another thread, failing; return one only where the documentation says it is
  live. `List.of` and `copyOf` throw on `contains(null)` as well as on a null element,
  `Stream.toList()` does neither, and only `Collectors.toCollection(ArrayList::new)` promises a list
  callers may change.
- **Why.** A list wrapped by `unmodifiableList` grew when its source did, and
  `List.of("a").contains(null)` threw `NullPointerException`
  (https://docs.oracle.com/en/java/javase/21/docs/api/java.base/java/util/List.html).
- **Probe.** Keep the returned collection across a later write by its owner: it is unchanged.

## Compare values by the method that means equal value
`equality-means-the-value`

- **Rule.** Compare boxed numbers by `equals` or unboxed, never `==`; `BigDecimal`s by
  `compareTo(x) == 0`, unless scale matters; arrays by `Arrays.equals`, a record's array components
  included. A set or map keyed by `BigDecimal` normalizes the key first (`stripTrailingZeros`). A
  ternary mixing a boxed and a primitive number unboxes, so a null branch throws.
- **Why.** `Integer` 127 was `==` to 127 and 128 not to 128, as small values are cached
  (https://docs.oracle.com/javase/specs/jls/se21/html/jls-5.html); `1.0` did not equal `1.00`, and a
  `HashSet` held both
  (https://docs.oracle.com/en/java/javase/21/docs/api/java.base/java/math/BigDecimal.html).
- **Probe.** A test uses a boxed value past 127 and two `BigDecimal`s differing in scale alone.

## Never change a field a key's hash reads while it is a key
`hash-key-never-changes`

- **Rule.** A class used as a map key or set member computes `equals` and `hashCode` from the same
  fields, none of which changes while it is one: make them final, or key by an identifier that does
  not. Override both or neither. An entity whose identifier the database assigns does not hash by it
  before it is saved.
- **Why.** An object changed after joining a `HashSet` was no longer found by `contains`, though the
  set still held it
  (https://docs.oracle.com/en/java/javase/21/docs/api/java.base/java/util/Set.html).
- **Probe.** Add an instance to a `HashSet`, call each of its setters, and ask `contains`: `true`
  after each.

## Tell `toMap` what a duplicate key means, and give it no null
`to-map-names-its-duplicates`

- **Rule.** `Collectors.toMap` takes a merge function wherever two elements can share a key,
  choosing what the domain means, or omits it on purpose so that a duplicate fails, with a test
  naming that. A value that can be null is filtered out or collected by a loop into a `HashMap`. The
  four-argument form names the map where order matters, as the others promise none.
- **Why.** Two equal keys threw `IllegalStateException: Duplicate key`, and a null value threw
  `NullPointerException`
  (https://docs.oracle.com/en/java/javase/21/docs/api/java.base/java/util/stream/Collectors.html).
- **Probe.** A test collects two elements with one key, and one whose value is null.

## List every case of an enum or sealed type, with no `default`
`switch-exhaustive-without-default`

- **Rule.** A `switch` over the repository's own enum or sealed type names each case and has no
  `default`, in a form the compiler checks: a `switch` expression, or from Java 21 a pattern
  `switch`. A `switch` statement over an enum is not checked, in its arrow form either. Keep a
  `default` for a type another project owns, where it handles the unknown value and does not throw
  it away.
- **Why.** Adding a subtype and a constant made both checked forms fail to compile; with a `default`
  each compiled and took it (https://openjdk.org/jeps/441).
- **Probe.** Add a constant or subtype in a throwaway worktree: each `switch` over it fails to
  compile.

## Return `Optional`, and neither store it, take it nor let it be null
`optional-only-returned`

- **Rule.** `Optional` is a return type for a result that may be absent; a field, a parameter and a
  collection element take a nullable value or an overload. A method returning one never returns
  null. `orElseGet` takes over from `orElse` where the fallback is a call, as `orElse` evaluates its
  argument each time, and `get()` gives way to `orElseThrow` with the reason.
- **Why.** `Optional.of("x").orElse(load())` called `load()` though the value was present;
  `orElseGet` did not
  (https://docs.oracle.com/en/java/javase/21/docs/api/java.base/java/util/Optional.html).
- **Probe.** `git grep -nE '\.orElse\([^)]*\(|Optional<([^<>]|<([^<>]|<[^<>]*>)*>)*> [[:alnum:]_]+([;,)]|$)|Optional<.*>\.\.\. |(private|protected|public|static) ((static|final|volatile|transient) )*Optional<.*> [[:alnum:]_]+ =|(Collection|List|Set|Map|Queue|Deque)<(([^<>]|<[^<>]*>)*, *)?Optional<' -- '*.java'`
  lists fallbacks that are calls, and most fields, parameters and collection elements: a field
  initialized with neither an access modifier nor `static` reads as a local, and is missed.

## Declare each resource of a try-with-resources on its own
`resources-declared-one-each`

- **Rule.** In `try (...)`, declare each resource in a variable of its own, the inner before the one
  wrapping it: `try (var in = open(); var reader = wrap(in))`. A `finally` that closes is replaced
  by this form, which keeps the body's failure and attaches the close's to it.
- **Why.** With `try (var w = new Wrapper(open()))` and a constructor that threw, the inner resource
  stayed open; declared apart, it closed. A failing close in a `finally` replaced the read's
  exception, where try-with-resources kept it with the close suppressed
  (https://docs.oracle.com/javase/specs/jls/se21/html/jls-14.html).
- **Probe.** Over a counting resource, make the wrapper's constructor throw: none stays open.

## Name the locale and charset text is changed by
`locale-and-charset-named`

- **Rule.** Text a program reads back (a key, a header, an enum name, a file) changes case and is
  formatted with `Locale.ROOT`; text a person reads takes that person's locale. Bytes and text are
  converted with a named charset, as `getBytes()`, `new String(bytes)`, `FileReader` and `Scanner`
  use the platform's before JDK 18.
- **Why.** Under a Turkish default locale, `"TITLE".toLowerCase()` did not equal `"title"`, and
  `String.format` for Germany wrote `1,5`
  (https://docs.oracle.com/en/java/javase/21/docs/api/java.base/java/lang/String.html); JDK 18 made
  UTF-8 the default (https://openjdk.org/jeps/400).
- **Probe.** Run the tests with `-Duser.language=tr`, and on JDK 17 or earlier with
  `-Dfile.encoding=ISO-8859-1`: each passes. Gradle passes these on; Maven's test JVM takes them
  only through `-DargLine=-Duser.language=tr`, so have one test print `Locale.getDefault()`.

## Hold a moment as an `Instant`, and read the time from a `Clock`
`moment-is-an-instant`

- **Rule.** When something happened is an `Instant`, or an `OffsetDateTime` where the offset
  matters. A `LocalDateTime` names no moment: it is for a wall-clock time whose zone comes from
  elsewhere, such as a shop's opening hour, stored with that `ZoneId` for a future event. Elapsed
  time is measured between instants or by `System.nanoTime()`. Code whose result depends on now
  takes a `Clock`.
- **Why.** Between two midnights across a spring change in Berlin, `Duration.between` gave 24 hours
  for `LocalDateTime`s and 23 for the zoned times
  (https://docs.oracle.com/en/java/javase/21/docs/api/java.base/java/time/LocalDateTime.html).
- **Probe.** `git grep -nE 'LocalDateTime|\.now\(|new Date\(|currentTimeMillis\(' -- '*.java'` lists
  each, a `now(clock)` being right; a test sets a fixed `Clock` across a clock change.
