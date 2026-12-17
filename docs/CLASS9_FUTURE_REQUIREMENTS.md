# Class Nine — Future Requirements (NOT IMPLEMENTED END-TO-END)

**User decision:** Finish Class Six to Eight FIRST. This file preserves already agreed Class Nine thresholds for later; do NOT apply to Class Six–Eight. A partial helper exists in rules.py, but there is no complete Class Nine processing or PDF workflow.

## Explicit Class Nine separate-component passing

For applicable Science subjects WITH a practical component:

| Component | Maximum | Pass threshold |
| --- | ---: | ---: |
| MCQ | 25 | 8 |
| CQ | 50 | 17 |
| Practical | 25 | 8 |
| Total | 100 | Must pass ALL THREE components separately |

Example: CQ 16 + MCQ 25 + Practical 25 = total 66, but FAIL for the subject because CQ below 17.

For applicable Humanities and Business Studies subjects WITHOUT practical:

| Component | Maximum | Pass threshold |
| --- | ---: | ---: |
| CQ | 70 | 23 |
| MCQ | 30 | 10 |
| Practical | N/A | N/A |
| Total | 100 | Must pass BOTH components separately |

Example: CQ 22 + MCQ 30 = 52 total, but FAIL because CQ below 23.

These splits apply **to the specific subject structures described**. Do NOT assume EVERY science/humanities/business paper has the same components. User believed current original Class Nine results probably use this system, but no real Class Nine PDF has been independently verified yet.

## Unresolved policy/questions — source PDFs and school approval required

1. Exact subject names, maximum marks and grouping for all three streams (Science, Humanities, Business).
2. Which subjects have the 25/50/25 split, which have 70/30, and which have other structures/no MCQ/no practical.
3. Bangla first/second, English first/second pass and combined grading rules for Class Nine; cannot assume Class 6–8 grouping.
4. Compulsory versus optional/fourth subjects; grade-point bonuses and effects of optional failure on total GPA/promotion.
5. Continuous Assessment and whether there is any pre-weighting or 80% conversion before correction.
6. Exactly how separate-component FAIL affects subject Grade/GP/GPA and the overall failed-group count even when subject total passes.
7. Whether the Class Six–Eight special component rounding/promotions should also be applied to Class Nine; user has not conclusively defined it per Class Nine subject.
8. GPA/overall grade, displayed rounding, Merit and ties for Class Nine; verify against the original school result format.
9. Source layout differences; authentic school software extraction adapters and visual design requirements.
10. Class Merit and ranking across classes, sections and streams.

## Engineering plan when authorized

- Keep proven Class 6–8 policy and code unchanged; introduce separate ClassNineProfile and per-subject components, stream and optional subject configuration.
- Make separate passes mandatory exactly where the reviewed subject profile requires; persist failed-component reasons (CQ_FAIL, MCQ_FAIL, PRACTICAL_FAIL) and audit every original source record.
- Read BOTH source PDFs for representative Science, Humanities and Business sections, reconstruct their original Grade/GP/GPA first and compare with school's originals.
- Implement new calculation and design adapters only after rules validated and accepted; use the same black/white A4 design principles where appropriate.
- Add boundary tests: MCQ25 scores 7/8, CQ50 16/17, Practical25 7/8, CQ70 22/23, MCQ30 9/10; also total-pass-but-component-fail tests.
- Verify optional-subject GPA, combined language policy, all printed fields, PDF visual render and independent audit; obtain school approval before release.
- Prevent any Class Nine change from breaking Class Six–Eight regression tests.

## Existing code is NOT a completed solution

rules.py defines class_9_component_pass(components, assessment_mode) with science_practical (CQ17, MCQ8, Practical8) and humanities_business (CQ23, MCQ10). It only returns pass/fail + failed component keys. It is NOT integrated into Class Nine GPA, grading, reports, PDF generation, source adapters or optional-subject handling.

**Never claim Class Nine ready until all missing school policies and actual Class Nine source formats are independently verified.**
