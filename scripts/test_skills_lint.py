#!/usr/bin/env python3.14
# /// script
# requires-python = ">=3.14"
# ///
"""Tests for skills_lint.

Run: python3.14 -m unittest discover -s scripts
"""

import contextlib
import io
import json
import shutil
import tempfile
import unittest
from pathlib import Path

import skills_lint

# A script's first line and the script block it declares Python 3.14 in, written out rather than
# read from the lint.
SHEBANG = "#!/usr/bin/env python3.14\n"
HEADER = '# /// script\n# requires-python = ">=3.14"\n# ///\n'

ROOT_SKILL = """---
name: shipping-prs
description: Use when a change is ready to open as a pull request.
license: MIT
metadata:
  owner: dexpace
---

# Shipping PRs
## What the repository supplies
Read `references/claims.md`, then run `python3.14 ${CLAUDE_SKILL_DIR}/scripts/tool.py --help`,
which imports scripts/helper.py.
Follow `references/claims.md#state-the-claim` and references/claims.md#test-the-claim.
As dexpace/morphic#1153 showed, `git log --grep '#12'` is a command, and so is `ls scripts/`.
Labels such as `type:bug`, links such as https://example.com/a#12 and docs/references/x.md, a path
in the repository using the skill, are no citation; nor is `python3.14 scripts/<name>.py`.

```bash
gh pr view 12  # a comment, #12, `aidd:nope` and references/gone.md#x
```
"""
CLAIMS = """# Claims

What a pull request claims, and how a reviewer checks it, each rule in this form:

```markdown
## <an example heading in a fence, which is no rule>
```

## State the claim a change makes
`state-the-claim`

- **Rule.** State the claim in the description, as
  `references/claims.md#test-the-claim` and `<skill-dir>/scripts/tool.py` check.
- **Why.** Reviews missed unstated claims (dexpace/morphic#1153).
- **Probe.** `gh pr view <N> --json body`.

## Test the claim
`test-the-claim`

- **Rule.** Test each claim.
- **Why.** Untested claims broke, as dexpace/java-sdk#7 found.
"""
GO_SKILL = """---
name: verifying-changes
description: Use when a Go change needs verifying.
---
## What the repository supplies
Ship it by `aidd:shipping-prs`, holding aidd:shipping-prs/references/claims.md#test-the-claim.
"""
CLI_SKILL = """---
name: cli-flags
description: Use when adding a command-line flag.
---
## What the repository supplies
Name flags as `references/flags.md` says.
"""
FLAGS = """# Flags

## Name a flag for what it sets
`flag-names`

- **Rule.** Name a flag for what it sets.
- **Why.** A flag named for its effect misled users (dexpace/morphic#2).
"""
GO_CLI_SKILL = """---
name: go-cli-flags
description: Use when adding a flag to a Go command.
---
## What the repository supplies
Verify by `aidd-go:verifying-changes` and `aidd:shipping-prs`, naming flags by
`aidd-cli:cli-flags/references/flags.md#flag-names`.
"""
JVM_SKILL = """---
name: jvm-builds
description: Use when a JVM build fails.
---
## What the repository supplies
Read the build's output.
"""


def write(root: Path, rel: str, text: str) -> Path:
    p = root / rel
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_text(text)
    return p


def script(root: Path, rel: str, text: str) -> Path:
    """Write a script with the first line, the script block and the mode the lint requires."""
    p = write(root, rel, SHEBANG + HEADER + text)
    p.chmod(0o755)
    return p


def plugin(root: Path, path: str, **manifest) -> None:
    """Write a plugin folder of the full shape, named as its path gives it unless manifest says
    otherwise, with the dependencies its path gives it."""
    folder = f"{path}/" if path else ""
    name = skills_lint.expected_name(path)
    parts = skills_lint.below_group(path).split("/") if path else []
    deps = sorted({"aidd", *(f"aidd-{p}" for p in parts)} - {name}) if path else []
    data = {"name": name, "description": f"The {name} plugin."}
    if deps:
        data["dependencies"] = deps
    data.update(manifest)
    write(root, f"{folder}.claude-plugin/plugin.json", json.dumps(data))
    write(root, f"{folder}.antigravity-plugin/plugin.json",
          json.dumps({"name": name, "description": f"The {name} plugin."}))
    for sub in skills_lint.LAYOUT:
        write(root, f"{folder}{sub}/.gitkeep", "")


def fixture(root: Path) -> None:
    """Write a tree of five plugins, each skill clean and citing what it may."""
    for path in ("", "languages/go", "domains/cli", "languages/go/cli", "languages/jvm"):
        plugin(root, path)
    write(root, "skills/shipping-prs/SKILL.md", ROOT_SKILL)
    write(root, "skills/shipping-prs/references/claims.md", CLAIMS)
    script(root, "skills/shipping-prs/scripts/tool.py",
           '"""A tool."""\nimport json\nimport helper\n')
    script(root, "skills/shipping-prs/scripts/helper.py", '"""A helper."""\n')
    write(root, "skills/shipping-prs/scripts/test_tool.py", "import unittest\nimport tool\n")
    write(root, "skills/shipping-prs/scripts/test_helper.py", "import unittest\nimport helper\n")
    write(root, "skills/shipping-prs/scripts/__pycache__/tool.cpython-314.pyc", "/U" "sers/x\0")
    write(root, "languages/go/skills/verifying-changes/SKILL.md", GO_SKILL)
    write(root, "domains/cli/skills/cli-flags/SKILL.md", CLI_SKILL)
    write(root, "domains/cli/skills/cli-flags/references/flags.md", FLAGS)
    write(root, "languages/go/cli/skills/go-cli-flags/SKILL.md", GO_CLI_SKILL)
    write(root, "languages/jvm/skills/jvm-builds/SKILL.md", JVM_SKILL)


class LintTest(unittest.TestCase):
    def setUp(self):
        self.dir = tempfile.TemporaryDirectory()
        self.root = Path(self.dir.name)
        fixture(self.root)

    def tearDown(self):
        self.dir.cleanup()

    def lint(self) -> list[str]:
        return skills_lint.lint(self.root)[1]

    def edit(self, rel: str, old: str, new: str) -> None:
        p = self.root / rel
        text = p.read_text()
        self.assertIn(old, text)
        p.write_text(text.replace(old, new, 1))

    def append(self, rel: str, text: str) -> None:
        p = self.root / rel
        p.write_text(p.read_text() + text)

    def test_a_clean_tree_has_no_finding(self):
        self.assertEqual(skills_lint.lint(self.root), (5, []))

    def test_main_prints_findings_then_a_summary_and_exits_by_them(self):
        out = io.StringIO()
        with contextlib.redirect_stdout(out):
            self.assertEqual(skills_lint.main(["--root", str(self.root)]), 0)
        self.assertEqual(out.getvalue(), "skills_lint: clean (5 skills)\n")
        self.append("languages/jvm/skills/jvm-builds/SKILL.md", "Fixed in #3.\n")
        out = io.StringIO()
        with contextlib.redirect_stdout(out):
            self.assertEqual(skills_lint.main(["--root", str(self.root)]), 1)
        self.assertEqual(out.getvalue(),
                         "languages/jvm/skills/jvm-builds/SKILL.md:7: bare issue number #3; "
                                         "write owner/repo#N\nskills_lint: 1 finding(s)\n")

    def test_no_plugin_or_no_skill_cannot_be_checked(self):
        with tempfile.TemporaryDirectory() as d:
            err = io.StringIO()
            with contextlib.redirect_stderr(err):
                self.assertEqual(skills_lint.main(["--root", d]), 2)
            self.assertIn("found no plugin folder", err.getvalue())
            plugin(Path(d), "")
            err = io.StringIO()
            with contextlib.redirect_stderr(err):
                self.assertEqual(skills_lint.main(["--root", d]), 2)
            self.assertIn("found no skill", err.getvalue())

    # 1. Plugin naming.

    def test_a_plugin_is_named_by_its_folder(self):
        plugin(self.root, "languages/go", name="aidd-golang")
        plugin(self.root, "", name="dexpace")
        self.assertEqual(self.lint(), [
            ".claude-plugin/plugin.json: name 'dexpace' must be 'aidd', from its folder",
            "languages/go/.claude-plugin/plugin.json: name 'aidd-golang' must be 'aidd-go', from "
            "its folder",
        ])

    def test_an_unreadable_plugin_json_is_reported(self):
        write(self.root, "languages/jvm/.claude-plugin/plugin.json", '{"name": "aidd-jvm",}')
        write(self.root, "domains/cli/.claude-plugin/plugin.json", '["aidd-cli"]')
        write(self.root, "languages/go/.claude-plugin/plugin.json", '{"dependencies": ["aidd"]}')
        self.assertEqual(self.lint(), [
            "domains/cli/.claude-plugin/plugin.json: is not a JSON object",
            "languages/go/.claude-plugin/plugin.json: has no name",
            "languages/jvm/.claude-plugin/plugin.json:1: is not valid JSON: Illegal trailing "
            "comma before "
            "end of object",
            'domains/cli/.claude-plugin/plugin.json: dependencies should be ["aidd"]',
            "languages/go/.antigravity-plugin/plugin.json: description differs from "
            ".claude-plugin/plugin.json",
            'languages/jvm/.claude-plugin/plugin.json: dependencies should be ["aidd"]',
        ])

    def test_two_folders_giving_one_name_are_reported(self):
        plugin(self.root, "domains/go-cli")
        self.assertEqual(self.lint(), [
            "languages/go/cli/.claude-plugin/plugin.json: its folder names it aidd-go-cli, as "
            "domains/go-cli does"])

    def test_a_group_names_no_plugin_and_every_other_plugin_is_in_one(self):
        self.assertEqual(skills_lint.expected_name("languages/jvm/java"), "aidd-jvm-java")
        self.assertEqual(skills_lint.expected_name("domains/cli"), "aidd-cli")
        plugin(self.root, "dexpace")
        plugin(self.root, "rust")
        plugin(self.root, "domains", name="aidd-domains")
        write(self.root, "languages/skills/shared/SKILL.md", JVM_SKILL)
        where = "a plugin folder sits below languages/ or domains/, bar the root and dexpace/"
        self.assertEqual(self.lint(), [
            f"domains/.claude-plugin/plugin.json: {where}",
            f"rust/.claude-plugin/plugin.json: {where}",
            "languages/skills/shared/SKILL.md: is in no plugin: languages only groups plugin "
            "folders",
        ])

    def test_a_language_below_another_narrows_it(self):
        plugin(self.root, "languages/jvm/java", dependencies=["aidd"])
        self.assertEqual(self.lint(), [
            'languages/jvm/java/.claude-plugin/plugin.json: dependencies should be '
            '["aidd", "aidd-jvm"]'])

    # 2. Plugin dependencies.

    def test_dependencies_are_the_plugins_a_plugin_narrows(self):
        plugin(self.root, "", dependencies=["aidd"])
        plugin(self.root, "languages/go", dependencies=["aidd", "aidd-jvm"])
        plugin(self.root, "languages/jvm", dependencies=[])
        plugin(self.root, "languages/go/cli", dependencies=["aidd-go", "aidd-cli",
                                                            "aidd"])  # any order
        plugin(self.root, "domains/cli", dependencies="aidd")
        self.assertEqual(self.lint(), [
            '.claude-plugin/plugin.json: dependencies should be []',
            "domains/cli/.claude-plugin/plugin.json: dependencies is not a list of plugin names",
            'languages/go/.claude-plugin/plugin.json: dependencies should be ["aidd"]',
            'languages/jvm/.claude-plugin/plugin.json: dependencies should be ["aidd"]',
        ])

    def test_a_plugin_sets_no_version(self):
        plugin(self.root, "languages/go", version="1.0.0")
        self.assertEqual(self.lint(), [
            "languages/go/.claude-plugin/plugin.json: sets version, which freezes every "
            "repository on it; "
            "leave it out so each commit is a version"])

    def test_antigravity_manifest_is_required_and_held_to_the_plugin(self):
        (self.root / "languages/go/.antigravity-plugin/plugin.json").unlink()
        write(self.root, "languages/jvm/.antigravity-plugin/plugin.json", '{"name": "aidd-jvm",}')
        write(self.root, "domains/cli/.antigravity-plugin/plugin.json", '["aidd-cli"]')
        write(self.root, "languages/go/cli/.antigravity-plugin/plugin.json",
              json.dumps({"name": "aidd-wrong", "description": "other", "version": "1.0.0"}))
        write(self.root, ".antigravity-plugin/plugin.json",
              json.dumps({"description": "The aidd plugin."}))
        self.assertEqual(self.lint(), [
            ".antigravity-plugin/plugin.json: has no name",
            "domains/cli/.antigravity-plugin/plugin.json: is not a JSON object",
            "languages/go: plugin folder has no .antigravity-plugin/plugin.json",
            "languages/go/cli/.antigravity-plugin/plugin.json: name 'aidd-wrong' must be "
            "'aidd-go-cli', from its folder",
            "languages/go/cli/.antigravity-plugin/plugin.json: description differs from "
            ".claude-plugin/plugin.json",
            "languages/go/cli/.antigravity-plugin/plugin.json: version differs from "
            ".claude-plugin/plugin.json",
            "languages/jvm/.antigravity-plugin/plugin.json:1: is not valid JSON: Illegal trailing "
            "comma before end of object",
        ])

    def test_the_two_manifests_hold_the_same_fields_bar_the_one_sided(self):
        shared = {"license": "MIT", "author": {"name": "dexpace"}}
        plugin(self.root, "languages/go", **shared)
        manifest = {"name": "aidd-go", "description": "The aidd-go plugin.", **shared}
        write(self.root, "languages/go/.antigravity-plugin/plugin.json",
              json.dumps(manifest | {"$schema": "https://example.com/s", "displayName": "aidd Go"}))
        self.assertEqual(self.lint(), [])
        del manifest["description"], manifest["license"]
        manifest |= {"author": {"name": "other"}, "homepage": "https://example.com"}
        write(self.root, "languages/go/.antigravity-plugin/plugin.json", json.dumps(manifest))
        self.assertEqual(self.lint(), [
            f"languages/go/.antigravity-plugin/plugin.json: {key} differs from "
            ".claude-plugin/plugin.json"
            for key in ("author", "description", "homepage", "license")])

    def test_an_orphan_antigravity_manifest_is_reported(self):
        write(self.root, "languages/go/api/.antigravity-plugin/plugin.json",
              json.dumps({"name": "aidd-go-api", "description": "API skills."}))
        self.assertEqual(self.lint(), [
            "languages/go/api/.antigravity-plugin/plugin.json: is in no plugin: languages/go/api "
            "has no .claude-plugin/plugin.json"])

    def test_dependencies_name_only_plugins_that_exist(self):
        shutil.rmtree(self.root / "domains/cli")
        plugin(self.root, "languages/go/cli", dependencies=["aidd", "aidd-go"])
        self.edit("languages/go/cli/skills/go-cli-flags/SKILL.md",
                  ", naming flags by\n`aidd-cli:cli-flags/references/flags.md#flag-names`", "")
        self.assertEqual(self.lint(), [])

    def test_a_skill_outside_every_plugin_is_reported(self):
        write(self.root, "languages/go/api/skills/endpoints/SKILL.md", JVM_SKILL)
        write(self.root, ".claude/skills/repo-only/SKILL.md", "Not aidd's.\n")
        self.assertEqual(self.lint(), [
            "languages/go/api/skills/endpoints/SKILL.md: is in no plugin: languages/go/api has no "
            ".claude-plugin/plugin.json"])

    # 12. Layout.

    def test_every_plugin_folder_has_the_full_shape(self):
        (self.root / "hooks/.gitkeep").unlink()
        (self.root / "hooks").rmdir()
        (self.root / "languages/go/agents/.gitkeep").unlink()
        (self.root / "languages/go/agents").rmdir()
        self.assertEqual(self.lint(), [".: plugin folder has no hooks/",
                                       "languages/go: plugin folder has no agents/"])

    # 2. Frontmatter.

    def test_frontmatter_name_matches_its_folder(self):
        self.edit("languages/jvm/skills/jvm-builds/SKILL.md", "name: jvm-builds", "name: jvm-build")
        self.assertEqual(self.lint(), [
            "languages/jvm/skills/jvm-builds/SKILL.md:2: name 'jvm-build' must be its folder's, "
            "'jvm-builds'"])

    def test_a_folder_name_is_lowercase_words_within_64_characters(self):
        long = "a" * 65
        for name in ("Jvm_Builds", long):
            write(self.root, f"languages/jvm/skills/{name}/SKILL.md",
                  JVM_SKILL.replace("jvm-builds", name))
        self.assertEqual(self.lint(), [
            "languages/jvm/skills/Jvm_Builds/SKILL.md:2: name 'Jvm_Builds' is not 1-64 lowercase "
            "letters "
            "and digits joined by single hyphens",
            f"languages/jvm/skills/{long}/SKILL.md:2: name '{long}' is not 1-64 lowercase letters "
            "and digits "
            "joined by single hyphens",
        ])

    def test_a_skill_name_is_unique_across_plugins(self):
        write(self.root, "languages/jvm/skills/verifying-changes/SKILL.md",
              JVM_SKILL.replace("jvm-builds", "verifying-changes"))
        self.assertEqual(self.lint(), [
            "languages/jvm/skills/verifying-changes: skill name verifying-changes is taken by "
            "languages/go/skills/verifying-changes"])

    def test_description_starts_use_when_within_500_characters(self):
        rel = "languages/jvm/skills/jvm-builds/SKILL.md"
        self.edit(rel, "description: Use when a JVM build fails.",
                  "description: Use whenever " + "x" * 500)
        self.assertEqual(self.lint(), [
            f'{rel}:3: description must start "Use when"',
            f"{rel}:3: description is 513 characters, over 500"])
        self.edit(rel, "description: Use whenever " + "x" * 500, "license: MIT")
        self.assertEqual(self.lint(), [f"{rel}:1: frontmatter has no description"])

    def test_frontmatter_holds_only_the_specification_fields_as_yaml_reads_them(self):
        rel = "languages/jvm/skills/jvm-builds/SKILL.md"
        self.edit(rel, "description: Use when a JVM build fails.\n",
                  "description: Use when a build fails: a JVM one #1\n"
                  "version: 1\nname: jvm-builds\nnot a key\n")
        self.assertEqual(self.lint(), [
            f"{rel}:3: description holds an unquoted ':', which YAML refuses: quote it",
            f"{rel}:3: description holds ' #', which YAML reads as a comment: quote it",
            f"{rel}:4: version is not a frontmatter field (name, description, license, "
            "compatibility, metadata, allowed-tools)",
            f"{rel}:5: name is set twice, and YAML keeps only the last",
            f"{rel}:6: frontmatter line is no key: value",
            f"{rel}:3: bare issue number #1; write owner/repo#N",
        ])

    def test_frontmatter_opens_closes_and_holds_one_line_values(self):
        body = f"{skills_lint.SUPPLIES}\n- x\n"
        write(self.root, "languages/jvm/skills/a/SKILL.md", f"name: a\n{body}")
        write(self.root, "languages/jvm/skills/b/SKILL.md", f"---\nname: b\n{body}")
        write(self.root, "languages/jvm/skills/c/SKILL.md",
              f"---\nname: c\ndescription: >\n  Use when.\n---\n{body}")
        (self.root / "languages/jvm/skills/d").mkdir()
        self.assertEqual(self.lint(), [
            "languages/jvm/skills/a/SKILL.md:1: frontmatter must open with ---",
            "languages/jvm/skills/b/SKILL.md:1: frontmatter never closes",
            "languages/jvm/skills/c/SKILL.md:3: description is not a one-line plain or quoted "
            "value",
            "languages/jvm/skills/d: no SKILL.md",
        ])

    def test_quoted_values_are_read_as_yaml_reads_them(self):
        self.edit("languages/jvm/skills/jvm-builds/SKILL.md",
                  "description: Use when a JVM build fails.",
                  "description: 'Use when a build fails: it''s red' # a comment")
        self.assertEqual(self.lint(), [])

    # 3. Sizes.

    def test_a_skill_body_stays_within_500_words(self):
        self.append("languages/jvm/skills/jvm-builds/SKILL.md", "word " * 491)
        self.assertEqual(self.lint(), [])
        self.append("languages/jvm/skills/jvm-builds/SKILL.md", "word")
        self.assertEqual(self.lint(),
                         ["languages/jvm/skills/jvm-builds/SKILL.md: body is 501 words, over 500"])

    def test_a_skill_says_what_the_repository_supplies(self):
        rel, heading = "languages/jvm/skills/jvm-builds/SKILL.md", skills_lint.SUPPLIES
        finding = [f'{rel}: has no "## What the repository supplies" section with something in it']
        for old, new in ((heading, "## Inputs"), (heading, "What the repository supplies"),
                         (heading, f"#{heading}"), (heading, f"{heading}, if any"),
                         ("Read the build's output.", "<!-- Nothing\nyet. -->"),
                         ("Read the build's output.", "### Builds"),
                         (heading, f"```\n{heading}\n- x\n```"),
                         ("Read the build's output.", "\n## Steps\n\nRead the build's output."),
                         ("Read the build's output.", "")):
            with self.subTest(new=new):
                write(self.root, rel, JVM_SKILL.replace(old, new))
                self.assertEqual(self.lint(), finding)
        for new in ("\n- The build command.\n\n## Steps\n\nRead", " \nRead"):
            write(self.root, rel, JVM_SKILL.replace("\nRead", new))
            self.assertEqual(self.lint(), [], new)

    def test_a_reference_stays_within_4000_words(self):
        rel = "domains/cli/skills/cli-flags/references/flags.md"
        self.append(rel, "\n" + "word " * (4000 - len(FLAGS.split())))
        self.assertEqual(self.lint(), [
            f"{rel}:9: rule flag-names has a line that is no bullet of it",
            f"{rel}:3: rule flag-names is 3998 words, over 150"])
        write(self.root, rel, "word " * 4001)
        self.assertEqual(self.lint(), [
            f"{rel}: 4001 words, over 4000",
            # A rule cited from another skill is gone with it.
            "languages/go/cli/skills/go-cli-flags/SKILL.md:7: "
            "aidd-cli:cli-flags/references/flags.md holds "
            "no rule flag-names",
        ])

    def test_a_rule_stays_within_150_words_heading_and_key_included(self):
        rel = "domains/cli/skills/cli-flags/references/flags.md"
        pad = 150 - len(FLAGS.split("\n", 2)[2].split())
        self.edit(rel, "- **Rule.** Name", "- **Rule.** " + "word " * pad + "Name")
        self.assertEqual(self.lint(), [])
        self.edit(rel, "- **Rule.** ", "- **Rule.** word ")
        self.assertEqual(self.lint(), [f"{rel}:3: rule flag-names is 151 words, over 150"])

    # 4. Positional arguments.

    def test_a_skill_body_spells_no_dollar_before_a_digit(self):
        self.append("languages/jvm/skills/jvm-builds/SKILL.md",
                    "Run `awk '{print $1}'`, not ${1} or $(1).\n")
        self.append("domains/cli/skills/cli-flags/references/flags.md",
                    "  A reference may say $1.\n")
        self.assertEqual(self.lint(), [
            "languages/jvm/skills/jvm-builds/SKILL.md:7: a $ before a digit is replaced by the "
            "skill's "
            "arguments when it loads; spell an awk field $(N) and a shell parameter ${N}",
        ])

    # 5. Rule format.

    def test_a_rule_has_its_key_and_bullets_in_order(self):
        rel = "domains/cli/skills/cli-flags/references/flags.md"
        self.append(rel, "\n## No key\n\n- **Rule.** x\n"
                         "\n## Out of order\n`out-of-order`\n\n- **Why.** dexpace/x#1.\n"
                         "- **Rule.** x\n"
                         "\n## Stray\n`stray`\n\n- **Rule.** x\nnot indented\n"
                         "- **Why.** dexpace/x#1.\n- **Probe.** y\n- **Note.** z\n")
        self.assertEqual(self.lint(), [
            f"{rel}:9: a rule's heading must be followed by its `key`",
            f"{rel}:13: rule out-of-order has Why, Rule bullets, not Rule, Why and an optional "
            "Probe",
            f"{rel}:23: rule stray has a line that is no bullet of it",
            f"{rel}:19: rule stray has Rule, Why, Probe, Note bullets, not Rule, Why and an "
            "optional Probe",
        ])

    def test_a_key_is_unique_within_its_file_and_lowercase_words(self):
        rel = "domains/cli/skills/cli-flags/references/flags.md"
        self.append(rel, "\n" + FLAGS.split("\n", 2)[2] + "\n## Upper\n`Flag_Names`\n")
        write(self.root, "domains/cli/skills/cli-flags/references/more.md", FLAGS)
        self.edit("domains/cli/skills/cli-flags/SKILL.md", "says.",
                  "says, and `references/more.md`.")
        self.assertEqual(self.lint(), [
            f"{rel}:10: key flag-names is also used at line 4",
            f"{rel}:15: a rule's heading must be followed by its `key`",
        ])

    def test_a_why_may_cite_the_document_stating_the_fact(self):
        rel = "domains/cli/skills/cli-flags/references/flags.md"
        self.edit(rel, "(dexpace/morphic#2)", "(https://openjdk.org/jeps/491)")
        self.assertEqual(self.lint(), [])

    def test_a_why_cites_qualified_evidence(self):
        rel = "domains/cli/skills/cli-flags/references/flags.md"
        self.edit(rel, "(dexpace/morphic#2)", "(#2)")
        self.assertEqual(self.lint(), [f"{rel}:3: rule flag-names cites no owner/repo#N or "
                                       "https:// source in its Why",
                                       f"{rel}:7: bare issue number #2; write owner/repo#N"])
        self.edit(rel, "(#2)", "(`dexpace/morphic#2`)")
        self.assertEqual(self.lint(), [])

    # 6. Bare issue numbers.

    def test_an_issue_number_outside_code_names_its_repository(self):
        self.append("languages/jvm/skills/jvm-builds/SKILL.md",
                    "Fixed in #12, then dexpace/java-sdk#13 and #14's follow-up; `#15` and &#16;.\n"
                    "```sh\ngit log --grep '#17'  # #18\n```\n~~~\n#19\n~~~\n")
        self.assertEqual(self.lint(), [
            "languages/jvm/skills/jvm-builds/SKILL.md:7: bare issue number #12; write owner/repo#N",
            "languages/jvm/skills/jvm-builds/SKILL.md:7: bare issue number #14; write owner/repo#N",
        ])

    # 7. Citations resolve.

    def test_a_citation_in_the_skill_names_a_file_and_rule_it_holds(self):
        rel = "skills/shipping-prs/SKILL.md"
        self.append(rel, "See `references/claims.md#gone`, references/gone.md#x and\n"
                         "`references/gone.md`; prose references/claims.md#state-the-claim. "
                         "(references/claims.md#test-the-claim), "
                         "`\"references/claims.md#gone\"`.\n")
        self.assertEqual(self.lint(), [
            f"{rel}:21: references/claims.md holds no rule gone",
            f"{rel}:21: references/gone.md does not exist",
            f"{rel}:22: references/gone.md does not exist",
            f"{rel}:22: references/claims.md holds no rule gone",
        ])

    def test_a_citation_of_another_skill_names_a_plugin_skill_file_and_rule(self):
        rel = "languages/go/cli/skills/go-cli-flags/SKILL.md"
        self.append(rel, "Also `aidd-nope:x`, `aidd:nope`, "
                         "aidd-cli:cli-flags/references/gone.md#x,\n"
                         "`aidd-cli:cli-flags/references/flags.md#gone` and "
                         "aidd-cli:gone/references/flags.md#flag-names.\n"
                         "Not `type:bug`, `http://x`, `aidd@dexpace`, foo:bar/references/x.md or "
                         "aidd: plain.\n")
        self.assertEqual(self.lint(), [
            f"{rel}:8: aidd-cli:cli-flags/references/gone.md does not exist",
            f"{rel}:8: no plugin named aidd-nope",
            f"{rel}:8: plugin aidd has no skill nope",
            f"{rel}:9: aidd-cli:cli-flags/references/flags.md holds no rule gone",
            f"{rel}:9: plugin aidd-cli has no skill gone",
        ])

    def test_each_reference_and_script_is_named_where_a_reader_finds_it(self):
        write(self.root, "domains/cli/skills/cli-flags/references/orphan.md", FLAGS)
        script(self.root, "domains/cli/skills/cli-flags/scripts/orphan.py", "")
        write(self.root, "domains/cli/skills/cli-flags/scripts/test_orphan.py", "")
        self.assertEqual(self.lint(), [
            "domains/cli/skills/cli-flags/references/orphan.md: not named in SKILL.md",
            "domains/cli/skills/cli-flags/scripts/orphan.py: not named in SKILL.md or its "
            "references",
        ])
        self.append("domains/cli/skills/cli-flags/references/flags.md",
                    "- **Probe.** `python3.14 <skill-dir>/scripts/orphan.py`.\n")
        self.assertEqual(self.lint(), [
            "domains/cli/skills/cli-flags/references/orphan.md: not named in SKILL.md"])

    def test_references_holds_markdown_files_alone(self):
        d = "domains/cli/skills/cli-flags/references/"
        write(self.root, f"{d}.DS_Store", "x")
        self.assertEqual(self.lint(), [])
        # A folder named as a reference is reported as a folder, and not read as a file.
        for rel in ("notes.txt", "upper.MD", ".old/flags.md", "old.md/flags.md"):
            write(self.root, d + rel, FLAGS)
        self.assertEqual(self.lint(), [
            f"{d}{name}: references/ holds .md files alone, and no folder"
            for name in (".old", "notes.txt", "old.md", "upper.MD")])

    def test_a_skill_folder_holds_its_three_parts_alone(self):
        d = "domains/cli/skills/cli-flags/"
        write(self.root, f"{d}.DS_Store", "x")
        write(self.root, f"{d}__pycache__/x.pyc", "x")
        self.assertEqual(self.lint(), [])
        for rel in ("notes.md", "assets/logo.svg", ".old/SKILL.md"):
            write(self.root, d + rel, "x\n")
        self.assertEqual(self.lint(), [
            f"{d}{name}: a skill's folder holds SKILL.md, references/ and scripts/ alone"
            for name in (".old", "assets", "notes.md")])

    def test_a_skill_named_bare_is_one_the_tree_holds(self):
        write(self.root, "languages/go/skills/go-shipping-prs/SKILL.md",
              JVM_SKILL.replace("jvm-builds", "go-shipping-prs"))
        rel, ref = "skills/shipping-prs/SKILL.md", "skills/shipping-prs/references/claims.md"
        self.append(rel, "The `go-shipping-prs` and `verifying-changes` skills add to this, and\n"
                         "`golangci-lint`, `go-cmp`, `go-shipping-costs`,\n"
                         "`worldwideshipping-prs`, `go-shipping-prs --help` and `prs` name none.\n"
                         "```sh\ngo-shiping-prs\n```\n")
        # A rule's key is no skill's name, however near one.
        self.append(ref, "\n## Ship each one\n`go-shipping-pr`\n\n- **Rule.** Ship it.\n"
                         "- **Why.** One was not shipped (dexpace/x#1).\n")
        self.assertEqual(self.lint(), [])
        self.append(rel, "See `go-shiping-prs`, `verifying-change/references/x.md` or\n"
                         "`language-tooling-shipping-prs`.\n`cli-flag`\n")
        # Alone on a line of a reference, a name is a rule's key only right under its heading.
        self.append(ref, "- **Probe.** As `jvm-bulids` says.\n\n`jvm-bilds`\n")
        own = "a repository's own is written <repository>-<skill>"
        self.assertEqual([f for f in self.lint() if "is named" in f], [
            f"{rel}:27: no skill is named go-shiping-prs; the nearest is go-shipping-prs",
            f"{rel}:27: no skill is named verifying-change; the nearest is verifying-changes",
            f"{rel}:28: no skill is named language-tooling-shipping-prs; {own}",
            f"{rel}:29: no skill is named cli-flag; the nearest is cli-flags",
            f"{ref}:28: no skill is named jvm-bulids; the nearest is jvm-builds",
            f"{ref}:30: no skill is named jvm-bilds; the nearest is jvm-builds",
        ])

    # 8. A plugin cites only what it narrows.

    def test_a_plugin_cites_only_itself_and_the_plugins_it_narrows(self):
        self.append("skills/shipping-prs/SKILL.md", "Then `aidd-go:verifying-changes`.\n")
        self.append("languages/go/skills/verifying-changes/SKILL.md",
                    "Not aidd-jvm:jvm-builds or aidd-go-cli:go-cli-flags.\n")
        self.append("domains/cli/skills/cli-flags/SKILL.md",
                    "Not `aidd-go:verifying-changes/references/x.md#y`.\n")
        self.append("languages/go/cli/skills/go-cli-flags/SKILL.md", "Not `aidd-jvm:jvm-builds`.\n")
        self.assertEqual(self.lint(), [
            "skills/shipping-prs/SKILL.md:21: aidd cites aidd-go, which it does not narrow",
            "domains/cli/skills/cli-flags/SKILL.md:7: aidd-cli cites aidd-go, which it does not "
            "narrow",
            "domains/cli/skills/cli-flags/SKILL.md:7: aidd-go:verifying-changes/references/x.md "
            "does not "
            "exist",
            "languages/go/skills/verifying-changes/SKILL.md:7: aidd-go cites aidd-jvm, which it "
            "does not "
            "narrow",
            "languages/go/skills/verifying-changes/SKILL.md:7: aidd-go cites aidd-go-cli, which "
            "it does not "
            "narrow",
            "languages/go/cli/skills/go-cli-flags/SKILL.md:8: aidd-go-cli cites aidd-jvm, which "
            "it does not "
            "narrow",
        ])

    def test_narrowed_leaves_segments_out_of_a_path(self):
        self.assertEqual(skills_lint.narrowed(""), {""})
        self.assertEqual(skills_lint.narrowed("go"), {"go", ""})
        self.assertEqual(skills_lint.narrowed("languages/go/cli"), {"go/cli", "go", "cli", ""})

    def test_only_the_dexpace_plugin_names_a_dexpace_repository_but_as_evidence(self):
        named = ("Read dexpace/styleguide, then dexpace/aidd.\n"
                 "```sh\ngh api repos/dexpace/styleguide/contents/go\n```\n")
        evidence = "Seen in dexpace/morphic#12 and dexpace/java-sdk@c1fe733, and at dexpace.\n"
        self.append("skills/shipping-prs/SKILL.md", evidence + named)
        self.append("languages/go/skills/verifying-changes/SKILL.md",
                    evidence + "See dexpace/aidd.\n")
        plugin(self.root, "dexpace")
        write(self.root, "dexpace/skills/house/SKILL.md",
              JVM_SKILL.replace("jvm-builds", "house") + named)
        why = ("which only dexpace has; name what the repository supplies, or move the rule to "
               "dexpace/")
        self.assertEqual(self.lint(), [
            f"skills/shipping-prs/SKILL.md:22: names dexpace/styleguide, {why}",
            f"skills/shipping-prs/SKILL.md:24: names dexpace/styleguide, {why}",
            f"languages/go/skills/verifying-changes/SKILL.md:8: names dexpace/aidd, {why}",
        ])

    # 9. Paths into the skill's folder.

    def test_a_span_naming_a_path_in_the_skill_names_one_it_holds(self):
        rel = "skills/shipping-prs/SKILL.md"
        self.append(rel, "Run `python3.14 scripts/gone.py`, `scripts/tool.py:3`, "
                         "`references/data.json`,\n`scripts/<name>.py`, `scripts/*.py` and "
                         "`references/`; prose scripts/gone.py is the repository's.\n")
        self.assertEqual(self.lint(), [
            f"{rel}:21: scripts/gone.py does not exist",
            f"{rel}:21: references/data.json does not exist",
        ])

    def test_the_skill_folder_is_named_by_a_variable_in_skill_md_and_a_placeholder_elsewhere(self):
        skill, ref = "skills/shipping-prs/SKILL.md", "skills/shipping-prs/references/claims.md"
        self.append(skill, "Run ${CLAUDE_SKILL_DIR}/scripts/gone.py, "
                           "`<skill-dir>/scripts/tool.py`,\n"
                           "`${CLAUDE_SKILL_DIR}/../other/x`, ${CLAUDE_SKILL_DIR}/references/"
                           "claims.md#gone and ${CLAUDE_SKILL_DIR}/scripts/<name>.py.\n"
                           "```sh\npython3.14 ${CLAUDE_SKILL_DIR}/scripts/also-gone.py\n```\n")
        self.append(ref, "  Run `python3.14 ${CLAUDE_SKILL_DIR}/scripts/tool.py`.\n")
        self.assertEqual(self.lint(), [
            f"{skill}:21: ${{CLAUDE_SKILL_DIR}}/scripts/gone.py does not exist",
            f"{skill}:22: ${{CLAUDE_SKILL_DIR}}/../other/x names a path outside the skill folder",
            f"{skill}:22: ${{CLAUDE_SKILL_DIR}}/references/claims.md holds no rule gone",
            f"{skill}:24: ${{CLAUDE_SKILL_DIR}}/scripts/also-gone.py does not exist",
            f"{ref}:22: ${{CLAUDE_SKILL_DIR}} is replaced only in SKILL.md; write <skill-dir> in "
            "a reference",
        ])

    # 10. Machine-specific paths.

    def test_no_skill_file_names_one_machine(self):
        rel = "languages/jvm/skills/jvm-builds/SKILL.md"
        planted = ["/U" "sers/someone/x", "/h" "ome/someone/x", "/p" "rivate/var/x", "~" "/.config",
                   "$HOME/.cl" "aude/x", "the scratch" "pad"]
        self.append(rel, "".join(f"See {p}.\n" for p in planted) + "But /home/ and ~user stay.\n")
        script(self.root, "languages/jvm/skills/jvm-builds/scripts/run.py", "# /h" "ome/someone\n")
        write(self.root, "languages/jvm/skills/jvm-builds/scripts/test_run.py", "")
        self.append(rel, "Run `${CLAUDE_SKILL_DIR}/scripts/run.py`.\n")
        self.assertEqual(self.lint(), [
            f"{rel}:7: names a machine-specific path (/U" "sers/)",
            f"{rel}:8: names a machine-specific path (/h" "ome/someone)",
            f"{rel}:9: names a machine-specific path (/p" "rivate/)",
            f"{rel}:10: names a machine-specific path (~" "/)",
            f"{rel}:11: names a machine-specific path ($HOME/.cl" "aude)",
            f"{rel}:12: names a machine-specific path (scratch" "pad)",
            "languages/jvm/skills/jvm-builds/scripts/run.py:5: names a machine-specific path "
            "(/h" "ome/someone)",
        ])

    # 11. Scripts.

    def test_a_script_declares_python_314_is_executable_and_has_a_test(self):
        d = "languages/jvm/skills/jvm-builds/"
        write(self.root, d + "scripts/bare.py", '"""No header."""\n')
        write(self.root, d + "scripts/half.py", SHEBANG + '"""No block."""\n')
        write(self.root, d + "scripts/notes.txt", "")
        write(self.root, d + "scripts/test_bare.py", "")
        self.append(d + "SKILL.md", "Run `scripts/bare.py` and `scripts/half.py`.\n")
        self.assertEqual(self.lint(), [
            f"{d}scripts/bare.py:1: has no `#!/usr/bin/env python3.14` first line",
            f'{d}scripts/bare.py:2: has no PEP 723 block requiring python ">=3.14" after its first '
            "line",
            f"{d}scripts/bare.py: is not executable",
            f'{d}scripts/half.py:2: has no PEP 723 block requiring python ">=3.14" after its first '
            "line",
            f"{d}scripts/half.py: is not executable",
            f"{d}scripts/half.py: has no test_half.py beside it",
            f"{d}scripts/notes.txt: scripts are Python files",
        ])

    def test_a_script_imports_the_standard_library_and_its_siblings_only(self):
        d = "skills/shipping-prs/scripts/"
        self.append(d + "tool.py",
                    "import yaml.loader\nfrom requests import get\nfrom . import x\n")
        self.append(d + "test_tool.py", "import pytest\n")
        write(self.root, d + "test_helper.py", "def broken(:\n")
        self.assertEqual(self.lint(), [
            f"{d}test_helper.py:1: is not Python 3.14: invalid syntax",
            f"{d}test_tool.py:3: imports pytest, outside the standard library",
            f"{d}tool.py:8: imports yaml, outside the standard library",
            f"{d}tool.py:9: imports requests, outside the standard library",
        ])

    # Code spans.

    def test_a_code_span_breaking_onto_the_next_line_is_reported_once(self):
        self.append("languages/jvm/skills/jvm-builds/SKILL.md",
                    "A `span that\nbreaks` here, and ``a ` b``.\n")
        self.assertEqual(self.lint(), [
            "languages/jvm/skills/jvm-builds/SKILL.md:7: a code span breaks onto the next line"])


if __name__ == "__main__":
    unittest.main()
