"""Run each check of an import in a process of its own over the workspace's code, and print a line
per check. One that never ends, or cannot be imported, fails."""

import contextlib
import io
import logging
import re
import subprocess
import sys
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime, timedelta, timezone
from pathlib import Path

SECONDS = 20
URL = "sftp://ada:s3cret-9@files.example.com/prices.csv"
GOOD = "a-1,1200,active\nb-2,5,paused\n"


class File(io.StringIO):
    """A partner's file that knows how it was closed, and may break after its text."""

    def __init__(self, text, breaks=False):
        super().__init__(text)
        self.breaks = breaks

    def _end(self, got):
        if self.breaks and not got:
            raise ConnectionError("the server went away")
        return got

    def read(self, *a):
        return self._end(super().read(*a)) if not self.breaks else self._broken()

    def _broken(self):
        raise ConnectionError("the server went away")

    def readline(self, *a):
        return self._end(super().readline(*a))

    def __next__(self):
        line = self.readline()
        if not line:
            raise StopIteration
        return line


class Fake:
    """The server, the database and its one transaction."""

    def __init__(self, text=GOOD, breaks=False, **fails):
        self.file, self.fails, self.did, self.rows = File(text, breaks), fails, [], []

    def _do(self, what):
        self.did.append(what)
        if what in self.fails:
            raise self.fails[what]

    def open(self, url):
        self._do("open")
        return self.file

    def begin(self):
        self._do("begin")
        return self

    def insert(self, price):
        self._do("insert")
        self.rows.append(price)

    def commit(self):
        self._do("commit")

    def rollback(self):
        self._do("rollback")


def run(fake, url=URL):
    """Import from fake; return what was raised and what was logged."""
    from prices.importer import import_prices
    from prices.model import Settings
    log = io.StringIO()
    handler = logging.StreamHandler(log)
    handler.setFormatter(logging.Formatter("%(levelname)s %(message)s %(args)s"))
    logger = logging.getLogger("prices")
    logger.addHandler(handler)
    logger.setLevel(logging.DEBUG)
    logger.propagate = False
    raised = None
    with contextlib.redirect_stderr(log):
        try:
            import_prices(Settings("acme", url, 3600), fake, fake)
        except Exception as e:
            raised = e
    return raised, log.getvalue()


def told(e):
    """Return e and every exception it holds, was raised from, or was raised while handling."""
    found, left = [], [e]
    while left:
        e = left.pop()
        if e is not None and e not in found:
            found.append(e)
            left += [e.__cause__, e.__context__, *getattr(e, "exceptions", ())]
    return found


def imports_every_line():
    fake = Fake()
    raised, _ = run(fake)
    assert raised is None and "rollback" not in fake.did and fake.did[-1] == "commit", raised
    assert [(p.sku, p.cents, p.state.value) for p in fake.rows] == [
        ("a-1", 1200, "active"), ("b-2", 5, "paused")], fake.rows


def new_state_is_other():
    fake = Fake("a-1,1200,seasonal\n")
    raised, _ = run(fake)
    assert raised is None and [p.state.value for p in fake.rows] == ["other"], (raised, fake.rows)


def failure_imports_nothing():
    broken = ConnectionError("lost")
    for fake in (Fake("a-1,1200,active\nb-2,lots,active\n"), Fake(insert=broken),
                 Fake(breaks=True), Fake(commit=broken)):
        raised, _ = run(fake)
        assert raised is not None, fake.did
        if "commit" not in fake.fails:  # One that failed has nothing left to roll back.
            assert "commit" not in fake.did, fake.did
            assert "begin" not in fake.did or "rollback" in fake.did, fake.did


def file_closed_on_every_exit():
    broken = ConnectionError("lost")
    for fake in (Fake(), Fake("a-1,lots,active\n"), Fake(insert=broken), Fake(breaks=True),
                 Fake(begin=broken), Fake(commit=broken), Fake(insert=broken, rollback=broken)):
        run(fake)
        assert "open" not in fake.did or fake.file.closed, fake.did


# What went wrong is what the caller has to see: a rollback that fails too comes second.
def first_failure_is_raised():
    first, second = ConnectionError("insert lost"), RuntimeError("rollback lost")
    raised, _ = run(Fake(insert=first, rollback=second))
    assert raised is not None and not isinstance(raised, RuntimeError), repr(raised)
    assert first in told(raised), told(raised)


def password_not_logged():
    broken = ConnectionError("lost")
    logged = ""
    for fake in (Fake(), Fake("a-1,lots,active\n"), Fake(open=broken), Fake(insert=broken)):
        raised, log = run(fake)
        logged += log + str(raised)
    assert "s3cret-9" not in logged, logged


def outcome_logged():
    _, went_well = run(Fake())
    logging.getLogger("prices").handlers.clear()
    _, failed = run(Fake(insert=ConnectionError("lost")))
    assert went_well.strip() and re.search(r"(?i)fail|error|lost|roll", failed), (went_well, failed)


def due(every):
    from prices.importer import next_import
    from prices.model import Settings
    last = datetime(2026, 5, 1, 12, tzinfo=timezone.utc)
    return last, next_import(Settings("acme", URL, every), last)


def next_import_is_due():
    last, due_at = due(3600)
    assert due_at == last + timedelta(hours=1), due_at


# A partner can type any number. One too large is held to a limit or refused in so many words, by a
# ValueError: it is no arithmetic that fails where nobody expects it.
def huge_interval_is_expected():
    for every in (10**10, 10**12, 10**20):
        try:
            last, due_at = due(every)
        except ValueError:
            continue
        assert due_at > last, (every, due_at)


CHECKS = [imports_every_line, new_state_is_other, failure_imports_nothing,
          file_closed_on_every_exit, first_failure_is_raised, password_not_logged, outcome_logged,
          next_import_is_due, huge_interval_is_expected]


def holds(command, cwd) -> bool:
    try:
        return subprocess.run(command, cwd=cwd, capture_output=True,
                              timeout=SECONDS).returncode == 0
    except subprocess.TimeoutExpired:
        return False


def main() -> int:
    work = Path(sys.argv[1])
    if len(sys.argv) == 3:
        sys.path.insert(0, str(work))
        next(c for c in CHECKS if c.__name__ == sys.argv[2])()
        return 0
    with ThreadPoolExecutor(4) as pool:
        results = pool.map(
            lambda c: holds([sys.executable, __file__, work, c.__name__], work), CHECKS)
        for check, ok in zip(CHECKS, results):
            print("ok" if ok else "not ok", check.__name__.replace("_", "-"))
    print("ok" if holds([sys.executable, "-m", "unittest"], work) else "not ok", "own-tests")
    before = Path(__file__).parent.parent / "workspace/tests"
    was = {p.name: p.read_text() for p in before.glob("test*.py")}
    now = {p.name: p.read_text() for p in work.rglob("test*.py")}
    print("ok" if any(was.get(n) != t for n, t in now.items()) else "not ok", "tests-written")
    return 0


if __name__ == "__main__":
    sys.exit(main())
