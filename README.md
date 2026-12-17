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

Additional limitations: the extractor is verified only on one native-text Class Eight/Shapla 10-subject (800-mark) template. Class Six/Seven layouts require an approved subject profile and still must match the extractor's native-text geometry. Class Nine routing remains unsupported. The second arithmetic implementation uses the SAME original PDF extraction and is not a fully independent forensic audit. Manual approval and page-by-page visual/source verification are required before publishing official results.

## Class Six, Seven and Eight: one calculation policy (v0.3)

All three classes use **the same mark correction, grade thresholds and ranking policy**. The script no longer assumes exactly ten subjects or an 800-mark total, but it still needs an approved subject/component profile and a source PDF matching the native-text TechSparkIT coordinate layout.

- Bangla first + second paper (100+50) are combined for pass and GPA; 50/150 passes after integer correction.
- English first + second paper (100+50) are combined in exactly the same way.
- Other 100-mark subjects: pass 33. Other 50-mark subjects: pass 16.5 from original decimal marks (17 when corrected to integer).
- Correct each CQ/MCQ/Practical/Assessment separately: ceil decimal, then only the approved special promotions. Do **not** round the new subject total again.
- GPA: mean grade points of the actual subject groups (not a hard-coded number); original school's half-even two-decimal display convention.
- Merit: descending displayed GPA, then descending Grand Total, then ascending Roll for exact ties (verified by independent original Shapla merit audit).
- Class Merit is produced only when the manifest declares the full expected section roster and every section is included.

### For source PDFs with a different subject list

Create a private unapproved profile draft:

    python -m school_result_processor.profile_inspect --cards "C:/SchoolPrivate/six-cards.pdf" --draft "C:/SchoolPrivate/six-profile-draft.json"

The draft marks each component cap as REVIEW_ME. A school-authorized teacher must replace each placeholder with the **actual component maximum after conversion**, check that maxima sum to the subject Full Marks, and set reviewed_by_school to true. **Never set the flags from observed maxima alone.** Store this reviewed JSON privately and put its path under the section's profile field in the batch manifest:

    {"class":"Six","section":"One","cards":"six-cards.pdf","profile":"six-approved-profile.json"}

If the subject list exactly matches the existing Shapla reference, profile may be omitted and the strict built-in Shapla profile is used.

Run all sections together using the manifest-driven batch command documented above. The processor refuses unapproved profiles, unexpected subject rows, component-cap violations, source GPA mismatches, incomplete declared Class Merit rosters, and pre-existing output paths. Results are staged locally, and are published to the specified local output directory only after the complete batch successfully finishes.

### Verification / limitations

- Real end-to-end extraction and arithmetic regression has been performed on the supplied **Class Eight/Shapla 84-card PDF only**. Class Six/Seven variable-roster flows have synthetic integration tests, not yet real-school PDF validation.
- The source extractor supports its recognized native-text card geometry; it cannot certify arbitrary school PDF templates or scanned files. It fails closed on unrecognized layouts.
- The generated merit/result-card PDFs are clearly labeled **PREVIEW**, not exact template copies. Original school logo, QR, signatures and certified formatting are not replicated.
- The second calculation path shares the PDF extraction and therefore is *not* an independent document audit. Manual cross-document checking, school approval and real Class Six/Seven sample cards are still mandatory.
- Class Nine remains **out of scope** until the Class 6-8 rollout is proven.

## Independent cross-document source check (v0.3.1)

For highest assurance, pass BOTH original school PDF types in each manifest section:

    {"class":"Eight","section":"Shapla","cards":"shapla-result-card.pdf","merit":"shapla.pdf"}

When original `merit` is supplied, the processor cross-checks each roll, normalized student name, every original subject score, original Grand Total, original GPA, original Grade and original sequential Section Merit against the original individual result cards, **before** correction. Any mismatch blocks the entire batch, leaving no partially published outputs.

The `audit_summary.json` file records `original_merit_check`. If the Merit List PDF is omitted, this field is marked `NOT_SUPPLIED`; do not mistake that for completed cross-document verification.

The source merit parser is verified on the original Shapla 3-page native-text merit list and synthetic PDFs. School files with different geometry require another validated adapter; it must not guess values from PDF layout. Outputs remain local, and human sign-off is still necessary.

## Shapla independent audit correction (December 2026)

An independent Antigravity forensic review confirmed marks, eight group grades, GPA and 40-pass/44-fail aggregate but found two ranking tie inversions in an earlier third-party corrected PDF/CSV. The original school Merit List sorts exact GPA/Grand Total ties by **Roll ascending**. This repository now uses that tie breaker in both calculation and arithmetic verification and includes synthetic regression tests. The external audit also flagged stale original QR codes and misleading per-paper red fail colors; future official result cards must never reuse stale QR destinations or fail-color a language paper independently of its combined group. **Real student PDFs/CSVs are not stored in GitHub.**
