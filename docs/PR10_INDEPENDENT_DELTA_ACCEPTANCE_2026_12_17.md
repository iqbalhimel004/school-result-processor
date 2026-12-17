# PR #10 Independent Delta Audit — Accepted Shapla Scope (2026-12-17)

## What was independently tested

The user supplied an Antigravity Neon re-audit transcript dated 2026-12-17. The independent test target was EXACT PR #10 head SHA `390a664827804cb1b5d87ff3f6929654679e0e4d`, compared with previously failing main `26b7c63e5689e1b8a1ca80b99d30f603924360a8`. Antigravity's reported run was strictly read-only. Its detailed artifacts were generated on the user's machine at `E:/school result processor/independent_forensic_audit/pr10_delta_review/` and are NOT stored in this code repository.

**Result:** Class Eight/Shapla E2E PASS at the tested SHA, **Class Six/Seven rollout NOT YET VERIFIED**.

- Original genuine Shapla source: unmodified processor successfully parsed 84/84 Result Cards and 84/84 original Merit List rows; zero original-source reconciliation differences.
- Independent calculations: 2,268 applicable numeric components, 1,092 N/A components, 840 individual paper totals and 672 grade-group computations. Original PASS/FAIL 37/47, corrected 40/44. Teacher comments: 40 PASS / 14 FAILED (PROMOTED) / 9 FAILED (SPECIALLY PROMOTED) / 21 FAILED.
- Final PDF: 84 A4 portrait cards + 4 A4 landscape Merit List pages; 840 subject-name cells, 336 summary tiles, 168 language boxes, 588 grading-scale cells, 84 writable comments, 84 identical approved signature image+alpha masks, 156 bold/underlined failed paper scores, 684 correctly unbolded passing paper scores; 0 recorded discrepancies.
- Previous 13 falsely accepted alterations are now detected. All 24/24 controlled PDF/logic mutations rejected. All 124/124 independent rule/boundary cases passed.
- 81/81 unit tests passed in Antigravity's Python 3.14.3 environment; overall line coverage 82% (finalize_section 86%, final_a4 90%). The *exact audited SHA* also had green GitHub PR CI on Python 3.11 and 3.12 with wheel signature packaging verified: [PR CI run #50047802730](https://github.com/iqbalhimel004/school-result-processor/actions/runs/50047802730).

## Independent finding closure

The previous independent baseline report found F-01 Critical parser failure, F-02..F-06 High, F-07..F-14 Medium and F-15 Low.

- **F-01 to F-13:** independent auditor reported PASS (13/13 resolved) on exact SHA above.
- **F-14: PARTIAL:** synthetic unmocked full two-original-PDF regression added and CI coverage improved; the auditor did NOT run genuine Class Six or Class Seven PDFs. A separate Drive inspection found the available Class Six/Seven print PDFs are vector-outlined, not native selectable text like Shapla; this requires either a text-preserving school-software export plus validated parser or a different carefully verified extraction adapter. **Do not use this Shapla PASS to claim those classes are production-ready.**
- **F-15: LOW DEFERRED:** approved school location text is hard-coded to Kishoreganj, minor AcroForm baseline polish, and possible PyMuPDF future deprecation warnings. None were blocking for the tested Shapla school.

## Merge and follow-up CI status

PR #10 was marked Ready and **squash-merged to main** with SHA `d649df4b0b9c8e4ee60a4190f55a5cb376e21ec5`, preserving the independently audited application code changes.

**Post-merge GitHub Actions note:** main push run [#50051069306](https://github.com/iqbalhimel004/school-result-processor/actions/runs/50051069306) failed on its first attempt and a rerun, with neither job executing a step (`steps=[]`, `runner_id=0`, no runner name; approximately 2-second runtime; `BlobNotFound` on logs). Confirmed root cause: the repository's GitHub account **exhausted its 2,000 included monthly free GitHub Actions minutes** (paid overage billing disabled). This is **not a Python test failure**; PR #10 head commit `390a664` passed Python 3.11 and 3.12 CI prior to exhaustion. While hosted minutes are exhausted, local Windows verification (`py -m pytest -q` plus local wheel signature verification) serves as the zero-cost test gate, with Actions workflow cost optimization tracked in a dedicated follow-up branch/PR.

## Correct next steps

1. Keep zero-cost local Windows verification (`py -m pytest -q` + wheel packaging check) as the active test gate while free hosted minutes are exhausted, and avoid triggering unnecessary GitHub-hosted runs on docs-only or superseded PR commits.
2. Obtain genuine Class Six/Seven **selectable-text original** Result Card + Merit List PDF pairs, if possible from Chrome `Save as PDF` or the school software's text-preserving export. Check native text with PyMuPDF. Existing Drive copies are vector outlines with zero text extraction, so the Shapla source parser cannot ingest them as-is.
3. Build class-specific strict source adapters / confirmed component-cap profiles only after verifying real examples. Independently reconcile every row; never infer unknown score fields.
4. Keep Class Nine separate-component passes and `edusitebd.tech` integration as future work until Class Six–Eight real-source rollout is complete.

These notes summarize a user-provided independent audit transcript, GitHub-retrieved CI/merge metadata, and prior Drive inspection; they are not a re-execution of the external Antigravity scripts within GitHub.
