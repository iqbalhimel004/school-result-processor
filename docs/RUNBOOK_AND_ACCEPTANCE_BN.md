# বাংলা Runbook: Class Six–Eight Result তৈরি ও QA

**নতুন AI/IDE-এর জন্য:** আগে root AGENTS.md, START_HERE_NEW_CHAT.md, RESULT_RULES_6_TO_8.md, FINAL_A4_DESIGN_SPEC.md পড়বে। ব্যবহারকারীকে আগের নিয়ম বা স্বাক্ষরের ছবি পুনরায় দিতে বলতে হবে না।

## ১. কোন ইনপুট লাগবে

একটি শাখার দুটি ORIGINAL PDF: (১) School Section Merit List, (২) Individual Result Cards (প্রতি শিক্ষার্থী এক পৃষ্ঠা)। আগের AI-corrected PDF/CSV authoritative নয়। Class Six–Eight একই academic rule, কিন্তু subject list এবং PDF template আলাদা হতে পারে। অনুমান করে নতুন profile বানানো যাবে না। Principal-এর দেওয়া genuine signature private repo-র src/school_result_processor/assets/headteacher_signature.png-তে auto-bundled।

## ২. Windows PowerShell চালানো

~~~powershell
git clone https://github.com/iqbalhimel004/school-result-processor.git
cd school-result-processor
py -m pip install -e ".[test]"
py -m pytest -q
py -m school_result_processor.finalize_section --cards "C:\SchoolPrivate\cards.pdf" --merit "C:\SchoolPrivate\merit.pdf" --output "C:\SchoolPrivate\new-output"
~~~

Year প্রতিটি মূল Result Card থেকে স্বয়ংক্রিয়ভাবে পড়া হবে; --year YYYY দিলে সেটি মূল বছরের সঙ্গে না মিললে output BLOCK হবে। Lato Regular/Bold স্থানীয়ভাবে ইনস্টল থাকতে হবে বা --font-regular/--font-bold পথ দিতে হবে। Output directory আগে থেকে থাকবে না। --signature সাধারণত প্রয়োজন নেই।

## ৩. ভিন্ন subject structure/profile

Shapla 10 papers / 800 নম্বরের hard-coded subject profile অন্য ক্লাসে অন্ধভাবে প্রয়োগ নয়। নতুন PDF-তে subject/component ভিন্ন হলে:

~~~powershell
py -m school_result_processor.profile_inspect --cards "C:\SchoolPrivate\class6-cards.pdf" --draft "C:\SchoolPrivate\draft-profile.json"
~~~

Draft-এ school-reviewed actual CQ/MCQ/Practical/CA caps, full marks এবং প্রতি subject-এর অনন্য short_label লিখুন। verified হওয়ার পর reviewed_by_school=true; finalize_section-এ --profile "C:\SchoolPrivate\approved-profile.json" দিন। Unknown layout হলে verified extractor adapter দরকার, N/A/blank/zero গুলিয়ে ফেলা যাবে না।

## ৪. গণনার ধাপ

- Original cards ও Original Merit-এর Roll, ID, Name, subject marks, GPA, grade, totals, ranks মিলিয়ে নিন।
- প্রতিটি প্রযোজ্য CQ/MCQ/Practical/CA মার্কে Decimal ceiling এবং ONLY 30–32→33, 38–39→40, 48–49→50, 58–59→60, 68–69→70, 78–79→80। 89→90 বা 99→100 নয়। Zero অপরিবর্তিত; blank=zero নয়।
- Corrected Subject Total = corrected components-এর যোগফল; দ্বিতীয়বার special promotion নয়। maxima ছাড়ালে STOP।
- Bangla 1st+2nd মোট 150-তে 50 হলেই পাশ; English একই। অন্য 100-mark-এ 33, 50-mark-এ 16.5 (integer corrected 17)। গ্রেড শতাংশের নির্ভুল সীমা A+80/A70/A-60/B50/C40/D33/F below33।
- GPA = প্রকৃত graded-group GP-এর mean, কোনো F-তে 0.00; ROUND_HALF_EVEN-এ 2 decimal। F1/F2 count subject GROUP অনুযায়ী।
- Section Merit = Displayed GPA DESC → Grand Total DESC → Roll ASC; sequential ranks।
- Failed group 0/1/2/3+ এ editable Teacher Comment: PASS / FAILED (PROMOTED) / FAILED (SPECIALLY PROMOTED) / FAILED।

## ৫. Result Card PDF ডিজাইন

A4 Portrait, ১ শিক্ষার্থী/পৃষ্ঠা, শুধু সাদা-কালো-হালকা ধূসর। Transparent original Bengali school logo/name ওপরে, শূন্যস্থান কম। Heading FINAL EXAMINATION, CLASS/SECTION ও মূল PDF-এর Medium/Shift। Student ID, Name, Roll, Section Merit। GRAND TOTAL, GPA, OVERALL GRADE, RESULT চারটি summary box। Table: No., Subject, Full, CQ, MCQ, Pract., CA, Total, Highest, Grade, GP। TOTAL MARKS সারিতে সকল component-এর সঠিক যোগফল। Combined Bangla ও English grade/GP, 7-cell Grading Scale। এক-লাইনে সুন্দর bordered highlight **Comment (By Class Teacher): [automatic result]**, Editable form field। Class Teacher/Guardian-এর ফাঁকা sign space এবং Head Teacher-এর ছোট genuine auto-sign। Footer: Powered by www.iqbalsir.bd। ছবি/QR/Preview/Review/Class Merit Pending নয়।

## ৬. Merit List PDF ডিজাইন

A4 Landscape; ২১ জন/পৃষ্ঠা; school header, ছাত্রসংখ্যা, pass/fail, full marks। Merit, Roll, Student Name, paper scores, Total, GPA, Grade। যে subject GROUP ফেল করেছে তার score **Bold + হালকা Underline**; বাংলা/ইংরেজির combined group fail হলে দুই paper score bold। নিচে legend, Powered by www.iqbalsir.bd ও page number।

## ৭. QA বাধ্যতামূলক

১. মূল দুই PDF cross-check। ২. Component maxima ও subject/grand totals। ৩. Group grades, GPA, result, comment, Merit। ৪. নতুন PDF থেকে প্রত্যেক numeric cell, Section Merit, total row, Grade/GPA, comments, bold failed-group score, A4 size পুনরায় পড়া। ৫. প্রথম-মাঝের-শেষ পৃষ্ঠা render করে লোগো, স্বাক্ষর, line wrapping, font, spacing, clipping, B&W print পরীক্ষা। ৬. CI tests ও verification.json পরীক্ষা। Partial verification-কে 'সব ঠিক' বলা যাবে না।

Shapla reference: 84 students; original pass/fail 37/47; corrected 40/44; comment counts 40/14/9/21; 156 bold failed-group paper scores; 10,500 printed fields/cells checked; v0.4.2 baseline 63 synthetic tests passed Python 3.11/3.12। অন্য শাখায় এগুলো default নয়।

## ৮. শুধু ডিজাইন বদলানোর অনুরোধ

যেমন logo ওপরে, sign ছোট, comment box বদল, spacing কম, merit failed score bold—src/school_result_processor/final_a4.py-তে **reusable template** পরিবর্তন করুন; মূল marks/policy নয়। User ONE SAMPLE চাইলে প্রথমে কেবল এক পাতার A4 PDF; পছন্দ হলে সম্পূর্ণ section। Source PDF overwrite নয়; নতুন output directory। docs/FINAL_A4_DESIGN_SPEC.md এবং tests-ও আপডেট; PDF পুনরায় render এবং QA।

## ৯. সমস্যা হলে

Unrecognized PDF → verified adapter, অনুমান নয়। Original GPA বা mark mismatch → specific Roll, Subject, Page রিপোর্ট। Missing/blank numeric → 0 নয়। Component overmax → silent cap নয়। Source Medium/Shift → প্রতিটি original card থেকে যাচাই। ভুল বছর → মূল PDF-এর year যাচাই; --year mismatch হলে BLOCK। Class Merit অসম্ভব এক শাখা থেকে → বাদ। Signature নেই → installed bundled asset check, ব্যবহারকারীকে re-upload নয়। Old preview design → ভুল CLI; finalize_section ব্যবহার। Real Class Six/Seven format এখনো আলাদাভাবে validate করতে হবে; Class Nine পরে।

## ১০. ভবিষ্যৎ

Class Nine rules ও খোলা প্রশ্ন docs/CLASS9_FUTURE_REQUIREMENTS.md। ভবিষ্যৎ website integration docs/EDUSITEBD_FUTURE_INTEGRATION.md। এক চ্যাট থেকে পরের চ্যাটে handoff docs/START_HERE_NEW_CHAT.md।
