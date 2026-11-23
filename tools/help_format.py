"""Commit help filename and section conventions."""

import re

HELP_DIR = "docs/help"
SECTIONS = (
    "1. What changed",
    "2. Why",
    "3. How it works",
    "4. How it was verified",
    "5. Risks, edge cases, and what could break",
    "6. Rollback / how to revert safely",
    "7. Traceability row",
    "8. Suggested owner and Conventional Commit message",
)
SLUG = r"[a-z0-9]+(?:-[a-z0-9]+)*"
NAME = re.compile(rf"(?P<date>\d{{4}}-\d{{2}}-\d{{2}})-(?P<seq>\d{{2}})-[a-z]+-{SLUG}\.md")
