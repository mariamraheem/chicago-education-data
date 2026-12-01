# Claude prompts for State of CPS 2026

Connect the repo folder and the Flourish connector first. Add Claude in Chrome as a fallback. Paste one prompt at a time and read the answer before the next.

## Standing rules (put these at the start of any session)

```text
Project: State of CPS 2026. Repo folder: state_of_cps/sy2026 inside chicago-education-data.
Rules: one source (ISBE Illinois Report Card). Every number comes from the CSVs in state_of_cps/sy2026/outputs, never from a brief. No em dashes and no generic AI transitions in prose. Scripts follow my structure: docstring, config at the top, one function per step, simple main().
Data notes: Illinois is blank for 2017-18 and 2018-19 because the ISBE statewide row is missing. Former EL is new this year, so show 2025-26 only and never call it a change or a trend. IAR cut scores changed in 2024-25, so mark a series break.
If you can't do a step, say exactly which one and give me click-by-click instructions. Do not work around it.
```

## 1. Orient and check the setup

```text
Read state_of_cps/sy2026/README.md and docs/SoE2026_build_summary.md. Then check that these exist and tell me what is missing: illinois_report_card/data/raw/<YYYY-YYYY>.xlsx for 2017-2018 through 2025-2026, the clean data under illinois_report_card/data/clean, naep/, yrbs/, five_essentials/ and reference/. Do not run anything yet.
```

## 2. Run the pipeline and check it

```text
From the repo root, run: python state_of_cps/sy2026/scripts/soe2026_flourish_exports.py --section all
Then:
1. Report how many sanity checks passed. Open outputs/_sanity_checks.csv and list any mismatch.
2. Open outputs/_could_not_build.csv and list what was left out and why.
3. Compare the file list with docs/SoE2026_build_summary.md and tell me about any file that appeared or disappeared.
Do not edit any file. Stop if a check fails and show me the row.
```

## 3. Add or change a table

```text
Add a table to the pipeline: [DESCRIBE THE TABLE: columns, geography, year, source measure].
Follow the existing pattern: copy a build function in the right section module, keep the config at the top, add the call to build(), add a line to the module docstring, and add a check() against a number you can verify in the raw ISBE file. Run --section all and show me the new CSV and the check result. Remainder of Illinois means statewide minus CPS.
```

## 4. Build one section's charts in Flourish

```text
Build the Section [N] charts in Flourish using the Flourish connector. Open state_of_cps/sy2026/mockups/SoE2026_section[N]_mockup.html. For each slide it lists the chart title, the CSV file, the Flourish template to use, the toggles (views) and any flag note. Use that as the chart plan.
Folder: [FLOURISH FOLDER NAME OR ID]. Theme: Kids First Chicago.
For each chart: create it from the template named in the mock-up, load the data from the CSV in outputs/section[N]_..., set the column bindings, name the chart after its CSV file, and set the title, subtitle and source from the mock-up caption. Add the flag notes as footnotes where they apply.
Section 1 icons: low income, IEP, English learners and Former EL use Pictogram, Waffle chart (people), from the s1_icons_*.csv files. Main category = Geography, Subcategory = Group, Values = Percent of enrollment, Color = Group.
Do one chart first and show me the result before you build the rest.
```

## 5. Build the story

```text
Create a Flourish story in folder [FLOURISH FOLDER NAME OR ID] for Section [N]. One slide per chart, in the order shown in state_of_cps/sy2026/mockups/SoE2026_section[N]_mockup.html. Use each slide's headline and body text from that file exactly as written. Do not edit the charts. If the connector can't build stories, give me the steps for the Flourish story editor.
```

## 6. Check Flourish against the CSVs

```text
For every chart in Flourish folder [FOLDER], read the chart data and compare it with its CSV in state_of_cps/sy2026/outputs. Report any chart whose values differ, any chart with a missing or unexpected column, and any caption number that does not match the CSV. Do not change anything.
```

## 7. Write or revise captions in my voice

```text
Write a headline and two or three sentences of body text for each slide in Section [N], using only numbers from the CSVs in outputs/section[N]_... . Short, plain sentences. No em dashes, no generic AI transitions, no hedging filler. Say what the chart shows and why it matters. For Former EL, give the 2025-26 value only. List every number you used with its file and cell so I can check it.
```

## 8. Roll the project to next year

```text
Copy state_of_cps/sy2026 to state_of_cps/sy2027. In state_of_cps/sy2027/scripts/soe2026/common.py change YEARS, LATEST and PRIOR to the new school years. Keep the structure. Rerun with --section all, list every sanity check that now fails because it still uses a 2025-26 expected value, and propose new expected values from the data. Do not overwrite sy2026.
```
