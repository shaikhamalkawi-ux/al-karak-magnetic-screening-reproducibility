# Decision guide and supporting materials

This repository supports *Magnetic Soil Screening under Chemical Assay Constraints: Feasibility, Plan Repair and Recovery Certification*.

## Four decisions

| Decision | Required information | Output and interpretation |
| --- | --- | --- |
| Joint feasibility | A declared reference frame, fixed chemical targets, recovery requirements and group limits | Whether any admissible reference list can satisfy all required objectives together. |
| Reference performance and absolute recovery | A fixed magnetic route, reference design and assay count | Reference-relative assay headroom alongside the fraction of chemical targets recovered. These are separate quantities. |
| Plan repair | Complete reference chemistry, group constraints and an initial list | Bounded exact alternatives for changing caps or replacing records. Without chemical target indicators, the software provides a candidate list. |
| Evidence capacity | Observed target counts, unmeasured records and remaining executed-panel capacity | Whether the declared recovery claim can be established under the fixed-indicator completion model. Every executed panel belongs in the assay ledger. |

The article and its journal supplement contain the scientific definitions, proof assumptions, case results and source limitations. The repository contains the public software, machine-readable inputs and outputs, synthetic examples and reproducibility instructions.

## Software and public reproductions

- [SoilScreen Studio source and instructions](../software/studio/README.md) combines the planning, repair and coverage interfaces. [Open the browser application](https://shaikhamalkawi-ux.github.io/al-karak-magnetic-screening-reproducibility/).
- [SoilScreen Lite instructions](soilscreen/README.md) describe fixed target flags, magnetic ranking, ties, headroom and conditional reference calculations.
- [SoilScreen Repair instructions](repair/README.md) describe grouped caps, feasible witnesses and bounded exact replacements.
- [Coverage calculator instructions](../software/coverage/README.md) describe observed-count inputs and capacity accounting.
- [GEMAS source ledger](../data/gemas/README.md) and [conditional 301-assay reproduction](../code/r19r18/README.md) provide the released source-specific calculation.
- [Reviewer reproduction guide](REVIEWER_REPRODUCTION.md) and [site-level replay record](SITE_LEVEL_REPLAY_CERTIFICATE.md) describe the public Al-Karak evidence.
- [Data dictionary](../data/DATA_DICTIONARY.md), [data reuse terms](../data/DATA_LICENSE.md) and [source disclosure](../SOURCE_DISCLOSURE.md) retain the source and access boundaries.

## Reading the software output

Use the same target definition and reference budget when comparing candidate lists. Inspect metal-specific recovery as well as aggregate recovery. Keep an improved reporting list separate from the cumulative list of acquired chemical panels.

The historical ranking comparisons concern declared chemical priorities within recorded frames. They are not regulatory exceedance classifications. Fixed-indicator certification also depends on freezing the indicator definition before evaluation; an unknown final top fraction is a different information model.

The reference calculations support design and evidence assessment. Prospective screening performance and realized financial savings require their own independent measurements.

## Versioned scientific sources

The released numerical engines and GEMAS replay are pinned at [e326bdeb187398be6a3360da8ec5f845107d0178](https://github.com/shaikhamalkawi-ux/al-karak-magnetic-screening-reproducibility/tree/e326bdeb187398be6a3360da8ec5f845107d0178). The original Studio source is pinned at [4e9134c0193a45d0b2f63834e66db081467698a1](https://github.com/shaikhamalkawi-ux/al-karak-magnetic-screening-reproducibility/tree/4e9134c0193a45d0b2f63834e66db081467698a1).

Source-specific restrictions continue to apply. The public subset does not reproduce every analysis in the controlled multi-archive study.
