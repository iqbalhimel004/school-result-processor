# School Result Processor - Class 6 to 8

A private, offline, deterministic Python system for correcting examination results from **two original school PDFs per section** and producing the user-approved **A4 black-and-white final PDFs**.

**Version 0.4.2 - Exact Shapla design contract:** [docs/FINAL_A4_DESIGN_SPEC.md](docs/FINAL_A4_DESIGN_SPEC.md).

## URGENT: Finish all 2026 Class 6–8 sections NOW

**Latest user instruction (2026-12-17):** Process the **9 complete original-PDF pairs, 614 students**, in the [private Google Drive source folder](https://drive.google.com/drive/u/0/folders/1ZP9ffHWO9mzz2EaHOm1zv5U-ZkIAgSIh). Prioritize producing **18 verified final A4 PDFs**; do not postpone this batch to implement permanent extraction adapters. Follow the [complete fast-track execution handoff](docs/FAST_TRACK_ALL_CLASS_6_TO_8_2026_HANDOFF.md) for exact filenames/counts, observed layout exceptions, one-off local extraction, reuse of `pipeline.recalculate` and `FinalA4Design`, source reconciliation, school logo/signature and mandatory full QA. The current normal `finalize_section` CLI **will fail on many of the new A4 original layouts** and must not be presented as their working ingestion method. **Original file readability has been checked; corrected full-class outputs are not yet complete.** All private data and intermediate files stay local.

## START HERE: New Chat, Gemini, Antigravity, Codex, IDE

Read **[AGENTS.md](AGENTS.md)** first, then the [complete new-chat handoff](docs/START_HERE_NEW_CHAT.md). All durable requirements from the original school-result conversation are documented in:

- [**URGENT fast-track 18-original-PDF / 614-student result finalization**](docs/FAST_TRACK_ALL_CLASS_6_TO_8_2026_HANDOFF.md)
- [Class 6–8 correction, grade/GPA, promotion-comment, Merit policy](docs/RESULT_RULES_6_TO_8.md)
- [Exact approved black-and-white A4 PDF design](docs/FINAL_A4_DESIGN_SPEC.md)
- [Bengali operating and verification runbook](docs/RUNBOOK_AND_ACCEPTANCE_BN.md)
- [Full project history, decisions, mistakes and PR links](docs/PROJECT_HISTORY_AND_DECISIONS.md)
- [Future-only Class Nine separate CQ/MCQ/Practical passing](docs/CLASS9_FUTURE_REQUIREMENTS.md)
- [Future edusitebd.tech website integration plan](docs/EDUSITEBD_FUTURE_INTEGRATION.md)

**New-chat use:** For this current full-class job, first use the private Drive folder in the fast-track handoff (if the AI has authorized access); user should not need to re-upload the 18 PDFs when the connector works. For an unrelated future section, upload the TWO ORIGINAL PDFs; ask the AI to read AGENTS.md and produce final A4 results. The Head Teacher signature is auto-bundled. For a design change, specify the PDF part to modify; if requesting a sample, the AI must show ONE Result Card first. Class Nine and edusitebd.tech integration are documented future work, not presently completed.


## Do not commit student information

Keep student IDs, names, marks, exam PDFs, result cards and outputs locally. The authorized Head Teacher signature supplied by the school is **permanently bundled as one verified PNG asset in this private GitHub repository** so it is automatically inserted on every Result Card; no repeated signature file is required. See [SECURITY.md](SECURITY.md).

## Independent audit remediation status

Independent Antigravity re-audit of PR #10 **PASSED for genuine Class Eight/Shapla**, including 84 source cards, 84 merit rows, 24/24 mutation rejections, 124/124 rule boundary cases and all final PDF checks. [Read the accepted delta audit and outstanding scope](docs/PR10_INDEPENDENT_DELTA_ACCEPTANCE_2026_12_17.md). These fixes have been merged (`d649df4`), while actual Class Six/Seven source PDFs require separate extraction adapters and validation. Post-merge main Actions failed before step execution because the account's 2,000 monthly free GitHub Actions minutes were exhausted (PR #10 commit `390a664` passed Python 3.11/3.12 CI prior to exhaustion); run `py -m pytest -q` locally for zero-cost verification.

## Quick start on Windows

Install Python 3.10 or newer and Lato Regular/Bold fonts on the PC. In PowerShell in the repository:

~~~powershell
py -m pip install -e ".[test]"
py -m pytest -q

py -m school_result_processor.finalize_section --cards "C:\SchoolPrivate\shapla-result-card.pdf" --merit "C:\SchoolPrivate\shapla.pdf" --output "C:\SchoolPrivate\results\shapla-final"
~~~

The authorized bundled signature is used automatically. Only if changing the signer, optionally pass --signature or set SCHOOL_RESULT_SIGNATURE. The exam year is now extracted from every ORIGINAL Result Card. Optional --year is a strict consistency check; mismatches BLOCK output. If fonts are not auto-detected, pass --font-regular and --font-bold with their installed local TTF paths. **Do not commit or distribute font binaries.**

An unfamiliar subject roster requires a school-reviewed profile with caps and one short_label per subject. Create an **unapproved draft** with:

~~~powershell
py -m school_result_processor.profile_inspect --cards "C:\SchoolPrivate\six-cards.pdf" --draft "C:\SchoolPrivate\six-profile-draft.json"
~~~

After official maxima are entered and checked, set reviewed_by_school true and pass --profile "C:\SchoolPrivate\six-approved.json" to the final command. The original PDF native-text geometry must also match the validated parser; it will stop instead of guessing unfamiliar marks.

## Final output

A new local output folder contains:

- Class_<Class>_<Section>_Final_Result_Cards_A4.pdf - **A4 portrait**, one page per student; original transparent black school header, source-derived Medium and Shift, no student photograph or QR, ID/Roll/Section Merit, all corrected mark components and full totals, Grade/GP/GPA, section-highest marks, compact grading scale, editable one-line teacher comment, authorized principal signature and footer.
- Class_<Class>_<Section>_Final_Merit_List_A4.pdf - **A4 landscape**, 21 students per page; GPA/Grand Total/Roll sorting and bold/underlined failed-group paper scores.
- merit_list.csv, component_audit.csv and verification.json - private reproducible audit evidence.

All marks and PDF table cells are recomputed and verified; any mismatch blocks publication of the entire output folder. Previous output folders are never overwritten. No extra preview/review or pending notices are printed, but school authorization is still necessary before official use.

## Rules at a glance

Correct components by ceiling, then only the specified promotions: 30-32 to 33; 38-39 to 40; 48-49 to 50; 58-59 to 60; 68-69 to 70; 78-79 to 80. Keep 89 and 99 unchanged. **Do not separately promote the new Subject Total**. Respect component maxima, zero and N/A.

Bangla 1st+2nd and English 1st+2nd combine as 150-mark grade groups and each pass at 50. Other 100-mark papers pass at 33 and 50-mark papers at 16.5 (17 integer). Grade on exact percentage; grade-point average across the actual groups, F group -> GPA 0.00, round displayed GPA using HALF_EVEN. Merit = **GPA descending, Total descending, Roll ascending**.

Automatic comment: 0 fails PASS; 1 fail FAILED (PROMOTED); 2 fails FAILED (SPECIALLY PROMOTED); 3+ fails FAILED. These are the user's requested teacher-comment categories.

## Capabilities and proof boundary

- **Tested on real data:** Original Class Eight/Shapla 84 Result Cards plus original 3-page Merit List, including a full generated-output numeric PDF audit.
- **Synthetic tests:** other Class 6-8 subject rosters, comment variations, failed-score bold logic, source-geometry rejection.
- **Not guaranteed:** any arbitrary PDF scan/layout, different school logo artwork, direct `finalize_section` CLI ingestion of newly re-exported Class Six/Seven/Kadom A4 cards. These Class 6–8 **source PDFs now exist and are native-text**; for this batch a private temporary extraction/reconciliation path is approved, preserving the verified calculation and output modules and school-reviewed caps. Do not silently substitute a grade/cap.
- **Not included:** Class Nine, student QR, photo, Class Merit across missing sections, database changes.
- **Other legacy commands:** older single-PDF CSV preview and multi-section batch preview tools remain available **only with explicit --legacy-preview**. They do NOT produce the approved final design; always use finalize_section for two-original-PDF A4 output.

The authorized genuine Head Teacher signature is now included in the installable package and automatically used if no override is configured. The installer verifies that this asset is packaged; the script never generates a substitute signature.

The Result Card's Medium and Shift are extracted from the ORIGINAL source PDF and must be consistent across all students in a section. The script refuses missing or inconsistent fields; it never assumes a Day Shift.
