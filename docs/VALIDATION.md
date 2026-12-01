# Validation record

Validated on CPython 3.13.1 / Windows in freshly created virtual environments.
The second environment installed only `requirements.txt`. Two independent full raw-
resource runs and a further default full run completed from the new directory.

- All **11 tests passed**, with no skips, failures or errors, including primary solar
  workbook processing and independent checks of all five original wind rasters.
- All 100,000 CAPEX inputs match the archive within about 2e-15 relative precision;
  maximum absolute CAPEX difference: 1.1823431123048067e-11 USD/kW.
- All **70 country** point/summary values and **12 regional** statistics match the
  approved references within `rtol=2e-12, atol=2e-10`.
- Maximum absolute summary difference: **1.3358203432289883e-12
  USD 2025/MWh**, attributable to floating-point arithmetic.
- Both independent runs have byte-identical country, regional, per-draw and resource-
  audit CSVs. They also have identical PNGs and PDFs after removing CreationDate only.
- The reproduced PNG is byte-identical to the latest approved figure. The approved
  and reproduced PDF bytes differ only in CreationDate.
- All **51 source-folder files** from the pre-assembly inventory remain
  unchanged (SHA-256 verified). No original file was removed or edited.

Full machine-readable evidence: `results/validation_report.json` and
`results/reference_comparison.csv`. Frozen references are confined to validation;
the active simulation does not read archived CAPEX or approved result values.

## Independent-run output fingerprints

| CSV | SHA-256 (both runs) |
|---|---|
| `country_summary.csv` | `7b7f3cc212bb57f3d652d5880c55e2a4ba55911410dd7c74fc1076b8f63fd854` |
| `regional_summary.csv` | `c204ceef3ca00d0a778e28292c887da9383c117c13010aea84e6416d5567ff31` |
| `mc_draws.csv` | `5297aed9b64b7a2a67c1ff311161c342a4e18c2f1245d027d7aa845e1112d8da` |
| `resource_audit.csv` | `dc905c2c901f0bf2f7296a9f4ed16fa855cffa9ecba597232cc54c88292b4676` |

Approved/reproduced PNG SHA-256:
`6587d6cf22b066787511ad93801c3618cb102d54cb952561db18cc4665133f2d`.

## Commands verified

```powershell
.venv/Scripts/python.exe -m pip install -r requirements.txt
.venv/Scripts/python.exe scripts/reproduce.py
.venv/Scripts/python.exe -m unittest discover -s tests -v
.venv/Scripts/python.exe scripts/reproduce.py --output-dir .validation/run_a
.venv/Scripts/python.exe scripts/reproduce.py --output-dir .validation/run_b
.venv/Scripts/python.exe scripts/compare_runs.py .validation/run_a .validation/run_b
```

The explicit `--from-processed` route was also executed successfully. A clean copy
extracted from the staged Git tree passed every recorded input checksum and ran
without the original working folder. In that copy, 10 tests passed and the single
raw-wind test correctly reported a skip because the rasters are not distributed.
The default full command correctly failed with all five missing-raster names.
No automatic fallback to processed CF occurred. Publication preflight checked
42 files (13,136,248 bytes), with no files over 100 MiB, virtual environments,
absolute machine paths or detected credential patterns. These checks do not establish
raw-resource availability in a future clone.

## Boundaries of the claim

This verification covers primary solar-CF extraction, wind-raster CF processing,
regenerated CAPEX/LCOE calculations, country/regional statistics, and the approved
figure on the tested environment. It does not establish the truth of cost-source
attributions against missing primary PDFs/MUV files, historical GWA download
availability, or the proprietary Solargis/GWA resource models themselves.
