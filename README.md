# School Result Processor (prototype, private data only)

A deterministic, fail-closed Python engine for processing **native-text TechSparkIT-style Class 6–8 individual result cards**, first validated on the supplied Class Eight/Shapla source layout.

**Status: CALCULATION PREVIEW; NOT FOR OFFICIAL PUBLICATION.** Independent audit, school approval, visual QA, and all class sections are required before publishing official results.

## Security

Keep all real source PDFs, student names/IDs, result cards, CSV/XLSX, and outputs **off GitHub**. This private repository contains only code and synthetic tests. See [SECURITY.md](SECURITY.md). Gitignore is not an access-control boundary.

## Local setup (Windows PowerShell)

```powershell
py -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -e ".[test]"
python -m pytest -q
python -m school_result_processor --cards "C:\SchoolData\shapla-result-card.pdf" --output "C:\SchoolData\processed-shapla"
```

Linux/Mac: use `python3 -m venv .venv`, `source .venv/bin/activate`, and `python -m ...`.

## Outputs

- `merit_list.csv`: Roll, GPA, grade, Grand Total, Section Merit; Class Merit deliberately blank.
- `component_audit.csv`: Original/corrected marks and source PDF page references.
- `subject_grades.csv`: Eight grade-bearing groups (Bangla 1+2, English 1+2, six other subjects).
- `audit_summary.json`: Counts and blocking limitations.

## Corrected mark policy

1. Fractional components round **up** to the next integer.
2. Promote only: 30–32→33; 38–39→40; 48–49→50; 58–59→60; 68–69→70; 78–79→80.
3. Examples: 29.2→33; 37.8→40; 88.6→89; 89→89; 99→99.
4. Subject total is the sum of corrected applicable CQ/MCQ/Practical/Assessment components. **Never promote the resulting total a second time.**
5. Subject totals over maximum block processing, never silently cap them.
6. Zero remains zero; N/A remains missing; blank is not absent/zero.
7. For Class 6–8: Bangla and English paper pairs combine to 150 marks, requiring 50 to pass. Other 100-mark subjects require 33, other 50-mark subjects require 16.5 (17 after integer correction).
8. Grades: A+ ≥80%, A ≥70%, A− ≥60%, B ≥50%, C ≥40%, D ≥33%, F below. GPA is the mean of 8 grade-bearing groups; GPA=0 when any group fails. Display at two decimals with ROUND_HALF_EVEN, which matched the source cards.
9. Merit: GPA descending, then Grand Total descending; remaining exact ties preserve original source card order.

## Scope and limitations

- Extractor is **strictly gated** to the native-text Shapla-compatible card format. Other layouts or scans require new validated adapters.
- Original Merit List is not independently re-extracted in this release.
- Class 9 separate CQ/MCQ/Practical pass **helper functions** are included, but complete Class 9 routing is **not implemented**.
- Official PDF/result-card rendering and all-section Class Merit are **not implemented**.
- Synthetic pytest checks and a successful local original-PDF reconstruction are **not** proof that all possible input formats work.
- Independent verification and school approval are mandatory before official use.

## v0.2 Multi-section batch preview

Use a PRIVATE directory on your PC for all original result-card PDFs, student names/IDs, output CSVs, and generated PDFs. Never upload those files to GitHub.

1. Prepare a local manifest JSON based on examples/manifest.template.json. Enter each Class 6–8 section and its original result-card PDF path.
2. Optionally provide the COMPLETE expected_sections roster for each class; Class Merit is generated only when all declared sections are present. Otherwise Class Merit is Pending.
3. Run on Windows PowerShell:

    python -m school_result_processor.batch --manifest "C:/SchoolPrivate/manifest.json" --output "C:/SchoolPrivate/output-v02"

4. The output contains separate folders per class/section, with printable A4 landscape Merit List and 1-page-per-student Result Cards, three audit CSVs, and JSON validation summaries. Add --no-pdf for CSV-only preview.
5. Use an EMPTY output directory. The tool refuses to overwrite existing section results.

This version uses a new PREVIEW PDF layout, not an exact reproduction of the school software's original template. It intentionally does not fabricate logo, QR, signatures, or official certification.

Additional limitations: the extractor is verified only on one native-text Class Eight/Shapla 10-subject (800-mark) template. Class Six/Seven layouts are attempted ONLY if they exactly match the strict validated structure. Class Nine routing remains unsupported. The second arithmetic implementation uses the SAME original PDF extraction and is not a fully independent forensic audit. Manual approval and page-by-page visual/source verification are required before publishing official results.
