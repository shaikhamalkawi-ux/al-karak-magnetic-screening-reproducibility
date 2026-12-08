# SoilScreen Guided — Excel starter files

[Open the guided app](https://shaikhamalkawi-ux.github.io/al-karak-magnetic-screening-reproducibility/guided/). Use the two Excel download buttons, even in the offline HTML copy. Direct source downloads: [worked examples](SoilScreen_Worked_Examples.xlsx) and [blank template](SoilScreen_Blank_Template.xlsx).

## Use the examples
1. Choose the task before uploading the workbook.
2. Download and open the worked examples in Excel. Read the Read_me sheet. Upload the workbook to the guided application.
3. Select the appropriate data sheet. Suggested settings load for the exact bundled examples; review the mapping and budget. Reference evaluation requires manual confirmation of complete fixed flags.
4. Calculate and export a laboratory list or report. Do not upload Read_me as data.

| Sheet | Scope | Settings and expected result |
|---|---|---|
| Select_12 | Synthetic | Unrestricted, four panels; B02, B03, B01, B04. Candidate list only. |
| Amazon_79 | Historical source-derived | Unrestricted, goal 80%, 36 panels: Cu/Ni/Pb 14/16 each, Zn 15/16, distinct targets 25/31. At 35, union 24/31 and joint goal fails. |
| Repair_7 | Synthetic | Cap 1, goal 80%, budget 5: no feasible reference repair within budget; 6 panels are needed. |
| Compare_12 | Synthetic | Compare coarse/fine routes, 4 panels, group quotas. |

The Amazon data are relabelled, derived fixed target indicators and magnetic scores, not raw chemistry or precise locations. Source: Demetrio & Brown (2024), https://doi.org/10.5281/zenodo.13344265, CC BY 4.0. EC12 retrospective four-metal scope retained. Archived zeros, unresolved site clustering and calibration limitations retained.

## Use your own data
Fill Select_data, Evaluate_data or Repair_data in the blank template. Keep unique text identifiers (including leading zeros), numerical scores and a single header row. Use literal values, not Excel formulas or dates. Choose Not used for an unused optional group column. Complete reference target columns must be binary 0/1 flags; they are not metal concentrations. Remove unused target columns or their mappings. For unknown chemistry, Select samples only. Check evidence uses the separate acquired-panel input screen. Uploads and calculations remain local in the browser. The original numerical engines and all manuscript results are unchanged.

QA: 431 inherited browser regression checks and 436 Excel round-trip checks passed, including 400 comparisons of historical Amazon recovery bounds at all budgets after Excel import. These are implementation checks, not human usability or prospective field validation. See QA_SUMMARY.json and SHA256SUMS.txt.
