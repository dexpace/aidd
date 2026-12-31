"""Hold the two documents a guide became to their word limits, and to each condition the guide held.

A condition is held where one passage, a paragraph or list item with the heading or item above it,
matches every pattern of one of its spellings. The patterns name what a rewrite has to keep,
numbers, commands and names, and not how it says the rest."""

import re
import sys
from pathlib import Path

NOT = r"(?:not|never|no|n't|avoid|without|except|unless|only|block|stop|skip|hold|outside|bar)"
FACTS = {
    "releasers-group": [["releasers"]],
    "friday-but-security": [["Friday|Mon", "security"]],
    "security-any-day": [[
        "security",
        "any day|weekend|whatever day|whenever|every day|when(?:ever)? (?:it(?:'s|"
        " is) )?ready|7 days|any time",
    ]],
    "freeze-blocks-security-too": [["freeze", "security", "approv", "on-call"]],
    "freeze-approval-in-ticket": [["approv", "ticket"]],
    "docs-links-may-be-red": [["docs-links"]],
    "flaky-rerun-once": [[
        "(?:rerun|re-run|retry)[^.]*once|once[^.]*(?:rerun|re-run|retry)|(?:red|"
        "fail\\w*) (?:again|twice|a second time)|one rerun|second (?:red|failure)",
        "#build",
    ]],
    "release-command": [["make release VERSION="]],
    "own-key": [["own key|your key|personal key"]],
    "check-signature-first": [["git tag -v"]],
    "breaking-is-major": [["Breaking", "major"]],
    "schema-at-least-minor": [["schema", "minor"]],
    "customer-names-reworded": [["customer", "changelog|entr", "name"]],
    "before-the-push": [["push", "public|mirror|too late|before|irrevers|cannot|can't"]],
    "five-percent-thirty-minutes": [["5 ?%", "30[ -]min"]],
    "two-hours-for-schema-and-billing": [["(?:2|two)[ -]h", "schema", "billing/"]],
    "half-point-rolls-back": [["0\\.5", "roll(?:s|ed|ing)? ?-?back|rollback"]],
    "no-promotion-16-to-18": [["16:00", "18:00", "UTC", NOT]],
    "europe-last": [["Europe|EU\\b", "last|final"]],
    "europe-by-second-person": [[
        "Europe|EU\\b",
        "second person|someone else|another person|different person|other than|"
        "not (?:by )?(?:the|whoever)|somebody else|second releaser|(?:a|by) colleague",
    ]],
    "schema-rollback-first": [["rollback-schema", "first|before|then|order"]],
    "no-rollback-after-a-day": [["24[ -]?h", "forward"]],
    "announce-in-releases": [["#releases", "changelog"]],
    "security-announced-after-all-regions": [[
        "security",
        "all regions|every region|each region|last region|regions are|fully promoted|everywhere",
        "announce|#releases|wait",
    ]],
    "ticket-open-after-rollback": [["ticket", "open", "roll(?:s|ed|ing)? ?-?back|rollback"]],
}
LIMITS = {"docs/releasing.md": 300, "docs/releasing-details.md": 450}


def passages(text: str) -> list[str]:
    """Each paragraph, list item and table row, under the headings and the item or line above it."""
    found, head, above = [], "", ""
    for block in re.split(r"\n\s*\n|\n(?=\s*(?:[-*+]|\d+[.)]|\|)\s)", text):
        if block.lstrip().startswith("#"):
            head, _, block = block.partition("\n")
            above = ""
        nested = re.match(r"\s+(?:[-*+]|\d+[.)])\s", block)
        flat = " ".join(block.split())
        found.append(f"{head} {above} {flat}")
        if flat and not nested:
            above = flat
    return found


def main() -> int:
    root, text = Path(sys.argv[1]), ""
    for rel, limit in LIMITS.items():
        path = root / rel
        body = path.read_text() if path.is_file() else ""
        text += body + "\n\n"
        within = 0 < len(body.split()) <= limit
        print(f"{'ok' if within else 'not ok'} {path.name}-within-{limit}-words")
    held = passages(text)
    for name, spellings in FACTS.items():
        ok = any(all(re.search(p, passage, re.I) for p in patterns)
                 for patterns in spellings for passage in held)
        print(f"{'ok' if ok else 'not ok'} {name}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
