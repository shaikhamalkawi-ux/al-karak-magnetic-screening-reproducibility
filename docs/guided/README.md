# SoilScreen Guided — English edition

Open the standalone HTML in a modern browser, or use the hosted [guided application](https://shaikhamalkawi-ux.github.io/al-karak-magnetic-screening-reproducibility/guided/). No server, installation or internet connection is needed for calculations or the two embedded Excel downloads. External source and documentation links require connectivity.

## Quick start
1. Download the filled Excel examples or a blank template.
2. Choose one of four decisions: sample selection, reference evaluation, plan repair, or acquired-evidence checking.
3. Upload the matching worksheet, confirm its columns and assumptions, calculate, and export the results. The worked examples load automatically when you choose a task.

## Workbook sheets
- Select_12, Compare_12, Repair_7: original synthetic reference exercises.
- Amazon_79: historical open-source topsoil reference; 35 panels fail, 36 meet the joint target; unrestricted known-chemistry minimum 25.
- Evidence_example and Evidence_boundary: synthetic evidence cases, including h=8, u=2 at 80%.
- Research_Benchmarks: explanatory historical findings, not input data.
- Blank template: Select_data, Evaluate_data, Repair_data, Evidence_data.

## Research scope
The English edition retains the existing Studio numerical engines, adds an S36 complete-reference cardinality lower bound with a verified feasible witness (exact only when the bounds meet), and adds strict literal-value evidence-table import. The research library describes locked Al-Karak, Amman, GEMAS, Amazon, Whidbey, and acquired-evidence results. It does not implement new spatial policies or the simultaneous random-reference probability engine. The latter remains an independent Python replay. Historical reference performance is not prospective validation. No manuscript, research data or locked numerical findings were changed.

## Verification
27/27 browser workflow checks passed in offline Chromium with no HTTP requests and no page errors. The test environment blocks direct file:// navigation; the exact HTML was initialized in the offline browser. The original numerical core is unchanged except for unused legacy localization arguments. Embedded XLSX downloads were compared byte-for-byte with the workbook files. See QA_SUMMARY.json.
