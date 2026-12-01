"""
Section 4 - Chronic absenteeism (SoE 2026).

All values come from the ILRC `General` sheet ("Chronic Absenteeism - <group>"), CPS district 299
and the statewide row. ILRC reports absenteeism by grade only from 2023-24.

Outputs (state_of_cps/sy2026/outputs/section4_chronic_absenteeism/):
    s4_03_ca_cps_vs_state.csv            chronic absenteeism, CPS vs Illinois, year on year
    s4_05_07_ca_by_race.csv              by race, CPS vs Illinois, 2024-25 and 2025-26
    s4_08_ca_by_group.csv                by Low Income / IEP / EL / Former EL
    s4_09_11_ca_trend_by_race_group.csv  CPS trend by race and student group
    s4_12_15_ca_by_grade.csv             by grade K-12, 2023-24 onward
"""
from __future__ import annotations

import pandas as pd

from .common import (CPS, GROUPS, IL, LATEST, PRIOR, RACES, YEARS, check, drop_empty_columns, ilrc_val,
                     not_built, note, r1, rate, short_year, snapshot, write_csv, year_frame)

SOURCE = "ISBE Illinois Report Card, General sheet (district 299 + statewide)"
TEMPLATE = "Chronic Absenteeism - {s}"
TOTAL_LABELS = ["Chronic Absenteeism", "Chronic Absenteeism - Total"]
GRADES = ["K"] + [str(g) for g in range(1, 13)]
GRADE_YEARS = ["2023-2024", "2024-2025", "2025-2026"]      # first year ISBE reports absenteeism by grade


def total(year, geo):
    return ilrc_val(year, geo, TOTAL_LABELS)


def build_s4_03_ca_cps_vs_state():
    rows = [{"School year": short_year(y), "CPS": r1(total(y, CPS)), "Illinois": r1(total(y, IL))} for y in YEARS]
    df = year_frame(rows)
    write_csv(4, "s4_03_ca_cps_vs_state.csv", df, SOURCE)
    latest = df[df["School year"] == short_year(LATEST)].iloc[0]
    check("CPS chronic absenteeism 2025-26 (website, about 38%)", latest["CPS"], 38.0, 1.0)
    note(f"Chronic absenteeism 2025-26: ILRC file says CPS {latest['CPS']}% and Illinois {latest['Illinois']}%. "
         "Last year's slide said 40%. 2019-20 was a school year cut short by COVID. "
         "Illinois is blank where ISBE's statewide row is missing (2017-18, 2018-19).")


def race_specs():
    return [("All students", ["Total"])] + [(name, outcome) for name, _e, outcome, _c in RACES]


def build_s4_05_07_ca_by_race():
    df = snapshot(TEMPLATE, race_specs(), "Race/ethnicity")
    write_csv(4, "s4_05_07_ca_by_race.csv", df, SOURCE)


def build_s4_08_ca_by_group():
    specs = [("All students", ["Total"])] + [(name, [suffix]) for name, suffix in GROUPS]
    # 'Total' is not a column name for chronic absenteeism; the all-students value is the bare label
    rows = []
    for name, suffixes in specs:
        row = {"Student group": name}
        for geo, tag in [(CPS, "CPS"), (IL, "Illinois")]:
            for year in [PRIOR, LATEST]:
                value = total(year, geo) if name == "All students" else rate(year, geo, TEMPLATE, suffixes[0])
                row[f"{tag} {short_year(year)}"] = r1(value)
        rows.append(row)
    write_csv(4, "s4_08_ca_by_group.csv", pd.DataFrame(rows), SOURCE + " (Former EL: 2025-26 only)")


def build_s4_09_11_ca_trend_by_race_group():
    rows = []
    for year in YEARS:
        row = {"School year": short_year(year), "All students (CPS)": r1(total(year, CPS)),
               "All students (Illinois)": r1(total(year, IL))}
        for name, _e, outcome, _c in RACES:
            row[f"{name} (CPS)"] = r1(next((rate(year, CPS, TEMPLATE, s) for s in outcome
                                            if rate(year, CPS, TEMPLATE, s) is not None), None))
        for name, suffix in GROUPS:
            row[f"{name} (CPS)"] = r1(rate(year, CPS, TEMPLATE, suffix))
        rows.append(row)
    df = drop_empty_columns(year_frame(rows), "s4_09_11_ca_trend_by_race_group")
    write_csv(4, "s4_09_11_ca_trend_by_race_group.csv", df, SOURCE)


def build_s4_12_15_ca_by_grade():
    rows = []
    for g in GRADES:
        row = {"Grade": "Kindergarten" if g == "K" else f"Grade {g}"}
        for geo, tag in [(CPS, "CPS"), (IL, "Illinois")]:
            for year in GRADE_YEARS:
                row[f"{tag} {short_year(year)}"] = r1(ilrc_val(year, geo, [f"Chronic Absenteeism - Grade {g}"]))
        rows.append(row)
    df = pd.DataFrame(rows)
    write_csv(4, "s4_12_15_ca_by_grade.csv", df, SOURCE + " (by grade from 2023-24)")
    not_built("Chronic absenteeism by grade before 2023-24",
              "ILRC only reports absenteeism by grade from 2023-24 and no other repo dataset has it "
              "(enrollment/ is enrollment counts only). Needs CPS's school-level attendance/absenteeism by grade "
              "(CPS Data Portal) or ISBE's older by-grade files.", "CPS / ISBE")


def build():
    build_s4_03_ca_cps_vs_state()
    build_s4_05_07_ca_by_race()
    build_s4_08_ca_by_group()
    build_s4_09_11_ca_trend_by_race_group()
    build_s4_12_15_ca_by_grade()
