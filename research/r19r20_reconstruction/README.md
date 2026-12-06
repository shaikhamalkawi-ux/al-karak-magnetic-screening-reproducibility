# R19R20 external-evidence reconstruction — separate research extension

Not part of the adopted R19R18 manuscript and not the recovered original historical R19R20 archive. The numerical reconstruction is independently executable on public-source input files. It is not prospective external validation.

Place the original files in `source/` next to `replay.py`:

* `Mendeley_Yunfu_Magnetic_53_samples.xlsx`: Ouyang, Tang & Li (2022), Mendeley Data, version 1, [DOI 10.17632/cth5f4f6dw.1](https://doi.org/10.17632/cth5f4f6dw.1), CC BY 4.0. SHA-256 `14e848baa0bb1303b99579c7628290ff976a088e3caa0796ee1e9732a7ae8d2c`. Download the matching magnetic/chemistry workbook from the DOI repository. Matching chemical method and independent site identities remain unresolved.
* `IE_GSI_GEMAS_Geochemistry_Agricultural_Grazing_Land_Soil_EU_WGS84.zip`: Geological Survey Ireland, EuroGeoSurveys and GEMAS team, [official ZIP](https://gsi.geodata.gov.ie/downloads/Geochemistry/Data/IE_GSI_GEMAS_Geochemistry_Agricultural_Grazing_Land_Soil_EU_WGS84.zip), CC BY 4.0; SHA-256 `5d12bc896f2899ed405d1f41bec7a6648febb5d5ffc5de9ab9da8db14786f9b4`. This is not BGR Extended.

Run `python -m pip install -r requirements.txt`, then `python replay.py` and compare `results/` with `expected/`. The outputs represent aggregate metal–record incidences and method-defined rankings, not pollution thresholds or realized savings. At 33 assays Yunfu recovers 59/66 incidences, but Cr reaches only 8/11; joint 80% is not established. The 1974-record GEMAS method comparison uses one identical matched frame and separate chemical endpoints. Source binaries are available from their providers; no restricted inputs or coordinates are republished here.
