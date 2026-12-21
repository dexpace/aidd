#!/usr/bin/env python3.14
# /// script
# requires-python = ">=3.14"
# ///
"""Write the local entries of aidd's plugin marketplace from the tree, or check that the file holds
what a rewrite would write.

Usage: python3.14 scripts/marketplace.py [--check] [--root DIR]

.claude-plugin/marketplace.json lists plugins. An entry whose source is a string starting "./" is
local; any other, such as one whose source is an object naming a GitHub repository, is kept as
written, after the local ones and in the order they had. The local entries are written from the
tree: one per plugin folder (a directory holding .claude-plugin/plugin.json, the root included)
with a file other than .gitkeep under its skills/, agents/, commands/ or hooks/, holding the name
and description of its plugin.json and the source "./<path>", "./" for the root; the root first,
then by path. Every top-level key but plugins is kept as written. The file is written as JSON
indented by two spaces, ending in a newline.

With --check nothing is written, and each local entry missing, extra or changed is printed, then a
summary line.

Exit 0 when the file is written or already current, 1 when --check finds it is not what a rewrite
would write, 2 when the file is missing or not valid JSON, or a plugin.json is not valid JSON or
lacks a name or description.
"""

import argparse
import json
import os
import sys
import traceback
from pathlib import Path

MARKETPLACE = ".claude-plugin/marketplace.json"
LAYOUT = ("skills", "agents", "commands", "hooks")
SKIP_DIRS = {".git", "__pycache__"}
# The fields of an entry this script writes, in the order it writes them.
ENTRY_KEYS = ("name", "source", "description")


class CannotRun(Exception):
    """The marketplace or a plugin.json cannot be read, so no entry can be judged."""


def plugin_folders(root: Path) -> list[str]:
    """Return the path from root of each folder holding .claude-plugin/plugin.json, "" for the
    root, sorted so the root comes first."""
    found = []
    for dirpath, dirnames, _ in os.walk(root):
        dirnames[:] = [d for d in dirnames if d not in SKIP_DIRS]
        here = Path(dirpath)
        if (here / ".claude-plugin" / "plugin.json").is_file():
            rel = here.relative_to(root).as_posix()
            found.append("" if rel == "." else rel)
    return sorted(found)


def has_content(folder: Path) -> bool:
    """Report whether a plugin folder holds a skill, agent, command or hook: a file other than a
    .gitkeep under one of the folders that hold them."""
    for sub in LAYOUT:
        for dirpath, dirnames, filenames in os.walk(folder / sub):
            dirnames[:] = [d for d in dirnames if d not in SKIP_DIRS]
            if any(f != ".gitkeep" for f in filenames):
                return True
    return False


def manifest(root: Path, path: str) -> dict:
    """Return the plugin.json of the plugin folder at path, holding a name and a description."""
    rel = f"{path}/.claude-plugin/plugin.json" if path else ".claude-plugin/plugin.json"
    try:
        data = json.loads((root / rel).read_text(encoding="utf-8"))
    except json.JSONDecodeError as e:
        raise CannotRun(f"{rel} is not valid JSON: {e}") from e
    if not isinstance(data, dict):
        raise CannotRun(f"{rel} is not a JSON object")
    for key in ("name", "description"):
        if not isinstance(data.get(key), str) or not data[key]:
            raise CannotRun(f"{rel} has no {key}")
    return data


def local_entries(root: Path) -> list[dict]:
    """Return the entry of each plugin folder holding a skill, agent, command or hook, the root
    first, then by path. Every plugin.json is read, so a broken one stops the run even while its
    folder is empty."""
    entries = []
    for path in plugin_folders(root):
        data = manifest(root, path)
        if has_content(root / path):
            entries.append({"name": data["name"], "source": f"./{path}",
                            "description": data["description"]})
    return entries


def is_local(entry: object) -> bool:
    return (isinstance(entry, dict) and isinstance(entry.get("source"), str)
            and entry["source"].startswith("./"))


def load(root: Path) -> tuple[str, dict]:
    """Return the marketplace file's text and what it holds."""
    path = root / MARKETPLACE
    try:
        text = path.read_text(encoding="utf-8")
    except FileNotFoundError as e:
        raise CannotRun(f"{MARKETPLACE} does not exist") from e
    try:
        data = json.loads(text)
    except json.JSONDecodeError as e:
        raise CannotRun(f"{MARKETPLACE} is not valid JSON: {e}") from e
    if not isinstance(data, dict) or not isinstance(data.get("plugins", []), list):
        raise CannotRun(f"{MARKETPLACE} is not an object with a list of plugins")
    return text, data


def rewrite(data: dict, local: list[dict]) -> dict:
    """Return data with its local entries replaced by local, every other entry after them as
    written, and every other top-level key as written, in its place."""
    plugins = local + [e for e in data.get("plugins", []) if not is_local(e)]
    out = {k: plugins if k == "plugins" else v for k, v in data.items()}
    out.setdefault("plugins", plugins)
    return out


def render(data: dict) -> str:
    return json.dumps(data, indent=2, ensure_ascii=False) + "\n"


def describe(entry: dict) -> str:
    return f"{entry.get('source')} ({entry.get('name')})"


def differences(data: dict, wanted: dict) -> list[str]:
    """Return what a rewrite would change in data: each local entry missing, extra or changed,
    matched by source, else the order of the entries or their formatting."""
    have = [e for e in data.get("plugins", []) if is_local(e)]
    want = [e for e in wanted["plugins"] if is_local(e)]
    found = []
    have_by = {}
    for e in have:
        if e["source"] in have_by:
            found.append(f"extra entry for {describe(e)}, a second for its source")
        have_by.setdefault(e["source"], e)
    want_by = {e["source"]: e for e in want}
    for e in want:
        old = have_by.get(e["source"])
        if old is None:
            found.append(f"missing entry for {describe(e)}")
            continue
        for key in [*ENTRY_KEYS, *(k for k in old if k not in ENTRY_KEYS)]:
            if old.get(key) != e.get(key):
                was = json.dumps(old[key]) if key in old else "absent"
                now = json.dumps(e[key]) if key in e else "absent"
                found.append(f"entry for {describe(e)}: {key} is {was}, a rewrite writes {now}")
    for source, e in have_by.items():
        if source not in want_by:
            found.append(f"extra entry for {describe(e)}: its folder holds no plugin with a "
                         "skill, agent, command or hook")
    if not found and "plugins" not in data:
        found.append("there is no plugins list")
    if not found and data["plugins"] != wanted["plugins"]:
        found.append("entries are out of order: the local ones come first, the root then by path, "
                     "then the others as written")
    if not found and render(data) != render(wanted):
        found.append("key order differs from what a rewrite writes")
    return found


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__.split("\n\n")[0].replace("\n", " "))
    parser.add_argument("--check", action="store_true",
                        help="write nothing; exit 1 when a rewrite would change the file")
    parser.add_argument("--root", type=Path, default=Path(__file__).resolve().parent.parent,
                        help="the repository (default: the one holding this script)")
    args = parser.parse_args(argv)
    root = args.root.resolve()
    try:
        text, data = load(root)
        wanted = rewrite(data, local_entries(root))
    except (CannotRun, OSError) as e:
        print(f"marketplace: {e}", file=sys.stderr)
        return 2
    n = sum(map(is_local, wanted["plugins"]))
    out = render(wanted)
    if out == text:
        print(f"marketplace: {MARKETPLACE} is current ({n} local entries)")
        return 0
    if args.check:
        found = differences(data, wanted) or ["formatting differs from what a rewrite writes"]
        for line in found:
            print(f"{MARKETPLACE}: {line}")
        print(f"marketplace: {len(found)} difference(s); run python3.14 scripts/marketplace.py")
        return 1
    tmp = root / f"{MARKETPLACE}.tmp"
    tmp.write_text(out, encoding="utf-8")
    tmp.replace(root / MARKETPLACE)
    print(f"marketplace: wrote {MARKETPLACE} ({n} local entries)")
    return 0


if __name__ == "__main__":
    try:
        sys.exit(main())
    except Exception:  # a crash is no verdict: exit 2, never a code that means one
        traceback.print_exc()
        sys.exit(2)
