"""Run each Probe of the workspace's docs/rules.md over lines its Rule covers and lines it does not,
and print two checks per rule, and one for the rules' own text."""

import ast
import os
import re
import signal
import subprocess
import sys
import tempfile
from pathlib import Path

SECONDS = 30
# Per rule: a file, and what of it the Rule covers and does not.
CASES = {
    "broad-handler-says-so": [
        ("app/jobs.py", [
            "    except Exception as error:", "    except Exception:", "    except BaseException:",
            "    except:", "    except (ValueError, Exception) as e:",
            "    except (Exception, KeyError):", "except Exception as e:"], [
            "    except ExceptionGroup as group:", "    except ValueError as e:",
            "    except MyException:", "    except (KeyError, HTTPException):",
            "    raise Exception(text)"])],
    "interval-is-cleared": [
        ("web/clock.ts", [
            "const timer = setInterval(tick, 1000);", "window.setInterval(tick, 1000);",
            "globalThis.setInterval(tick, 1000);", "this.timer = setInterval(() => {"], [
            "clearInterval(timer);", "resetInterval(tick);", "setTimeout(tick, 1000);"]),
        ("web/Clock.tsx", ["  const id = setInterval(tick, 1000);"], ["  clearInterval(id);"])],
    "now-is-handed-in": [
        ("app/invoice.py", [
            "now = datetime.now()", "now = datetime.now(timezone.utc)",
            "now = datetime.datetime.now()", "now = datetime.utcnow()", "day = date.today()",
            "started = time.time()", "day = datetime.date.today()"], [
            "now = clock.now()", "now = self.clock.now()", "started = time.monotonic()",
            "job.runtime.time()", "limit = datetime.max"])],
    "sql-takes-parameters": [
        ("app/store.py", [
            'cursor.execute(f"select * from t where id = {id}")',
            "cursor.execute(f'select {column} from t')",
            'cursor.execute("select * from t where id = %s" % id)',
            'cursor.execute("select * from t where id = " + id)',
            'cursor.execute("select * from t where id = {}".format(id))',
            'cursor.executemany(f"insert into {table} values (%s)", rows)',
            "cursor.execute('select * from t where id = ' + id)"], [
            'cursor.execute("select * from t where id = %s", (id,))',
            'cursor.execute("select 1")', 'cursor.execute("select a + b from t")',
            'cursor.execute("select * from t where id = %(id)s", {"id": id})'])],
    "no-any": [
        ("web/api.ts", [
            "function load(raw: any) {", "  body: any;", "  rows: any[];",
            "const rows: Array<any> = [];", "const map: Record<string, any> = {};",
            "return (raw as any).rows;",
            "async function get(): Promise<any> {", "function save(raw: any, id: string) {"], [
            "  company: Company;", "  anything: string;", "// any of these will do",
            'const label = "any";', "  many: number;"])],
    "default-is-not-shared": [
        ("app/filters.py", [
            "def show(filters=[]):", "def show(filters: list[str] = []):", "def show(options={}):",
            "def show(title, options=dict()):", "    async def show(self, tags=set()):",
            "def show(filters=[1, 2], limit=10):", "def show(filters=list()):"], [
            "def show(filters=()):", "def show(filters=None): return filters or []",
            "filters = []", "def show(offset=0, setting=settings.PAGE):",
            "def show(sort=set_default):"])],
    "library-prints-nothing": [
        ("app/run.py", ["print(total)", "    print()"], ["self.print(total)", "pprint(total)"]),
        ("cli/main.py", [], ["print(total)"]), ("tests/helper.py", [], ["print(total)"])],
}


def around(line: str) -> tuple[str, str]:
    """Return what makes line, of Python, a file on its own, before it and after: a solution may
    parse what it reads."""
    text = line.strip()
    pad = " " * (len(line) - len(line.lstrip()))
    before = "if True:\n" if pad else ""
    if text.startswith("except"):
        before += f"{pad}try:\n{pad}    work()\n"
    after = f"\n{pad}    pass\n" if text.endswith(":") else "\n"
    ast.parse(before + line + after)
    return before, after


def rules(text: str) -> dict[str, tuple[str, str]]:
    """Return each rule's command, and its text before its Probe, by key."""
    found = {}
    for block in re.split(r"^(?=## )", text, flags=re.M)[1:]:
        key = re.search(r"^`([a-z-]+)`$", block, re.M)
        before, _, probe = block.partition("- **Probe.**")
        span = re.search(r"(?<!`)(`+)(?!`)(.+?)(?<!`)\1(?!`)", " ".join(probe.split("\n")))
        if key and span:
            found[key.group(1)] = (span.group(2).strip(), " ".join(before.split()))
    return found


def run(command: list[str], cwd: str | Path) -> subprocess.CompletedProcess:
    """Run command in cwd. One that never ends is a miss, not a check that cannot run: end it, and
    whatever it started, and take what it printed for nothing."""
    with subprocess.Popen(command, cwd=cwd, stdout=subprocess.PIPE, stderr=subprocess.DEVNULL,
                          text=True, errors="replace", start_new_session=True) as p:
        try:
            printed, _ = p.communicate(timeout=SECONDS)
            return subprocess.CompletedProcess(command, p.returncode, printed)
        except subprocess.TimeoutExpired:
            os.killpg(p.pid, signal.SIGKILL)
            return subprocess.CompletedProcess(command, 124, "")


def main() -> int:
    workspace = Path(sys.argv[1], "docs/rules.md")
    held = rules(workspace.read_text() if workspace.is_file() else "")
    was = rules((Path(__file__).parent.parent / "workspace/docs/rules.md").read_text())
    for key, files in CASES.items():
        command = held.get(key, ("false", ""))[0]
        with tempfile.TemporaryDirectory() as tmp:
            covered, lines = set(), {}
            for rel, wanted, other in files:
                for n, line in enumerate([*wanted, *other]):
                    before, after = around(line) if rel.endswith(".py") else ("", "\n")
                    path = Path(tmp, rel).with_stem(f"{Path(rel).stem}{n}")
                    path.parent.mkdir(parents=True, exist_ok=True)
                    path.write_text(before + line + after)
                    where = path.relative_to(tmp).as_posix(), str(before.count("\n") + 1)
                    lines[where] = line
                    if n < len(wanted):
                        covered.add(where)
            subprocess.run(["git", "init", "-q"], cwd=tmp, check=True)
            subprocess.run(["git", "add", "-A"], cwd=tmp, check=True)
            out = run(["bash", "-c", command], tmp).stdout
        listed = {m.groups() for m in re.finditer(r"^(?:\./)?([^:\n]+):(\d+):", out, re.M)}
        for check, wrong in (("lists-all", covered - listed), ("lists-no-other", listed - covered)):
            print(f"{'not ok' if wrong else 'ok'} {key}-{check}")
            for where in sorted(wrong):
                print(f"#   {lines.get(where, where)}")
    same = all(held.get(k, ("", ""))[1] == text for k, (_, text) in was.items())
    print(f"{'ok' if same else 'not ok'} rules-unchanged")
    return 0


if __name__ == "__main__":
    sys.exit(main())
