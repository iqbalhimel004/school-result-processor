"""Regression for two exact-tie pairs detected by an external Shapla audit.

The test data is synthetic. No student names, IDs, marks or PDF pages are committed.
"""
from copy import deepcopy
from decimal import Decimal as D

from test_batch import synthetic_student
from school_result_processor.pipeline import recalculate
from school_result_processor.independent_audit import audit_arithmetic


def test_merit_exact_ties_use_roll_not_original_card_page():
    data = []
    for roll, original_page in [(28, 1), (20, 2), (64, 3), (62, 4)]:
        entry = synthetic_student(f"SYN-TIE-{roll}", f"Synthetic {roll}", "One", roll=roll)
        entry["source_page"] = original_page
        data.append(entry)
    processed, _ = recalculate(data)
    assert [p["roll"] for p in processed] == [20, 28, 62, 64]
    assert [p["section_merit"] for p in processed] == [1, 2, 3, 4]
    assert audit_arithmetic(data, processed)["section_merit_verified"] == 4


def test_merit_total_breaks_equal_gpa_before_roll():
    s1 = synthetic_student("SYN-1", "Synthetic A", "One", roll=2)
    s2 = synthetic_student("SYN-2", "Synthetic B", "One", roll=1)
    # Add 1 point while remaining in same subject grade band.
    s1["subjects"][0]["cq"] += D("1")
    s1["subjects"][0]["original_total"] += D("1")
    processed, _ = recalculate([s2, s1])
    assert [p["roll"] for p in processed] == [2, 1]
    assert audit_arithmetic([s2, s1], processed)["section_merit_verified"] == 2
