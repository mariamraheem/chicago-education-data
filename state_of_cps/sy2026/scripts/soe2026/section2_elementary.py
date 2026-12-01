"""
Section 2 - Elementary outcomes: NAEP and IAR (SoE 2026).

Outputs (state_of_cps/sy2026/outputs/section2_elementary/):
    s2_04_09_naep_avg_scores.csv         NAEP average scale scores, Chicago vs large cities, Illinois, nation
    s2_10_15_naep_pct_proficient.csv     NAEP % at or above Proficient, same layout
    s2_28_31_iar_trend.csv               ELA and Math proficiency by race, low income, IEP, year on year
    s2_32_33_el_vs_former_el.csv         EL vs Former EL proficiency by grade, 2025-26
    s2_34_former_el_prof.csv             Former EL proficiency by grade, CPS vs Illinois
    s2_32_33b_el_former_el_prof_long.csv Grade | Subject | Geography | All Students | EL | Former EL, CPS and Illinois
    s2_35_37_iar_by_race.csv             ELA, Math, Science by race, CPS vs Illinois
    s2_38_39_iar_ela_by_group.csv        ELA and Math by Low Income / IEP / EL / Former EL

Both NAEP files have one block of columns per subject-grade panel; Flourish picks the
columns for each chart. IAR files do the same with an "ELA - " / "Math - " prefix.
"""
from __future__ import annotations

import json

import pandas as pd

from .common import (CPS, GROUPS, IL, LATEST, NAEP_LONG_CSV, NAEP_RAW_DIR, NAEP_WORKBOOK, PRIOR,
                     PROFICIENCY_SOURCE, RACES, YEARS, check, drop_empty_columns, ilrc_val, note,
                     not_built, r1, short_year, write_csv)

# ------------------------------------------------------------------ CONFIG
NAEP_PANELS = [("Mathematics", 4, "Math Gr 4"), ("Mathematics", 8, "Math Gr 8"),
               ("Reading", 4, "Reading Gr 4"), ("Reading", 8, "Reading Gr 8")]
NAEP_JURISDICTIONS = {"Chicago": "Chicago", "Large city": "Large cities",
                      "Illinois": "Illinois", "National public": "Nation"}
NAEP_FIRST_YEAR = 2003            # Chicago joined the district assessment in 2003
NAEP_LAST_RELEASED = 2024         # 2026 NAEP was administered early 2026; results not released yet
# % at or above Proficient is not in the repo's naep/ pipeline (scale scores only).
# It comes from the NAEP Data Service API, stattype ALC:AP, cached in naep/data/raw/.
# Source: https://www.nationsreportcard.gov/api_documentation.aspx
NAEP_API_URL = "https://www.nationsreportcard.gov/DataService/GetAdhocData.aspx"
NAEP_API_CODES = {"XC": "Chicago", "NL": "Large cities", "IL": "Illinois", "NP": "Nation"}
NAEP_SUBSCALE = {"mathematics": "MRPCM", "reading": "RRPCM"}
IAR_YEARS = [y for y in YEARS if y not in ("2017-2018", "2019-2020")]   # PARCC in 2017-18, no 2019-20 test
SUBJECTS = [("ELA", "ELA"), ("Math", "Math")]          # (ILRC name, chart name)
SOURCE_IAR = "ISBE Illinois Report Card, ELAMathScience sheet (CPS district + statewide)"
SOURCE_NAEP = "NAEP Data Service (naep/data/clean or hand-built NAEP_Compiled.xlsx)"


# ------------------------------------------------------------------ NAEP
def load_naep_avg_scores() -> pd.DataFrame:
    """All-student average scale scores: Year, Jurisdiction, Subject, Grade, Score."""
    if NAEP_LONG_CSV.exists():
        df = pd.read_csv(NAEP_LONG_CSV)
        df = df[df["group_type"] == "All students"]
        df = df.rename(columns={"year": "Year", "jurisdiction": "Jurisdiction", "subject": "Subject",
                                "grade": "Grade", "average_scale_score": "Score"})
        return df[["Year", "Jurisdiction", "Subject", "Grade", "Score"]]
    import openpyxl
    note(f"NAEP: {NAEP_LONG_CSV.name} not found, used hand-built workbook {NAEP_WORKBOOK.name}. "
         "Run naep/scripts/01_scrape.py and 02_compile.py to switch to the repo pipeline.")
    wb = openpyxl.load_workbook(NAEP_WORKBOOK, read_only=True, data_only=True)
    rows = [r for r in wb["All Data"].iter_rows(min_row=2, values_only=True) if r[0]]
    wb.close()
    df = pd.DataFrame(rows, columns=["Year", "Jurisdiction", "Subject", "Grade", "Category",
                                     "Category Value", "Score", "SD"])
    return df[df["Category"] == "All students"][["Year", "Jurisdiction", "Subject", "Grade", "Score"]]


def fetch_pct_proficient(subject: str, grade: int) -> list[dict]:
    """Cached API rows for one subject/grade; calls the API only if the cache file is missing."""
    path = NAEP_RAW_DIR / f"naep_pct_proficient_{subject.lower()}_g{grade}.json"
    if path.exists():
        return json.loads(path.read_text())["result"]
    import requests
    rows = []
    years = sorted({int(y) for y in range(NAEP_FIRST_YEAR, NAEP_LAST_RELEASED + 1)})
    for year in years:
        params = {"type": "data", "subject": subject.lower(), "grade": grade,
                  "subscale": NAEP_SUBSCALE[subject.lower()], "variable": "TOTAL",
                  "jurisdiction": ",".join(NAEP_API_CODES), "stattype": "ALC:AP", "Year": year}
        try:
            body = json.loads(requests.get(NAEP_API_URL, params=params, timeout=120).text, strict=False)
        except Exception:
            continue                     # no data for that year (NAEP is every two years)
        rows += body.get("result", [])
    if rows:
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(json.dumps({"status": 200, "result": rows}))
    return rows


def naep_wide(frames: dict) -> pd.DataFrame:
    """{panel name: long df (Year, Jurisdiction, Score)} -> one wide table, Year first."""
    out = None
    for panel, df in frames.items():
        wide = df.pivot_table(index="Year", columns="Jurisdiction", values="Score")
        wide = wide[[j for j in NAEP_JURISDICTIONS.values() if j in wide.columns]]
        wide.columns = [f"{panel} - {c}" for c in wide.columns]
        out = wide if out is None else out.join(wide, how="outer")
    return out[out.index >= NAEP_FIRST_YEAR].dropna(how="all").reset_index()


def build_s2_04_09_naep_avg_scores():
    df = load_naep_avg_scores()
    df = df.assign(Jurisdiction=df["Jurisdiction"].map(NAEP_JURISDICTIONS)).dropna(subset=["Jurisdiction"])
    frames = {panel: df[(df["Subject"] == subject) & (df["Grade"] == grade)]
              for subject, grade, panel in NAEP_PANELS}
    wide = naep_wide(frames)
    write_csv(2, "s2_04_09_naep_avg_scores.csv", wide, SOURCE_NAEP,
              int_cols=[c for c in wide.columns if c != "Year"])
    last = wide[wide["Year"] == NAEP_LAST_RELEASED].iloc[0]
    check("NAEP Chicago grade 4 math 2024 (brief fig 1)", last["Math Gr 4 - Chicago"], 223, 0.6)
    check("NAEP Chicago grade 8 reading 2024 (brief fig 1)", last["Reading Gr 8 - Chicago"], 255, 0.6)
    not_built("NAEP 2026 results", "NAEP was administered in early 2026 and the results are not published yet "
              "(searches found no release; one source says early 2027). Files keep 2024 as the latest year. "
              "Add 2026 by rerunning once the API returns it.", "https://nces.ed.gov/nationsreportcard/")


def build_s2_10_15_naep_pct_proficient():
    frames = {}
    for subject, grade, panel in NAEP_PANELS:
        rows = fetch_pct_proficient(subject, grade)
        df = pd.DataFrame([{"Year": r["year"], "Jurisdiction": NAEP_API_CODES.get(r["jurisdiction"]),
                            "Score": r["value"] if r.get("isStatDisplayable", 1) else None}
                           for r in rows]).dropna(subset=["Jurisdiction"])
        frames[panel] = df
    if not any(len(d) for d in frames.values()):
        not_built("s2_10_15_naep_pct_proficient.csv", "NAEP API unreachable and no cached files in naep/data/raw/",
                  NAEP_API_URL)
        return
    wide = naep_wide(frames)
    write_csv(2, "s2_10_15_naep_pct_proficient.csv", wide,
              "NAEP Data Service API, stattype ALC:AP (at or above Proficient)")
    last = wide[wide["Year"] == NAEP_LAST_RELEASED].iloc[0]
    check("NAEP Chicago grade 4 math % proficient 2024", last["Math Gr 4 - Chicago"], 24.0, 0.1)


# ------------------------------------------------------------------ IAR
def prof_labels(subject: str, suffix: str | None, grade: int | None = None) -> list[str]:
    """Column names for a proficiency rate under the chosen source (see PROFICIENCY_SOURCE)."""
    if PROFICIENCY_SOURCE == "iar":
        grade_part = f" Grade {grade}" if grade else ""
        return [f"IAR {subject} Proficiency Rate{grade_part} - {suffix or 'Total'}"]
    grade_part = f" Grade {grade}" if grade else ""
    return [f"% {subject} Proficiency{grade_part}" + (f" - {suffix}" if suffix else "")]


def prof(year, geo, subject, suffixes, grade=None):
    """Proficiency % for one subject/group (suffixes = alternative ILRC group names)."""
    for suffix in suffixes if suffixes else [None]:
        value = ilrc_val(year, geo, prof_labels(subject, suffix, grade))
        if value is not None:
            return value
    return None


def race_suffixes(index):
    return RACES[index][2]


def build_s2_28_31_iar_trend():
    rows = []
    for year in IAR_YEARS:
        row = {"School year": short_year(year)}
        for subject, chart in SUBJECTS:
            row[f"{chart} - All students (CPS)"] = prof(year, CPS, subject, None)
            row[f"{chart} - All students (Illinois)"] = prof(year, IL, subject, None)
            for i, (name, *_rest) in enumerate(RACES):
                row[f"{chart} - {name}"] = prof(year, CPS, subject, race_suffixes(i))
            for name, suffix in GROUPS[:2]:
                row[f"{chart} - {name}"] = prof(year, CPS, subject, [suffix])
        rows.append(row)
    df = drop_empty_columns(pd.DataFrame(rows), "s2_28_31_iar_trend")
    write_csv(2, "s2_28_31_iar_trend.csv", df, SOURCE_IAR + f" ({PROFICIENCY_SOURCE} proficiency rate)")
    note("IAR trend: ISBE changed performance-level cut scores in 2024-25, so 2024-25 onward is not directly "
         "comparable with earlier years (mark a series break). No 2019-20 test; 2017-18 was PARCC and is left out. "
         "Illinois 2018-19 is blank (statewide row missing).")


def build_s2_32_33_el_vs_former_el():
    rows = []
    for label, grade in [("All grades 3-8", None)] + [(f"Grade {g}", g) for g in range(3, 9)]:
        row = {"Grade": label}
        for subject, chart in SUBJECTS:
            row[f"{chart} - All students"] = prof(LATEST, CPS, subject, None, grade)
            row[f"{chart} - English Learners"] = prof(LATEST, CPS, subject, ["EL"], grade)
            row[f"{chart} - Former EL"] = prof(LATEST, CPS, subject, ["Former EL"], grade)
        rows.append(row)
    write_csv(2, "s2_32_33_el_vs_former_el.csv", pd.DataFrame(rows), SOURCE_IAR + ", CPS 2025-26")
    not_built("'Never EL' series in s2_32_33_el_vs_former_el.csv",
              "ISBE publishes proficiency for EL and Former EL only. Never EL can be backed out of the all-students "
              "rate using enrollment shares, but that is an estimate, so it was left out.")
    note("Former EL is ISBE's own subgroup from 2025-26 (enrollment from 2024-25). I could not see last year's "
         "method (the 2025 slide files are not in the repo); if last year built Former EL by another route, "
         "the two years are not comparable.")


def build_s2_34_former_el_prof():
    rows = []
    for label, grade in [("All grades 3-8", None)] + [(f"Grade {g}", g) for g in range(3, 9)]:
        row = {"Grade": label}
        for subject, chart in SUBJECTS:
            row[f"{chart} - Former EL (CPS)"] = prof(LATEST, CPS, subject, ["Former EL"], grade)
            row[f"{chart} - Former EL (Illinois)"] = prof(LATEST, IL, subject, ["Former EL"], grade)
        rows.append(row)
    write_csv(2, "s2_34_former_el_prof.csv", pd.DataFrame(rows), SOURCE_IAR + ", 2025-26")


def build_s2_32_33b_el_former_el_prof_long():
    """One row per grade, subject and geography; All Students, EL and Former EL side by side."""
    subject_names = {"ELA": "English Language Arts", "Math": "Mathematics"}
    rows = []
    for subject, chart in SUBJECTS:
        for label, grade in [("All grades 3-8", None)] + [(f"Grade {g}", g) for g in range(3, 9)]:
            for geo, geography in [(CPS, "CPS"), (IL, "Illinois")]:
                rows.append({"Grade": label, "Subject": subject_names[chart], "Geography": geography,
                             "All Students": prof(LATEST, geo, subject, None, grade),
                             "English Learners": prof(LATEST, geo, subject, ["EL"], grade),
                             "Former English Learners": prof(LATEST, geo, subject, ["Former EL"], grade)})
    df = pd.DataFrame(rows)
    write_csv(2, "s2_32_33b_el_former_el_prof_long.csv", df, SOURCE_IAR + ", CPS and Illinois 2025-26")
    first = df[(df["Grade"] == "All grades 3-8") & (df["Subject"] == "English Language Arts")].set_index("Geography")
    check("Former EL ELA all grades, CPS", first.loc["CPS", "Former English Learners"], 78.8)
    check("Former EL ELA all grades, Illinois", first.loc["Illinois", "Former English Learners"], 77.7)


def _two_year_columns(subject, suffixes):
    """CPS/Illinois x PRIOR/LATEST columns for one subject and group."""
    out = {}
    for geo, tag in [(CPS, "CPS"), (IL, "Illinois")]:
        for year in [PRIOR, LATEST]:
            out[f"{tag} {short_year(year)}"] = prof(year, geo, subject, suffixes)
    return out


def build_s2_35_37_iar_by_race():
    rows = []
    for i, (name, *_rest) in enumerate(RACES):
        row = {"Race/ethnicity": name}
        for subject, chart in SUBJECTS + [("Science", "Science")]:
            for col, value in _two_year_columns(subject, race_suffixes(i)).items():
                row[f"{chart} - {col}"] = value
        rows.append(row)
    write_csv(2, "s2_35_37_iar_by_race.csv", pd.DataFrame(rows),
              SOURCE_IAR + " (Science = ISA, ELAMathScience (2) sheet)")


def build_s2_38_39_iar_ela_by_group():
    rows = []
    for name, suffix in [("All students", None)] + GROUPS:
        row = {"Student group": name}
        for subject, chart in SUBJECTS:
            for col, value in _two_year_columns(subject, [suffix] if suffix else None).items():
                row[f"{chart} - {col}"] = value
        rows.append(row)
    write_csv(2, "s2_38_39_iar_ela_by_group.csv", pd.DataFrame(rows), SOURCE_IAR)


def check_proficiency_totals():
    """CPS 2025-26 totals against the Report Card website (same ELAMathScience rate the charts use)."""
    check("CPS ELA proficiency 2025-26 (website)", ilrc_val(LATEST, CPS, ["% ELA Proficiency"]), 44.6)
    check("CPS Math proficiency 2025-26 (website)", ilrc_val(LATEST, CPS, ["% Math Proficiency"]), 28.6)
    check("CPS Science proficiency 2025-26 (website)", ilrc_val(LATEST, CPS, ["% Science Proficiency"]), 37.3)


def flag_elementary_on_track():
    not_built("Elementary On-Track (slides 16-25: overall, by race, other groups, 6th-8th grade On-Track by EL status)",
              "Elementary/middle-grade On-Track is not in the Illinois Report Card (only 9th grade On-Track is) and "
              "not in any repo dataset. Needs CPS's school-level On-Track file or the UChicago To&Through data "
              "(https://toandthrough.uchicago.edu).", "CPS / To&Through")


def build():
    build_s2_04_09_naep_avg_scores()
    build_s2_10_15_naep_pct_proficient()
    build_s2_28_31_iar_trend()
    build_s2_32_33_el_vs_former_el()
    build_s2_34_former_el_prof()
    build_s2_32_33b_el_former_el_prof_long()
    build_s2_35_37_iar_by_race()
    build_s2_38_39_iar_ela_by_group()
    check_proficiency_totals()
    flag_elementary_on_track()
