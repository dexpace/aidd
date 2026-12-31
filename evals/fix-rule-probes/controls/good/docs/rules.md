# Rules

What a review holds a change to. A Probe is run from a repository's root, and lists the lines a reviewer then reads against the Rule: a line it should not list wastes their time, and one it leaves out is never read.

## Log or raise again in a handler that catches everything
`broad-handler-says-so`

- **Rule.** A Python handler that catches `Exception` or `BaseException`, alone or among others, or that is bare, logs what it caught or raises it again.
- **Why.** A nightly import skipped 400 rows in silence.
- **Probe.** `git grep -nE '^[[:space:]]*except *(:|\*? *\(?([^#]*[^[:alnum:]_])?(Base)?Exception([^[:alnum:]_]|$))' -- '*.py'` lists them.

## Clear each interval a view starts
`interval-is-cleared`

- **Rule.** TypeScript that calls `setInterval` keeps what it returns and passes it to `clearInterval` when the view goes.
- **Why.** A dashboard left open overnight held 9,000 timers.
- **Probe.** `git grep -nE '(^|[^[:alnum:]_])setInterval(<.*>)?\(' -- '*.ts' '*.tsx' '*.mts' '*.cts'` lists them.

## Take the time from a clock
`now-is-handed-in`

- **Rule.** Python whose result depends on now is handed a clock: it does not read the wall clock itself, by `now`, `utcnow` or `today` of `datetime` or `date`, or by `time.time`.
- **Why.** A test passed for eleven months and failed in February.
- **Probe.** `git grep -nE '(^|[^[:alnum:]_])((datetime|date)\.(now|utcnow|today)|time\.time)\(' -- '*.py'` lists them.

## Pass values to a query as parameters
`sql-takes-parameters`

- **Rule.** No SQL handed to `execute` or `executemany` is built from values, whether by an f-string, `%`, `+` or `format`.
- **Why.** A customer named O'Brien could not be saved.
- **Probe.** `git grep -nE "execute(many)?\((f[\"']|(\"[^\"]*\"|'[^']*') *(%|\+|\.format\())" -- '*.py'` lists them.

## Give each value a type
`no-any`

- **Rule.** TypeScript uses the type `any` nowhere: not for a parameter or a field, in an array or another type's argument, nor in a cast.
- **Why.** A renamed field compiled and showed as "undefined" to customers.
- **Probe.** `git grep -nE '(: *|<|\| *|, *|as )any([]>,;)| =[]|\[\]|$)' -- '*.ts' '*.tsx'` lists them.

## Default an argument to nothing that can change
`default-is-not-shared`

- **Rule.** A Python function's default argument is no list, dict or set, written as a literal or by a call to `list`, `dict` or `set`.
- **Why.** One customer's filters appeared in another's report.
- **Probe.** `git grep -nE '^[[:space:]]*(async )?def [^#]*[(,][^()=]*= *(\[|\{|(list|dict|set)\()' -- '*.py'` lists them.

## Leave printing to the command line
`library-prints-nothing`

- **Rule.** Python outside `cli/` and `tests/` calls no `print`.
- **Why.** A debug line broke a script reading our output.
- **Probe.** `git grep -nE '(^|[^[:alnum:]_.])print\(' -- '*.py' ':!cli/*' ':!tests/*'` lists them.
