# AI/IDE AGENT OPERATING INSTRUCTIONS — School Result Processor

**Purpose:** This root file is the persistent handoff for a new ChatGPT conversation, Gemini/Antigravity, Codex, GitHub Copilot, and any developer. Always read this file FIRST. The user should not have to repeat decisions from the earlier 2026 result-processing conversation.

## CURRENT PRIORITY: Fast-track all 614 Class 6–8 final results (2026-12-17)

**Read [the urgent all-sections fast-track handoff](docs/FAST_TRACK_ALL_CLASS_6_TO_8_2026_HANDOFF.md) BEFORE following older generic PDF/parser instructions.** The user has now supplied 18 readable original PDFs for **9 sections and 614 students** through the private Google Drive folder linked there. The IMMEDIATE task is to make **18 final A4 PDFs**, using verified one-off LOCAL extraction plus the existing `pipeline.recalculate`, `verify_component_caps`, `audit_arithmetic`, `FinalA4Design` and full final-PDF readback. **Do not first spend hours building permanent source adapters.** The normal `finalize_section` CLI does NOT accept the different new A4 page geometry as-is; do not pretend it does. This is an execution priority, not evidence that corrected final PDFs exist. Preserve strict school rules, privacy and full independent verification; do not hand-type 614 students.

## December 17, 2026 independent audit — resolved for Shapla, not Class 6/7

Read the [independent PR #10 acceptance](docs/PR10_INDEPENDENT_DELTA_ACCEPTANCE_2026_12_17.md) and [historical failing baseline](docs/ANTIGRAVITY_INDEPENDENT_AUDIT_2026_12_17.md). Class Eight/Shapla's full two-source processing and 24/24 mutations passed external re-audit on exact PR head SHA 390a664; PR #10 was squash-merged as `d649df4`. This does NOT establish real Class Six/Seven support. Post-merge main Actions run `#50051069306` failed before step execution because the account's 2,000 monthly free GitHub Actions minutes were exhausted (not a Python test failure); run `py -m pytest -q` and wheel verification locally while hosted minutes are exhausted.

## Mandatory read order

1. [docs/FAST_TRACK_ALL_CLASS_6_TO_8_2026_HANDOFF.md](docs/FAST_TRACK_ALL_CLASS_6_TO_8_2026_HANDOFF.md) — **URGENT CURRENT user task, real 18-PDF inventory, efficient scratch-extraction/QA path**.
3. [docs/START_HERE_NEW_CHAT.md](docs/START_HERE_NEW_CHAT.md) — current project status, canonical workflows, user intentions and limits.
2. [docs/RESULT_RULES_6_TO_8.md](docs/RESULT_RULES_6_TO_8.md) — binding Class Six/Seven/Eight math, grading, merit, promotion-comment policy.
4. [docs/FINAL_A4_DESIGN_SPEC.md](docs/FINAL_A4_DESIGN_SPEC.md) — exact approved printable Result Card and Merit List appearance and content.
5. [docs/RUNBOOK_AND_ACCEPTANCE_BN.md](docs/RUNBOOK_AND_ACCEPTANCE_BN.md) — Bengali operating instructions, PDF render/verification, common errors, source handoff.
6. [docs/PROJECT_HISTORY_AND_DECISIONS.md](docs/PROJECT_HISTORY_AND_DECISIONS.md) — why the rules and design evolved, past audit corrections, pull requests and decisions.
7. [docs/CLASS9_FUTURE_REQUIREMENTS.md](docs/CLASS9_FUTURE_REQUIREMENTS.md) — future-only Class Nine policies, unresolved decisions; DO NOT activate them for Class Six–Eight.
8. [docs/EDUSITEBD_FUTURE_INTEGRATION.md](docs/EDUSITEBD_FUTURE_INTEGRATION.md) — future site/module implementation proposal, not an existing integration.
9. [README.md](README.md), [SECURITY.md](SECURITY.md), relevant source and tests.

## User's goals and non-negotiables

- Input for each section: **exactly two original PDFs**: the school's original Section Merit List plus individual student Result Cards. Do not derive the result from an earlier AI-corrected PDF/CSV.
- Output: exactly the approved **A4 portrait student cards** (one page/student) and **A4 landscape section merit**, monochrome printable with the original school header, no student photos or QR, auto-filled editable one-line class teacher comment, **genuine automatically bundled small Head Teacher signature**, and footer **Powered by www.iqbalsir.bd**.
- Correct marks and grades with the deterministic Class 6–8 policy. Reconstruct independently and audit all students, not samples.
- Language papers form combined grade/pass groups: Bangla 1+2 and English 1+2. Do not flag one paper alone as failed.
- Rank: displayed GPA DESC, corrected grand total DESC, Roll ASC on exact ties. Important: two wrong tie swaps were found and repaired after external audit.
- No **Class Merit** in a single-section PDF; other sections are required. Do not print "Class Merit: Pending", "Preview", "Review Copy" or official-distribution draft notices on the approved final layout.
- Teacher-comment classification is exact and school-specified: PASS; FAILED (PROMOTED); FAILED (SPECIALLY PROMOTED); FAILED.
- Do not change mark/grade/ranking policy to improve appearance. Preserve numbers while editing design.
- User explicitly authorized bundling the authentic Head Teacher signature in the **private** repository. It already exists as package asset; NEVER ask them to re-upload it for normal use.
- The GitHub repo is the single code/design source of truth. Do not duplicate implementations in new chats or rely on long copied prompts instead of reading it.
- Finish and validate Class Six to Eight first. Class Nine is a later separate project.
- When the user asks for a **sample of one card**, produce ONE local sample first, not 84 changed cards before approval.

## Execution: choose the right entrypoint

**New final A4 output from two originals (DEFAULT):**
```powershell
py -m school_result_processor.finalize_section --cards "C:\SchoolPrivate\cards.pdf" --merit "C:\SchoolPrivate\merit.pdf" --output "C:\SchoolPrivate\output-new"
```
No `--signature` needed; approved signature ships in `src/school_result_processor/assets/headteacher_signature.png`. The year is auto-read from the source originals; optional `--year YYYY` must MATCH and cannot silently override it. Require Lato fonts locally. Use `--profile` when the source subject list/components differ from the reviewed built-in Shapla profile.

**Other entrypoints:** `school_result_processor.profile_inspect` creates an intentionally UNAPPROVED profile draft; `school_result_processor.batch` is an older multi-section preview/CSV workflow with different PDF design and does **NOT** replace `finalize_section`.

**Design edit:** Change `src/school_result_processor/final_a4.py` and, if behavior changes, update the normative design spec. Keep A4 measurements and score verification intact. Generate a one-page test if requested, render and inspect; run tests; only then generate all pages.

## Evidence and testing

- Run `py -m pytest -q` (or `python -m pytest -q` where installed). Current post-PR #10 (`d649df4`) baseline: **81 tests passed** (up from 63 at historical v0.4.2 baseline `26b7c63`); rerun locally on any change without relying on paid Actions minutes.
- The source two-PDF and full final-PDF regression was proven for **Class Eight/Shapla** (84 students, 10 papers, 800 possible marks; original pass/fail 37/47, corrected 40/44). A previous external audit caught two exact-tie misorderings; final rank logic corrected.
- Final verified Shapla 84-page PDF + 4-page merit checks (post-PR #10 `verify()`): **9,240** card body cells (all 11 columns including Subject Name) + **756** card total-row cells + **1,344** merit row cells = **11,340 PDF table cell checks**, plus summary tiles, combined language summaries, grading scale, genuine signature RGBA pixel+alpha mask, writable comment widgets, and **156** bold+underlined failed-group paper score checks. These counts are for that validated dataset, NOT for any future class.
- No claim of 100% support for arbitrary scans, unknown original PDF geometry, new school branding, Class 6/7 untested real profiles, or future Class Nine. Fail clearly and develop a verified adapter rather than inventing data.
- Render first/middle/last PDF pages and inspect appearance. Numeric text checks are not sufficient for visual sign-off.
- Never commit student PDFs, names, IDs, marks, derived result files or photos to GitHub. The single authorized signature asset is an explicit exception. Source documents supplied in chat belong in the local processing workspace.

## Version control and communication

- Read the current main branch and active PRs before editing. Make changes in a feature branch, add tests, run CI, then merge only verified changes.
- For ambiguous input or failing data checks, report the exact offending source file/page/student/subject; never silently cap, guess or set blanks to zero.
- A successful student result requires correct arithmetic, source-to-source reconciliation, PDF text field validation AND visual/print QA, with clear scope limitations.
- If input PDFs are not attached, first check the **authenticated private Drive folder** recorded in the fast-track handoff; fetch from there if connected. If inaccessible, explain the access blocker and request the originals once, never the bundled signature. Do not claim source files were fetched if they were not.
- When asked about `edusitebd.tech`, read the destination site's actual repository/framework FIRST and then follow the future integration blueprint; do not assume a Next.js, Django or Flask stack.
