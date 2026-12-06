# SoilScreen Studio 2.0 — HTML-first application

Open [the public app](https://shaikhamalkawi-ux.github.io/al-karak-magnetic-screening-reproducibility/) or open `docs/index.html` in a modern browser. No Python, backend, account or network service is needed for calculations. The original bilingual SoilScreen Lite, repair and coverage pages remain available under `docs/soilscreen/`, `docs/repair/` and `docs/coverage/`. Start with the synthetic 12-record example, then use the CSV template.

## What changed

- Unified three-tab interface, all-objective comparison, joint fixed-flag goal/mean-parity check, first and persistent joint budgets, recovery curves with score-tie envelopes, per-metal results, actual seeded random lists and exact fixed-count random means, and expandable marginal probability/headroom diagnostics.
- Reference-plan repair shows nondominated cap/count frontiers and witnesses or same-count replacement lists. Evidence capacity displays per-metal deterministic lower bounds, group slots and calibration-accounted panel totals.
- CSV/JSON exports and browser print/save-to-PDF; uploaded data stay local. Invalid inputs or work limits fail closed. No external dependencies for use. The new interface is English with Arabic quick-start and a link to the original bilingual planner.

The numerical engines were extracted from the pinned R19R18 software at commit `e326bdeb187398be6a3360da8ec5f845107d0178`. Existing S1/S2/S3 paths and calculations are unchanged; the new UI combines their outputs. The joint condition is the conjunction of positive-total fixed-target lower tie bounds, not simultaneous probability. No raw chemical tie, missing-chemistry imputation, regulatory, future-site, cost-saving or new BGR extension claims. The planner inherits a 2,000-record/30-flag limit. Full curves are withheld above `(N+1)*N*routes*objectives > 12,000,000`; exact marginal probability calls are withheld above 500 records or 12 objectives and retain the inherited 1.5 million transition cap. A missing value is not approximated. Exact repair inherits the original bounded domain and work-limit HOLD.

## Rebuild and check (Python is for reproduction only)

From repository root: `python software/studio/build.py`. `docs/index.html` is generated from `shell.html`, `engines.js` and `ui.js`. Install `playwright` and Chromium for `python software/studio/test_studio.py`; set `CHROMIUM_EXECUTABLE` if different from `/usr/bin/chromium`, and optionally `SOILSCREEN_QA_DIR` for screenshots and QA output. The test compares exhaustive small-frame recovery, fixed reference tails and budget scans, the original Python coverage engine and original JavaScript repair engine; exercises downloads, invalid inputs, injection escaping, large-domain withholding and desktop/mobile. See `QA_STUDIO.json`. Tests are synthetic implementation checks, not field validation.

The previous landing page remains at `docs/legacy_portal.html` and the entire original public release remains pinned. No restricted BGR material or private inputs are included.
