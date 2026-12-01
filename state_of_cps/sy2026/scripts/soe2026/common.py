"""
Shared config and helpers for the State of CPS 2026 (SoE 2026) Flourish exports.

Every section module (section1_context.py ... section5_wellbeing.py) imports from
here. Nothing in this file builds a chart file by itself.

What lives here
  - CONFIG: repo paths, school years, standard race order, standard subgroups
  - ILRC reader: pulls the CPS (district 299) and Illinois (statewide) rows out of
    the raw ISBE Report Card workbooks. The repo's clean CSVs drop the statewide
    row, so the raw .xlsx files are the only place Illinois totals live.
  - write_csv / not_built / check: record every output, every gap and every
    sanity check so the runner can print the summary at the end.

Inputs  (all under the repo root):
    illinois_report_card/data/raw/<YYYY-YYYY>.xlsx   (run 01_scrape.py first)
    illinois_report_card/data/clean/*_district_clean.csv, *_school_clean.csv
    reference/schools/*.csv, reference/geo/community_areas.geojson
Outputs: state_of_cps/sy2026/outputs/section<N>_<name>/*.csv
"""
from __future__ import annotations

import os
import pickle
import re
from pathlib import Path

import pandas as pd

# ------------------------------------------------------------------ CONFIG
# This file lives at <repo>/state_of_cps/sy2026/scripts/soe2026/common.py.
#   SOE_DIR   = the edition folder (state_of_cps/sy2026): scripts, outputs, docs, mockups
#   REPO_ROOT = the repo root, where the shared raw data lives
# SOE_REPO_ROOT lets you point the script at another checkout's data without editing it.
SOE_DIR = Path(__file__).resolve().parents[2]
REPO_ROOT = Path(os.environ.get("SOE_REPO_ROOT", Path(__file__).resolve().parents[4]))

ILRC_RAW = REPO_ROOT / "illinois_report_card" / "data" / "raw"
ILRC_CLEAN = REPO_ROOT / "illinois_report_card" / "data" / "clean"
ENROLLMENT_CLEAN = REPO_ROOT / "enrollment" / "data" / "clean" / "enrollment_general_clean.csv"
SCHOOL_CROSSWALK = REPO_ROOT / "reference" / "schools" / "school_crosswalk.csv"
RCDTS_CROSSWALK = REPO_ROOT / "reference" / "schools" / "school_rcdts_crosswalk.csv"
COMMUNITY_AREAS_GEOJSON = REPO_ROOT / "reference" / "geo" / "community_areas.geojson"
FIVE_E_CSV = REPO_ROOT / "five_essentials" / "data" / "clean" / "5essentials_cps_benchmark.csv"
YRBS_LONG_CSV = REPO_ROOT / "yrbs" / "data" / "clean" / "yrbs_prevalence_long.csv"
NAEP_LONG_CSV = REPO_ROOT / "naep" / "data" / "clean" / "naep_scores_long.csv"
NAEP_WORKBOOK = REPO_ROOT / "naep" / "data" / "reference" / "NAEP_Compiled.xlsx"   # fallback until 01/02 naep scripts run
NAEP_RAW_DIR = REPO_ROOT / "naep" / "data" / "raw"

OUT_ROOT = SOE_DIR / "outputs"
CACHE_PATH = OUT_ROOT / "_cache" / "ilrc_cps_il_rows.pkl"
SECTION_DIRS = {1: "section1_context", 2: "section2_elementary", 3: "section3_high_school",
                4: "section4_chronic_absenteeism", 5: "section5_wellbeing"}

# School years in the Report Card (one raw workbook per year).
YEARS = ["2017-2018", "2018-2019", "2019-2020", "2020-2021", "2021-2022",
         "2022-2023", "2023-2024", "2024-2025", "2025-2026"]
LATEST = "2025-2026"      # the "2026" Report Card
PRIOR = "2024-2025"

CPS_RCDTS = {"15-016-2990-25-0000", "150162990250000"}
STATE_RCDTS = {"65-000-0000-80-0000", "650000000800000"}
CPS, IL = "cps", "illinois"

# Standard race order used on every chart.
# name, enrollment-% labels, outcome-column suffixes, advanced-coursework suffixes
RACES = [
    ("Hispanic/Latine", ["Hispanic or Latino"], ["Hispanic or Latino"], ["Hispanic"]),
    ("Black", ["Black or African American"], ["Black or African American"], ["Black"]),
    ("White", ["White"], ["White"], ["White"]),
    ("Asian", ["Asian"], ["Asian"], ["Asian"]),
    ("Two or More", ["Two or More Races"], ["Two or More Races"], ["Two or More Races"]),
    ("American Indian", ["American Indian or Alaska Native"], ["American Indian or Alaska Native"], ["Am Ind/Alaska Nat"]),
    ("Pacific Islander", ["Native Hawaiian or Other Pacific Islander"], ["Native Hawaiian or Other Pacific Islander"], ["Hawaiian/Pac Islander"]),
    ("MENA", ["Middle Eastern or North African", "MENA"], ["MENA"], ["MENA"]),
]
# Standard subgroups: display name, ILRC suffix. Former EL only exists for some measures.
GROUPS = [("Low Income", "Low Income"), ("Students with IEPs", "IEP"),
          ("English Learners", "EL"), ("Former EL", "Former EL")]

# ILRC reports two ELA/Math proficiency rates that don't match exactly (see
# illinois_report_card/README.md, Known data issues).
#   "elamathscience": '% ELA Proficiency - <group>'  (the number the Report Card site shows)
#   "iar":            'IAR ELA Proficiency Rate - <group>'  (IAR only; subgroup columns 2023-24+)
PROFICIENCY_SOURCE = "elamathscience"

# ------------------------------------------------------------------ run log
BUILT: list[dict] = []        # one entry per CSV written
NOT_BUILT: list[dict] = []    # things that could not be built, and why
CHECKS: list[dict] = []       # sanity checks against the numbers in the brief
NOTES: list[str] = []         # anything else worth printing (definitions, caveats)


def short_year(year: str) -> str:
    """'2025-2026' -> '2025-26'."""
    return f"{year[:4]}-{year[7:]}"


def to_num(value):
    """Cell -> float, or None for blanks and ISBE suppression text like '*n<10'."""
    if isinstance(value, bool):
        return None
    if isinstance(value, (int, float)):
        return None if value != value else float(value)
    if isinstance(value, str):
        try:
            return float(value.strip().replace(",", "").replace("%", ""))
        except ValueError:
            return None
    return None


def r1(value):
    """Round a percentage to 1 decimal; None stays None."""
    return None if value is None or value != value else round(float(value), 1)


def write_csv(section: int, name: str, df: pd.DataFrame, source: str, int_cols=()) -> Path:
    """Write one Flourish-ready CSV (no index) and record it for the summary."""
    out_dir = OUT_ROOT / SECTION_DIRS[section]
    out_dir.mkdir(parents=True, exist_ok=True)
    df = df.copy()
    for col in df.columns:
        if col in int_cols:
            df[col] = pd.to_numeric(df[col], errors="coerce").round(0).astype("Int64")
        elif pd.api.types.is_float_dtype(df[col]):
            df[col] = df[col].round(1)
    path = out_dir / name
    df.to_csv(path, index=False)
    BUILT.append({"file": f"{SECTION_DIRS[section]}/{name}", "rows": len(df),
                  "cols": len(df.columns), "source": source})
    return path


def not_built(item: str, reason: str, source: str = "") -> None:
    NOT_BUILT.append({"item": item, "reason": reason, "source": source})


def note(text: str) -> None:
    NOTES.append(text)


def check(name: str, actual, expected, tol: float = 0.05) -> None:
    """Compare a computed number to the one in the brief; record the result."""
    ok = actual is not None and abs(float(actual) - float(expected)) <= tol
    CHECKS.append({"check": name, "expected": expected, "actual": actual, "ok": ok})


# ------------------------------------------------------------------ ILRC reader
def _cache_sheet(ws):
    """(headers, cps_row, il_row) for one sheet. RCDTS column differs by year."""
    headers = cps_row = il_row = None
    rcdts_idx = 0
    for i, row in enumerate(ws.iter_rows(values_only=True)):
        if i == 0:
            headers = row
            rcdts_idx = headers.index("RCDTS") if "RCDTS" in headers else 0
            continue
        rcdts = str(row[rcdts_idx])
        if rcdts in CPS_RCDTS:
            cps_row = row
        elif rcdts in STATE_RCDTS:
            il_row = row
        if cps_row is not None and il_row is not None:
            break
    return headers, cps_row, il_row


def build_ilrc_cache() -> dict:
    """Read every sheet of every raw workbook once; keep only the CPS and statewide rows."""
    import openpyxl
    cache = {}
    for path in sorted(ILRC_RAW.glob("*.xlsx")):
        wb = openpyxl.load_workbook(path, read_only=True, data_only=True)
        for sheet in wb.sheetnames:
            cache[(path.stem, sheet)] = _cache_sheet(wb[sheet])
        wb.close()
        print(f"  cached {path.stem}", flush=True)
    CACHE_PATH.parent.mkdir(parents=True, exist_ok=True)
    with open(CACHE_PATH, "wb") as f:
        pickle.dump(cache, f)
    return cache


_ROWS = None


def ilrc_rows(refresh: bool = False) -> dict:
    """{(year, sheet): (headers, cps_row, il_row)}; built from the raw workbooks if needed."""
    global _ROWS
    if _ROWS is None or refresh:
        if CACHE_PATH.exists() and not refresh:
            with open(CACHE_PATH, "rb") as f:
                _ROWS = pickle.load(f)
        else:
            if not list(ILRC_RAW.glob("*.xlsx")):
                raise SystemExit(f"No Report Card workbooks in {ILRC_RAW}. "
                                 "Run illinois_report_card/scripts/01_scrape.py first.")
            print("Reading raw ILRC workbooks (a few minutes the first time)...")
            _ROWS = build_ilrc_cache()
    return _ROWS


def ilrc_val(year: str, geo: str, labels: list[str], sheets: list[str] | None = None):
    """First numeric value of any of `labels` in any (or the listed) sheet of `year`."""
    for (y, sheet), (headers, cps_row, il_row) in ilrc_rows().items():
        if y != year or headers is None or (sheets and sheet not in sheets):
            continue
        row = cps_row if geo == CPS else il_row
        if row is None:
            continue
        for label in labels:
            if label in headers:
                value = to_num(row[headers.index(label)])
                if value is not None:
                    return value
    return None


def il_val(year: str, labels: list[str], kind: str = "pct", sheets=None):
    """Illinois value from ISBE's statewide row. ISBE's statewide row is missing in 2017-18 and
    2018-19, so Illinois is blank for those years. A district-row rebuild was tried and rejected:
    it missed ISBE's own statewide EL % by about 0.8 pt in 2019-20."""
    return ilrc_val(year, IL, labels, sheets)


# ------------------------------------------------------------------ label helpers
def enrollment_pct_labels(group: str) -> list[str]:
    return [f"% Student Enrollment - {group}", f"% Student Enrollment -{group}",
            f"Student Enrollment - {group} %"]


def enrollment_count_labels(group: str) -> list[str]:
    return [f"# Student Enrollment - {group}", f"# Student Enrollment -{group}"]


def race_outcome_labels(template: str, race_index: int) -> list[str]:
    """Fill '<template with {s}>' with every outcome suffix for one race."""
    return [template.format(s=s) for s in RACES[race_index][2]]


def share_pct(part, whole):
    return r1(part / whole * 100) if part is not None and whole else None


def year_frame(rows: list[dict]) -> pd.DataFrame:
    """Rows (one dict per school year) -> DataFrame, dropping years with no data at all."""
    df = pd.DataFrame(rows)
    value_cols = [c for c in df.columns if c != df.columns[0]]
    return df.dropna(how="all", subset=value_cols).reset_index(drop=True)


def drop_empty_columns(df: pd.DataFrame, label: str = "") -> pd.DataFrame:
    """Drop all-blank value columns (e.g. MENA in years ISBE did not report it) and say so."""
    empty = [c for c in df.columns[1:] if df[c].isna().all()]
    if empty:
        note(f"{label}: dropped all-blank columns {empty}")
    return df.drop(columns=empty)


# ------------------------------------------------------------------ shared table builders
def rate(year, geo, template, suffix):
    """ILRC rate for one group suffix; template contains {s}."""
    return ilrc_val(year, geo, [template.format(s=suffix)])


def snapshot(template, specs, first_col):
    """Rows = groups; columns = CPS/Illinois x PRIOR/LATEST for the template."""
    out = []
    for name, suffixes in specs:
        row = {first_col: name}
        for geo, tag in [(CPS, "CPS"), (IL, "Illinois")]:
            for year in [PRIOR, LATEST]:
                value = next((rate(year, geo, template, s) for s in suffixes
                              if rate(year, geo, template, s) is not None), None)
                row[f"{tag} {short_year(year)}"] = r1(value)
        out.append(row)
    return drop_blank_rows(pd.DataFrame(out))


def drop_blank_rows(df):
    return df.dropna(how="all", subset=list(df.columns[1:])).reset_index(drop=True)


def trend(template, specs, geo_tags=((CPS, "CPS"),), total_il=True):
    """Rows = school years; one column per group (CPS), plus Illinois total."""
    rows = []
    for year in YEARS:
        row = {"School year": short_year(year)}
        for name, suffixes in specs:
            row[f"{name} (CPS)"] = next((rate(year, CPS, template, s) for s in suffixes
                                         if rate(year, CPS, template, s) is not None), None)
        if total_il:
            row["All students (Illinois)"] = rate(year, IL, template, "Total")
        rows.append(row)
    return drop_empty_columns(year_frame(rows), "trend")


