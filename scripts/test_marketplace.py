#!/usr/bin/env python3.14
# /// script
# requires-python = ">=3.14"
# ///
"""Tests for marketplace.

Run: python3.14 -m unittest discover -s scripts
"""

import contextlib
import io
import json
import tempfile
import unittest
from pathlib import Path

import marketplace

EXTERNAL = {"name": "dexpace-styleguide",
            "source": {"source": "github", "repo": "dexpace/styleguide"},
            "description": "Styleguide skills."}


def write(root: Path, rel: str, text: str) -> Path:
    p = root / rel
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_text(text)
    return p


def plugin(root: Path, path: str, name: str, description: str) -> None:
    """Write a plugin folder of the full shape, each of its folders held by a .gitkeep alone."""
    folder = f"{path}/" if path else ""
    write(root, f"{folder}.claude-plugin/plugin.json",
          json.dumps({"description": description, "name": name, "dependencies": ["aidd"]}))
    for sub in marketplace.LAYOUT:
        write(root, f"{folder}{sub}/.gitkeep", "")


class MarketplaceTest(unittest.TestCase):
    def setUp(self):
        self.dir = tempfile.TemporaryDirectory()
        self.root = Path(self.dir.name)
        plugin(self.root, "", "aidd", "Any project.")
        plugin(self.root, "languages/go", "aidd-go", "Go.")
        plugin(self.root, "languages/jvm", "aidd-jvm", "The JVM — Kotlin too.")
        plugin(self.root, "languages/go/cli", "aidd-go-cli", "Go commands.")
        write(self.root, "skills/shipping-prs/SKILL.md", "")
        write(self.root, "languages/jvm/agents/reviewer.md", "")
        # The external entry first, ahead of a stale local one, with keys around plugins.
        self.write_marketplace({
            "name": "dexpace",
            "owner": {"name": "dexpace"},
            "plugins": [EXTERNAL, {"name": "aidd", "source": "./", "description": "Old."}],
            "metadata": {"description": "dexpace plugins."},
        })

    def tearDown(self):
        self.dir.cleanup()

    def write_marketplace(self, data: dict) -> None:
        write(self.root, marketplace.MARKETPLACE, json.dumps(data))

    def text(self) -> str:
        return (self.root / marketplace.MARKETPLACE).read_text()

    def run_main(self, *args: str) -> tuple[int, str, str]:
        out, err = io.StringIO(), io.StringIO()
        with contextlib.redirect_stdout(out), contextlib.redirect_stderr(err):
            code = marketplace.main(["--root", str(self.root), *args])
        return code, out.getvalue(), err.getvalue()

    def test_a_rewrite_lists_each_plugin_with_content_then_keeps_the_others(self):
        self.assertEqual(self.run_main(), (0, "marketplace: wrote .claude-plugin/marketplace.json "
                                              "(2 local entries)\n", ""))
        self.assertEqual(self.text(), json.dumps({
            "name": "dexpace",
            "owner": {"name": "dexpace"},
            "plugins": [
                {"name": "aidd", "source": "./", "description": "Any project."},
                {"name": "aidd-jvm", "source": "./languages/jvm",
                 "description": "The JVM — Kotlin too."},
                EXTERNAL,
            ],
            "metadata": {"description": "dexpace plugins."},
        }, indent=2, ensure_ascii=False) + "\n")
        self.assertEqual(self.run_main("--check"), (
            0, "marketplace: .claude-plugin/marketplace.json is current (2 local entries)\n", ""))
        self.assertEqual(self.run_main(), (
            0, "marketplace: .claude-plugin/marketplace.json is current (2 local entries)\n", ""))

    def test_a_plugin_folder_is_listed_once_it_holds_a_skill_and_sorted_by_path(self):
        self.run_main()
        write(self.root, "languages/go/cli/skills/flags/SKILL.md", "")
        write(self.root, "languages/go/hooks/hooks.json", "{}")
        self.run_main()
        sources = [e["source"] for e in json.loads(self.text())["plugins"]]
        self.assertEqual(sources, ["./", "./languages/go", "./languages/go/cli", "./languages/jvm",
                                   EXTERNAL["source"]])

    def test_a_folder_of_gitkeeps_and_caches_is_not_listed(self):
        write(self.root, "languages/go/skills/__pycache__/x.pyc", "")
        self.run_main()
        sources = [e["source"] for e in json.loads(self.text())["plugins"]]
        self.assertEqual(sources, ["./", "./languages/jvm", EXTERNAL["source"]])

    def test_check_reports_a_changed_description_and_writes_nothing(self):
        self.run_main()
        plugin(self.root, "", "aidd", "Any project at all.")
        before = self.text()
        self.assertEqual(self.run_main("--check"), (1, (
            ".claude-plugin/marketplace.json: entry for ./ (aidd): description is "
            "\"Any project.\", a rewrite writes \"Any project at all.\"\n"
            "marketplace: 1 difference(s); run python3.14 scripts/marketplace.py\n"), ""))
        self.assertEqual(self.text(), before)

    def test_check_reports_a_stale_entry_for_a_folder_now_empty_and_a_missing_one(self):
        self.run_main()
        (self.root / "languages/jvm/agents/reviewer.md").unlink()
        write(self.root, "languages/go/commands/build.md", "")
        self.assertEqual(self.run_main("--check"), (1, (
            ".claude-plugin/marketplace.json: missing entry for ./languages/go (aidd-go)\n"
            ".claude-plugin/marketplace.json: extra entry for ./languages/jvm (aidd-jvm): its "
            "folder holds "
            "no plugin with a skill, agent, command or hook\n"
            "marketplace: 2 difference(s); run python3.14 scripts/marketplace.py\n"), ""))

    def test_check_reports_a_field_a_rewrite_drops_order_and_formatting(self):
        local = {"name": "aidd", "source": "./", "description": "Any project."}
        jvm = {"name": "aidd-jvm", "source": "./languages/jvm",
               "description": "The JVM — Kotlin too."}
        base = {"name": "dexpace", "owner": {"name": "dexpace"},
                "metadata": {"description": "dexpace plugins."}}
        cases = [
            ([{**local, "version": "1.0.0"}, jvm, EXTERNAL],
             'entry for ./ (aidd): version is "1.0.0", a rewrite writes absent'),
            ([EXTERNAL, local, jvm],
             "entries are out of order: the local ones come first, the root then by path, then "
             "the others as written"),
            ([{"source": "./", "name": "aidd", "description": "Any project."}, jvm, EXTERNAL],
             "key order differs from what a rewrite writes"),
        ]
        for plugins, want in cases:
            with self.subTest(want):
                self.write_marketplace({"name": "dexpace", "owner": base["owner"],
                                        "plugins": plugins, "metadata": base["metadata"]})
                code, out, _ = self.run_main("--check")
                self.assertEqual((code, out.split("\n")[0]),
                                 (1, f"{marketplace.MARKETPLACE}: {want}"))
        self.run_main()
        write(self.root, marketplace.MARKETPLACE, json.dumps(json.loads(self.text())))
        code, out, _ = self.run_main("--check")
        self.assertEqual((code, out.split("\n")[0]), (
            1, f"{marketplace.MARKETPLACE}: formatting differs from what a rewrite writes"))

    def test_an_unreadable_file_cannot_be_checked(self):
        cases = [
            (lambda: (self.root / marketplace.MARKETPLACE).unlink(),
             ".claude-plugin/marketplace.json does not exist"),
            (lambda: write(self.root, marketplace.MARKETPLACE, "{"),
             ".claude-plugin/marketplace.json is not valid JSON: "),
            (lambda: write(self.root, marketplace.MARKETPLACE, '{"plugins": {}}'),
             ".claude-plugin/marketplace.json is not an object with a list of plugins"),
            (lambda: write(self.root, "languages/go/.claude-plugin/plugin.json", "{"),
             "languages/go/.claude-plugin/plugin.json is not valid JSON: "),
            (lambda: write(self.root, "languages/go/.claude-plugin/plugin.json",
                           '{"name": "aidd-go"}'),
             "languages/go/.claude-plugin/plugin.json has no description"),
            (lambda: write(self.root, ".claude-plugin/plugin.json", '{"description": "x"}'),
             ".claude-plugin/plugin.json has no name"),
        ]
        for plant, want in cases:
            with self.subTest(want):
                self.tearDown()
                self.setUp()
                plant()
                for args in ((), ("--check",)):
                    code, out, err = self.run_main(*args)
                    self.assertEqual((code, out), (2, ""))
                    self.assertStartsWith(err, f"marketplace: {want}")


if __name__ == "__main__":
    unittest.main()
