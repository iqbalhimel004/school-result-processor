# Project History, User Decisions, Why They Were Made, and Prior Bugs

**This is a durable factual reconstruction of the result-processing work and approved decisions from the 2026 ChatGPT conversation, NOT the verbatim transcript.** The source PDFs, student identities, full ChatGPT transcript and past generated result PDFs are not committed to GitHub. Future agents should read the actual code, these documents, and currently supplied originals rather than relying on this timeline as a data source.

## 0. Original user goal

The user (a Bangladeshi school teacher) needed to correct annual examination results for **many sections across Classes 6, 7 and 8**, originally supplied as two school-software PDFs PER SECTION (a Section Merit List and one-page-per-student Result Cards). The first pilot was **Class Eight, Shapla Section**. The user sought:
- Exact reliable adjustment of existing decimal/component marks without losing original student identities.
- New Grade, GP, GPA, pass/fail and correct Merit List; original school ranking behavior, not a newly invented sorting rule.
- Beautiful, compact **print-ready A4 monochrome** individual cards and section merit, including original genuine logo, actual principal signature, school-approved remarks and website footer.
- A deterministic, reusable **Python/GitHub system** so future ChatGPT/Gemini/Antigravity/IDE runs need just the two new PDFs rather than retracing manual calculations.
- A separate future plan for Class Nine and possible use by the user's school website project edusitebd.tech.

## 1. Shapla data discovered

Shapla source Section Merit List: shapla.pdf, 3 A3 landscape pages. Original individual cards: shapla-result-card.pdf, 84 landscape card pages. 84 students, 10 papers (100+50 Bangla, 100+50 English, 100 Math, 100 Science, 100 BGS, 100 Religion, 50 ICT, 50 Home Science) = 800 full marks.

The school originally reported 37 pass, 47 fail. Text was native/extractable, so extraction used PyMuPDF. Original Bengali school header artwork was available in the source PDF. The progress cards carried student ID, Roll, source scores, highest subject marks, GPA, subject group grades, a photo/QR in the original software's design. School name: Zilla Smarani Girls' High School, Kishoreganj. Original mark print could show decimals like 37.80 and 29.60 and a note '80% of X'.

Original grade grouping was verified against all source cards: Bangla combined, English combined, six other subjects → 8 GP groups, HALF_EVEN for displayed GPA. Source 50-mark subject pass can occur at >=16.5 marks. This means a single weak Bangla/English paper is not a separate failing grade.

## 2. Policy decisions and alternatives rejected

Earlier suggestions included rounding fractional marks UP, special near-grade promotions including 89→90 and 99→100, and an optional second special bump on a newly recalculated Subject Total. The user **explicitly rejected 89→90 and 99→100**, and the agreed final pipeline applies the correction to **each applicable CQ/MCQ/Practical/CA component only**, then sums to Subject Total without a second bump. The 29.01–32.99 area promotes to 33 (29.00 does not); 37.80 promotes to 40; other exact promotion pairs in RESULT_RULES_6_TO_8.md. Zero stays zero; unknown blanks are not absent.

Grades and GPA MUST be recomputed after correction. User confirmed GPA-first merit, with Grand Total DESC as second sort. Independent Antigravity audit of early corrected PDFs found **two incorrect exact-tie pairs**:
- Merit 21: Roll 20 should precede Roll 28 (Merit 22).
- Merit 56: Roll 62 should precede Roll 64 (Merit 57).

The original school list showed the third tie-break is **Roll ASC**, not original source card page order. Both pipeline and independent checker were corrected, with regression tests. This was a genuine fault despite earlier optimistic verification claims; do not repeat false 'fully verified' statements without full field-by-field evidence.

Class Six–Eight passing policy was clarified: Bangla 1st/2nd combined total >=50/150, English 1st/2nd same. Other 100-mark graded paper >=33, 50-mark >=16.5 (17 after integer transformation). For individual Grade/GP, use exact percent, not a rounded score percent. Passing students GPA = grade point mean; any failing group gives GPA 0.00 and F-count grade. Do not apply Class Nine separate-component pass to Class Six–Eight.

## 3. External audit and corrections to the PDF presentation

An independent Antigravity review of the first corrected Shapla outputs concluded numerical component/subject/GPA calculations and 40 pass / 44 fail were consistent, but flagged the rank-pair mistakes above, **17 misleading red-number/color situations**, stale QR codes linked to the OLD original school result, and incomplete Class Merit. Correction strategy:
- Recalculate ranking with Roll ASC for exact GPA and Grand Total ties.
- No stale QR in output; no student photograph in new cards.
- Do not mark an individual language paper red/failed when combined group passes; mark failed-GROUP paper scores bold on Merit List instead.
- Do not print old '80% of...' annotations alongside transformed scores.
- Single-section Class Merit cannot be computed from only Shapla, so omit Class Merit instead of printing 'Pending'.
- Regenerate clean A4 PDFs and re-extract expected table cells for verification.

Corrected Shapla final distribution: 40 PASS; 44 FAIL. Remarks by failed GROUP count: 14 one-group failed, 9 two-group failed, 21 three-plus failed. Thus 40+14+9+21=84.

## 4. Approved print design evolution — user-driven decisions

The user repeatedly refined the output layout (all need to survive in final_a4.py and FINAL_A4_DESIGN_SPEC.md):

1. Both files A4 and printer friendly. Result Card A4 PORTRAIT with one student per page; Section Merit A4 LANDSCAPE, 21 rows/page (4 for Shapla).
2. Genuine original school logo/header; remove colored/green background to TRANSPARENT; lift it closer to the top, reduce unused top margin.
3. No student photo and no QR; retain necessary identity, roll, subject, marks, group grades, Grand Total, GPA, Section Merit and 'Highest Marks'.
4. Remove all 'SECTION RESULT REVIEW COPY', 'Class Merit: Pending', 'NOT FOR OFFICIAL DISTRIBUTION', 'Preview' and similar printed banners. This cosmetic decision does NOT replace actual school approval.
5. Make the layout crisp and visually balanced, *all black/white/light-grey only*, not color: ordinary school printer uses monochrome; readable table lines, proper spacing and white margins.
6. Add a clear 'TOTAL MARKS' aggregate row: each applicable CQ, MCQ, Practical, CA sum; paper-full marks sum and Subject Total sum, reconciled to Grand Total (Shapla 800).
7. Improve grading scale: seven evenly spaced cells with exact percentages A+ through F, compact note about language groups.
8. Bigger physical white space for Guardian, Class Teacher, and Head Teacher signature lines. Insert authentic Head Teacher signature automatically (after first shrinking it to an appropriate proportion; approx 78×26 points). Other two slots remain blank.
9. Class Teacher comment first requested editable. Later asked to automatically fill it by failed group category. Latest approved layout: **'Comment (By Class Teacher): PASS/FAILED...' all on ONE LINE**, with a neatly highlighted rectangular faint-grey bordered box, black left accent and vertical divider. Editable AcroForm field, so teachers can change/print it.
10. Add small, tasteful, centered footer to BOTH PDFs: **Powered by www.iqbalsir.bd**.
11. Merit List failing GROUP paper totals are **bold and subtly underlined**, so failing subjects are noticeable even on grayscale print. For combined failed Bangla or English both paper scores are bold; don't treat a language paper separately.
12. User finally requested that genuine signature be **bundled permanently in the PRIVATE GitHub repo** so they need not upload it again; v0.4.2 includes the byte-verified signature image as package data. Explicit user instruction superseded an earlier default of keeping the signature only local.

Student source cards were not edited in place. The new printable PDFs are a derived presentation; original school database is not modified.

## 5. Why Python + GitHub rather than per-section AI manual editing

An LLM manually transcribing and recalculating 11 sections repeatedly invites missed marks and inconsistent layout. A single Python processor provides deterministic Decimal score correction, per-class profiles, full reconciliation, independent second math pass, reusable A4 template, regression tests and version control. The user's GitHub repository is the durable handoff between chats and IDEs, not a warehouse of real student PDFs.

The scripts are separated into:
- Extraction (original source cards and merit), strict schema/layout constraints.
- Academic policy (Decimal conversions, graded group formation, GPA, tie rules, component maxima).
- Secondary arithmetic verification (distinct calculations on shared parsed data).
- PDF design (single approved black/white A4 template, file/page checks).
- Command-line orchestration (2 originals, fail closed, atomic output).
- Synthetic tests and GitHub Actions CI.
- Reviewed profile inspection for differing real Class Six/Seven subjects.

### Important past bugs/safeguards

- Wrong tie sorting by original card page → fixed Roll ASC.
- Classifying 'Bangladesh and Global Studies' as Bangla by broad string prefix → group only exact language paper names.
- Misleading marks when colored red individually → no color; bold only actual failed GROUP paper scores in Merit.
- Double-promotion of subject sum → prohibited.
- Possible per-component overflow due to special bump → explicit approved maximum and block.
- Original source's '80% of' annotations becoming inconsistent after correction → not copied.
- Old QR would reference unmodified database → QR removed.
- Old hardcoded 84 students/800 maximum/10 subjects → dynamic profile and checks; no blind assumptions for different rosters.
- Old hardcoded 'Bangla Medium'/'Day Shift' → extract and check Medium/Shift per student from original cards; don't invent.
- Incomplete multi-section batch output → stage atomic output, reject overwrites.
- Verified new signatures need correct packaging → add installable-wheel test; no repeated signature input.
- Numeric PDF text-layer checks alone cannot guarantee visual print quality → render & inspect actual PDFs, especially long names and Bengali header.

## 6. Development PR timeline (stable repo references)

- PR #1: initial multi-section batch preview, separate arithmetic checker, PDF preview and synthetic tests.
- PR #2: Class Six–Eight common grade policy with variable paper profiles, approved maxima and atomic batch outputs.
- PR #3: original Section Merit List versus original Result Cards cross-document verification.
- PR #4: fix GPA+Grand Total exact ties with Roll ASC, based on external audit.
- PR #5: final reproducible approved A4 monochrome template and 2-original-PDF finalize_section workflow.
- PR #6: expanded generated-PDF audit to every Merit List field and the Result Card TOTAL MARKS row.
- PR #7: Medium and Shift derived from original PDF, not a hardcoded Shapla value.
- PR #8: school-authorized true Head Teacher signature bundled and verified in wheel; no --signature required.
- This documentation/handoff PR: establishes AGENTS.md and comprehensive operating, policy, history, Class Nine and edusitebd.tech future guides.

Each PR is at https://github.com/iqbalhimel004/school-result-processor/pull/NUMBER. Inspect latest git history and current CI rather than assuming that old PR status represents today's head.

## 7. Verified data and current known limits

Class Eight/Shapla original two PDFs were the only fully real school source format validated as of 2026-12-17. 84 students; 840 subject rows, 3,360 theoretical component slots, 2,268 applicable numeric score fields. Corrected output re-extraction: 8,400 card body numeric/grade cells + 756 card aggregate cells + 1,344 Merit List row fields = **10,500 checked printed cells**, plus 156 failed-group paper bold checks and 84 comment/signature checks. GitHub v0.4.2 synthetic test baseline: **63 passed at audited 26b7c63 baseline** on Python 3.11/3.12, wheel asset included.

Not yet demonstrated: actual Class Six/Seven original PDFs of unverified geometry, entire class merit across all sections, alternate schools, scanned PDFs, live website integration, Class Nine end-to-end processing. Do not say these are finished simply because a pure rule function exists. Development stops on unknown/unreviewed profiles.

## 8. Future direction and user priorities

1. **Complete rollout for Classes Six–Eight first**: real sample PDF pairs from Six and Seven, validate source reader or add narrowly scoped adapters/profiles, run full original+final PDF QA. Repeat across all sections using the same template/policy. User prefers complete independent audits before official publication.
2. **Class Nine only later**, with stream and component-specific separate passes. See CLASS9_FUTURE_REQUIREMENTS.md.
3. **Potential edusitebd.tech integration** later: reuse Python package as a versioned module or isolated service, build upload/processing UI and review workflow after inspecting actual website repo. See EDUSITEBD_FUTURE_INTEGRATION.md.

## 9. Handoff instructions

If new ChatGPT sees only a message like 'Here are two PDFs, check the repo and give me the results', it MUST read AGENTS.md and START_HERE_NEW_CHAT.md then choose finalize_section, use original two PDFs, audit, render and deliver A4. Never ask user to resupply the authentic Head Teacher signature. For a design change, work on final_a4.py and spec, provide one sample if requested, keep mathematics invariant and rerun all tests. If layout differs, report exact limitation rather than guessing.

**This file preserves all durable work decisions, not a literal line-by-line transcript or copies of students' confidential documents.**
