"""
Section 5 - School climate and student wellbeing: 5Essentials and YRBS (SoE 2026).

Outputs (state_of_cps/sy2026/outputs/section5_wellbeing/):
    s5_05_09_5es_student_measures.csv     student survey measures, elementary and high school, by survey year
    s5_10_12_5es_teacher_measures.csv     teacher survey measures, elementary and high school, by survey year
    s5_05_09_..._other_school_types.csv   same for middle and primary schools (not charted last year)
    s5_15_witnessed_violence_by_race.csv  YRBS: saw someone attacked in their neighborhood, by race
    s5_16_sad_hopeless_trend.csv          YRBS: felt sad or hopeless, Chicago / Illinois / US
    s5_17_sad_hopeless_by_race.csv        YRBS: felt sad or hopeless, Chicago by race
    s5_18_mental_health_not_good.csv      YRBS: mental health most of the time or always not good
    s5_19_20_suicide_plan.csv             YRBS: made a suicide plan, trend and by race
    _check_yrbs_2023_vs_2025.csv          2023 vs 2025 side by side, for a check against CDC's YRBS Explorer

5Essentials: scores are the CPS average across schools (cps_score), by survey year (2023-2026).
YRBS: weighted prevalence from yrbs/data/clean/yrbs_prevalence_long.csv. Estimates based on
fewer than 100 students (suppress = True) are left blank, never zero, and are listed in the notes.
"""
from __future__ import annotations

import pandas as pd

from .common import FIVE_E_CSV, YRBS_LONG_CSV, note, not_built, r1, write_csv

# ------------------------------------------------------------------ CONFIG
SCHOOL_TYPES = {"Elementary School (K/PK-8)": "Elementary", "High School (9-12)": "High school"}
OTHER_SCHOOL_TYPES = {"Middle School (6-8)": "Middle", "Primary School (K/PK-5)": "Primary"}
# chart name -> indicator name in the benchmark file
STUDENT_MEASURES = {"Safety": "Safety", "School Safety": "School Safety",
                    "Student-Teacher Trust": "Student-Teacher Trust",
                    "Peer Support": "Peer Support for Academic Work",
                    "Parent Supportiveness": "Parent Supportiveness",
                    "Emotional Health": "Emotional Health",
                    "Human & Social Resources": "Human & Social Resources in the Community",
                    "Rigorous Study Habits": "Rigorous Study Habits"}
# The brief says "classroom measures" without naming them; these three describe classroom conditions.
TEACHER_MEASURES = {"Classroom Disruptions": "Classroom Disruptions",
                    "Quality of Student Discussion": "Quality of Student Discussion",
                    "Student Responsibility": "Student Responsibility",
                    "Collective Responsibility": "Collective Responsibility",
                    "Parent Influence on Decision Making": "Parent Influence on Decision Making in Schools"}
JUMP_FLAG = 10          # flag 5Essentials measures that move more than this many points in one survey year

YRBS_RACES = [("Hispanic/Latine", "Hispanic/Latino"), ("Black", "Black or African American"),
              ("White", "White"), ("All other races", "All other races")]   # CDC's four race groups for Chicago
YRBS_GEOGRAPHIES = [("Chicago", "Chicago"), ("Illinois", "Illinois"), ("United States", "United States")]
YRBS = {"witnessed": "qn17", "sad": "qn26", "plan": "qn28", "mental": "qn81"}
YRBS_TREND_FROM = 2017
YRBS_RACE_FROM = 2019


# ------------------------------------------------------------------ 5Essentials
def five_e_frame() -> pd.DataFrame:
    df = pd.read_csv(FIVE_E_CSV)
    # the benchmark file has duplicate rows; keep the one with the most schools
    df = df.sort_values("n_schools", ascending=False)
    return df.drop_duplicates(["survey_year", "school_type", "level", "indicator", "respondent"])


def five_e_table(df, respondent, measures, school_types) -> pd.DataFrame:
    sub = df[(df["level"] == "measure") & (df["respondent"] == respondent)]
    out = None
    for school_type, short in school_types.items():
        for chart_name, indicator in measures.items():
            one = sub[(sub["school_type"] == school_type) & (sub["indicator"] == indicator)]
            series = one.set_index("survey_year")["cps_score"].rename(f"{short} - {chart_name}")
            out = series.to_frame() if out is None else out.join(series, how="outer")
    out = out.sort_index().reset_index().rename(columns={"survey_year": "Survey year"})
    return out.dropna(axis=1, how="all")


def flag_large_jumps(table: pd.DataFrame, label: str) -> None:
    """Note any measure that moves more than JUMP_FLAG points between consecutive survey years."""
    flagged = []
    table = table.copy()
    values = table.set_index("Survey year")
    for col in values.columns:
        diffs = values[col].dropna().diff().dropna()
        for year, change in diffs.items():
            if abs(change) > JUMP_FLAG:
                flagged.append(f"{col} {year - 1}->{year}: {change:+.0f}")
    if flagged:
        note(f"5Essentials {label}: large one-year moves (more than {JUMP_FLAG} points): " + "; ".join(flagged))
    else:
        note(f"5Essentials {label}: no measure moves more than {JUMP_FLAG} points between survey years.")


def build_s5_05_09_5es_student_measures():
    df = five_e_frame()
    table = five_e_table(df, "Student", STUDENT_MEASURES, SCHOOL_TYPES)
    scores = lambda t: [c for c in t.columns if c != "Survey year"]
    write_csv(5, "s5_05_09_5es_student_measures.csv", table, "5Essentials CPS benchmark file (five_essentials/), "
              "student survey measures, CPS average across schools", scores(table))
    flag_large_jumps(table, "student measures (elementary, high school)")
    other = five_e_table(df, "Student", STUDENT_MEASURES, OTHER_SCHOOL_TYPES)
    write_csv(5, "s5_05_09_5es_student_measures_other_school_types.csv", other, "5Essentials CPS benchmark file",
              scores(other))
    flag_large_jumps(other, "student measures (middle, primary)")
    note("5Essentials comparability: the data files do not say whether the 2025 survey moved to new benchmarks, so that "
         "claim is unverified here. five_essentials/README.md flags that 2025 is missing six student measures "
         "(including Peer Support for Academic Work, left blank in 2025) and that high school Academic Engagement jumps "
         "from 91-99 (2022-24) to about 70 in 2026, a possible scoring change. Large one-year moves are listed above; "
         "treat any 2024-to-2025 break as a possible methodology change before charting a trend line through it.")


def build_s5_10_12_5es_teacher_measures():
    df = five_e_frame()
    table = five_e_table(df, "Teacher", TEACHER_MEASURES, SCHOOL_TYPES)
    write_csv(5, "s5_10_12_5es_teacher_measures.csv", table, "5Essentials CPS benchmark file (five_essentials/), "
              "teacher survey measures, CPS average across schools", [c for c in table.columns if c != "Survey year"])
    flag_large_jumps(table, "teacher measures")
    note("5Essentials teacher measures: 'classroom measures' were not named in the brief; I used "
         f"{list(TEACHER_MEASURES)[:3]}. Edit TEACHER_MEASURES in section5_wellbeing.py to change.")


# ------------------------------------------------------------------ YRBS
_YRBS = None


def yrbs_frame() -> pd.DataFrame:
    global _YRBS
    if _YRBS is None:
        _YRBS = pd.read_csv(YRBS_LONG_CSV)
        _YRBS["suppressed"] = _YRBS["suppress"].astype(str).str.lower().eq("true") | (_YRBS["n"] < 100)
    return _YRBS


def yrbs_series(code, geography, group_type, group, year_from) -> pd.Series:
    """% by year for one indicator/geography/group. Suppressed estimates become NaN and are noted."""
    df = yrbs_frame()
    sub = df[(df["indicator"] == code) & (df["geography"] == geography) & (df["group_type"] == group_type)
             & (df["group"] == group) & (df["year"] >= year_from)]
    for _, row in sub[sub["suppressed"]].iterrows():
        SUPPRESSED.append(f"{code} {geography} {group} {int(row['year'])} (n={int(row['n'])})")
    sub = sub[~sub["suppressed"]]
    return sub.set_index("year")["pct"].round(1)


SUPPRESSED: list[str] = []


def total_group(code, geography):
    """Name of the 'Total' group row for this indicator (usually 'Total')."""
    df = yrbs_frame()
    groups = df[(df["indicator"] == code) & (df["geography"] == geography) & (df["group_type"] == "Total")]["group"]
    return groups.iloc[0] if len(groups) else "Total"


def total_trio(code, year_from) -> pd.DataFrame:
    cols = {name: yrbs_series(code, geo, "Total", total_group(code, geo), year_from) for name, geo in YRBS_GEOGRAPHIES}
    return pd.DataFrame(cols).sort_index()


def race_table(code, year_from, with_total=True) -> pd.DataFrame:
    cols = {name: yrbs_series(code, "Chicago", "Race/ethnicity", group, year_from) for name, group in YRBS_RACES}
    if with_total:
        cols["All students (Chicago)"] = yrbs_series(code, "Chicago", "Total", total_group(code, "Chicago"), year_from)
    return pd.DataFrame(cols).sort_index()


def with_year(df: pd.DataFrame) -> pd.DataFrame:
    out = df.copy()
    out.index.name = "Survey year"
    return out.reset_index()


SOURCE_YRBS = "CDC YRBSS via yrbs/data/clean/yrbs_prevalence_long.csv (weighted %, n<100 blank)"


def build_s5_15_witnessed_violence_by_race():
    table = race_table(YRBS["witnessed"], 1991)
    write_csv(5, "s5_15_witnessed_violence_by_race.csv", with_year(table.dropna(how="all")), SOURCE_YRBS)


def build_s5_16_sad_hopeless_trend():
    write_csv(5, "s5_16_sad_hopeless_trend.csv", with_year(total_trio(YRBS["sad"], YRBS_TREND_FROM).dropna(how="all")),
              SOURCE_YRBS)


def build_s5_17_sad_hopeless_by_race():
    write_csv(5, "s5_17_sad_hopeless_by_race.csv", with_year(race_table(YRBS["sad"], YRBS_RACE_FROM).dropna(how="all")),
              SOURCE_YRBS)


def build_s5_18_mental_health_not_good():
    trio = total_trio(YRBS["mental"], 1991).dropna(how="all")
    race = race_table(YRBS["mental"], 1991, with_total=False).add_prefix("Chicago - ")
    table = trio.join(race, how="outer").dropna(how="all")
    write_csv(5, "s5_18_mental_health_not_good.csv", with_year(table), SOURCE_YRBS)
    note(f"YRBS 'mental health most of the time or always not good' (qn81) is only asked from "
         f"{int(table.index.min())}; the trend has {len(table)} survey years.")


def build_s5_19_20_suicide_plan():
    trend = total_trio(YRBS["plan"], YRBS_TREND_FROM).add_prefix("Trend - ")
    race = race_table(YRBS["plan"], YRBS_RACE_FROM).add_prefix("By race - ")
    table = trend.join(race, how="outer").dropna(how="all")
    write_csv(5, "s5_19_20_suicide_plan.csv", with_year(table), SOURCE_YRBS)


def check_2023_vs_2025():
    """Chicago 2025 has the smallest sample (892 students) and drops sharply from 2023: print both years."""
    df = yrbs_frame()
    rows = []
    for key, code in YRBS.items():
        for name, geo in YRBS_GEOGRAPHIES:
            sub = df[(df["indicator"] == code) & (df["geography"] == geo) & (df["group_type"] == "Total")]
            by_year = sub.set_index("year")
            row = {"indicator": code, "label": sub["indicator_label"].iloc[0][:70] if len(sub) else "",
                   "geography": name}
            for year in (2023, 2025):
                row[f"{year} %"] = round(by_year.loc[year, "pct"], 1) if year in by_year.index else None
                row[f"{year} n"] = int(by_year.loc[year, "n"]) if year in by_year.index else None
            row["change (pts)"] = (round(row["2025 %"] - row["2023 %"], 1)
                                   if row["2025 %"] is not None and row["2023 %"] is not None else None)
            rows.append(row)
    out = pd.DataFrame(rows)
    write_csv(5, "_check_yrbs_2023_vs_2025.csv", out, "yrbs_prevalence_long.csv (check file, not a chart)")
    note("YRBS 2023 vs 2025 side by side (verify in CDC's YRBS Explorer before charting):\n"
         + out.to_string(index=False))


def report_suppressed():
    if SUPPRESSED:
        note("YRBS estimates left blank (fewer than 100 students): " + "; ".join(sorted(set(SUPPRESSED))))
    note("YRBS race groups: CDC reports four groups for Chicago (Hispanic/Latino, Black, White, All other races), so the "
         "standard eight-group race order cannot be applied to the YRBS charts.")


def build():
    build_s5_05_09_5es_student_measures()
    build_s5_10_12_5es_teacher_measures()
    build_s5_15_witnessed_violence_by_race()
    build_s5_16_sad_hopeless_trend()
    build_s5_17_sad_hopeless_by_race()
    build_s5_18_mental_health_not_good()
    build_s5_19_20_suicide_plan()
    check_2023_vs_2025()
    report_suppressed()
