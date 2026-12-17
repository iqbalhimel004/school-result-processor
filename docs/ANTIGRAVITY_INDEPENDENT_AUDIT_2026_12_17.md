# Independent Antigravity Neon Audit — December 17, 2026 — Historical Failing Baseline

**RESOLUTION UPDATE:** This file documents the historic failed main commit 26b7c63 and why fixes were required. The follow-up independent delta audit PASSED F-01 through F-13 for Shapla on PR #10 SHA 390a664, with 24/24 controlled mutations rejected; PR #10 was squash-merged as d649df4. Read [PR10_INDEPENDENT_DELTA_ACCEPTANCE_2026_12_17.md](PR10_INDEPENDENT_DELTA_ACCEPTANCE_2026_12_17.md) for exact scope and remaining Class Six/Seven/source-layout limitations. The old "do not merge" instructions below are preserved as HISTORICAL acceptance gates, not current PR status.

## Historical audited baseline

Audited main SHA: 26b7c63e5689e1b8a1ca80b99d30f603924360a8 (v0.4.2). Independent verdict: **FAIL** despite passing the then-current 63 synthetic unit tests. The user supplied the original detailed INDEPENDENT_AUDIT_REPORT.md, INDEPENDENT_FINDINGS.csv, TEST_MATRIX.md, AUDIT_EVIDENCE.zip, and the audit transcript. Do not commit source PDF student data or other raw private evidence.

**Critical reproduced failure:** The unmodified baseline crashed on six genuine Shapla Result Cards (pages 6,20,26,60,79,81). A broad metadata-label coordinate window mistakenly counted the word "Medium" in the VALUE "Bangla Medium" as a second metadata label. The auditor temporarily bypassed this condition in-memory for its subsequent computation audit. After the bypass, all 84 genuine Shapla student calculations matched an independent calculator (2,268 numeric components, 840 paper totals, 672 graded groups, all grades/GPAs/ranks, 156 bold failed-paper marks), but the unmodified command remained broken.

**Verification gap:** 13 of 24 controlled corruption cases were improperly accepted by old arithmetic/PDF auditors. This is why prior CI success was not sufficient for publication.

## Findings and branch-fix status

PATCHED-IN-PR means a candidate correction exists, not that independent re-audit passed.

| Finding | Severity | Description | Status |
| --- | --- | --- | --- |
| F-01 | Critical | Long-name metadata label/value collision breaks original Shapla extraction | PATCHED-IN-PR: anchor labels to ID x-coordinate, test actual PDF coordinate uniqueness across 84 originals plus unmocked synthetic extraction |
| F-02 | High | Independent arithmetic ignores overall Grade, class/medium/shift and negative inputs | PATCHED-IN-PR: independently validate all and add mutation tests |
| F-03 | High | PDF verifier misses Subject Name, Grade/Result tiles, language boxes, Grading Scale, exact Roll and writable comments | PATCHED-IN-PR: detailed PDF region/widget comparison |
| F-04 | High | Wrong signature image passes by preserving image count | PATCHED-IN-PR: verify authentic color/SMask pixels, dimensions, location |
| F-05 | High | Static non-Shapla BGS legend, unverified Merit footer/summary/underlines | PATCHED-IN-PR: dynamic legend and rendered footer/vector checks |
| F-06 | High | Long names crash Merit List generation | PATCHED-IN-PR: 2-line name rendering |
| F-07 | Medium | Blank/boolean mark treated as N/A or raw exception | PATCHED-IN-PR: fail-closed pure rules and arithmetic |
| F-08 | Medium | Fixed default 2026 year silently corrupts newer/older source header | PATCHED-IN-PR: source year is mandatory and auto-derived, optional year must match |
| F-09 | Medium | Original Merit with 4-digit Roll or wrapped name silently drops rows | PATCHED-IN-PR: five-digit Roll, wrapped names, actionable parse errors |
| F-10 | Medium | Legacy entrypoints produce nonfinal preview/CSV but can be invoked accidentally | PATCHED-IN-PR: --legacy-preview explicit opt-in |
| F-11 | Medium | ReportLab font cache reused the first TTF path across runs | PATCHED-IN-PR: path-digest font aliases |
| F-12 | Medium | Unhandled AuditMismatch and profile subject-count IndexError | PATCHED-IN-PR: clean exception handling and roster validation |
| F-13 | Medium | Historical test count 59 stale; module contradicts bundled signature | PATCHED-IN-PR: docs corrected to 63 at audited baseline SHA, module docstring corrected |
| F-14 | Medium | Little source PDF extraction CI coverage; no real Class Six/Seven source | PARTIAL: added unmocked native-text end-to-end synthetic 2-PDF test; genuine Class Six and Seven pairs still NOT TESTED |
| F-15 | Low | Hardcoded school location and minor comment-widget baseline polish | PENDING: school-approved current design unchanged; needs explicit later school/multischool config decision |

## Hard acceptance gates before a final release

1. GitHub CI runs Python 3.11/3.12 green on final commit, with no private student data committed.
2. FULL unmodified source extractor + finalize_section CLI on BOTH genuine original Shapla PDFs, without monkeypatch: 84 students and no errors.
3. Independent recomputation: original 37/47 PASS/FAIL, corrected 40/44; comments 40/14/9/21, 156 failed-group paper score highlights; zero mismatches on every original component and generated paper/group/GPA/merit.
4. Full rendered 84-card + 4-page merit visual/field verification and genuine signature in all pages; compare first/middle/last and every fail-category page.
5. Re-run ALL 24 original controlled independent mutation cases on patched output/verifier and confirm each corrupted output is rejected (or record specifically unsupported cases). Passing only synthetic CI tests is not sufficient.
6. Verify real Class Six and Seven original source profiles/geometry before stating those classes are production ready.

The user has the full original Antigravity audit evidence. Do not claim full repair or merge this draft PR into main until actual end-to-end Shapla and mutation re-audit are independently verified. A future new chat should begin at AGENTS.md and this file.
