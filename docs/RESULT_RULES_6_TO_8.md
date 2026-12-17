# Binding Class 6–8 School Result Rules (2026 baseline)

**Applies identically to Class Six, Seven, Eight as an academic rule**, subject to each class's actually confirmed original PDF layout, paper list and converted component maxima. These are the decisions explicitly made in the user's conversation, not a claim about a country-wide regulation.

## 1. Original sources and precision

Use BOTH original school-software PDFs for each section: student Result Cards and Section Merit List. Verify counts, Roll, ID/Name, all original paper marks, original grand total, grade, GPA and original ranks before correcting.

Use Python Decimal. Do NOT equate a blank entry with zero, absence or N/A; flag it. Zero is numeric zero and remains zero. N/A stays non-applicable. Correct individual numeric CQ, MCQ, Practical, Continuous Assessment (CA); do not transform a subject's pre-existing total directly.

## 2. Exact mark correction, two steps only

Step 1: ceiling every positive decimal to the next integer, keep already integral marks unchanged (28.60→29; 35.20→36; 88.60→89; 98.20→99).

Step 2: apply ONLY these special promotions to the Step 1 integer:

| After ceiling | Final |
| --- | --- |
| 30, 31, 32 | 33 |
| 38, 39 | 40 |
| 48, 49 | 50 |
| 58, 59 | 60 |
| 68, 69 | 70 |
| 78, 79 | 80 |

Boundary examples: 29.00→29; 29.01→33; 29.20→33; 29.60→33; 30.00→33; 32.80→33; 37.00→37; 37.80→40; 38.20→40; 47.20→50; 57.40→60; 67.80→70; 77.20→80; 88.60→89; **89→89**; 98.20→99; **99→99**. NEVER promote 89→90 or 99→100.

Original user decision specifically rejected universal tens promotion and the proposed SECOND special promotion of a new Subject Total. Thus:

**Corrected Subject Total = corrected CQ + corrected MCQ + corrected Practical + corrected CA (only applicable parts). No extra bump afterward.** Example corrected 54+24+11=89, not 90.

Check the paper maximum and each applicable component's official converted maximum. Never silently cap/redistribute marks if promotion exceeds a permitted cap; stop, identify source field and request a resolved school policy.

## 3. Paper groups, pass/fail and GPA

Bangla 1st (100) + Bangla 2nd (50) = one **150-mark graded group**, minimum **50/150** to pass. English 1st (100) + English 2nd (50) = a second **150-mark graded group**, minimum **50**. Each group's Grade and GP is shared by its two component-paper rows. No individual Bangla/English paper pass requirement.

Example: Bangla 1st 20 + Bangla 2nd 35 = 55/150 → passing; no failed group. A combined 49/150 is failing and both paper values in the Merit List get bold styling.

For other 100-mark graded subjects, 33/100 passes. For other 50-mark graded subjects, 16.5/50 passes (17 once scores are integer). The original school software gave ICT 16.80/50 a passing D; this supports the real 16.5 boundary.

Exact percentage → Letter / GP:

| Percentage | Grade | GP |
| --- | --- | ---: |
| 80–100% | A+ | 5.00 |
| 70 to below 80% | A | 4.00 |
| 60 to below 70% | A- | 3.50 |
| 50 to below 60% | B | 3.00 |
| 40 to below 50% | C | 2.00 |
| 33 to below 40% | D | 1.00 |
| below 33% | F | 0.00 |

Never round percentage before comparing to a grade boundary. Grade-bearing GROUP count = two language groups + each other independent graded subject. Shapla has 10 papers but 8 GROUPS; a different approved 6/7 profile may have a different number. GPA = mean of group GP. If any group F, overall GPA = 0.00 and overall grade F1/F2/F3... counting **groups**, not separately printed papers. For passing students, display GPA rounded to 2 decimals with **ROUND_HALF_EVEN**, which independently reproduced the original Shapla GPA. Letter from displayed GPA: 5→A+, >=4→A, >=3.5→A-, >=3→B, >=2→C, >=1→D.

## 4. Merit and Highest

Section Merit ORDER: **displayed two-decimal GPA descending**, **corrected Grand Total descending**, **Roll ascending (Roll ASC)** if both equal. Positions are sequential 1...N even for exact score ties. Do not use source PDF page position as final tie breaker.

External forensic audit identified prior wrong orders at positions 21/22 (correct Roll 20 before Roll 28), and 56/57 (correct Roll 62 before Roll 64). This was fixed in code and synthetic regression.

Highest Marks shown beside each paper in a Result Card = highest corrected paper total among students IN THAT SECTION, not the maximum across all sections.

Do not infer whole-class Class Merit from one section. Single-section final A4 PDF omits the Class Merit field entirely.

## 5. Automatic teacher comments and failure formatting

The overall Result tile uses PASS for 0 failed grade groups, FAIL otherwise. The automatically populated **editable** Comment (By Class Teacher) field is:

| Number of failed GROUPS | Exact Comment |
| ---: | --- |
| 0 | PASS |
| 1 | FAILED (PROMOTED) |
| 2 | FAILED (SPECIALLY PROMOTED) |
| 3+ | FAILED |

These are the user's school reporting categories. The FAIL Result and 0.00 GPA can remain on a one/two-group-failed student's card; the Comment does not alter the numeric result or imply the external school database was promoted.

In the Merit List, a paper total is **bold and subtly underlined** only if its GPA-bearing GROUP is F. For combined failing Bangla, emphasize BOTH Bangla paper totals. For combined failing English, emphasize BOTH English paper totals. Do not bold a low single paper when its combined language group PASSES. The standalone subject's own failed group determines its bold paper score. Original red highlighting was judged misleading in the B&W output.

## 6. Approved original Shapla converted component profile

| Original subject | Max | CQ cap | MCQ cap | Practical cap | CA cap |
| --- | ---: | ---: | ---: | ---: | ---: |
| Bangla 1st Paper | 100 | 56 | 24 | N/A | 20 |
| Bangla 2nd Paper | 50 | 28 | 12 | N/A | 10 |
| English 1st Paper | 100 | 80 | N/A | N/A | 20 |
| English 2nd Paper | 50 | 40 | N/A | N/A | 10 |
| Mathmaties (source PDF typo; display Mathematics) | 100 | 56 | 24 | N/A | 20 |
| Science | 100 | 56 | 24 | N/A | 20 |
| Bangladesh and Global Studies | 100 | 56 | 24 | N/A | 20 |
| Religion | 100 | 56 | 24 | N/A | 20 |
| Information and Communications Technology | 50 | 20 | N/A | 20 | 10 |
| Home Science | 50 | N/A | N/A | 40 | 10 |

Full marks sum to **800**. This source profile is verified only for the Shapla-style converted score layout; do not apply it without checking Class Six/Seven subjects/components. For new subjects, use local profile_inspect to draft, review actual caps and short_labels, and set reviewed_by_school=true only after genuine validation.

## 7. Shapla audit reference (not a default)

84 students, 10 papers, 8 grade-bearing groups, original 37 PASS/47 FAIL, corrected 40 PASS/44 FAIL. Comments: PASS 40, FAILED(PROMOTED) 14, FAILED(SPECIALLY PROMOTED) 9, FAILED 21. 156 bold paper cells in final A4 Merit. Numeric validations: 840 paper totals; 3,360 possible CQ/MCQ/Practical/CA slots, 2,268 present numeric components; 8,400 Result Card body cells + 756 total row + 1,344 Merit List cells = 10,500 PDF output cells/fields re-extracted. No assumption that these quantities match other classes/sections.

## 8. File ownership

Rules: rules.py; caps: component_caps.py; source extraction: extract_cards.py; cross-document source check: source_merit.py; output recalculation & ranking: pipeline.py; separate math check: independent_audit.py; final document: final_a4.py and finalize_section.py.

**The policy file is authoritative to the user's approved decisions. If tests/implementation differ, investigate and reconcile, never change the policy silently.** Class Nine component pass is a FUTURE separate policy: see CLASS9_FUTURE_REQUIREMENTS.md.
