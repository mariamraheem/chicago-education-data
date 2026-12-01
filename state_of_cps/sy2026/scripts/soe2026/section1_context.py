"""
Section 1 - Context: who CPS serves (SoE 2026).

One function per output file. All values come from the ILRC `General` sheet
(CPS = district 299, Illinois = statewide row).

Outputs (state_of_cps/sy2026/outputs/section1_context/):
    s1_04_enrollment_share.csv      CPS vs rest of Illinois, total enrollment
    s1_05_06_race.csv               % enrollment by race, CPS vs Illinois
    s1_07_low_income_share.csv      CPS vs rest of Illinois, low-income students
    s1_08_low_income_pct.csv        low-income % of enrollment
    s1_09_iep_share.csv             students with IEPs
    s1_10_former_el_share.csv       Former EL % of enrollment, 2025-26 only (new subgroup)
    s1_11_el_share.csv              English learners
    s1_12_el_trend.csv              EL % of enrollment, CPS vs Illinois
    s1_13_enrollment_by_group.csv   2025-26 counts: Total, IEP, Low-income, EL, Former EL, by geography
    s1_14_icon_values.csv           same counts, transposed, with the icon value and icon counts
"""
from __future__ import annotations

import pandas as pd

from .common import (CPS, IL, LATEST, PRIOR, RACES, YEARS, check,
                     enrollment_count_labels, enrollment_pct_labels, il_val, ilrc_val, note,
                     r1, share_pct, short_year, write_csv, year_frame)

SOURCE = "ISBE Illinois Report Card, General sheet (district 299 + statewide)"
INT_COLS = ["CPS", "Rest of Illinois"]

# Groups in the 2025-26 count tables: (display name, ILRC group name; None = all students)
ENROLLMENT_GROUPS = [("Total", None), ("IEP", "IEP"), ("Low-income", "Low Income"),
                     ("EL", "EL"), ("Former EL", "Former EL")]
# Students per icon for each group. Chosen so the larger geography stays under 10 icons.
ICON_VALUES = {"Total": 200000, "IEP": 30000, "Low-income": 100000, "EL": 30000, "Former EL": 10000}


def total_enrollment(year, geo):
    labels = ["# Student Enrollment", "Student Enrollment - Total"]
    return il_val(year, labels, "count") if geo == IL else ilrc_val(year, CPS, labels)


def group_count(year, geo, group):
    """# students in a group; if ISBE has no count column, % x total enrollment."""
    labels = enrollment_count_labels(group)
    value = il_val(year, labels, "count") if geo == IL else ilrc_val(year, CPS, labels)
    if value is not None:
        return value
    pct_labels = enrollment_pct_labels(group)
    pct = il_val(year, pct_labels) if geo == IL else ilrc_val(year, CPS, pct_labels)
    total = total_enrollment(year, geo)
    return round(pct / 100 * total) if pct is not None and total else None


def group_pct(year, geo, group):
    labels = enrollment_pct_labels(group)
    return il_val(year, labels) if geo == IL else ilrc_val(year, CPS, labels)


def build_s1_04_enrollment_share():
    rows = []
    for year in YEARS:
        cps, il = total_enrollment(year, CPS), total_enrollment(year, IL)
        rows.append({"School year": short_year(year), "CPS": cps,
                     "Rest of Illinois": il - cps if cps and il else None,
                     "CPS share of Illinois (%)": share_pct(cps, il)})
    df = year_frame(rows)
    write_csv(1, "s1_04_enrollment_share.csv", df, SOURCE, INT_COLS)
    latest = df[df["School year"] == short_year(LATEST)].iloc[0]
    check("CPS total enrollment 2025-26", latest["CPS"], 313936, 0)
    check("Illinois total enrollment 2025-26", latest["CPS"] + latest["Rest of Illinois"], 1819118, 0)
    prior = df[df["School year"] == short_year(PRIOR)].iloc[0]
    check("CPS total enrollment 2024-25", prior["CPS"], 323047, 0)
    check("Illinois total enrollment 2024-25", prior["CPS"] + prior["Rest of Illinois"], 1848560, 0)


def build_s1_05_06_race():
    rows = []
    for name, enroll_labels, _, _ in RACES:
        row = {"Race/ethnicity": name}
        for geo, tag in [(CPS, "CPS"), (IL, "Illinois")]:
            for year in [PRIOR, LATEST]:
                labels = [pl for g in enroll_labels for pl in enrollment_pct_labels(g)]
                value = il_val(year, labels) if geo == IL else ilrc_val(year, CPS, labels)
                row[f"{tag} {short_year(year)} (%)"] = r1(value)
        rows.append(row)
    df = pd.DataFrame(rows)
    write_csv(1, "s1_05_06_race.csv", df, SOURCE)


def _share_table(group, name_cps, name_il):
    """Counts CPS vs rest of Illinois, plus % of enrollment for both."""
    rows = []
    for year in YEARS:
        cps, il = group_count(year, CPS, group), group_count(year, IL, group)
        rows.append({"School year": short_year(year),
                     f"{name_cps}": cps,
                     f"Rest of Illinois": il - cps if cps and il else None,
                     f"CPS share of Illinois {name_il} (%)": share_pct(cps, il),
                     f"CPS {name_il} as % of CPS enrollment": r1(group_pct(year, CPS, group)),
                     f"Illinois {name_il} as % of Illinois enrollment": r1(group_pct(year, IL, group))})
    return year_frame(rows)


def build_s1_07_low_income_share():
    df = _share_table("Low Income", "CPS", "low-income students")
    write_csv(1, "s1_07_low_income_share.csv", df, SOURCE, INT_COLS)
    latest = df[df["School year"] == short_year(LATEST)].iloc[0]
    check("CPS low-income students 2025-26", latest["CPS"], 218496, 0)
    check("Illinois low-income students 2025-26", latest["CPS"] + latest["Rest of Illinois"], 864402, 0)
    prior = df[df["School year"] == short_year(PRIOR)].iloc[0]
    check("CPS low-income students 2024-25", prior["CPS"], 238309, 0)


def build_s1_08_low_income_pct():
    rows = []
    for year in YEARS:
        cps_n, il_n = group_count(year, CPS, "Low Income"), group_count(year, IL, "Low Income")
        cps_t, il_t = total_enrollment(year, CPS), total_enrollment(year, IL)
        rest = (il_n - cps_n) / (il_t - cps_t) * 100 if all([cps_n, il_n, cps_t, il_t]) else None
        rows.append({"School year": short_year(year), "CPS": r1(group_pct(year, CPS, "Low Income")),
                     "Illinois": r1(group_pct(year, IL, "Low Income")),
                     "Rest of Illinois": r1(rest)})
    df = year_frame(rows)
    write_csv(1, "s1_08_low_income_pct.csv", df, SOURCE)
    latest = df[df["School year"] == short_year(LATEST)].iloc[0]
    check("CPS low-income % 2025-26", latest["CPS"], 69.6)
    check("Illinois low-income % 2025-26", latest["Illinois"], 47.5)


def build_s1_09_iep_share():
    df = _share_table("IEP", "CPS", "IEP students")
    write_csv(1, "s1_09_iep_share.csv", df, SOURCE, INT_COLS)
    latest = df[df["School year"] == short_year(LATEST)].iloc[0]
    check("CPS IEP students 2025-26", latest["CPS"], 52532, 0)
    check("Illinois IEP students 2025-26", latest["CPS"] + latest["Rest of Illinois"], 304563, 0)
    check("CPS IEP % 2025-26", latest["CPS IEP students as % of CPS enrollment"], 16.7)


def build_s1_11_el_share():
    df = _share_table("EL", "CPS", "English learners")
    write_csv(1, "s1_11_el_share.csv", df, SOURCE, INT_COLS)
    latest = df[df["School year"] == short_year(LATEST)].iloc[0]
    prior = df[df["School year"] == short_year(PRIOR)].iloc[0]
    check("CPS EL students 2025-26", latest["CPS"], 87873, 0)
    check("Illinois EL students 2025-26", latest["CPS"] + latest["Rest of Illinois"], 318654, 0)
    check("CPS EL students 2024-25", prior["CPS"], 91285, 0)
    check("CPS EL % 2025-26", latest["CPS English learners as % of CPS enrollment"], 28.0)


def build_s1_12_el_trend():
    rows = [{"School year": short_year(y), "CPS": r1(group_pct(y, CPS, "EL")),
             "Illinois": r1(group_pct(y, IL, "EL"))} for y in YEARS]
    df = year_frame(rows)
    write_csv(1, "s1_12_el_trend.csv", df, SOURCE + " (Illinois blank for 2017-18 and 2018-19: ISBE statewide row missing)")
    expected_il = dict(zip(YEARS[2:], [12.5, 12.9, 13.7, 14.6, 16.4, 17.5, 17.5]))
    for year, value in expected_il.items():
        got = df.loc[df["School year"] == short_year(year), "Illinois"]
        check(f"Illinois EL % {short_year(year)}", got.iloc[0] if len(got) else None, value, 0.1)
    expected_cps = dict(zip(YEARS[3:], [20.4, 21.6, 22.9, 26.0, 28.3, 28.0]))
    for year, value in expected_cps.items():
        got = df.loc[df["School year"] == short_year(year), "CPS"]
        check(f"CPS EL % {short_year(year)}", got.iloc[0] if len(got) else None, value, 0.1)


def build_s1_10_former_el_share():
    """Former EL as % of enrollment, 2025-26 only (new ISBE subgroup this year, so no trend)."""
    year = short_year(LATEST)
    df = pd.DataFrame([{"School year": year,
                        "CPS": r1(group_pct(LATEST, CPS, "Former EL")),
                        "Illinois": r1(group_pct(LATEST, IL, "Former EL"))}])
    write_csv(1, "s1_10_former_el_share.csv", df, SOURCE + " (Former EL is new this year, 2025-26 only)")
    check("CPS Former EL % 2025-26", df["CPS"].iloc[0], 6.8)
    check("Illinois Former EL % 2025-26", df["Illinois"].iloc[0], 6.2)


def group_counts_latest():
    """{group: (CPS, Remainder of Illinois, Illinois total)} for the latest year."""
    counts = {}
    for name, group in ENROLLMENT_GROUPS:
        get = total_enrollment if group is None else (lambda y, g, grp=group: group_count(y, g, grp))
        cps, il = get(LATEST, CPS), get(LATEST, IL)
        counts[name] = (cps, il - cps, il)
    return counts


def build_s1_13_enrollment_by_group():
    """One row per geography, one column per group (latest year only, no commas)."""
    counts = group_counts_latest()
    rows = []
    for i, geography in enumerate(["CPS", "Remainder of Illinois"]):
        row = {"Year": short_year(LATEST), "Geography": geography}
        for name, values in counts.items():
            row[f"Enrollment of {name} Students"] = values[i]
        rows.append(row)
    df = pd.DataFrame(rows)
    write_csv(1, "s1_13_enrollment_by_group.csv", df, SOURCE + " (Remainder of Illinois = statewide minus CPS)",
              [c for c in df.columns if c.startswith("Enrollment")])
    cps, remainder, total = counts["Total"]
    check("CPS total enrollment 2025-26", cps, 313936, 0)
    check("Illinois total enrollment 2025-26", total, 1819118, 0)
    check("Remainder of Illinois EL 2025-26", counts["EL"][1], 230781, 0)


def build_s1_14_icon_values():
    """Same counts, transposed, plus how many icons each geography gets at the chosen icon value."""
    rows = []
    for name, (cps, remainder, total) in group_counts_latest().items():
        value = ICON_VALUES[name]
        rows.append({"Students": name, "CPS": cps, "Remainder of Illinois": remainder, "Illinois total": total,
                     "Icon value (students per icon)": value,
                     "CPS icons": round(cps / value, 1), "Remainder of Illinois icons": round(remainder / value, 1)})
    df = pd.DataFrame(rows)
    write_csv(1, "s1_14_icon_values.csv", df, SOURCE + " (icon values set in ICON_VALUES)",
              ["CPS", "Remainder of Illinois", "Illinois total", "Icon value (students per icon)"])
    too_many = df[df["Remainder of Illinois icons"] >= 10]
    if len(too_many):
        note("Icon values: " + ", ".join(too_many["Students"]) + " have 10 or more icons for the remainder of Illinois. Raise ICON_VALUES.")


def report_former_el():
    """Former EL is a new ISBE subgroup this year (2025-26), so there is no trend to chart."""
    note("Former EL is new in the ISBE data this year (its own subgroup from 2025-26, enrollment counts from 2024-25). "
         "Every Former EL chart shows 2025-26 only; do not describe 2024-25 to 2025-26 as a change.")


def build():
    build_s1_04_enrollment_share()
    build_s1_05_06_race()
    build_s1_07_low_income_share()
    build_s1_08_low_income_pct()
    build_s1_09_iep_share()
    build_s1_10_former_el_share()
    build_s1_11_el_share()
    build_s1_12_el_trend()
    build_s1_13_enrollment_by_group()
    build_s1_14_icon_values()
    report_former_el()
