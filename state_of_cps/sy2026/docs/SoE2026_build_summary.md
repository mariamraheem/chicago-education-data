# SoE 2026 Flourish exports: build summary

## 1. Scripts

Run from the repo root: `python state_of_cps/sy2026/scripts/soe2026_flourish_exports.py` (or `--section 1..5`, `--refresh-cache` to re-read the raw ILRC workbooks).

- `state_of_cps/sy2026/scripts/soe2026_flourish_exports.py`: runner, `--section`, prints the summary below
- `state_of_cps/sy2026/scripts/soe2026/common.py`: config (paths, years, race order, subgroups), ILRC reader, shared table builders
- `state_of_cps/sy2026/scripts/soe2026/maps.py`: RCDTS to CPS school ID to community area joins
- `state_of_cps/sy2026/scripts/soe2026/section1_context.py` ... `section5_wellbeing.py`: one function per output file

Support files added to the repo: `reference/schools/school_rcdts_crosswalk.csv` (RCDTS to CPS school ID, SY18-SY25), `naep/data/raw/naep_pct_proficient_*.json` (NAEP % Proficient, cached from the API), `naep/data/reference/NAEP_Compiled.xlsx` (fallback until the repo NAEP pipeline has run).

## 2. Output files

| File | Rows | Columns | Source |
|---|---|---|---|
| section1_context/s1_04_enrollment_share.csv | 9 | 4 | ISBE Illinois Report Card, General sheet (district 299 + statewide) |
| section1_context/s1_05_06_race.csv | 8 | 5 | ISBE Illinois Report Card, General sheet (district 299 + statewide) |
| section1_context/s1_07_low_income_share.csv | 9 | 6 | ISBE Illinois Report Card, General sheet (district 299 + statewide) |
| section1_context/s1_08_low_income_pct.csv | 9 | 4 | ISBE Illinois Report Card, General sheet (district 299 + statewide) |
| section1_context/s1_09_iep_share.csv | 9 | 6 | ISBE Illinois Report Card, General sheet (district 299 + statewide) |
| section1_context/s1_11_el_share.csv | 9 | 6 | ISBE Illinois Report Card, General sheet (district 299 + statewide) |
| section1_context/s1_12_el_trend.csv | 9 | 3 | ISBE Illinois Report Card, General sheet (district 299 + statewide) (Illinois blank for 2017-18 and 2018-19: ISBE statewide row missing) |
| section1_context/s1_13_enrollment_by_group.csv | 2 | 7 | ISBE Illinois Report Card, General sheet (district 299 + statewide) (Remainder of Illinois = statewide minus CPS) |
| section1_context/s1_14_icon_values.csv | 5 | 7 | ISBE Illinois Report Card, General sheet (district 299 + statewide) (icon values set in ICON_VALUES) |
| section2_elementary/s2_04_09_naep_avg_scores.csv | 11 | 17 | NAEP Data Service (naep/data/clean or hand-built NAEP_Compiled.xlsx) |
| section2_elementary/s2_10_15_naep_pct_proficient.csv | 11 | 17 | NAEP Data Service API, stattype ALC:AP (at or above Proficient) |
| section2_elementary/s2_28_31_iar_trend.csv | 7 | 23 | ISBE Illinois Report Card, ELAMathScience sheet (CPS district + statewide) (elamathscience proficiency rate) |
| section2_elementary/s2_32_33_el_vs_former_el.csv | 7 | 7 | ISBE Illinois Report Card, ELAMathScience sheet (CPS district + statewide), CPS 2025-26 |
| section2_elementary/s2_34_former_el_prof.csv | 7 | 5 | ISBE Illinois Report Card, ELAMathScience sheet (CPS district + statewide), 2025-26 |
| section2_elementary/s2_32_33b_el_former_el_prof_long.csv | 28 | 6 | ISBE Illinois Report Card, ELAMathScience sheet (CPS district + statewide), CPS and Illinois 2025-26 |
| section2_elementary/s2_35_37_iar_by_race.csv | 8 | 13 | ISBE Illinois Report Card, ELAMathScience sheet (CPS district + statewide) (Science = ISA, ELAMathScience (2) sheet) |
| section2_elementary/s2_38_39_iar_ela_by_group.csv | 5 | 9 | ISBE Illinois Report Card, ELAMathScience sheet (CPS district + statewide) |
| section3_high_school/s3_03_ap_exams_pct_enrollment.csv | 8 | 13 | ISBE Illinois Report Card (CPS district 299 + statewide) (enrollment ratios from 2023-24, when ISBE starts reporting grade-level enrollment) |
| section3_high_school/s3_03b_ap_takers_pct_enrollment_cps_history.csv | 9 | 5 | ISBE AP test takers / CPS 20th-day enrollment (enrollment/data/clean); denominator differs from s3_03 by under 1% |
| section3_high_school/s3_04_07_ap_by_grade.csv | 9 | 13 | ISBE Illinois Report Card (CPS district 299 + statewide) |
| section3_high_school/s3_08_10_adv_coursework_by_race.csv | 9 | 13 | ISBE Illinois Report Card (CPS district 299 + statewide), General (2) sheet (ILRC reports advanced coursework from 2023-24) |
| section3_high_school/s3_11_15_adv_coursework_map.csv | 77 | 15 | ISBE school-level advanced coursework (General 2) + grade 9-12 enrollment, joined RCDTS -> CPS school_id -> community area (reference/schools) |
| section3_high_school/s3_17_hs_snapshot.csv | 4 | 5 | ISBE Illinois Report Card (CPS district 299 + statewide) |
| section3_high_school/s3_18_hs_trends.csv | 9 | 7 | ISBE Illinois Report Card (CPS district 299 + statewide) |
| section3_high_school/s3_19_grad_by_race.csv | 9 | 5 | ISBE Illinois Report Card (CPS district 299 + statewide), 4-year rate |
| section3_high_school/s3_19b_grad_by_race_trend.csv | 9 | 9 | ISBE Illinois Report Card (CPS district 299 + statewide), 4-year rate |
| section3_high_school/s3_20_grad_by_group.csv | 5 | 5 | ISBE Illinois Report Card (CPS district 299 + statewide), 4-year rate |
| section3_high_school/s3_20b_grad_by_group_trend.csv | 9 | 6 | ISBE Illinois Report Card (CPS district 299 + statewide), 4-year rate |
| section3_high_school/s3_22_23_el_former_el_fot_grad.csv | 4 | 5 | ISBE Illinois Report Card (CPS district 299 + statewide), 2025-26 only (Former EL is a new ISBE breakout) |
| section3_high_school/s3_34_act_avg_scores.csv | 3 | 5 | ISBE Illinois Report Card (CPS district 299 + statewide), ACT sheet, grade 11 (1-36 scale) |
| section3_high_school/s3_35_37_act_ela.csv | 13 | 5 | ISBE Illinois Report Card (CPS district 299 + statewide), ACT sheet, grade 11 ELA proficiency |
| section3_high_school/s3_38_40_act_math.csv | 13 | 5 | ISBE Illinois Report Card (CPS district 299 + statewide), ACT sheet, grade 11 Math proficiency |
| section3_high_school/s3_41_43_act_science.csv | 13 | 5 | ISBE Illinois Report Card (CPS district 299 + statewide), ACT sheet, grade 11 Science proficiency |
| section3_high_school/s3_44_act_map.csv | 77 | 9 | ISBE school-level ACT sheet (grade 11 proficiency) + grade 11 enrollment, joined to community areas (reference/schools) |
| section4_chronic_absenteeism/s4_03_ca_cps_vs_state.csv | 9 | 3 | ISBE Illinois Report Card, General sheet (district 299 + statewide) |
| section4_chronic_absenteeism/s4_05_07_ca_by_race.csv | 8 | 5 | ISBE Illinois Report Card, General sheet (district 299 + statewide) |
| section4_chronic_absenteeism/s4_08_ca_by_group.csv | 5 | 5 | ISBE Illinois Report Card, General sheet (district 299 + statewide) (Former EL: 2025-26 only) |
| section4_chronic_absenteeism/s4_09_11_ca_trend_by_race_group.csv | 9 | 15 | ISBE Illinois Report Card, General sheet (district 299 + statewide) |
| section4_chronic_absenteeism/s4_12_15_ca_by_grade.csv | 13 | 7 | ISBE Illinois Report Card, General sheet (district 299 + statewide) (by grade from 2023-24) |
| section5_wellbeing/s5_05_09_5es_student_measures.csv | 4 | 16 | 5Essentials CPS benchmark file (five_essentials/), student survey measures, CPS average across schools |
| section5_wellbeing/s5_05_09_5es_student_measures_other_school_types.csv | 4 | 13 | 5Essentials CPS benchmark file |
| section5_wellbeing/s5_10_12_5es_teacher_measures.csv | 4 | 11 | 5Essentials CPS benchmark file (five_essentials/), teacher survey measures, CPS average across schools |
| section5_wellbeing/s5_15_witnessed_violence_by_race.csv | 3 | 6 | CDC YRBSS via yrbs/data/clean/yrbs_prevalence_long.csv (weighted %, n<100 blank) |
| section5_wellbeing/s5_16_sad_hopeless_trend.csv | 5 | 4 | CDC YRBSS via yrbs/data/clean/yrbs_prevalence_long.csv (weighted %, n<100 blank) |
| section5_wellbeing/s5_17_sad_hopeless_by_race.csv | 4 | 6 | CDC YRBSS via yrbs/data/clean/yrbs_prevalence_long.csv (weighted %, n<100 blank) |
| section5_wellbeing/s5_18_mental_health_not_good.csv | 3 | 8 | CDC YRBSS via yrbs/data/clean/yrbs_prevalence_long.csv (weighted %, n<100 blank) |
| section5_wellbeing/s5_19_20_suicide_plan.csv | 5 | 9 | CDC YRBSS via yrbs/data/clean/yrbs_prevalence_long.csv (weighted %, n<100 blank) |
| section5_wellbeing/_check_yrbs_2023_vs_2025.csv | 12 | 8 | yrbs_prevalence_long.csv (check file, not a chart) |

## 3. Sanity checks

48 of 48 checks reproduce (enrollment, low income, IEP, EL, EL % trends, ELA/Math/Science proficiency, AP participation, On-Track, graduation, NAEP 2024, chronic absenteeism). No mismatches.

Things that are not mismatches but need a decision:

- Chronic absenteeism 2025-26 is 38.8% for CPS in the ISBE file (last year's slide said 40%; 2024-25 was 40.1%).
- Former EL is new this year (ISBE's own subgroup from 2025-26), so every Former EL chart shows 2025-26 only and has no trend.
- ELA/Math proficiency uses the ELAMathScience rate (the Report Card site number) for every year and group. The `iar` sheet rate differs by up to about 1 point (CPS 2025-26 ELA 45.7 vs 44.6). Switch with `PROFICIENCY_SOURCE` in `common.py`.
- ISBE changed IAR cut scores in 2024-25: mark a series break between 2023-24 and 2024-25. No 2019-20 test.
- YRBS Chicago 2025 (n=887) vs 2023: sad or hopeless 40.6 to 28.8, suicide plan 12.1 to 6.2, mental health not good 27.7 to 20.3, saw violence in neighborhood 40.8 to 34.4. Illinois did not move the same way on the first three (flat or up); on mental health not good it also fell, 26.0 to 20.4. Full side-by-side in `section5_wellbeing/_check_yrbs_2023_vs_2025.csv`. Check CDC's YRBS Explorer before charting.
- 5Essentials: no student or teacher measure for elementary or high schools moves more than 10 points between survey years, so I see no sign of a break in those charts. Middle schools jump 12 points on three measures. The files do not confirm a benchmark change in 2025. Peer Support is blank in 2025 (not surveyed).
- Chicago NAEP 2026: not released yet; files stop at 2024.
- ACT map 2025-26: ISBE suppressed ELA proficiency for 54 schools, so fewer areas have values than in 2024-25.
- AP: CPS exams taken drop from 106,693 (2021-22) to 72,181 (2022-23) in ISBE's data. Confirm before charting.

## 4. Needs external data

| Chart | What is missing | Likely source |
|---|---|---|
| Elementary On-Track, overall and by race, other groups (slides 16-25) | ILRC only reports 9th-grade On-Track | CPS school-level On-Track file, or UChicago To&Through |
| 6th-8th grade On-Track by EL status | not in any repo dataset | CPS On-Track by EL status, To&Through |
| Never EL proficiency (s2_32_33) | ISBE publishes EL and Former EL only | ISBE or CPS request; otherwise an estimate |
| SAT slides 24-32 | SAT ended after 2023-24; no 2026 data | none for 2026 (ILRC SAT sheet has history to 2023-24 if you want it) |
| Chronic absenteeism by grade before 2023-24 | ILRC reports by grade from 2023-24 only | CPS Data Portal attendance by grade |
| Illinois 2017-18 and 2018-19 totals (most measures) | ISBE statewide row missing in those files | ISBE Report Card site, State page (includes Illinois EL %) |
| NAEP 2026 | not published | NAEP Data Explorer when released |
| Last year's methods (proficiency rate) | 2025 slide files are not in the repo | your 2025 files |

## 5. Indicators not found, and what I searched

- **Elementary or middle-grade On-Track**: searched ILRC headers for `on track`, `on-track`, `ninth`, `freshman` (all years). Only `% 9th Grade on Track - <group>` exists.
- **Never EL proficiency**: searched `% ELA Proficiency - Never EL`, `IAR ELA Proficiency Rate Grade N - Never EL`, and Never EL in the elamathscience, iar and isa sheets. Only `% Student Enrollment - Never EL` and `# Student Enrollment - Never EL` exist.
- **SAT 2024-25 and 2025-26**: `SAT Reading Average`, `SAT ELA Proficiency Rate - Total` and related columns stop at 2023-24.
- **CRDC chronic absenteeism**: `% CRDC Chronic Absenteeism` is empty for CPS and Illinois in 2025-26; the ILRC `Chronic Absenteeism - <group>` columns are used instead.
- **MENA**: no MENA values before 2024-25 for outcome measures (dropped where all blank).
- **YRBS race groups**: CDC reports four groups for Chicago (Hispanic/Latino, Black, White, All other races), so the eight-group order cannot be used on YRBS charts. Suppressed (n under 100): all-other-races 2021 (n=76-79) on four indicators, and qn81 2025 (n=98); left blank.
- **YRBS indicator mapping**: witnessed violence = `qn17` (saw someone attacked, beaten, stabbed or shot in their neighborhood); mental health not good = `qn81`; sad or hopeless = `qn26`; suicide plan = `qn28`. Confirm these match your slides.
- **Teacher 'classroom measures'**: not named in the brief; I used Classroom Disruptions, Quality of Student Discussion, Student Responsibility. Edit `TEACHER_MEASURES`.

## 6. Other decisions

- AP ratio columns use ISBE grade 9-12 enrollment (2023-24 onward). `s3_03b` has the longer CPS history using CPS 20th-day enrollment (differs by under 1%).
- Map files (s3_11_15, s3_44): area percentages are sums of school counts over the area's high schools; areas without a CPS high school are blank; `community_area` matches `reference/geo/community_areas.geojson`. The ACT map weights school rates by grade 11 enrollment times participation.
- IAR files are laid out with an `ELA - ` / `Math - ` prefix per chart; NAEP files have one block of columns per subject and grade.
- Extra files beyond the brief: s3_03b, s3_19b, s3_20b (trends), s3_22_23 (EL On-Track and graduation), the other-school-types 5Essentials file, and `_check_yrbs_2023_vs_2025.csv`.
