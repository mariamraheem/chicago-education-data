# State of CPS 2026 (sy2026)

Everything for the 2026 edition of State of CPS: the pipeline that builds the Flourish CSVs, the CSVs, the run reports, the build summary and the editable mock-up pages.

## Layout

```text
state_of_cps/sy2026/
  scripts/
    soe2026_flourish_exports.py     entry point
    soe2026/                        common.py, maps.py, section1_context.py ... section5_wellbeing.py
  outputs/
    section1_context/ ... section5_wellbeing/   one CSV per Flourish chart
    _file_list.csv  _sanity_checks.csv  _could_not_build.csv    run reports
  docs/
    SoE2026_build_summary.md        readable summary of the last full run
    CLAUDE_PROMPTS.md               prompts for running and rebuilding this with Claude
  mockups/
    SoE2026_section1_mockup.html ... section5   editable story pages with captions and chart previews
```

Shared raw data stays at the repo root (illinois_report_card, naep, yrbs, five_essentials, reference). `common.py` finds it from the repo root.

## Run it

From the repo root:

```bash
python state_of_cps/sy2026/scripts/soe2026_flourish_exports.py --section all
```

Always use `--section all` before you commit. A single-section run overwrites the run reports with only that section.

Then open `outputs/_sanity_checks.csv`. Every row should pass (48 of 48 at the last full run).

## Rules

- One source: ISBE Illinois Report Card. Take every number from the data, never from the brief.
- Illinois is blank for 2017-18 and 2018-19 (ISBE statewide row missing).
- Former EL is new this year. Show 2025-26 only and never describe it as a change or trend.
- IAR cut scores changed in 2024-25. Mark a series break and shade the older years.
- Scripts follow one structure: docstring, config at the top, one function per output file, a simple `main()`.
- Prose has no em dashes and no generic AI transitions.

## Hand-made files

`outputs/section1_context/s1_icons_*.csv` (four files for the Flourish icon charts) are not built by the pipeline.

## Next year

Copy `state_of_cps/sy2026` to `state_of_cps/sy2027`, change YEARS, LATEST and PRIOR in `scripts/soe2026/common.py`, and rerun.
