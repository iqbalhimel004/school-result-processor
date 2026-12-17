# Final A4 Result Contract - Classes Six, Seven and Eight

Version 0.4.2. Reference: the user-approved black-and-white Class Eight/Shapla December 2026 Result Card and Section Merit List.

**This document is normative for any AI, IDE or script using the repository.** Do not invent marks, students, grading, design elements, Class Merit, QR codes, photographs, or signatures. If a source PDF uses an unfamiliar geometry or subject profile, STOP and request source-format verification.

## A. Inputs and command

For EACH section supply two original, native-text school-software PDFs: (1) individual Result Cards (one source page per student), and (2) the original Section Merit List. Recalculate from these originals; never adopt an earlier corrected CSV as source.

The school-authorized real Head Teacher signature is permanently bundled in src/school_result_processor/assets/headteacher_signature.png and used automatically on every card. No --signature or environment variable is required. An optional --signature argument or SCHOOL_RESULT_SIGNATURE may override it. The black transparent school letterhead is extracted directly from the original Result Card PDF. The user expressly authorized retaining this Head Teacher signature in the PRIVATE code repository. Original school PDFs and student records remain outside GitHub.

Install Python 3.10+, the repository package, Lato Regular and Lato Bold TTF locally. Do not commit font files.

Example Windows PowerShell:

~~~powershell
py -m pip install -e ".[test]"
py -m pytest -q
py -m school_result_processor.finalize_section --cards "C:\SchoolPrivate\class8\shapla-result-card.pdf" --merit "C:\SchoolPrivate\class8\shapla.pdf" --output "C:\SchoolPrivate\output\shapla-final"
~~~

Use --font-regular and --font-bold for explicit local Lato file paths, and optional --year only to VERIFY the exam year detected from originals. Mismatch blocks. Output MUST be a non-existent directory; no overwrites.

For a different subject layout, produce a locally reviewed component-cap profile with the profile_inspect command, and use --profile. The profile needs official component maxima and a unique short_label for each paper in its original PDF order (e.g. BN1, BN2, EN1, EN2, Math, Sci). Do NOT infer caps from observed top scores.

## B. Unchanged mark and grade policy

1. For each individual numeric CQ, MCQ, Practical and Continuous Assessment mark: round a non-integer UP to the next integer; then promote only 30-32 to 33, 38-39 to 40, 48-49 to 50, 58-59 to 60, 68-69 to 70, and 78-79 to 80. Examples: 29.20 to 33; 37.80 to 40; 88.60 to 89. No 89-to-90 or 99-to-100 promotion.
2. Zero stays zero; N/A stays N/A. Unspecified blank values must be flagged, not treated as absent or zero. Any component above its officially approved maximum is a BLOCKING ERROR.
3. New Subject Total = sum of adjusted components. Never apply the special promotion a second time to the Subject Total.
4. Bangla 1st+2nd and English 1st+2nd are each one 150-mark grade-bearing group. Passing each combination requires 50. A single language paper does NOT fail on its own.
5. All other 100-mark subjects pass at 33 and 50-mark subjects pass at 16.5 (17 after integer correction). Exact percentages are never rounded before grade lookup.
6. Grade scale: A+ 80-100%, A 70-below 80%, A- 60-below 70%, B 50-below 60%, C 40-below 50%, D 33-below 40%, F below 33%.
7. Grade points 5,4,3.5,3,2,1,0 respectively. GPA is the mean of ALL grade-bearing subject groups (two combined languages plus other individual subjects). Any F group gives overall GPA 0.00 and an overall F1, F2, F3 etc. Otherwise display GPA using two-decimal ROUND_HALF_EVEN, as verified against the original school result system.
8. Section Merit: descending DISPLAYED GPA, then descending Grand Total, then ascending Roll for exact ties. Assign sequential merit 1..N. Source PDF page ordering must not override the final roll tie breaker.
9. Highest Marks on a card is the highest CORRECTED paper total among students in that SAME SECTION.

## C. School-requested teacher remarks

Exact Comment (By Class Teacher) values, auto-filled and editable:

- Zero failed groups: PASS
- One failed group: FAILED (PROMOTED)
- Two failed groups: FAILED (SPECIALLY PROMOTED)
- Three or more failed groups: FAILED

These are the school's requested reporting categories; do not claim external database promotion records were changed.

## D. Final Result Card design - A4 Portrait

- One student per A4 portrait page, sorted by corrected Section Merit. Only white, black and faint greys. Genuine school Bengali logo/name centered high near top; transparent background. No student photo, QR, or Class Merit field. Do not print Preview, Review, Pending or other draft warning labels.
- Heading centered: FINAL EXAMINATION YYYY, then INDIVIDUAL PROGRESS REPORT | CLASS <NAME> | <SECTION>, then the exact source-derived MEDIUM | SHIFT Shift | Kishoreganj. Never assume Bangla Medium or Day Shift when the originals differ.
- Light outlined identity box: exact Name, STUDENT ID, Roll, SECTION MERIT X / N.
- Four outlined summary tiles: GRAND TOTAL corrected/full, GPA X.XX/5.00, OVERALL GRADE, RESULT PASS/FAIL.
- Main table has 11 columns: No., Subject, Full, CQ, MCQ, Pract., CA, Total, Highest, Grade, GP; preserve paper order from the original. Render N/A with a dash, not zero. Both Bangla rows show the COMBINED Bangla Grade/GP; both English rows show the combined English Grade/GP.
- End table with a clearly separated TOTAL MARKS row: Full, CQ, MCQ, Practical, CA and subject Total sums; this last total must equal Grand Total. No Highest/Grade/GP in this aggregate row.
- Below, a compact two-column combined Bangla and English group summary showing marks /150 (or the verified combined maximum), Grade and GP.
- GRADING SCALE (PERCENTAGE): seven neatly aligned cells A+ through F showing the exact scale from Section B, then one short note explaining corrected components and combined language grading.
- One-line boxed callout in the approved design, full width, faint grey background, thin dark outline, narrow black left strip and vertical divider: Comment (By Class Teacher): <AUTO-CLASSIFIED VALUE>. The comment is an EDITABLE single-line PDF form field.
- Three generously spaced signature columns and lines: Class Teacher, Guardian, Head Teacher. Class Teacher and Guardian fields remain unsigned. ONLY the authorized actual Head Teacher signature image (small, approx. 78 x 26 pt) appears above the Head Teacher line.
- Footer: Class <NAME> - <SECTION> | YYYY on left, Powered by www.iqbalsir.bd in center, Sheet X of N on right.
- Exact Lato Regular and Bold metrics; long subject names may wrap into at most 2 lines. Never clip or silently omit. The approved printer output uses A4 Actual Size 100%, Black and White. Supported card table range: 7-12 paper rows (if unknown, stop).

## E. Section Merit List design - A4 Landscape

- A4 landscape; 21 students per page (84 students = 4 pages). Black ink and faint grey cell bands. Real transparent school header top-left; FINAL EXAMINATION YYYY and SECTION MERIT LIST top-right, with Class and Section.
- Four summary tiles: total students, PASS with count and percent, FAIL with count and percent, full marks.
- Columns: Merit, Roll, Student Name, one per source paper in its original order, Total, GPA, Grade. For the known Shapla layout the ten short labels are BN1, BN2, EN1, EN2, Math, Sci, BGS, Rel, ICT, Home. For different rosters require approved unique short_labels.
- FAIL GROUP FORMATTING: A score is bold AND subtly underlined when its corresponding grade-bearing group is F. When Bangla is F, bold BOTH Bangla paper totals; when English is F, bold BOTH English paper totals. Do not mark a passing language group because one individual paper has low marks.
- Footer contains the key to subject abbreviations and the meaning of bold marks, page X of Y, and centered Powered by www.iqbalsir.bd.
- Preserve GPA-first rank, Grand Total second, ascending Roll third; no skipped or duplicated ranks; no misleading Class Merit.

## F. Verification and safety

Mandatory before emitting results:

1. Compare original Section Merit List against original Result Cards for the full roster, names, Rolls, original paper totals, total marks, GPA, Grade and original rank.
2. Reconstruct component corrections, grade/GP and GPA, failure counts, Grand Total and rank; verify approved component caps; perform second arithmetic check. Do not reuse a corrected AI CSV as truth.
3. Generate BOTH PDFs in a temporary local directory, then extract EACH generated card table cell and Merit subject mark to compare against expected numbers and grade points. Verify comments and their editable field values; A4 geometry; no student photos/QR; and bold status of every failed-group paper score. Fail closed on any mismatch; publish no partial batch.
4. Render sample beginning/middle/end pages and inspect visually for clipping, borders, fonts, signatures and alignment. Automated text extraction is not a substitute for visual checks.
5. Produce local merit_list.csv, component_audit.csv and verification.json for audit evidence. NEVER commit real school PDFs, names, IDs, marks, photos or outputs to GitHub or GitHub Actions; use synthetic tests only. EXCEPTION: the user-authorized Head Teacher signature asset is already bundled in this PRIVATE repository at src/school_result_processor/assets/headteacher_signature.png; do not add other signature assets without authorization.
6. Authenticated principal signature placement and promotion remarks require explicit school authorization before official distribution. Other sections must be processed separately before computing Class Merit.

## G. Validation boundary

Shapla Class Eight, real original 84 cards + original three-page Merit List, is the proven source format: 840 subject entries, 84 grades/GPA, 156 bold paper scores, 40 pass and 44 fail. The generator re-rendered 84 A4 cards and 4 A4 landscape merit pages and read every numeric table cell back. Synthetic different-roster tests also pass. Other real Class Six/Seven source geometries and unapproved component profiles are NOT proven; unknown layouts must fail clearly and undergo a one-time adapter/profile verification. Class Nine is outside scope.

### Shift and medium source integrity

Read the exact `Medium` and `Shift` labels from each native original Result Card. Both are mandatory. Verify all student cards in a section agree; fail closed if absent/mixed rather than printing the reference Shapla values. The footer uses no fabricated information.
