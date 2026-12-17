"""Prevent regression of the A-to-Z new-chat handoff documentation.

Only checks public project text and synthetic code structure; never reads real
student records or executes any school grading change.
"""
from pathlib import Path
import re

ROOT = Path(__file__).resolve().parents[1]

REQUIRED = [
    "AGENTS.md",
    "README.md",
    "docs/START_HERE_NEW_CHAT.md",
    "docs/RESULT_RULES_6_TO_8.md",
    "docs/FINAL_A4_DESIGN_SPEC.md",
    "docs/RUNBOOK_AND_ACCEPTANCE_BN.md",
    "docs/PROJECT_HISTORY_AND_DECISIONS.md",
    "docs/CLASS9_FUTURE_REQUIREMENTS.md",
    "docs/EDUSITEBD_FUTURE_INTEGRATION.md",
]


def read(path):
    return (ROOT / path).read_text(encoding="utf-8")


def test_all_mandatory_handoff_documents_are_present_and_substantial():
    for path in REQUIRED:
        file = ROOT / path
        assert file.exists(), f"Missing handoff document {path}"
        assert len(read(path)) > 900, f"Document unexpectedly empty: {path}"


def test_internal_readme_and_agents_links_are_resolvable():
    for path in ("AGENTS.md", "README.md"):
        text = read(path)
        for raw in re.findall(r"\]\(([^)]+)\)", text):
            if "://" in raw or raw.startswith("#"):
                continue
            target = raw.split("#", 1)[0]
            assert (ROOT / Path(path).parent / target).exists(), (
                f"{path} links to nonexistent {raw}")


def test_policy_handoff_retains_critical_rules_and_scope():
    rules = read("docs/RESULT_RULES_6_TO_8.md")
    assert "89→90" in rules and "99→100" in rules
    assert "ROUND_HALF_EVEN" in rules
    assert "Roll ASC" in rules
    assert "FAILED (SPECIALLY PROMOTED)" in rules
    assert "50/150" in rules
    assert "second" in rules.lower()
    future = read("docs/CLASS9_FUTURE_REQUIREMENTS.md")
    for token in ("MCQ", "CQ", "Practical", "25", "50", "70", "30",
                  "17", "23", "10", "NOT IMPLEMENTED"):
        assert token in future


def test_design_and_signature_and_website_plans_are_consistent():
    spec = read("docs/FINAL_A4_DESIGN_SPEC.md")
    guide = read("docs/START_HERE_NEW_CHAT.md")
    assert "headteacher_signature.png" in spec
    assert "headteacher_signature.png" in guide
    assert "Powered by www.iqbalsir.bd" in spec
    assert "edusitebd.tech" in read("docs/EDUSITEBD_FUTURE_INTEGRATION.md")
    assert "Class Nine" in read("docs/PROJECT_HISTORY_AND_DECISIONS.md")
    assert (ROOT / "src/school_result_processor/assets/headteacher_signature.png").exists()
