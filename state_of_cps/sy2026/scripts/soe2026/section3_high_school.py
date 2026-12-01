"""
Section 3 - High school outcomes: AP, advanced coursework, On-Track, graduation, ACT (SoE 2026).

Outputs (state_of_cps/sy2026/outputs/section3_high_school/):
    s3_03_ap_exams_pct_enrollment.csv     AP exams taken/passed and test takers as % of grade 9-12 enrollment
    s3_03b_ap_takers_pct_enrollment_cps_history.csv   same ratio, CPS only, back to 2017-18 (CPS 20th-day enrollment)
    s3_04_07_ap_by_grade.csv              AP test takers by grade 10, 11, 12
    s3_08_10_adv_coursework_by_race.csv   AP, Dual Credit, IB enrollment % by race
    s3_11_15_adv_coursework_map.csv       AP / IB / Dual Credit % by community area
    s3_17_hs_snapshot.csv                 9th-grade On-Track, 4/5/6-year graduation
    s3_18_hs_trends.csv                   same measures year on year
    s3_19_grad_by_race.csv (+ s3_19b trend)       4-year graduation by race
    s3_20_grad_by_group.csv (+ s3_20b trend)      4-year graduation by Low Income / IEP / EL / Former EL
    s3_22_23_el_former_el_fot_grad.csv    On-Track and graduation, EL vs Former EL (2025-26)
    s3_34_act_avg_scores.csv              ACT average scores
    s3_35_37_act_ela.csv, s3_38_40_act_math.csv, s3_41_43_act_science.csv   ACT proficiency by group
    s3_44_act_map.csv                     ACT ELA and Math proficiency by community area

SAT: ACT replaced the SAT as the state high school test in 2024-25, so no SAT file is built.
"""
from __future__ import annotations

import pandas as pd

from .common import (CPS, ENROLLMENT_CLEAN, GROUPS, IL, LATEST, PRIOR, RACES, YEARS, check,
                     drop_blank_rows, ilrc_val, not_built, note, r1, rate, share_pct, short_year,
                     snapshot, trend, write_csv, year_frame)
from .maps import all_community_areas, cps_school_rows

# ------------------------------------------------------------------ CONFIG
SOURCE = "ISBE Illinois Report Card (CPS district 299 + statewide)"
HS_GRADES = [9, 10, 11, 12]
# AP column names changed three times; first label that exists in a year wins.
AP_TAKERS = ["Students Taking One or More AP Exams Grade {g}",
             "Number of students who took one or more AP Exams Grade {g}",
             "Number of students who took one ore more AP Exams Grade {g}"]       # 'ore' is ISBE's typo
AP_EXAMS_TAKEN = ["Total AP Exams Taken Grade {g}", "Number of AP Exams taken Grade {g}",
                  "Number of students who took AP Exams Grade {g}"]
AP_EXAMS_PASSED = ["Total AP Exams Eligible to Earn College Credit Grade {g}",
                   "Number of AP Exams passed Grade {g}", "Number of students who passed AP Exams Grade {g}"]
AP_PASSERS = ["Students Eligible to Earn College Credit for One or More AP Exams Grade {g}",
              "Number of students who passed one or more AP Exams Grade {g}",
              "Number of students who passed one ore more AP Exams Grade {g}"]
COURSEWORK = [("AP", "Advanced Placement"), ("Dual Credit", "Dual Credit"), ("IB", "IB")]   # chart name, ILRC name
ACT_SUBJECTS = [("ELA", "ELA"), ("Math", "Math"), ("Science", "Science")]
ACT_YEARS = [PRIOR, LATEST]
SCHOOL_GENERAL = "illinois_report_card_general_school_clean.csv"
SCHOOL_GENERAL2 = "illinois_report_card_general2_school_clean.csv"
SCHOOL_ACT = "illinois_report_card_act_school_clean.csv"


# ------------------------------------------------------------------ helpers
def sum_grades(year, geo, templates, grades=HS_GRADES):
    """Sum over grades; None unless every grade has a value."""
    total = 0.0
    for g in grades:
        value = ilrc_val(year, geo, [t.format(g=g) for t in templates])
        if value is None:
            return None
        total += value
    return total


def cps_grade_enrollment(year, grades):
    """CPS 20th-day enrollment for the given grades (enrollment/ dataset)."""
    df = pd.read_csv(ENROLLMENT_CLEAN, low_memory=False)
    df = df[df["Year"] == year]
    if df.empty:
        return None
    return float(sum(df[f"Grade {g}"].fillna(0).sum() for g in grades))


def grade_enrollment(year, geo, grades):
    """ILRC grade enrollment (ISBE reports it from 2023-24). One source for every ratio in the files."""
    return sum_grades(year, geo, ["# Student Enrollment -Grade {g}"], grades)


# ------------------------------------------------------------------ AP
def build_s3_03_ap_exams_pct_enrollment():
    rows = []
    for year in YEARS:
        row = {"School year": short_year(year)}
        for geo, tag in [(CPS, "CPS"), (IL, "Illinois")]:
            takers = sum_grades(year, geo, AP_TAKERS)
            enrollment = grade_enrollment(year, geo, HS_GRADES)
            row[f"AP exams taken ({tag})"] = sum_grades(year, geo, AP_EXAMS_TAKEN)
            row[f"AP exams passed or credit-eligible ({tag})"] = sum_grades(year, geo, AP_EXAMS_PASSED)
            row[f"Students taking 1+ AP exam ({tag})"] = takers
            row[f"Grade 9-12 enrollment ({tag})"] = enrollment
            row[f"Test takers as % of grade 9-12 enrollment ({tag})"] = share_pct(takers, enrollment)
            row[f"Students per AP test taker ({tag})"] = r1(enrollment / takers) if takers and enrollment else None
        rows.append(row)
    df = year_frame(rows)
    int_cols = [c for c in df.columns if "(%" not in c and "%" not in c and "per AP" not in c and c != "School year"]
    write_csv(3, "s3_03_ap_exams_pct_enrollment.csv", df, SOURCE + " (enrollment ratios from 2023-24, when ISBE "
              "starts reporting grade-level enrollment)", int_cols)
    latest = df[df["School year"] == short_year(LATEST)].iloc[0]
    check("CPS share of grades 9-12 taking an AP exam, 2025-26 (%)",
          latest["Test takers as % of grade 9-12 enrollment (CPS)"], 28.1, 0.3)
    check("Illinois share of grades 9-12 taking an AP exam, 2025-26 (%)",
          latest["Test takers as % of grade 9-12 enrollment (Illinois)"], 24.6, 0.3)
    note("AP: CPS exams taken drop from 106,693 (2021-22) to 72,181 (2022-23) in ISBE's data; confirm before charting. "
         "'Passed' means a score of 3+ through 2023-24; from 2024-25 ISBE reports exams 'eligible to earn college credit'. "
         "Ratios use ISBE grade 9-12 enrollment, so they start in 2023-24; s3_03b has a longer CPS-only history.")


def build_s3_03b_ap_takers_pct_enrollment_cps_history():
    """CPS-only history: ISBE AP test takers / CPS 20th-day grade 9-12 enrollment (different denominator source)."""
    rows = []
    for year in YEARS:
        takers = sum_grades(year, CPS, AP_TAKERS)
        enrollment = cps_grade_enrollment(year, HS_GRADES)
        rows.append({"School year": short_year(year), "Students taking 1+ AP exam (CPS, ISBE)": takers,
                     "Grade 9-12 enrollment (CPS 20th day)": enrollment,
                     "Test takers as % of grade 9-12 enrollment": share_pct(takers, enrollment),
                     "Students per AP test taker": r1(enrollment / takers) if takers and enrollment else None})
    df = year_frame(rows)
    write_csv(3, "s3_03b_ap_takers_pct_enrollment_cps_history.csv", df,
              "ISBE AP test takers / CPS 20th-day enrollment (enrollment/data/clean); denominator differs from "
              "s3_03 by under 1%", [df.columns[1], df.columns[2]])


def build_s3_04_07_ap_by_grade():
    rows = []
    for year in YEARS:
        row = {"School year": short_year(year)}
        for g in [10, 11, 12]:
            for geo, tag in [(CPS, "CPS"), (IL, "Illinois")]:
                takers = ilrc_val(year, geo, [t.format(g=g) for t in AP_TAKERS])
                row[f"Grade {g} - students taking 1+ AP exam ({tag})"] = takers
                enrollment = grade_enrollment(year, geo, [g])
                row[f"Grade {g} - % of grade enrollment ({tag})"] = share_pct(takers, enrollment)
        rows.append(row)
    df = year_frame(rows)
    write_csv(3, "s3_04_07_ap_by_grade.csv", df, SOURCE,
              [c for c in df.columns if "students taking" in c])


def build_s3_08_10_adv_coursework_by_race():
    rows = []
    specs = [("All students", ["All"])] + [(name, course) for name, _e, _o, course in RACES]
    for name, suffixes in specs:
        row = {"Race/ethnicity": name}
        for chart, ilrc in COURSEWORK:
            template = f"% Students enrolled in {ilrc} Coursework - {{s}}"
            for geo, tag in [(CPS, "CPS"), (IL, "Illinois")]:
                for year in [PRIOR, LATEST]:
                    value = next((rate(year, geo, template, s) for s in suffixes
                                  if rate(year, geo, template, s) is not None), None)
                    row[f"{chart} - {tag} {short_year(year)} (%)"] = r1(value)
        rows.append(row)
    write_csv(3, "s3_08_10_adv_coursework_by_race.csv", drop_blank_rows(pd.DataFrame(rows)),
              SOURCE + ", General (2) sheet (ILRC reports advanced coursework from 2023-24)")


# ------------------------------------------------------------------ community-area maps
def adv_coursework_by_area(year):
    """AP / IB / Dual Credit student counts and grade 9-12 enrollment summed by community area."""
    course_cols = {chart: f"# Students enrolled in {ilrc} Coursework - All" for chart, ilrc in COURSEWORK}
    ap_alt = "# Students enrolled in Advanced Placement Coursework - All"
    coursework = cps_school_rows(SCHOOL_GENERAL2, year, list(course_cols.values()))
    enroll_cols = [f"# Student Enrollment -Grade {g}" for g in HS_GRADES]
    enrollment = cps_school_rows(SCHOOL_GENERAL, year, enroll_cols)
    enrollment["hs_enrollment"] = enrollment[enroll_cols].sum(axis=1, min_count=4)
    merged = coursework.merge(enrollment[["rcdts_clean", "hs_enrollment"]], on="rcdts_clean", how="left")
    merged = merged[merged["hs_enrollment"] > 0]
    rows = []
    for area, grp in merged.groupby("community_area"):
        row = {"community_area": area, "High schools included": len(grp)}
        for chart, col in course_cols.items():
            ok = grp[col].notna()          # suppressed counts (n<10) are left out of numerator and denominator
            students, enr = grp.loc[ok, col].sum(), grp.loc[ok, "hs_enrollment"].sum()
            row[f"{chart} students {short_year(year)}"] = students if ok.any() else None
            row[f"{chart} % of grade 9-12 enrollment {short_year(year)}"] = share_pct(students, enr) if ok.any() else None
        rows.append(row)
    return pd.DataFrame(rows).set_index("community_area")


def build_s3_11_15_adv_coursework_map():
    frames = []
    for year in [PRIOR, LATEST]:
        df = adv_coursework_by_area(year)
        df = df.rename(columns={"High schools included": f"High schools included {short_year(year)}"})
        frames.append(df)
    wide = pd.concat(frames, axis=1)
    wide = wide.reindex(all_community_areas())
    wide.index.name = "community_area"
    # columns: community_area, then pct columns first for easy picking in Flourish
    pct_cols = [c for c in wide.columns if "%" in c]
    other = [c for c in wide.columns if c not in pct_cols]
    wide = wide[pct_cols + other].reset_index()
    int_cols = [c for c in wide.columns if "students" in c or "included" in c]
    write_csv(3, "s3_11_15_adv_coursework_map.csv", wide,
              "ISBE school-level advanced coursework (General 2) + grade 9-12 enrollment, joined RCDTS -> CPS school_id "
              "-> community area (reference/schools)", int_cols)
    note("Map files: area % = sum of students in the course across the area's high schools / sum of their grade 9-12 "
         "enrollment (schools with suppressed counts left out). Areas with no CPS high school are blank. "
         "Area = where the school is located, not where students live.")


# ------------------------------------------------------------------ On-Track and graduation
def build_s3_17_hs_snapshot():
    measures = [("9th-grade On-Track", "% 9th Grade on Track"),
                ("4-year graduation rate", "High School 4-Year Graduation Rate - Total"),
                ("5-year graduation rate", "High School 5-Year Graduation Rate - Total"),
                ("6-year graduation rate", "High School 6-Year Graduation Rate - Total")]
    rows = []
    for name, label in measures:
        row = {"Measure": name}
        for geo, tag in [(CPS, "CPS"), (IL, "Illinois")]:
            for year in [PRIOR, LATEST]:
                row[f"{tag} {short_year(year)}"] = r1(ilrc_val(year, geo, [label]))
        rows.append(row)
    df = pd.DataFrame(rows)
    write_csv(3, "s3_17_hs_snapshot.csv", df, SOURCE)
    latest = {r["Measure"]: r["CPS 2025-26"] for r in rows}
    check("CPS 9th-grade On-Track 2025-26", latest["9th-grade On-Track"], 83.6)
    check("CPS 4-year graduation 2025-26", latest["4-year graduation rate"], 83.0)
    check("CPS 5-year graduation 2025-26", latest["5-year graduation rate"], 84.7)


def build_s3_18_hs_trends():
    measures = [("9th-grade On-Track", "% 9th Grade on Track"),
                ("4-year graduation rate", "High School 4-Year Graduation Rate - Total"),
                ("5-year graduation rate", "High School 5-Year Graduation Rate - Total")]
    rows = []
    for year in YEARS:
        row = {"School year": short_year(year)}
        for name, label in measures:
            for geo, tag in [(CPS, "CPS"), (IL, "Illinois")]:
                row[f"{name} ({tag})"] = r1(ilrc_val(year, geo, [label]))
        rows.append(row)
    write_csv(3, "s3_18_hs_trends.csv", year_frame(rows), SOURCE)
    note("On-Track: CPS 2018-19 is blank (ISBE reported counts only); Illinois blank in 2017-18 and 2018-19 "
         "(statewide row missing).")


def build_s3_19_grad_by_race():
    template = "High School 4-Year Graduation Rate - {s}"
    specs = [("All students", ["Total"])] + [(name, outcome) for name, _e, outcome, _c in RACES]
    write_csv(3, "s3_19_grad_by_race.csv", snapshot(template, specs, "Race/ethnicity"), SOURCE + ", 4-year rate")
    write_csv(3, "s3_19b_grad_by_race_trend.csv", trend(template, specs[1:]), SOURCE + ", 4-year rate")


def build_s3_20_grad_by_group():
    template = "High School 4-Year Graduation Rate - {s}"
    specs = [("All students", ["Total"])] + [(name, [suffix]) for name, suffix in GROUPS]
    write_csv(3, "s3_20_grad_by_group.csv", snapshot(template, specs, "Student group"), SOURCE + ", 4-year rate")
    write_csv(3, "s3_20b_grad_by_group_trend.csv", trend(template, specs[1:]), SOURCE + ", 4-year rate")


def build_s3_22_23_el_former_el_fot_grad():
    measures = [("9th-grade On-Track", "% 9th Grade on Track - {s}"),
                ("4-year graduation rate", "High School 4-Year Graduation Rate - {s}"),
                ("5-year graduation rate", "High School 5-Year Graduation Rate - {s}"),
                ("6-year graduation rate", "High School 6-Year Graduation Rate - {s}")]
    rows = []
    for name, template in measures:
        row = {"Measure": name}
        for geo, tag in [(CPS, "CPS"), (IL, "Illinois")]:
            for group, suffix in [("English Learners", "EL"), ("Former EL", "Former EL")]:
                row[f"{group} ({tag})"] = r1(rate(LATEST, geo, template, suffix))
        rows.append(row)
    write_csv(3, "s3_22_23_el_former_el_fot_grad.csv", pd.DataFrame(rows), SOURCE + ", 2025-26 only "
              "(Former EL is a new ISBE breakout)")
    note("EL 9th-grade On-Track and EL graduation (slides 22-23): ILRC does report them by EL / Former EL status, so "
         "these did not need To&Through. Only 2025-26 exists for Former EL.")


# ------------------------------------------------------------------ ACT
def act_labels(subject, suffix):
    return [f"ACT {subject} Proficiency Rate Grade 11 - {suffix}",
            f"HS Assessment {subject} Proficiency Rate - {suffix}"]


def act_value(year, geo, subject, suffixes):
    for suffix in suffixes:
        value = ilrc_val(year, geo, act_labels(subject, suffix))
        if value is not None:
            return value
    return None


def build_s3_34_act_avg_scores():
    rows = []
    for subject, name in ACT_SUBJECTS:
        row = {"Subject": name}
        for geo, tag in [(CPS, "CPS"), (IL, "Illinois")]:
            for year in ACT_YEARS:
                row[f"{tag} {short_year(year)}"] = ilrc_val(year, geo, [f"ACT {subject} Average Score - Grade 11"])
        rows.append(row)
    write_csv(3, "s3_34_act_avg_scores.csv", pd.DataFrame(rows), SOURCE + ", ACT sheet, grade 11 (1-36 scale)")


def build_act_proficiency(subject, file_name):
    specs = [("All students", ["Total"])] + [(name, outcome) for name, _e, outcome, _c in RACES] + \
            [(name, [suffix]) for name, suffix in GROUPS]
    rows = []
    for name, suffixes in specs:
        row = {"Student group": name}
        for geo, tag in [(CPS, "CPS"), (IL, "Illinois")]:
            for year in ACT_YEARS:
                row[f"{tag} {short_year(year)}"] = r1(act_value(year, geo, subject, suffixes))
        rows.append(row)
    write_csv(3, file_name, drop_blank_rows(pd.DataFrame(rows)),
              SOURCE + f", ACT sheet, grade 11 {subject} proficiency")


def build_s3_35_43_act_proficiency():
    build_act_proficiency("ELA", "s3_35_37_act_ela.csv")
    build_act_proficiency("Math", "s3_38_40_act_math.csv")
    build_act_proficiency("Science", "s3_41_43_act_science.csv")


def build_s3_44_act_map():
    """ELA and Math proficiency by community area, weighted by (grade 11 enrollment x participation)."""
    frames = []
    for year in ACT_YEARS:
        cols = [f"ACT {s} Proficiency Rate Grade 11 - Total" for s, _ in ACT_SUBJECTS[:2]] + \
               [f"ACT {s} Participation Rate Grade 11 - Total" for s, _ in ACT_SUBJECTS[:2]]
        act = cps_school_rows(SCHOOL_ACT, year, cols)
        suppressed = int((act[cols[0]].isna() & act[cols[2]].notna()).sum())
        note(f"ACT map {short_year(year)}: ISBE suppressed ELA proficiency (n<10) for {suppressed} CPS schools that "
             f"reported participation; those schools are left out, so some areas are blank.")
        enr = cps_school_rows(SCHOOL_GENERAL, year, ["# Student Enrollment -Grade 11"])
        df = act.merge(enr[["rcdts_clean", "# Student Enrollment -Grade 11"]], on="rcdts_clean", how="left")
        rows = []
        for area, grp in df.groupby("community_area"):
            row = {"community_area": area}
            for subject, _ in ACT_SUBJECTS[:2]:
                prof = grp[f"ACT {subject} Proficiency Rate Grade 11 - Total"]
                part = grp[f"ACT {subject} Participation Rate Grade 11 - Total"].fillna(100) / 100
                weight = grp["# Student Enrollment -Grade 11"].fillna(0) * part
                ok = prof.notna() & (weight > 0)
                row[f"{subject} proficiency {short_year(year)} (%)"] = (
                    r1((prof[ok] * weight[ok]).sum() / weight[ok].sum()) if ok.any() else None)
                row[f"{subject} schools {short_year(year)}"] = int(ok.sum())
            rows.append(row)
        frames.append(pd.DataFrame(rows).set_index("community_area"))
    wide = pd.concat(frames, axis=1).reindex(all_community_areas())
    wide.index.name = "community_area"
    wide = wide.reset_index()
    count_cols = [c for c in wide.columns if "schools" in c]
    write_csv(3, "s3_44_act_map.csv", wide, "ISBE school-level ACT sheet (grade 11 proficiency) + grade 11 enrollment, "
              "joined to community areas (reference/schools)", count_cols)
    note("ACT map: area proficiency = average of school grade 11 proficiency rates weighted by grade 11 enrollment x "
         "participation rate (ISBE does not publish tested counts). Treat areas with 1-2 schools as one school's result.")


def flag_sat():
    not_built("SAT slides (24-32)", "ACT replaced the SAT as Illinois's grade 11 test in 2024-25 and ILRC's SAT sheet "
              "stops at 2023-24, so there is no SAT for the 2026 report. Not built; keep ACT as the HS assessment story.")


def build():
    build_s3_03_ap_exams_pct_enrollment()
    build_s3_03b_ap_takers_pct_enrollment_cps_history()
    build_s3_04_07_ap_by_grade()
    build_s3_08_10_adv_coursework_by_race()
    build_s3_11_15_adv_coursework_map()
    build_s3_17_hs_snapshot()
    build_s3_18_hs_trends()
    build_s3_19_grad_by_race()
    build_s3_20_grad_by_group()
    build_s3_22_23_el_former_el_fot_grad()
    build_s3_34_act_avg_scores()
    build_s3_35_43_act_proficiency()
    build_s3_44_act_map()
    flag_sat()
