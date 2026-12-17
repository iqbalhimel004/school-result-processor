# START HERE — Complete Handoff for New Chat / AI / IDE

**Repo:** iqbalhimel004/school-result-processor (private).
**Current working baseline:** v0.4.2, Class Six–Eight academic engine and independently verified genuine Class Eight/Shapla A4 finalization on PR #10; Class Six/Seven original PDF vector-outline extraction is not yet implemented or verified. See [PR #10 independent acceptance](PR10_INDEPENDENT_DELTA_ACCEPTANCE_2026_12_17.md).
**User language:** Bengali. Explain results in Bengali; code and file paths may be English.
**Purpose:** A new ChatGPT, Gemini/Antigravity, Codex, IDE or developer should read this repo and act on two uploaded ORIGINAL school PDFs without asking the user to restate the prior conversation.

## Read in order

1. Root AGENTS.md (mandatory agent policies).
2. docs/RESULT_RULES_6_TO_8.md (binding calculations and academic policy).
3. docs/FINAL_A4_DESIGN_SPEC.md (pixel/print design contract).
4. docs/RUNBOOK_AND_ACCEPTANCE_BN.md (operating, QA and error procedures).
5. docs/PROJECT_HISTORY_AND_DECISIONS.md (how and why decisions changed).
6. docs/CLASS9_FUTURE_REQUIREMENTS.md (future-only, not implemented).
7. docs/EDUSITEBD_FUTURE_INTEGRATION.md (future website strategy).
8. README, SECURITY.md, src/ and tests/.

## If the user uploads two ORIGINAL PDFs

The two inputs are (a) original Section Merit List, (b) original individual Result Cards for one Class Six/Seven/Eight section. DO NOT use old AI-corrected PDFs/CSVs as input truth. Source documents sometimes use different page layouts. Identify which is which; check class/section/student count, original numbers, original GPA and source correspondence. If validated native-text format and a school-reviewed paper/component profile are available, execute the finalization entrypoint, using the automatically bundled genuine Head Teacher signature.

~~~powershell
py -m pip install -e ".[test]"
py -m pytest -q
py -m school_result_processor.finalize_section --cards "C:\SchoolPrivate\cards.pdf" --merit "C:\SchoolPrivate\merit.pdf" --output "C:\SchoolPrivate\results-new"
~~~

Exam year is derived automatically from the original cards; optional --year YYYY verifies it and rejects mismatches. Lato regular/bold fonts must be available locally; otherwise provide their local installed paths. The output folder must not already exist. If another class's subject profile is not the built-in Shapla profile, create a local draft using the profile_inspect command, have official component maxima and short labels reviewed, then pass --profile. Never make up component maxima based on observed student marks.

**Outputs:** One A4-portrait black/white Result Card per student; A4-landscape Section Merit List with bold/underlined failed-group paper marks; audit CSV/JSON. No student photo, stale QR, Class Merit Pending or Preview/Review Copy banners. Comment is auto-filled and editable; real signature already embedded; footer Powered by www.iqbalsir.bd.

Re-extract every printed score and rank; independently reconstruct mathematics, check document-to-document consistency, render first/middle/last pages and inspect for clipping. For a visual change, edit the reusable template in src/school_result_processor/final_a4.py, NOT just one generated PDF. If the user asks for a sample, make ONE result-card PDF first; on approval build the full batch.

## Status — achieved versus deferred

**Working:** deterministic Decimal mark ceiling and limited special promotions; Bangla+English combined grades; GP/GPA/pass/fail and exact tie ranking; source two-PDF reconciliation; Shapla component-cap profile; independent second arithmetic implementation on the same parsed data; final A4 1-page cards and 21-row/page merits; transparent original logo artwork, bundled authorized signature, grading scale, editable teacher remarks, signed/unsigned slots, black-white print design; ZIP/wheel package includes signature; CI tests (v0.4.2 baseline: 63 passed on Python 3.11 and 3.12).

**Not proven/implemented universally:** actual Class Six/Seven original PDF layouts (only synthetic variation tested), arbitrary scan/OCR formats and other school image layouts, all-class Class Merit from one section, updating school databases, Class Nine final processing, and production edusitebd.tech integration. Unknown inputs must cause a clear blocked state, not guessed output.

## Shapla benchmark facts (historic example, not defaults for another class)

- School: Zilla Smarani Girls' High School, Kishoreganj.
- Class Eight, Shapla: original files shapla.pdf (3 pages, A3 landscape merit) and shapla-result-card.pdf (84 pages of individual cards).
- 84 students, 10 papers, maximum overall 800, 8 graded groups (Bangla 1+2, English 1+2, 6 others).
- Source: 37 PASS / 47 FAIL. Recomputed: 40 PASS / 44 FAIL.
- Comments: 40 PASS; 14 FAILED (PROMOTED); 9 FAILED (SPECIALLY PROMOTED); 21 FAILED.
- 156 paper score cells bold because their grade-bearing group failed.
- Antigravity audit found two wrong equal-GPA/total tie orders in an EARLIER corrected output: positions 21/22 and 56/57. Correct rule GPA descending, total descending, Roll ascending.
- Full final regression: 8,400 body cells + 756 total-row cells + 1,344 merit row cells = **10,500 printed cells/fields** from 84 A4 cards and 4 A4 merit pages checked. Also check styling, comments and signatures separately.
- These benchmark numbers do not apply automatically to another section.

## Main code ownership map

| File | Purpose |
| --- | --- |
| src/school_result_processor/rules.py | Pure correction, grade, group, GPA and future Class9 helper |
| component_caps.py | Built-in approved Shapla marks and user-reviewed new profiles |
| extract_cards.py | Native-text individual card extraction; fail-closed |
| source_merit.py | Original Merit List and original cards reconciliation |
| pipeline.py | Corrected student records, score details, ranked student list |
| independent_audit.py | Secondary arithmetic cross-check, shares the parser |
| final_a4.py | **Approved final look** and PDF re-extraction validators |
| finalize_section.py | **Preferred two-source FINAL A4 CLI** |
| assets/headteacher_signature.png | Authentic user-authorized school signature, package-bundled |
| batch.py, pdf_export.py | **Older batch preview**, different design; not final template |
| tests/ | Synthetic CI tests, original-data regression needs local uploads |

## Ready-to-paste new ChatGPT request

"I uploaded the two ORIGINAL section PDFs. Read the GitHub repo https://github.com/iqbalhimel004/school-result-processor, beginning at AGENTS.md and docs/START_HERE_NEW_CHAT.md, including policy, final A4 design and QA runbook. Correct ALL marks, GPA, grades and Section Merit using the repo's current finalization tool, confirm input profile, regenerate print-ready A4 Result Cards and Merit List, and give me both PDFs. The Head Teacher signature is bundled; do not ask for it again. Report any unresolved input or validation errors instead of guessing."

For a layout edit:

"Read the same repo and its exact FINAL_A4_DESIGN_SPEC. Modify only [my requested visual change] in the reusable template; keep scores/policy the same. Provide ONE A4 sample first, audit it, and make the entire section after I approve."

## Conflicts and uncertainty

Treat the user's finalized written rules and source PDFs as authoritative for policy and data, respectively. If docs, source implementation, and historic examples disagree, investigate rather than silently choose. Add regression tests and reconcile before generating the final report. The raw chat transcript is NOT an input dataset and is not stored in Git; this dossier preserves the durable decisions and timeline, not confidential student records.
