"""
School-level helpers for the community-area map files (section 3).

ISBE school rows are keyed by RCDTS; the repo's reference/ lookups are keyed by CPS's
6-digit school_id. reference/schools/school_rcdts_crosswalk.csv (schoolID, rcdts, year)
links the two, and reference/schools/school_crosswalk.csv gives each school's community
area. Community area names are uppercase and match reference/geo/community_areas.geojson,
so the map CSVs join to the boundaries on `community_area`.
"""
from __future__ import annotations

import json

import pandas as pd

from .common import (COMMUNITY_AREAS_GEOJSON, ILRC_CLEAN, RCDTS_CROSSWALK, SCHOOL_CROSSWALK, note,
                     not_built, to_num)

CPS_RCDTS_PREFIX = "150162990"


def normalize_rcdts(series: pd.Series) -> pd.Series:
    return series.astype(str).str.replace("-", "", regex=False).str.strip()


def all_community_areas() -> list[str]:
    """The 77 community area names, exactly as the boundary file spells them."""
    features = json.load(open(COMMUNITY_AREAS_GEOJSON))["features"]
    return sorted(f["properties"]["community_area"] for f in features)


def rcdts_to_area() -> pd.Series:
    """RCDTS -> community area. Uses the most recent CPS school_id that the repo crosswalk knows."""
    bridge = pd.read_csv(RCDTS_CROSSWALK, dtype=str)
    areas = pd.read_csv(SCHOOL_CROSSWALK, dtype=str)[["school_id", "community_area"]]
    merged = bridge.merge(areas, left_on="schoolID", right_on="school_id", how="inner")
    merged = merged.dropna(subset=["community_area"]).sort_values("year")
    return merged.drop_duplicates("rcdts", keep="last").set_index("rcdts")["community_area"]


def cps_school_rows(file_name: str, year: str, columns: list[str]) -> pd.DataFrame:
    """CPS (district 299) rows of one clean school file for `year`, with numeric columns and a
    community_area column. Schools with no area match are counted in a note, not guessed."""
    path = ILRC_CLEAN / file_name
    df = pd.read_csv(path, low_memory=False)
    df = df[df["school_year"] == year].copy()
    df["rcdts_clean"] = normalize_rcdts(df["RCDTS"])
    df = df[df["rcdts_clean"].str.startswith(CPS_RCDTS_PREFIX)]
    keep = ["rcdts_clean", "School Name"] + [c for c in columns if c in df.columns]
    missing = [c for c in columns if c not in df.columns]
    if missing:
        note(f"{file_name} {year}: columns not found {missing}")
    df = df[keep]
    for col in keep[2:]:
        df[col] = df[col].map(to_num)
    df["community_area"] = df["rcdts_clean"].map(rcdts_to_area())
    unmatched = df["community_area"].isna().sum()
    if unmatched:
        note(f"{file_name} {year}: {unmatched} CPS school rows have no community area in the crosswalk "
             "(left out of the map)")
    return df.dropna(subset=["community_area"])
