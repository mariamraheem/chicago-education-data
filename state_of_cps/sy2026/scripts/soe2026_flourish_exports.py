"""
Build the Flourish-ready CSVs for State of CPS 2026 (SoE 2026) from repo data.

One CSV per chart panel, wide format (label column first, one column per series),
no index column, percentages rounded to 1 decimal, standard race order everywhere.
Outputs go to state_of_cps/sy2026/outputs/section<N>_<name>/.

Run from the repo root:
    python state_of_cps/sy2026/scripts/soe2026_flourish_exports.py                  # all five sections
    python state_of_cps/sy2026/scripts/soe2026_flourish_exports.py --section 3      # one section
    python state_of_cps/sy2026/scripts/soe2026_flourish_exports.py --refresh-cache  # re-read raw ILRC workbooks

Before the first run (data lives outside git, see illinois_report_card/README.md):
    python illinois_report_card/scripts/01_scrape.py
    python illinois_report_card/scripts/02_clean.py
    python illinois_report_card/scripts/03_clean_categories.py
    python yrbs/scripts/02_compile.py          # only if yrbs/data/clean is empty

Next year: copy state_of_cps/sy2026 to sy2027, change YEARS / LATEST / PRIOR in
scripts/soe2026/common.py, then rerun.

Structure: state_of_cps/sy2026/scripts/soe2026/common.py holds config and helpers; one module per section
(section1_context.py ... section5_wellbeing.py) has one function per output file.
"""
from __future__ import annotations

import argparse
import importlib
import sys
from pathlib import Path

import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parent))
from soe2026 import common  # noqa: E402

SECTION_MODULES = {1: "section1_context", 2: "section2_elementary", 3: "section3_high_school",
                   4: "section4_chronic_absenteeism", 5: "section5_wellbeing"}


def run_section(number: int) -> None:
    print(f"\n=== Section {number}: {SECTION_MODULES[number]} ===")
    module = importlib.import_module(f"soe2026.{SECTION_MODULES[number]}")
    module.build()


def print_summary() -> None:
    pd.set_option("display.width", 250, "display.max_colwidth", 70, "display.max_rows", 500)
    print("\n\n=== FILES WRITTEN ===")
    print(pd.DataFrame(common.BUILT).to_string(index=False))
    print("\n=== SANITY CHECKS (numbers from the brief) ===")
    checks = pd.DataFrame(common.CHECKS)
    if len(checks):
        checks["status"] = checks["ok"].map({True: "ok", False: "MISMATCH"})
        print(checks[["check", "expected", "actual", "status"]].to_string(index=False))
        print(f"\n{int(checks['ok'].sum())} of {len(checks)} checks match")
    print("\n=== COULD NOT BUILD ===")
    for item in common.NOT_BUILT:
        print(f"- {item['item']}: {item['reason']}")
    print("\n=== NOTES ===")
    for text in common.NOTES:
        print(f"- {text}")


def write_run_files() -> None:
    """Leave the file list and the could-not-build list next to the CSVs."""
    common.OUT_ROOT.mkdir(parents=True, exist_ok=True)
    pd.DataFrame(common.BUILT).to_csv(common.OUT_ROOT / "_file_list.csv", index=False)
    pd.DataFrame(common.NOT_BUILT).to_csv(common.OUT_ROOT / "_could_not_build.csv", index=False)
    pd.DataFrame(common.CHECKS).to_csv(common.OUT_ROOT / "_sanity_checks.csv", index=False)


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__.split("\n")[1])
    parser.add_argument("--section", default="all", help="1-5 or all (default)")
    parser.add_argument("--refresh-cache", action="store_true",
                        help="re-read the raw ILRC workbooks instead of using the cached rows")
    args = parser.parse_args()

    common.ilrc_rows(refresh=args.refresh_cache)
    sections = list(SECTION_MODULES) if args.section == "all" else [int(args.section)]
    for number in sections:
        run_section(number)
    print_summary()
    write_run_files()


if __name__ == "__main__":
    main()
