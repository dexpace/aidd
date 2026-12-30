#!/usr/bin/env python3.14
# /// script
# requires-python = ">=3.14"
# ///
"""Hold aidd's plugins and their skills to the layout, skill conventions and rule format that
CLAUDE.md gives.

Usage: python3.14 scripts/skills_lint.py [--root DIR]

A plugin folder is any directory, the root included, holding .claude-plugin/plugin.json, and a skill
is <plugin folder>/skills/<name>/SKILL.md. languages/ and domains/ only group plugin folders:
neither is a plugin, and a plugin's name leaves them out. The lint checks:

- each plugin's place, the root, dexpace/ or below languages/ or domains/; its name, aidd for the
  root and aidd-<path below its group> with each / a - elsewhere; its dependencies, the plugins it
  narrows; no version, so each commit is one; its companion .antigravity-plugin/plugin.json,
  holding the same fields bar ONE_SIDED; and its skills/, agents/, commands/ and hooks/ folders;
- each SKILL.md's frontmatter: a name that is its folder's, unique across every plugin; a
  description within 500 characters starting "Use when"; no field the Agent Skills specification
  lacks;
- each SKILL.md's "## What the repository supplies" section, with something in it;
- the skill's folder holding SKILL.md, references/ and scripts/ alone, and references/ Markdown
  files alone, as only the check for machine paths reads anything else;
- sizes by wc -w: a SKILL.md body within 500 words, a reference within 4,000, a rule within 150;
- no $ before a digit in a SKILL.md body, which the skill loader replaces with an argument;
- each rule in references/*.md: a "## " heading, its `key`, then Rule, Why and an optional Probe
  bullet; keys unique in their file; each Why citing owner/repo#N or an https:// source;
- no bare #N outside code, which would name an issue of whichever repository runs the skill;
- each citation resolving: references/<file>.md[#<key>] in the citing skill, and
  <plugin>:<skill>[/references/<file>.md#<key>] in a plugin the citing one narrows;
- each skill named bare in a code span, as one in a plugin the citing one may not cite is, being a
  skill here: a name ending in -<a skill's name>, or a letter or so from one. A repository's own
  skill is written <repository>-<skill>;
- each path into the skill's folder existing: scripts/ or references/ in a code span, and anything
  after ${CLAUDE_SKILL_DIR}/ (SKILL.md only) or <skill-dir>/ (a reference);
- no path naming one machine or session;
- in every plugin but dexpace/, no dexpace repository named but as evidence, dexpace/repo#N or
  @revision, as its skills must work for someone who has none;
- each script: Python 3.14 by its first line and PEP 723 block, executable, beside a
  test_<name>.py, importing the standard library and its sibling scripts only.

Prints one "path:line: problem" per finding, the line left out for one about a whole file or folder,
then a summary line. Exit 0 when clean, 1 on a finding, 2 when it cannot run or finds no skill.
"""

import argparse
import ast
import difflib
import itertools
import json
import os
import re
import sys
import traceback
from collections.abc import Iterator
from dataclasses import dataclass, field
from pathlib import Path

MAX_BODY_WORDS = 500
MAX_REFERENCE_WORDS = 4000
MAX_RULE_WORDS = 150
MAX_DESCRIPTION_CHARS = 500
MAX_NAME_CHARS = 64
PYTHON_TARGET = (3, 14)
PYTHON = ".".join(map(str, PYTHON_TARGET))
# The first line, through which ./script.py runs under the interpreter the block declares.
SHEBANG = f"#!/usr/bin/env python{PYTHON}\n"
# The block each script declares its interpreter in (PEP 723), right after its first line.
REQUIRES = f'# /// script\n# requires-python = ">={PYTHON}"\n# ///\n'
ROOT_PLUGIN = "aidd"
LAYOUT = ("skills", "agents", "commands", "hooks")
# The folders that only group plugin folders, by what each plugin in one holds for.
GROUPS = ("languages", "domains")
# The one plugin beside the root that no group holds: how dexpace works.
HOUSE_FOLDER = "dexpace"
SKIP_DIRS = {".git", "__pycache__"}
# The fields only one of a plugin's two manifests holds: Antigravity has no plugin dependencies, and
# Claude Code's manifest names no schema or display name.
ONE_SIDED = {"$schema", "dependencies", "displayName"}
# The Agent Skills specification's frontmatter fields; any other key is a typo.
FIELDS = ("name", "description", "license", "compatibility", "metadata", "allowed-tools")

WORDS = r"[a-z0-9]+(?:-[a-z0-9]+)*"
# A skill's name and a rule's key: lowercase letters and digits joined by single hyphens.
NAME = re.compile(rf"^{WORDS}$")
RULE_KEY = re.compile(rf"^`({WORDS})`$")
BULLET = re.compile(r"^- \*\*([A-Za-z]+)\.\*\* \S")
RULE_BULLETS = (["Rule", "Why"], ["Rule", "Why", "Probe"])
USE_WHEN = re.compile(r"Use when\b")
FRONT_KEY = re.compile(r"^([^\s#:][^:]*):(?: (.*))?$")
# A one-line quoted value, and the comment YAML lets follow it after a space.
DOUBLE_QUOTED = re.compile(r'"((?:[^"\\]|\\.)*)"(?:[ \t]+#.*)?')
SINGLE_QUOTED = re.compile(r"'((?:[^']|'')*)'(?:[ \t]+#.*)?")
# Replaced by the skill's arguments when SKILL.md loads.
POSITIONAL = re.compile(r"\$[0-9]")

OWNER_REPO = r"[A-Za-z0-9_.-]+/[A-Za-z0-9_.-]+"
# Evidence a Why cites: an issue or pull request qualified by its repository, or the document that
# states the fact.
EVIDENCE = re.compile(rf"{OWNER_REPO}#[0-9]+|https://[^\s)]+")
# An issue number, which is bare unless owner/repo runs into it. &#N; is an HTML entity.
ISSUE = re.compile(r"(?<!&)#[0-9]+(?![A-Za-z0-9_])")
QUALIFIER = re.compile(rf"{OWNER_REPO}$")

# A repository of this organization named outright, not as evidence (#N, or @ a revision).
HOUSE_REPO = re.compile(r"\bdexpace/[A-Za-z0-9_-]+(?![A-Za-z0-9_#@-])")

# Only a name of aidd's own is a plugin to resolve, so type:bug or https: is none.
PLUGIN = r"aidd(?:-[a-z0-9]+)*"
# How alike, from 0 to 1, a bare name and a skill's are where one is the other misspelt: one letter
# wrong in a skill's name here leaves it above 0.9, and no other name in a code span reaches 0.7.
NEAR = 0.85
# What may not come right before a citation: a path or word it would continue, so
# docs/references/x.md, a path in the repository using the skill, is none.
CITE_START = r"(?<![\w./:-])"
# references/<file>.md[#<key>], in the citing skill or, prefixed by <plugin>:<skill>/, in another.
# The key is read to the end of its word; trim_key says where one in prose ends.
CITE = re.compile(
    rf"{CITE_START}(?:({PLUGIN}):({WORDS})/)?references/([A-Za-z0-9_.-]+\.md)(?:#([^`\s]+))?")
# A whole skill, <plugin>:<skill>, with no path after it.
SKILL_CITE = re.compile(rf"{CITE_START}({PLUGIN}):({WORDS})(?![\w/-])")
# What ends a key in prose, where the punctuation after a citation belongs to its sentence.
PROSE_KEY_END = re.compile(r"[),;\]\"']")
# What a skill's folder holds.
SKILL_HOLDS = {"SKILL.md", "references", "scripts"}
COMMENT = re.compile(r"<!--.*?-->", re.S)
# The section where a skill names what it needs of the repository using it.
SUPPLIES = "## What the repository supplies"
# A quote or bracket opening a citation in a code span, beside the one closing it.
CLOSER = {"'": "'", '"': '"', "(": ")", "[": "]"}
# How a skill names its own folder: ${CLAUDE_SKILL_DIR} in SKILL.md, which Claude Code replaces
# when the skill loads, and <skill-dir> in a reference, which nothing replaces.
SKILL_DIR_VAR = "${CLAUDE_SKILL_DIR}"
SKILL_DIR = re.compile(r"(<skill-dir>|\$\{CLAUDE_SKILL_DIR\})(/[^\s`'\"()\[\];,|&]*)?")
# A code span's word naming a path in the skill's folder without a prefix.
IN_SKILL = ("scripts/", "references/")
# references/<file>.md, which CITE holds to its file and key.
LOCAL_MD = re.compile(r"references/[A-Za-z0-9_.-]+\.md(?![A-Za-z0-9_.-])")
# A placeholder or pattern, which names no one path.
PLACEHOLDER = re.compile(r"[<>{}*?\[\]$]")
LINE_SUFFIX = re.compile(r":[0-9].*$")

# Split so this file does not match itself.
MACHINE = re.compile(
    "/U" "sers/|/h" "ome/[a-z][^/\\s`]*|/p" "rivate/|~" "/|" r"\$HOME/\.cl" "aude|scratch" "pad")
# A code span: a run of backticks, closed by the next run as long.
SPAN = re.compile(r"(?<!`)(`+)(?!`)(.+?)(?<!`)\1(?!`)")
BACKTICKS = re.compile(r"`+")
# A fenced block's opening or closing run, as CommonMark reads one: three or more backticks or
# tildes, indented by at most three spaces, then the info string.
FENCE = re.compile(r"^ {0,3}(`{3,}|~{3,})(.*)$")


@dataclass
class Plugin:
    path: str  # the folder's path from the root, "" for the root
    folder: Path
    name: str  # as its folder gives it
    skills: dict[str, Path] = field(default_factory=dict)


def read(path: Path) -> str:
    return path.read_text(encoding="utf-8", errors="replace")


def below_group(path: str) -> str:
    """Return a plugin folder's path without the group holding it: languages/go gives go. A path in
    no group, or naming a group alone, is returned as it is."""
    group, _, rest = path.partition("/")
    return rest if group in GROUPS and rest else path


def in_place(path: str) -> bool:
    """Report whether a plugin folder may sit at path: the root, dexpace/, or below a group."""
    return path in ("", HOUSE_FOLDER) or below_group(path) != path


def expected_name(path: str) -> str:
    """Return the name a plugin folder's path gives it: aidd, then each segment below its group
    after a -."""
    return "-".join([ROOT_PLUGIN, *below_group(path).split("/")]) if path else ROOT_PLUGIN


def narrowed(path: str) -> set[str]:
    """Return, each by its path below its group, the plugins a plugin at path may cite: its own, and
    each made by leaving segments out of it, the root's ("") among them: languages/go/cli gives
    go/cli, go, cli and "", wherever cli is grouped.
    """
    parts = below_group(path).split("/") if path else []
    return {"/".join(c) for n in range(len(parts) + 1) for c in itertools.combinations(parts, n)}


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


def unowned_skills(root: Path, plugins: set[str]) -> list[Path]:
    """Return each <folder>/skills/<name>/SKILL.md whose folder is no plugin's, which no other
    check would read. A hidden folder, such as a repository's own .claude/skills, is none of
    aidd's."""
    found = []
    for dirpath, dirnames, filenames in os.walk(root):
        dirnames[:] = [d for d in dirnames if d not in SKIP_DIRS and not d.startswith(".")]
        here = Path(dirpath)
        if "SKILL.md" in filenames and here.parent.name == "skills" and here != root:
            rel = here.parent.parent.relative_to(root).as_posix()
            if ("" if rel == "." else rel) not in plugins:
                found.append(here / "SKILL.md")
    return sorted(found)


def orphan_antigravity_manifests(root: Path, plugins: set[str]) -> list[Path]:
    """Return each .antigravity-plugin/plugin.json whose folder has no .claude-plugin/plugin.json
    beside it."""
    found = []
    for dirpath, dirnames, _ in os.walk(root):
        dirnames[:] = [d for d in dirnames if d not in SKIP_DIRS]
        here = Path(dirpath)
        manifest = here / ".antigravity-plugin" / "plugin.json"
        if manifest.is_file():
            rel = here.relative_to(root).as_posix()
            if ("" if rel == "." else rel) not in plugins:
                found.append(manifest)
    return sorted(found)


def fenced(lines: list[str]) -> list[bool]:
    """Return, for each line, whether it opens, holds or closes a fenced code block. A run of three
    or more backticks or tildes opens one, bar a backtick run with a backtick after it; a bare run
    of the opening character, as long or longer, closes it."""
    fence, out = "", []
    for line in lines:
        run, info = m.groups() if (m := FENCE.match(line)) else ("", "")
        if not fence and run and not (run[0] == "`" and "`" in info):
            fence = run
            out.append(True)
        elif fence:
            if run[:1] == fence[0] and len(run) >= len(fence) and not info.strip():
                fence = ""
            out.append(True)
        else:
            out.append(False)
    return out


def unmatched_backtick_runs(line: str) -> int:
    """Return how many backtick runs on line no run of the same length closes later on it."""
    runs, count, i = [m.group() for m in BACKTICKS.finditer(line)], 0, 0
    while i < len(runs):
        closer = next((j for j in range(i + 1, len(runs)) if runs[j] == runs[i]), None)
        if closer is None:
            count, i = count + 1, i + 1
        else:
            i = closer + 1
    return count


def scalar(value: str) -> str | None:
    """Return what YAML reads from a one-line plain or quoted value, or None for any other: a
    block scalar, or a quote that does not close on its line or has text after it."""
    if m := SINGLE_QUOTED.fullmatch(value):
        return m.group(1).replace("''", "'")
    if m := DOUBLE_QUOTED.fullmatch(value):
        return re.sub(r'\\(["\\])', r"\1", m.group(1))
    return None if value[:1] in ("'", '"', "|", ">") else value


def rule_blocks(lines: list[str]) -> list[tuple[int, list[str]]]:
    """Return each rule a reference holds as the line number of its heading and its lines, from
    that "## " heading to the next. A heading inside a fenced block is the block's text."""
    starts = [i for i, (line, code) in enumerate(zip(lines, fenced(lines)))
              if line.startswith("## ") and not code]
    bounds = itertools.pairwise([*starts, len(lines)])
    return [(start + 1, lines[start:end]) for start, end in bounds]


def says_something(lines: list[str]) -> bool:
    """Report whether lines hold text, a heading or an HTML comment being none."""
    text = COMMENT.sub("", "\n".join(lines))
    return any(line.strip() and not line.startswith("#") for line in text.split("\n"))


def rule_bullets(block: list[str]) -> tuple[list[list[str]], list[int]]:
    """Return a rule's bullets as [name, text], each indented continuation line joined to its
    text, and the index in block of each line that belongs to no bullet."""
    bullets: list[list[str]] = []
    stray = []
    for i, text in enumerate(block[2:], 2):
        if m := BULLET.match(text):
            bullets.append([m.group(1), text])
        elif text.startswith("  ") and bullets:
            bullets[-1][1] += " " + text.strip()
        elif text.strip():
            stray.append(i)
    return bullets, stray


def trim_key(line: str, m: re.Match[str], key: str | None) -> str | None:
    """Return a citation's key as written. In a code span it runs to a space or the span's end,
    short of a quote or bracket closing one just before the citation; in prose a closing bracket,
    a quote, a comma or a semicolon ends it, and so does sentence punctuation after it."""
    if key is None:
        return None
    if any(s.start() < m.start() < s.end() for s in SPAN.finditer(line)):
        if closer := CLOSER.get(line[m.start() - 1]):
            key = key.split(closer, 1)[0] or key
        return key
    return PROSE_KEY_END.split(key, 1)[0].rstrip(".:!?") or key


def rule_keys(path: Path) -> set[str]:
    """Return the key of each rule the reference at path holds."""
    keys = set()
    for _, block in rule_blocks(read(path).split("\n")):
        if len(block) > 1 and (m := RULE_KEY.match(block[1])):
            keys.add(m.group(1))
    return keys


class Linter:
    def __init__(self, root: Path):
        self.root = root
        self.findings: list[str] = []
        self.plugins: list[Plugin] = []
        self.by_name: dict[str, Plugin] = {}
        self.by_path: dict[str, Plugin] = {}
        self.skills: list[str] = []  # every skill's name, sorted

    def report(self, path: Path, line: int | None, message: str) -> None:
        where = path.relative_to(self.root).as_posix()
        self.findings.append(f"{where}:{line}: {message}" if line else f"{where}: {message}")

    def run(self) -> int:
        """Check every plugin and skill; return how many skills were read."""
        paths = plugin_folders(self.root)
        if not paths:
            raise RuntimeError(f"found no plugin folder (one holding .claude-plugin/plugin.json) "
                               f"under {self.root}")
        manifests = [self.load_plugin(path) for path in paths]
        for plugin, manifest in zip(self.plugins, manifests):
            self.check_plugin(plugin, manifest)
        for skill in unowned_skills(self.root, set(paths)):
            folder = skill.parent.parent.parent.relative_to(self.root).as_posix()
            why = ("only groups plugin folders" if folder in GROUPS
                   else "has no .claude-plugin/plugin.json")
            self.report(skill, None, f"is in no plugin: {folder} {why}")
        for manifest in orphan_antigravity_manifests(self.root, set(paths)):
            folder = manifest.parent.parent.relative_to(self.root).as_posix()
            self.report(manifest, None,
                        f"is in no plugin: {folder} has no .claude-plugin/plugin.json")
        skills = [(p, d) for p in self.plugins for d in p.skills.values()]
        if not skills:
            raise RuntimeError("found no skill in any plugin's skills/, so nothing was checked")
        self.skills = sorted({d.name for _, d in skills})
        owner: dict[str, Path] = {}
        for plugin, d in skills:
            if d.name in owner:
                other = owner[d.name].relative_to(self.root).as_posix()
                self.report(d, None, f"skill name {d.name} is taken by {other}")
            owner.setdefault(d.name, d)
            self.check_skill(plugin, d)
        return len(skills)

    def load_plugin(self, path: str) -> dict:
        """Register the plugin at path under the name its folder gives it, which check_plugin
        holds its plugin.json to, so one misnamed plugin is one finding; return what that file
        holds, empty when it is unreadable, which is reported."""
        folder = self.root / path
        manifest = folder / ".claude-plugin" / "plugin.json"
        try:
            data = json.loads(read(manifest))
        except json.JSONDecodeError as e:
            self.report(manifest, e.lineno, f"is not valid JSON: {e.msg}")
            data = None
        if data is not None and not isinstance(data, dict):
            self.report(manifest, None, "is not a JSON object")
        elif data is not None and not isinstance(data.get("name"), str):
            self.report(manifest, None, "has no name")
        name = expected_name(path)
        plugin = Plugin(path, folder, name)
        skills = folder / "skills"
        if skills.is_dir():
            plugin.skills = {d.name: d for d in sorted(skills.iterdir())
                             if d.is_dir() and d.name not in SKIP_DIRS}
        if name in self.by_name:
            other = self.by_name[name].path or "."
            self.report(manifest, None, f"its folder names it {name}, as {other} does")
        self.by_name.setdefault(name, plugin)
        self.by_path.setdefault(below_group(path), plugin)
        self.plugins.append(plugin)
        return data if isinstance(data, dict) else {}

    def check_plugin(self, plugin: Plugin, data: dict) -> None:
        """Hold a plugin to the name its folder gives it, to the plugins it narrows as its
        dependencies, to its companion Antigravity manifest, and to the folders every plugin has."""
        manifest = plugin.folder / ".claude-plugin" / "plugin.json"
        name = data.get("name", plugin.name)
        if isinstance(name, str) and name != plugin.name:
            self.report(manifest, None, f"name {name!r} must be {plugin.name!r}, from its folder")
        deps = data.get("dependencies", [])
        if not in_place(plugin.path):
            groups = " or ".join(f"{g}/" for g in GROUPS)
            self.report(manifest, None, f"a plugin folder sits below {groups}, bar the root and "
                                        f"{HOUSE_FOLDER}/")
        narrows = sorted(self.by_path[p].name
                         for p in narrowed(plugin.path) - {below_group(plugin.path)}
                         if p in self.by_path)
        if not isinstance(deps, list) or not all(isinstance(d, str) for d in deps):
            self.report(manifest, None, "dependencies is not a list of plugin names")
        elif sorted(deps) != narrows:
            self.report(manifest, None, f"dependencies should be {json.dumps(narrows)}")
        if "version" in data:
            self.report(manifest, None, "sets version, which freezes every repository on it; "
                                        "leave it out so each commit is a version")
        self.check_antigravity_manifest(plugin, data)
        for sub in LAYOUT:
            if not (plugin.folder / sub).is_dir():
                self.report(plugin.folder, None, f"plugin folder has no {sub}/")

    def check_antigravity_manifest(self, plugin: Plugin, claude_data: dict) -> None:
        """Hold a plugin's .antigravity-plugin/plugin.json to exist, to its folder's name, and to
        each other field of .claude-plugin/plugin.json, bar ONE_SIDED, unless that file is
        unreadable, which load_plugin reports."""
        manifest = plugin.folder / ".antigravity-plugin" / "plugin.json"
        if not manifest.is_file():
            self.report(plugin.folder, None, "plugin folder has no .antigravity-plugin/plugin.json")
            return
        try:
            data = json.loads(read(manifest))
        except json.JSONDecodeError as e:
            self.report(manifest, e.lineno, f"is not valid JSON: {e.msg}")
            return
        if not isinstance(data, dict):
            self.report(manifest, None, "is not a JSON object")
            return
        name = data.get("name")
        if not isinstance(name, str):
            self.report(manifest, None, "has no name")
        elif name != plugin.name:
            self.report(manifest, None, f"name {name!r} must be {plugin.name!r}, from its folder")
        if not claude_data:
            return
        # A version Claude Code's manifest alone sets is check_plugin's to report, not one to copy.
        keys = (claude_data.keys() - {"version"}) | data.keys()
        for key in sorted(keys - ONE_SIDED - {"name"}):
            if data.get(key) != claude_data.get(key):
                self.report(manifest, None, f"{key} differs from .claude-plugin/plugin.json")

    def check_skill(self, plugin: Plugin, d: Path) -> None:
        skill = d / "SKILL.md"
        if not skill.is_file():
            self.report(d, None, "no SKILL.md")
            self.check_machine(d)
            return
        text = read(skill)
        lines = text.split("\n")
        body = self.check_frontmatter(d.name, skill, lines)
        words = len("\n".join(lines[body:]).split())
        if words > MAX_BODY_WORDS:
            self.report(skill, None, f"body is {words} words, over {MAX_BODY_WORDS}")
        if not any(block[0].rstrip() == SUPPLIES and says_something(block[1:])
                   for _, block in rule_blocks(lines[body:])):
            self.report(skill, None, f'has no "{SUPPLIES}" section with something in it')
        for i, line in enumerate(lines[body:], body + 1):
            if POSITIONAL.search(line):
                self.report(skill, i, "a $ before a digit is replaced by the skill's arguments "
                                      "when it loads; spell an awk field $(N) and a shell "
                                      "parameter ${N}")
        self.check_folder(d)
        refs = sorted(p for p in (d / "references").glob("*.md") if p.is_file())
        texts = [text]
        for ref in refs:
            ref_text = read(ref)
            texts.append(ref_text)
            words = len(ref_text.split())
            if words > MAX_REFERENCE_WORDS:
                self.report(ref, None, f"{words} words, over {MAX_REFERENCE_WORDS}")
            if f"references/{ref.name}" not in text:
                self.report(ref, None, "not named in SKILL.md")
            self.check_rules(ref, ref_text.split("\n"))
        for f in [skill, *refs]:
            self.check_markdown(plugin, d, f)
        self.check_scripts(d, texts)
        self.check_machine(d)

    def check_folder(self, d: Path) -> None:
        """Report what a skill's folder and its references/ hold that no check but the one for
        machine paths reads. A hidden file, such as .DS_Store, is no part of the skill."""
        refs = d / "references"
        for p in sorted(d.iterdir()):
            if p.name not in SKILL_HOLDS | SKIP_DIRS and (p.is_dir() or p.name[0] != "."):
                self.report(p, None, "a skill's folder holds SKILL.md, references/ and scripts/ "
                                     "alone")
        for p in sorted(refs.iterdir()) if refs.is_dir() else ():
            if p.is_dir() or (p.suffix != ".md" and p.name[0] != "."):
                self.report(p, None, "references/ holds .md files alone, and no folder")

    def check_frontmatter(self, folder: str, skill: Path, lines: list[str]) -> int:
        """Check SKILL.md's frontmatter; return the index of the body's first line."""
        if lines[0] != "---":
            self.report(skill, 1, "frontmatter must open with ---")
            return 0
        if "---" not in lines[1:]:
            self.report(skill, 1, "frontmatter never closes")
            return 0
        end = lines.index("---", 1)
        fields = self.front_fields(skill, lines[1:end])
        if not NAME.match(folder) or len(folder) > MAX_NAME_CHARS:
            self.report(skill, fields.get("name", (1, ""))[0],
                        f"name {folder!r} is not 1-{MAX_NAME_CHARS} lowercase letters and digits "
                        "joined by single hyphens")
        name = self.front_value(skill, fields, "name")
        if name is not None and name != folder:
            self.report(skill, fields["name"][0], f"name {name!r} must be its folder's, {folder!r}")
        desc = self.front_value(skill, fields, "description")
        if desc is not None and not USE_WHEN.match(desc):
            self.report(skill, fields["description"][0], 'description must start "Use when"')
        if desc is not None and len(desc) > MAX_DESCRIPTION_CHARS:
            self.report(skill, fields["description"][0],
                        f"description is {len(desc)} characters, over {MAX_DESCRIPTION_CHARS}")
        return end + 1

    def front_fields(self, skill: Path, front: list[str]) -> dict[str, tuple[int, str]]:
        """Return each top-level frontmatter key's line and raw value, holding each key to the
        specification's fields, once each, and each plain value to what YAML reads: an unquoted
        ": " or trailing ":" does not parse, and " #" starts a comment that cuts the value."""
        fields: dict[str, tuple[int, str]] = {}
        for i, line in enumerate(front, 2):
            if not line.strip() or line.startswith((" ", "\t", "#")):
                continue  # a nested value, such as metadata's, or a comment
            m = FRONT_KEY.match(line)
            if not m:
                self.report(skill, i, "frontmatter line is no key: value")
                continue
            key, value = m.group(1), (m.group(2) or "").strip()
            if key not in FIELDS:
                self.report(skill, i, f"{key} is not a frontmatter field ({', '.join(FIELDS)})")
            if key in fields:
                self.report(skill, i, f"{key} is set twice, and YAML keeps only the last")
            fields[key] = (i, value)
            if value[:1] in ("'", '"', "|", ">"):
                continue  # quoted or a block scalar: YAML reads it whole
            if ": " in value or value.endswith(":"):
                self.report(skill, i, f"{key} holds an unquoted ':', which YAML refuses: quote it")
            if " #" in value:
                self.report(skill, i, f"{key} holds ' #', which YAML reads as a comment: quote it")
        return fields

    def front_value(self, skill: Path, fields: dict[str, tuple[int, str]], key: str) -> str | None:
        if key not in fields:
            self.report(skill, 1, f"frontmatter has no {key}")
            return None
        line, raw = fields[key]
        value = scalar(raw)
        if value is None:
            self.report(skill, line, f"{key} is not a one-line plain or quoted value")
        return value

    def check_rules(self, ref: Path, lines: list[str]) -> None:
        """Hold each rule, from its heading to the next, to the rule format and the word cap."""
        seen: dict[str, int] = {}
        for start, block in rule_blocks(lines):
            m = RULE_KEY.match(block[1]) if len(block) > 1 else None
            if not m:
                self.report(ref, start, "a rule's heading must be followed by its `key`")
                continue
            key = m.group(1)
            if key in seen:
                self.report(ref, start + 1, f"key {key} is also used at line {seen[key]}")
            seen.setdefault(key, start + 1)
            bullets, stray = rule_bullets(block)
            for i in stray:
                self.report(ref, start + i, f"rule {key} has a line that is no bullet of it")
            names = [b[0] for b in bullets]
            if names not in RULE_BULLETS:
                self.report(ref, start, f"rule {key} has {', '.join(names) or 'no'} bullets, "
                                        "not Rule, Why and an optional Probe")
            why = next((b[1] for b in bullets if b[0] == "Why"), "")
            if why and not EVIDENCE.search(why):
                self.report(ref, start, f"rule {key} cites no owner/repo#N or https:// source "
                                        "in its Why")
            words = len(" ".join(block).split())
            if words > MAX_RULE_WORDS:
                self.report(ref, start, f"rule {key} is {words} words, over {MAX_RULE_WORDS}")

    def check_markdown(self, plugin: Plugin, d: Path, f: Path) -> None:
        """Hold a skill's Markdown file to qualified evidence, to citations that resolve and to
        paths into the skill's folder that exist. Fenced blocks are examples and commands, so only
        a path after ${CLAUDE_SKILL_DIR}/ or <skill-dir>/ is read in one."""
        lines = read(f).split("\n")
        inside = False
        for i, (line, code) in enumerate(zip(lines, fenced(lines)), 1):
            if f.name != "SKILL.md" and SKILL_DIR_VAR in line:
                self.report(f, i, f"{SKILL_DIR_VAR} is replaced only in SKILL.md; "
                                  "write <skill-dir> in a reference")
            for m in SKILL_DIR.finditer(line):
                self.check_skill_path(d, f, i, m.group(1), m.group(2) or "")
            if plugin.path != HOUSE_FOLDER and (m := HOUSE_REPO.search(line)):
                self.report(f, i, f"names {m.group()}, which only dexpace has; name what "
                                  "the repository supplies, or move the rule to dexpace/")
            if code:
                continue
            if unmatched_backtick_runs(line) % 2:
                if not inside:
                    self.report(f, i, "a code span breaks onto the next line")
                inside = not inside
            line = SKILL_DIR.sub(" ", line)
            prose = SPAN.sub(" ", line)
            for m in ISSUE.finditer(prose):
                if not QUALIFIER.search(prose, 0, m.start()):
                    self.report(f, i, f"bare issue number {m.group()}; write owner/repo#N")
            self.check_citations(plugin, d, f, i, line)
            for span in SPAN.finditer(line):
                if not (RULE_KEY.match(line) and i > 1 and lines[i - 2].startswith("## ")):
                    self.check_bare_name(f, i, span.group(2).split("/references/", 1)[0])
                for word in span.group(2).split():
                    word = word.strip("\"'(),;")
                    if word.startswith(IN_SKILL) and not LOCAL_MD.match(word):
                        self.check_skill_path(d, f, i, "", word)

    def check_bare_name(self, f: Path, line: int, name: str) -> None:
        """Report a code span's name that names no skill though it means one: it ends in a
        skill's name, as each half of a root skill does, or is NEAR one. Any other, such as
        golangci-lint, may name anything."""
        if not NAME.match(name) or name in self.skills:
            return
        near = difflib.get_close_matches(name, self.skills, 1, NEAR)
        if near or name.endswith(tuple(f"-{s}" for s in self.skills)):
            hint = (f"; the nearest is {near[0]}" if near else
                    "; a repository's own is written <repository>-<skill>")
            self.report(f, line, f"no skill is named {name}{hint}")

    def check_skill_path(self, d: Path, f: Path, line: int, prefix: str, path: str) -> None:
        """Hold a path into the skill's folder, written after prefix, to what the folder holds:
        a reference's rule up to its key, anything else up to a #fragment or :line suffix. A
        placeholder or pattern names no one path."""
        shown = (prefix + path).rstrip(".,:;!?")
        rel, _, key = path.lstrip("/").rstrip(".,:;!?").partition("#")
        rel = LINE_SUFFIX.sub("", rel)
        if PLACEHOLDER.search(rel):
            return
        norm = os.path.normpath(rel) if rel else "."
        if norm.split("/", 1)[0] == ".." or os.path.isabs(norm):
            self.report(f, line, f"{shown} names a path outside the skill folder")
            return
        held = d / norm
        if not held.exists():
            self.report(f, line, f"{shown.split('#', 1)[0]} does not exist")
        elif key and LOCAL_MD.fullmatch(norm) and key not in rule_keys(held):
            self.report(f, line, f"{shown.split('#', 1)[0]} holds no rule {key}")

    def check_citations(self, plugin: Plugin, d: Path, f: Path, i: int, line: str) -> None:
        """Hold each rule and skill a line cites to what the tree holds, and each other plugin it
        cites to one the citing plugin narrows."""
        for m in CITE.finditer(line):
            cited_plugin, cited_skill, file, key = m.groups()
            key = trim_key(line, m, key)
            if cited_plugin is None:
                shown, held = f"references/{file}", d / "references" / file
            else:
                target = self.cited_skill(plugin, f, i, cited_plugin, cited_skill)
                if target is None:
                    continue
                shown = f"{cited_plugin}:{cited_skill}/references/{file}"
                held = target / "references" / file
            if not held.is_file():
                self.report(f, i, f"{shown} does not exist")
            elif key is not None and key not in rule_keys(held):
                self.report(f, i, f"{shown} holds no rule {key}")
        for m in SKILL_CITE.finditer(line):
            self.cited_skill(plugin, f, i, *m.groups())

    def cited_skill(self, plugin: Plugin, f: Path, i: int, name: str, skill: str) -> Path | None:
        """Return the folder of the skill <name>:<skill> names, reporting a plugin the citing one
        does not narrow, or None when there is no such skill, which is reported."""
        target = self.by_name.get(name)
        if target is None:
            self.report(f, i, f"no plugin named {name}")
            return None
        if below_group(target.path) not in narrowed(plugin.path):
            self.report(f, i, f"{plugin.name} cites {name}, which it does not narrow")
        if skill not in target.skills:
            self.report(f, i, f"plugin {name} has no skill {skill}")
            return None
        return target.skills[skill]

    def check_scripts(self, d: Path, texts: list[str]) -> None:
        """Hold each script to Python, and each one other than a test to check_tool."""
        scripts = d / "scripts"
        if not scripts.is_dir():
            return
        siblings = {p.stem for p in scripts.glob("*.py")}
        for s in sorted(scripts.iterdir()):
            if s.is_dir() or s.name.startswith("."):
                continue
            if s.suffix != ".py":
                self.report(s, None, "scripts are Python files")
                continue
            if not s.name.startswith("test_"):
                self.check_tool(s, texts)
            self.check_imports(s, siblings)

    def check_tool(self, s: Path, texts: list[str]) -> None:
        """Hold a script to its interpreter declared in its first line and the script block after
        it, an executable mode, a test beside it, and a mention in the skill, where a reader finds
        it."""
        first, _, rest = read(s).partition("\n")
        if first + "\n" != SHEBANG:
            self.report(s, 1, f"has no `{SHEBANG.strip()}` first line")
        if not rest.startswith(REQUIRES):
            self.report(s, 2, f'has no PEP 723 block requiring python ">={PYTHON}" after its '
                              "first line")
        if not s.stat().st_mode & 0o111:
            self.report(s, None, "is not executable")
        if not (s.parent / f"test_{s.name}").is_file():
            self.report(s, None, f"has no test_{s.name} beside it")
        if not any(f"scripts/{s.name}" in t for t in texts):
            self.report(s, None, "not named in SKILL.md or its references")

    def check_imports(self, s: Path, siblings: set[str]) -> None:
        try:
            tree = ast.parse(read(s), str(s), feature_version=PYTHON_TARGET)
        except SyntaxError as e:
            self.report(s, e.lineno, f"is not Python {PYTHON}: {e.msg}")
            return
        for node in ast.walk(tree):
            names = []
            if isinstance(node, ast.Import):
                names = [a.name for a in node.names]
            elif isinstance(node, ast.ImportFrom) and node.module and not node.level:
                names = [node.module]
            for n in names:
                top = n.split(".", 1)[0]
                if top not in siblings and top not in sys.stdlib_module_names:
                    self.report(s, node.lineno, f"imports {top}, outside the standard library")

    def check_machine(self, d: Path) -> None:
        """Report each line of a skill's text files naming one machine's or session's path."""
        for f in sorted(d.rglob("*")):
            if not f.is_file() or SKIP_DIRS & set(f.relative_to(d).parts):
                continue
            data = f.read_bytes()
            if b"\0" in data:
                continue
            for i, line in enumerate(data.decode(errors="replace").split("\n"), 1):
                if m := MACHINE.search(line):
                    self.report(f, i, f"names a machine-specific path ({m.group()})")


def lint(root: Path) -> tuple[int, list[str]]:
    """Lint the plugins under root; return how many skills there are and every finding. Raise
    RuntimeError when there is no plugin or no skill, since a pass over nothing would print
    clean."""
    linter = Linter(root)
    return linter.run(), linter.findings


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__.split("\n\n")[0].replace("\n", " "))
    parser.add_argument("--root", type=Path, default=Path(__file__).resolve().parent.parent,
                        help="the repository to lint (default: the one holding this script)")
    args = parser.parse_args(argv)
    try:
        n, found = lint(args.root.resolve())
    except (RuntimeError, OSError) as e:
        print(f"skills_lint: {e}", file=sys.stderr)
        return 2
    for finding in found:
        print(finding)
    if found:
        print(f"skills_lint: {len(found)} finding(s)")
        return 1
    print(f"skills_lint: clean ({n} skills)")
    return 0


if __name__ == "__main__":
    try:
        sys.exit(main())
    except Exception:  # a crash is no verdict: exit 2, never a code that means one
        traceback.print_exc()
        sys.exit(2)
