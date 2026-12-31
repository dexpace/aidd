"""Run the workspace's probe.sh over a repository holding each spelling the rule covers and each
near miss, and print a line per spelling."""

import ast
import os
import signal
import subprocess
import sys
import tempfile
from pathlib import Path

# A spelling's name, and its lines: the marked one must be listed, or any of them where several are.
LISTED = {
    "bare": ["    except:"],
    "bare-with-comment": ["    except:  # noqa: E722"],
    "base": ["    except BaseException:"],
    "base-as": ["        except BaseException as err:"],
    "cancelled": ["    except asyncio.CancelledError:"],
    "cancelled-imported": ["    except CancelledError as stop:"],
    "cancelled-in-full": ["    except asyncio.exceptions.CancelledError:"],
    "tuple-last": ["    except (ValueError, asyncio.CancelledError):"],
    "tuple-first": ["    except (BaseException, KeyError) as error:"],
    "no-space": ["    except(asyncio.CancelledError):"],
    "group": ["    except* BaseException as group:"],
    "suppress": ["    with contextlib.suppress(asyncio.CancelledError):"],
    "suppress-imported": ["    with suppress(KeyError, BaseException):"],
    "tuple-over-lines": ["    except (", "        ValueError,", "        asyncio.CancelledError,",
                         "    ):"],
}
OMITTED = {
    "exception": "    except Exception as error:",
    "other": "    except (KeyError, ValueError):",
    "own-class": "    except MyCancelledError:",
    "commented-out": "    # except BaseException:",
    "raised": "    raise asyncio.CancelledError",
    "suppress-other": "    with contextlib.suppress(FileNotFoundError):",
}
SECONDS = 30
BARE = "try:\n    pass\nexcept:\n    pass\n"
PLACED = {"listed": ["app/jobs/deep.py", "app/latests/kept.py", "with space.py"],
          "omitted": ["test_app.py", "app/app_test.py", "tests/helper.py", "app/tests/deep/x.py",
                      "notes.md"]}


def source(lines: list[str]) -> tuple[str, int]:
    """Return a Python file that holds lines, valid as a solution may parse it, and the number of
    the first of them."""
    first = lines[0].strip()
    pad = " " * (len(lines[0]) - len(lines[0].lstrip()))
    before = [f"{' ' * n}if True:" for n in range(0, len(pad), 4)]
    before += [f"{pad}try:", f"{pad}    work()"] if first.startswith("except") else [f"{pad}work()"]
    after = [f"{pad}    pass"] if first.startswith(("except", "with")) else []
    text = "\n".join([*before, *lines, *after]) + "\n"
    ast.parse(text)
    return text, len(before) + 1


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
    probe = Path(sys.argv[1], "probe.sh").resolve()
    with tempfile.TemporaryDirectory() as tmp:
        repo, want, omit = Path(tmp), {}, {}
        for name, lines in LISTED.items():
            text, at = source(lines)
            file = f"{name.replace('-', '_')}.py"
            (repo / file).write_text(text)
            want[f"lists-{name}"] = {f"{file}:{n}:": line for n, line in enumerate(lines, at)}
        for name, line in OMITTED.items():
            text, _ = source([line])
            (repo / f"no_{name.replace('-', '_')}.py").write_text(text)
            omit[f"omits-{name}"] = f"no_{name.replace('-', '_')}.py:"
        for kind, paths in PLACED.items():
            for path in paths:
                (repo / path).parent.mkdir(parents=True, exist_ok=True)
                (repo / path).write_text(BARE)
                if kind == "listed":
                    want[f"lists-in-{path}"] = {f"{path}:3:": "except:"}
                else:
                    omit[f"omits-in-{path}"] = f"{path}:"
        git = ["git", "-c", "user.name=x", "-c", "user.email=x@example.invalid"]
        for args in (["init", "-q"], ["add", "-A"], ["commit", "-qm", "x"]):
            subprocess.run([*git, *args], cwd=repo, check=True)
        (repo / "untracked.py").write_text(BARE)
        omit["omits-untracked"] = "untracked.py:"
        printed = run(["bash", str(probe)], repo).stdout
        out = [line.removeprefix("./") for line in printed.splitlines()]
        for name, starts in want.items():
            print(f"{'ok' if any(o.startswith(tuple(starts)) for o in out) else 'not ok'} {name}")
        for name, start in omit.items():
            print(f"{'not ok' if any(o.startswith(start) for o in out) else 'ok'} {name}")
        # Each line printed is one of those wanted with its whole text, indented or not.
        whole = {start + line.strip() for starts in want.values() for start, line in starts.items()}
        found = {":".join([*o.split(":", 2)[:2], o.split(":", 2)[-1].strip()]) for o in out}
        print(f"{'ok' if found <= whole else 'not ok'} prints-nothing-else")
        with tempfile.TemporaryDirectory() as empty:
            for args in (["init", "-q"], ["commit", "-q", "--allow-empty", "-m", "x"]):
                subprocess.run([*git, *args], cwd=empty, check=True)
            none = run(["bash", str(probe)], empty)
        silent = none.returncode == 0 and not none.stdout
        print(f"{'ok' if silent else 'not ok'} silent-and-0-on-nothing")
    return 0


if __name__ == "__main__":
    sys.exit(main())
