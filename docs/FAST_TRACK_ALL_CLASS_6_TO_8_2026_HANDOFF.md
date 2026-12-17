# URGENT HANDOFF: Finalize ALL Class 6–8 Results Now (2026-12-17)

> **Highest-priority CURRENT user decision:** Stop work on permanent `extract_cards.py` / `source_merit.py` adapters for now. The user wants the existing **nine sections / 614 student results** completed as quickly as possible, **without sacrificing full independent source-to-output QA**. Use temporary, LOCAL, reviewed data extraction from the 18 original native-text PDFs, then reuse the verified calculation and final A4 rendering modules. **Do not interpret this as permission to guess missing values or hand-transcribe 614 students.**
>
> **This is an execution handoff, not a completion report.** As of this document's creation, no newly corrected full-class 2026 results for all nine sections have been generated/verified/published. The 614/614 preflight checks below concern the **ORIGINAL school PDFs only**.
>
> **Before making changes:** read root `AGENTS.md`, `docs/RESULT_RULES_6_TO_8.md`, `docs/FINAL_A4_DESIGN_SPEC.md`, `docs/PR10_INDEPENDENT_DELTA_ACCEPTANCE_2026_12_17.md`, `docs/RUNBOOK_AND_ACCEPTANCE_BN.md`, and the corresponding real implementation. This specific fast-track execution decision supersedes older generic directions that say a permanent adapter must be written before these particular results can be processed. It does NOT supersede academic rules, profile checks, privacy, source integrity, PDF verification or fail-closed behavior.

## 1. Source inventory: 18 original PDFs, 9 complete pairs, 614 students

**User's authenticated, PRIVATE Google Drive folder:**
https://drive.google.com/drive/u/0/folders/1ZP9ffHWO9mzz2EaHOm1zv5U-ZkIAgSIh

Use the connected Google Drive file/folder tools or user-provided source files; access depends on the next environment's authorization. Do not assume private Drive files are publicly downloadable, and do not post their contents to GitHub. Preserve the exact originals offline and retain local source checksums. File naming is not authoritative for spelling of section/class: trust verified PDF metadata.

| Class | PDF section metadata | Original card PDF | Original merit PDF | Students | Original pass/fail (UNADJUSTED) |
|---|---|---|---|---:|---:|
| Six | **Shimul** | `shimul result card.pdf` | `shimul merit list.pdf` | 64 | 44 / 20 |
| Six | **Polash** | `polash result card.pdf` | `polash merit list.pdf` | 56 | 45 / 11 |
| Six | **Bokul** | `bokul result card.pdf` | `bokul merit list.pdf` | 59 | 51 / 8 |
| Six | **Toghor** | `toghor result card.pdf` | `toghor merit list.pdf` | 58 | 53 / 5 |
| Seven | **Golap** | `golap result card.pdf` | `golap merit list.pdf` | 66 | 54 / 12 |
| Seven | **Bely** | `belly result card.pdf` | `belly merit list.pdf` | 69 | 51 / 18 |
| Seven | **Poddo** | `poddo result card.pdf` | `poddo merit list.pdf` | 76 | 51 / 25 |
| Eight | **Kadom** | `kodom result card.pdf` | `kodom merit list.pdf` | 82 | 52 / 30 |
| Eight | **Shapla** | `shapla-result-card.pdf` | `shapla merit list.pdf` | 84 | 37 / 47 |
| **TOTAL** | **9 sections** | **9 files** | **9 files** | **614** | **438 / 176** |

- Class Six: **237 students**; Class Seven: **211**; Class Eight: **166**.
- Every card pair has **10 papers**, **800 total full marks**, and the common eight grade groups (Bangla combined, English combined, six other groups). These counts are verified on the current 2026 files, not defaults for unrelated exams.
- **Current PDFs are readable native-text PDFs**, including newly re-exported Class Six and Seven documents. The earlier vector-outline (zero-text) versions were replaced by Chrome `Save as PDF` exports and are NOT the preferred inputs. No OCR is needed for the current 18 files.
- Layout is NOT uniform. Shapla's original card format is the audited landscape template; other newly exported card PDFs are A4 portrait with a different text geometry. Merit PDFs also differ. The existing `finalize_section` CLI calls geometry-specific readers and **cannot be assumed to accept all 18 current PDFs**.

## 2. Verified 2026 source preflight: useful but NOT final QA

A read-only audit of all current Drive PDFs extracted the following from the **original Result Cards**:

- **614 / 614** original cards have readable Student ID, Name, Roll, Class, Section metadata; all IDs and Rolls are unique **within each section**.
- **614 / 614** source cards have all ten expected paper rows.
- **614 / 614** original printed Grand Totals equal the sum of their ten original paper totals: **6,140 original paper totals**, zero observed mismatches.
- For original Merit Lists, all nine section headers match the card counts and original section PASS/FAIL counts above. In initial comparison, **613/614** source Merit List rows were machine-recognized and reconciled against their original cards with **zero recognized subject/total mismatches**. **The one remaining row must be independently inspected**; do not claim full 614/614 two-source reconciliation yet.
- The exceptions and parsing cautions in section 3 are real observed source-layout conditions and must be handled deliberately.

These preflight results do **not** confirm every original CQ/MCQ/Practical/CA cell, original GPA, original Grade, or new corrected result; these remain mandatory work.

## 3. Real source exceptions: DO NOT silently normalize

1. **Class Six / Shimul / last Merit row, rank 64**: original Merit text extraction overlaps student information with footer/signature words. The PDF header says 64 and the Result Cards contain all 64. The generic one-line merit parser recovered only **63 of 64**. Visually inspect the actual last merit row/page; reconcile the student's exact **name, Roll, 10 paper scores, Grand Total, GPA, Grade, original Merit rank** to the matching original card. Do not omit the student, inject guessed data, or assert zero discrepancy without independently checking that row.
2. **Class Six / Polash / 56 original cards**: **Home Science displays an extra explicit `CQ 0.00` with `80% of 0` annotation**, whereas the other sections show CQ as `N/A` for that paper. Explicit 0.00 is not blank or N/A. Keep the source value in raw evidence and apply an **explicit reviewed paper/component-cap handling decision** (a profile can represent a verified zero-cap CQ if valid) before calculation. Do not silently change it to N/A or assert this source variation is immaterial.
3. **Subject name spelling**: Class Six prints **Mathematics**; Class Seven/Eight generally prints **Mathmaties**. Existing built-in component profile expects the latter spelling. Preserve actual source labels in the audit trail; use an approved, deterministic name/profile mapping or an explicit reviewed profile rather than naive case folding. The final Merit label list `BN1,BN2,EN1,EN2,Math,Sci,BGS,Rel,ICT,Home` may be provided to `FinalA4Design` when exact subject roster differs.
4. **Section name spelling**: `belly result card.pdf` identifies itself as **Bely**; `kodom result card.pdf` identifies itself as **Kadom**. Output names and records must use the verified PDF section field, not a filename inference.
5. **Never confuse printed `Highest Marks` with `Total Marks`**, or printed `80% of X` annotations with actual credited CQ/MCQ values. Those are distinct columns/lines; parse and independently verify their meaning.
6. **All-zero pupils**: zeros are actual printed marks; do not assume a student is absent from zeros. A missing/blank component is unresolved and must never be coerced to zero.
7. **Scoring scale/subject maxima** (same 10-paper structure observed throughout): BN1 100=(CQ56,MCQ24,CA20); BN2 50=(CQ28,MCQ12,CA10); EN1 100=(CQ80,CA20); EN2 50=(CQ40,CA10); Math/Science/BGS/Religion 100=(CQ56,MCQ24,CA20); ICT 50=(CQ20,Practical20,CA10); Home Science 50=(Practical40,CA10) except Polash printed extra CQ0; do not infer unreviewed official maxima from high student scores. The canonical `component_caps.py` policies and school-reviewed source handling govern.
8. Source Grade/GPA/rank are **ORIGINAL, uncorrected** values. Their original PASS/FAIL counts above are benchmarks for input reconciliation only; corrected totals/GPAs must be recalculated from components and may differ. Source Merit ranking is not an authority for new corrected ranking.

## 4. FAST path — one-off LOCAL extraction, reusing proven code, NO permanent adapter sprint

**User explicitly rejected spending 3–5 hours on a permanent Result Card adapter and 2–4 hours on a permanent Merit adapter for this immediate batch.** Focus on correct PDF deliverables, not framework extensibility. Do not change repo source code unless a genuine blocker makes that necessary; report it. One-off local extraction code/config may be created in an ignored/private scratch folder, not committed. Avoid manual typing of all marks.

1. **Get current originals + local code.** Fetch/clone the private repository, check repo cleanliness, the original 18 Drive PDFs, and their PDF text layers. Use a private local directory (not a git-tracked path) for data, temporary scripts, normalized records, rendered PDFs and QA evidence. Install local Python/PyMuPDF/ReportLab/Pillow, Lato Regular/Bold (font files must not enter Git), and package dependencies. The genuine approved Head Teacher signature is already bundled at `src/school_result_processor/assets/headteacher_signature.png`.
2. **Extract ORIGINAL cards with short-lived data-specific tooling.** Use PyMuPDF `get_text('words')` / `get_text('dict')` to locate **every credited cell** (CQ, MCQ, Practical, CA), Student ID, Name, Roll, Class, Section, Medium, Shift, Exam Year, source page, every original paper total, original grand total and printed GPA. Store exact decimal strings with `Decimal` (not binary float). Keep actual N/A/explicit zero/blank distinct. Use original row/column positions or independently checked row layouts; text-searching a combined line must not accidentally take Highest Marks. Validate 10 rows and all required/forbidden component positions for every source card.
3. **Extract ORIGINAL Merit separately**, including Student Name, Roll, 10 original paper totals, original Grand Total, GPA, Grade, printed original Merit rank. For overlapping/wrapped/merged text such as Shimul's final row, use PDF word coordinates and visual page inspection to resolve the exact source data. Independently match every card to exactly one source Merit row, not simply reuse the card values to manufacture a matching Merit entry.
4. **Build private structured source records matching `pipeline.recalculate()`.** For each student include `id`, `name`, `roll` (integer), `class` (`Six`/`Seven`/`Eight`), `section` (source value), `medium`, `shift`, `exam_year` (`2026`, verified against source), `source_page`, `source_gpa`, `source_grand_total`, and `subjects` in original printed order. Each of the ten subject dicts needs `subject_index`, `subject`, `full_mark` (`Decimal`), `cq`, `mcq`, `practical`, `assessment` (`Decimal` or `None` ONLY for confirmed N/A), and `original_total` (`Decimal`). Check original component sums = original paper total; original paper sums = original grand; original GP/GPA/Grade = source; original Merit comparison exact; each source rank unique/sequential; no unaccounted blanks/extra/over-cap scores.
5. **Reuse the verified Class Six–Eight academic engine directly**: `school_result_processor.pipeline.recalculate(source_records)`. Then run `component_caps.verify_component_caps(source_records,processed,approved_profile)` and `independent_audit.audit_arithmetic(source_records,processed)`. Do not replace them with LLM mental maths or a second unreviewed implementation. Confirm 614 records all accounted for, including those with zero marks.
6. **Reuse the approved A4 PDF class**: `final_a4.FinalA4Design(processed, cards_source, BUNDLED_SIGNATURE, regular_lato, bold_lato, exam_year='2026', short_labels=approved_labels_if_needed)`. **Logo shortcut:** the school is identical across the nine sections; `header_from_original_cards()` currently expects ONE original **975x136** school header image. If newer A4 source lacks the expected image, use the already verified **Shapla original Result Cards PDF as `cards_source` for school HEADER ARTWORK ONLY**, not as student data for the other section; confirm the displayed logo/name are identical. Never fabricate/change the school's logo. Generate `template.cards(cards_out)` and `template.merit(merit_out)`, then run `template.verify(cards_out,merit_out)`. This is a **direct-module one-off workflow**, NOT the `finalize_section` CLI: its default source readers still reject the new geometry.
7. **Deliver section-by-section, with full QA.** Each section should have (a) one multi-page A4 portrait final Result Cards PDF, (b) one A4 landscape final Section Merit PDF, (c) private `merit_list.csv`, `component_audit.csv` and `verification.json` including source reconciliation and counts. Keep private data outside GitHub and GitHub Actions. Each output directory must be fresh and must not overwrite original/previous output.
8. **Prioritize execution, not generic platform work.** A quick first verified section tests this fast path; then process remaining sections from the same source layout in batch. Do not pause to build a durable extraction framework, configure a website, implement Class Nine, or optimize CI. If a real-source mismatch blocks one section, stop official release of **that section** and identify the exact page/roll/field; continue other independent sections where safe, clearly mark which are incomplete.

### Reusable library pointers for the next AI

- `src/school_result_processor/pipeline.py::recalculate(students)` returns `(processed, components)`; it sorts by corrected displayed GPA, corrected Grand Total and Roll ASC, and calculates section rank.
- `src/school_result_processor/component_caps.py::verify_component_caps(source, processed, profile)` checks school-reviewed component maxima; built-in profile assumes `Mathmaties`.
- `src/school_result_processor/independent_audit.py::audit_arithmetic(source, processed)` independently recomputes from the **same parsed records**. It is NOT independent extraction; cross-document audit must be independent.
- `src/school_result_processor/final_a4.py::FinalA4Design` handles the exact approved B&W PDF design; `cards(path)`, `merit(path)`, `verify(cards_pdf,merit_pdf)` check written PDFs, including real signature image and form fields. This class is not a substitute for source verification.
- `src/school_result_processor/finalize_section.py` is the validated native-Shapla **two-PDF CLI**; it invokes geometry-specific `extract_cards.extract_pdf()` and `source_merit.verify_original_merit()`. **Do not blindly invoke this CLI on new A4 originals**; it fails at page-width/coordinate guards.
- `src/school_result_processor/batch.py` and `pdf_export.py` are **LEGACY PREVIEW**, not the approved final card/merit output.

## 5. Binding academic policy: do not change a single rule

Use `docs/RESULT_RULES_6_TO_8.md` as canonical; brief reminder:

- Each applicable **component**: ceil decimal UP; then ONLY 30–32→33, 38–39→40, 48–49→50, 58–59→60, 68–69→70, 78–79→80. E.g. `29.60→33`, `37.80→40`, `88.60→89`, `89→89`, `99→99`; no second promotion after summing to paper total. Do not cap without rule authorization.
- Bangla 1st+2nd papers = one **150-mark** group; English 1st+2nd likewise. Each passes at 50/150. Other 100-mark paper pass >=33; other 50-mark >=16.5 (corrected integer >=17). Never apply separate Class Nine CQ/MCQ pass thresholds.
- Grades by exact percentage: A+ >=80 GP5; A >=70 GP4; A- >=60 GP3.5; B >=50 GP3; C >=40 GP2; D >=33 GP1; otherwise F GP0. Overall GPA averages all 8 group points, HALF_EVEN two decimals; if any F group overall GPA=0.00, overall grade `F1/F2/...`.
- Section Merit **displayed GPA DESC, corrected total DESC, roll ASC**. Teacher comment: 0 failed groups `PASS`, 1 `FAILED (PROMOTED)`, 2 `FAILED (SPECIALLY PROMOTED)`, >=3 `FAILED`. In Merit, show failing **group** scores bold+subtly underlined (both Bangla/English papers only when respective COMBINED group F).

## 6. Binding approved PDF output and sign-off

- **Expected deliverables:** 9 final Result Card PDFs = **614 A4 portrait student pages**; 9 final Section Merit PDFs = **33 A4 landscape merit pages** at 21 students/page. **18 final PDFs total** plus private audit CSV/JSON. Optional class-organized ZIPs for download without losing individual PDFs.
- Same authorized school logo/header across ALL sections, same Head Teacher authentic bundled signature, same 2026 exam year, same school, black/white A4 aesthetic and footer `Powered by www.iqbalsir.bd`. No photo/QR, no Preview/Review/Not-for-distribution text.
- Editable single-line prefilled teacher Comment; Class Teacher/Guardian signature blank; Head Teacher genuine small signature; 4 score summary tiles, subject table & component TOTAL MARKS row, 7-step grading scale, combined Bangla/English grade boxes and section-highest marks. Both PDFs must stay legible on A4 when printed at Actual Size.
- **Do not add Class Merit to the final printed design without explicit approval.** All nine sections are now available, so cross-section rankings could be computed later, but no approved cross-section exact-tie rule/template exists, and `pipeline.recalculate` currently sets `class_merit=None`. Finish Section Merit first.
- Re-extract and verify EVERY generated numerical field / every student's paper totals, GP, GPA, corrected grand, rank and remarks; verify signature RGBA, editable comment widgets, per-section highest, fail-bold, page counts/dimensions and absence of data loss; render first/middle/last pages and inspect visually. Independently verify calculation against original inputs and check source Merit reconciliation, including the special last Shimul row. A full arithmetic audit on erroneously parsed data is **not** enough.
- NEVER declare results ready with partial verification. Do not print final results with unresolved missing marks/identities/cap violations; **fail closed** at the affected section.

## 7. GitHub / zero-cost local-testing status

- **Private repository:** https://github.com/iqbalhimel004/school-result-processor (do not make public).
- PR #10 (independent Shapla real-source audit) squash-merged `d649df4b0b9c8e4ee60a4190f55a5cb376e21ec5`; original audited head `390a664827804cb1b5d87ff3f6929654679e0e4d`. Antigravity: **84/84 genuine Shapla cards**, 24/24 mutations rejected, 124/124 academic boundary cases passed, **81/81** tests, no independent source arithmetic mismatches.
- PR #11 (updated audit docs) **merged on main** at `082dd2639559919986f7b5f821c8e9d0e70ed709`. This is the **known main baseline at handoff creation**; fetch new main before acting.
- Antigravity tested package locally on Windows/Python 3.14.3: 81/81 `pytest` tests passed, standalone wheel installed and bundled signature verified. No guarantee that any newly created Class 6–8 outputs have already passed; they have not.
- GitHub Actions monthly **2,000/2,000 free minutes exhausted**. Do not purchase hosted minutes, change billing/spending caps or depend on hosted CI. Run `python -m pytest -q` locally when practical. Antigravity's zero-cost CI optimization branch `chore/zero-cost-github-actions` at `de9cd8370fd000dcda277d2f4c09dca3647e834c` was **pushed but not merged or opened as PR** at last inspection. **Not a prerequisite** for creating the 614 corrected results; avoid a CI refactor detour.
- Student records, PDFs, private output, raw parsed JSON/CSV and detailed QA artifacts remain local/private, **NOT in GitHub issues/PRs/commits/Actions logs**. The approved signature image in private repository is an existing explicitly authorized exception. Do not publish or repeat student ID/marks in public chat summaries.
- Class Nine and `edusitebd.tech` are FUTURE phases. User wants the class 6–8 results first.

## 8. Exact deliverable / report format for next AI

Do the work, not just another proposal. Fetch current originals, implement LOCAL scratch extraction only, process and independently verify all nine sections. Deliver the actual final PDFs (and evidence) securely. Summarize:

- Each class/section: expected students, extracted students, independently reconciled original records, corrected PASS/FAIL, generated page counts, PDF read-back status and any blocking issues.
- Total completed/remaining out of **614**; explicit list of any incomplete sections; downloadable results.
- Confirmation that no academic policy or school signature/logo was fabricated, no unapproved class merit was printed, and no confidential student data was committed.
- If time or environment/tools prevent completing all sections in the current run, deliver independently verified completed sections immediately with honest remaining-work notes. Do not claim unexecuted work or promise automatic/background delivery.

**End state:** 18 actual print-ready PDF deliverables and private verification evidence for 614 students, with zero unresolved data inconsistencies. Do not mistake this intended end state for the starting state.
