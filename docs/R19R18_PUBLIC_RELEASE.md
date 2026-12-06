# R19R18 public research software and selected numerical reproduction

Adopted manuscript: *Magnetic Soil Screening under Limited Chemical Assays: Plan Feasibility, Repair and Evidence Sufficiency*. Author review; not submitted or accepted. This public software/data update does not change any scientific results or promote later research pilots.

## Applications

- [Unified portal source](index.html); intended Pages address: https://shaikhamalkawi-ux.github.io/al-karak-magnetic-screening-reproducibility/ (requires repository Pages deployment).
- [SoilScreen Lite](soilscreen/index.html): S1, original adopted HTML, synthetic example and browser tests.
- [SoilScreen Repair](repair/SoilScreen_Repair_R19R12.html): S2, original adopted HTML and exact small-frame test.
- [Coverage browser demo](coverage/index.html): browser adaptation of the S3 count calculation; [original Python source and synthetic fixture](../software/coverage/).

All applications are static, use local data, and do not establish predictive safety. For offline use, download the HTML files and open in a browser.

## Numerical replays and licensing

- [Al-Karak public dataset and existing verifiers](../data/), with its existing CC BY 4.0 data terms and no private site coordinates.
- [GSI GEMAS source derivative and exact R19R18 minimum](../code/r19r18/). The 2097-record primary frame is checked against the public GSI source; no geometry or unpublished third-party workbook is included.
- [R19R20 reconstructed external evidence](../research/r19r20_reconstruction/) is a separately labelled extension, not the adopted article. Obtain source binaries from the attributed CC BY repositories.

Public source materials do not reconstruct the entire multi-archive manuscript. Some research inputs, source-to-cell audits and executable replays still require controlled access. Do not infer permission to redistribute Amman/Dong workbooks, Cologne/New Zealand extracted records, historical instrument files, or precise private site information. No R19R21 pilot or submission manuscript is posted.

## Verification

Run S1's four Python/Playwright browser checks in `docs/soilscreen/`, `node test.js` in `docs/repair/`, and `python plan_coverage.py synthetic_input.json` in `software/coverage/`. The browser adaptation is validated separately.
