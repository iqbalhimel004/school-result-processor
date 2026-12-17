# Future Integration Plan for edusitebd.tech (NOT IMPLEMENTED)

**User request:** The Class Six–Eight Python script should eventually be usable inside the user's edusitebd.tech website/repository, ideally so they can upload two original PDFs and receive the same verified final A4 result PDFs without manual setup.

**Status as of 2026-12-17:** A dedicated edusitebd.tech GitHub repository could NOT be identified as either iqbalhimel004/edusitebd.tech or iqbalhimel004/edusitebd-tech via the currently available GitHub connection (both returned 404). This does NOT prove no such repo exists under another name, org or account. **Do not invent the site's stack or edit another website now.** First ask for the ACTUAL website repo URL when the user requests implementation, then read its full architecture and deployment config.

## Existing processor to reuse

The canonical independent module is school-result-processor, version baseline v0.4.2:
- Pure Decimal rules in rules.py; source PDF extraction and cross-check in extract_cards.py/source_merit.py; component profiles in component_caps.py.
- final two-source orchestration in finalize_section.py, user-approved monochrome A4 design in final_a4.py, independent arithmetic checks in independent_audit.py.
- Package includes user's explicitly authorized genuine Head Teacher signature automatically; do NOT require a website administrator to upload this signature for each student or section.
- Input: two ORIGINAL school PDF files per section; optional teacher-reviewed component-profile JSON for different paper layouts; exam year if other than 2026.
- Output: individual A4 portrait result cards PDF, A4 landscape merit list PDF, local audit CSVs and verification.json; failure MUST return auditable errors, never partial or fake success.

## Recommended boundary: a versioned Python processing service

Do NOT copy/paste grading equations into frontend JavaScript or reimplement GPA in a separate language; that creates divergent results. Treat Python as one versioned domain engine imported as a package or launched as an isolated worker, depending on the actual website runtime.

Proposed separations:
1. **Policy layer:** class, stream, school-config, subject profile, Decimal correction, Grade/GP/GPA, remark and Merit; no HTTP.
2. **Source adapter:** original PDF parser versions mapped by observed layout, strict source-to-source verification, block incompatible/scan-only unknown formats.
3. **Render layer:** approved final A4 design template with school header/signature and audit extraction. The signature must be a deliberate per-school asset if this service later supports many schools; the currently bundled signature is ONLY for this school.
4. **Orchestration worker:** write source PDFs to a fresh private job directory, validate, calculate, generate, PDF-audit, atomically publish outputs, return an immutable job summary.
5. **Website/API adapter:** upload/authentication, progress/errors, download links, application-specific storage and review permissions; never decide grades independently.

## Suggested API/jobs (examples, NOT existing routes)

POST /api/results/jobs — upload 2 original PDFs + class/section/exam_year + optional reviewed profile selection; server returns job ID and validation status.

GET /api/results/jobs/:id — job status such as QUEUED, VALIDATING, BLOCKED, GENERATED, VERIFIED, APPROVED; where BLOCKED includes source PDF/page/roll/subject discrepancy.

GET /api/results/jobs/:id/outputs — access 2 final PDFs and verification report only when verified and approved according to school's workflow.

POST /api/results/jobs/:id/approve — optional school approval step recording authorized reviewer and immutable version of policy/template used.

For a synchronous small server integration, executing finalize_section via a controlled subprocess can be an initial MVP; for many PDFs or concurrent teachers, a real queue/worker and persistent job records are more reliable.

## Suggested data model

ResultJob: job_id, school_id, exam_name, exam_year, class, section, source_file_checksums, original_parser_profile, official component-cap-profile version, policy version, template version, signature asset version, job status, audit summary, created_at.

StudentResult: student_id, roll, name, section, original component references, corrected component fields, paper totals, group grades/GP, GPA, result, failed-group count, section merit, teacher comment.

ResultArtifact: kind (MERIT_PDF, CARDS_PDF, COMPONENT_CSV, VERIFICATION_JSON), checksum, content location, validated page and field counts.

Store original PDF assets in separate private storage. Never store student result rows or source PDFs in this code repo/GitHub Issues/CI. Retain a school-controlled audit trail for a generated result and any reprint.

## Important requirements for the site

- The website's frontend must show Class, Section, year, original source file names and pass/fail summary before download; never silently substitute a school, section or student.
- One section only → omit whole-class Class Merit. Whole-class ranking requires ALL relevant sections and a separately audited class-level merge feature.
- UI labels and teacher remarks should match the approved school output; comments remain editable in PDF.
- Verify source data and component maxima independently before approving files. Do not auto-infer missing scores or use AI OCR without correction/approval.
- Allow PDF preview of one Result Card for a design change, then regenerate approved full result.
- Offer downloadable A4 B&W PDFs; no old QR, no photos, no preview warnings printed on finals.
- Model audit failures as BLOCKED with actionable diagnostics; do not create a downloadable final file on unresolved inconsistency.
- User's actual Head Teacher signature is currently part of the private school processor package. Future multi-school architecture needs a per-school signature configuration, not accidental reuse of this signature for unrelated schools.

## Incremental implementation roadmap (after source repo is available)

1. Inspect edusitebd.tech actual codebase, runtime, authentication, object storage, deployment, route framework and existing report UI. Decide whether to call Python in-process, as subprocess, or via isolated worker.
2. Pin a specific tested school-result-processor version and expose a thin adapter for one section; no duplication of formulas.
3. Use the existing two-PDF CLI as golden-reference parity check: the website path must produce exactly the same corrected rows, GPA, Merit and PDF cell values as the command.
4. Add upload UI, file validations, source profile configuration, preview, school approval, download and transparent error logs.
5. Add concurrency, private storage, checksum-based reproducibility and regression tests; verify 2026 Shapla example locally only (do not commit student fixtures).
6. Validate Class Six/Seven actual source formats and profiles; when all sections are available, implement separate whole-class Merit path.
7. Only AFTER Class Six–Eight stable rollout start Class Nine profile+grading implementation using CLASS9_FUTURE_REQUIREMENTS.md.

## Acceptance criteria for a later site integration

- Given the SAME two original PDFs, reviewed subject profile, year and processor version, website output matches CLI numeric data and PDFs in all meaningful rendered fields.
- Correct grade grouping and comments, all 84 (or actual N) cards and complete rank list, source identity/total/GPA cross-check, correct bold score cells, genuine authorized signature, transparent source logo and A4 print layout.
- Deliberately tampered source PDF, missing student, mismatched GPA, wrong cap, unknown geometry, wrong class/section and absent original file MUST BLOCK.
- No user needs to re-upload the Head Teacher signature after installation.
- Website changes must not weaken Python's fail-closed validation or existing synthetic CI.

This is an architecture/implementation brief only. No edusitebd.tech code has been edited by the documentation work.
