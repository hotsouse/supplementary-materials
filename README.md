# Central Asia LCOE ? Figure 3

## 1. Overview

Reproducible scenario analysis supporting Figure 3 of **?RENEWABLE ENERGY PROSPECTS
AND CHALLENGES IN CENTRAL ASIA?**. The package covers Kazakhstan (KAZ), Kyrgyzstan
(KGZ), Tajikistan (TJK), Turkmenistan (TKM), and Uzbekistan (UZB), for **Solar PV** and
**Onshore Wind** only. It preserves the latest approved two-row regional figure:
Times New Roman Bold, 30 pt, orange/blue boxes, no title, country list, or IRENA
benchmark lines. Values are **USD 2025/MWh**, with an **8% real discount rate**.

The country Monte Carlo samples are regenerated from a recovered, fully regression-
checked Gaussian stream. The primary solar workbook and five original wind rasters
were reprocessed during validation. Source-vintage and cost-document limitations
remain explicit; see [audit](docs/AUDIT.md) and [validation](docs/VALIDATION.md).

## 2. Repository Structure

| Directory | Contents |
|---|---|
| `data/raw/` | Primary solar workbook, country/lake masks, archived CAPEX regression inputs, wind download/hash manifest |
| `data/processed/` | Ten active country?technology parameter sets and cost provenance |
| `data/` | Input checksums, source register, expected font fingerprint |
| `scripts/` | Resource processing, Monte Carlo/LCOE calculation, approved renderer, run comparison |
| `results/` | Country/regional summaries, resource audit, run metadata; generated draw CSV is Git-ignored |
| `figures/` | Final `Figure_3.png` (600 dpi) and `Figure_3.pdf` |
| `tests/` | Independent DCF, source-resource and regression tests; frozen approved summary references |
| `docs/` | Dependency audit, exclusions, extraction provenance, numerical validation |

## 3. Data Sources

| Organization / dataset | Official link | Input, units, price basis | Purpose |
|---|---|---|---|
| World Bank / ESMAP / Solargis, country rankings (2020) | [Original workbook](https://datacatalogfiles.worldbank.org/ddh-published/0038379/1/DR0046831/solargis_pvpotential_countryranking_2020_data.xlsx) | Level 1 PVOUT, kWh/kWp/day; non-monetary | Solar CF |
| DTU / World Bank, Global Wind Atlas | [GIS downloads](https://globalwindatlas.info/download/gis-files) | IEC Class II capacity factor, fraction; 100 m | Area-weighted gross wind CF |
| Natural Earth, 1:10m Admin 0 and lakes | [Countries ZIP](https://naturalearth.s3.amazonaws.com/10m_cultural/ne_10m_admin_0_countries.zip), [lakes ZIP](https://naturalearth.s3.amazonaws.com/10m_physical/ne_10m_lakes.zip) | Geographic polygons; non-monetary | Land masks |
| IRENA, costs in 2025 | [Publication page](https://www.irena.org/Publications/2026/Jul/Renewable-Power-Generation-Costs-in-2025) | CAPEX USD 2025/kW; PV FOM USD 2025/kW/year | Inherited cost inputs; page-level provenance retained |
| IRENA, costs in 2024 | [Report](https://www.irena.org/-/media/Files/IRENA/Agency/Publication/2025/Jul/IRENA_TEC_RPGC_in_2024_2025.pdf) | 25-year life and wind O&M reference | Lifetime / inherited O&M |
| World Bank, Pink Sheet | [Official source](https://www.worldbank.org/en/research/commodity-markets) | MUV 116.1/115.1 | Inherited wind FOM price conversion |

Full role/availability notes: `data/source_register.csv`. Cost inputs are verified
against the supplied calculation workbook; the 2025 PDF and MUV workbook were not
present for a fresh primary-document verification. No unsupported claim of such a
verification is made. The source-register notes identify this distinction.

## 4. Input Parameters

CAPEX is USD 2025/kW (DC for PV). CF is a fraction, displayed below in percent.

| Country | Solar CAPEX | Solar CF (%) | Wind CAPEX | Wind CF (%) |
|---|---:|---:|---:|---:|
| Kazakhstan | 667 | 15.364683 | 1353 | 38.460742 |
| Kyrgyzstan | 667 | 17.157160 | 976 | 16.866604 |
| Tajikistan | 667 | 18.098221 | 976 | 18.095347 |
| Turkmenistan | 667 | 18.211632 | 976 | 34.845550 |
| Uzbekistan | 640 | 17.798849 | 1382 | 33.029870 |

Global CAPEX proxies are 667 (PV) and 976 (wind). The three country-specific exceptions
are Uzbekistan PV (640), Kazakhstan wind (1353), and Uzbekistan wind (1382).
Fixed annual O&M is **11.23** for PV (inherited non-OECD proxy) and
**38.33014769765421** for wind (inherited regional proxy: `38 ? 116.1 / 115.1`),
in USD 2025/kW/year, shared across countries. VOM is **0 USD/MWh**. Lifetime is
**25 years** for both technologies. No additional country financing, degradation,
curtailment or project-loss factors are introduced. Exact values and classifications
are in `data/processed/parameters.csv` and `parameter_provenance.csv`.

## 5. Methodology

With constant annual generation:

```text
CRF  = r / [1 ? (1 + r)^(?n)]
LCOE = (CAPEX ? CRF + FOM) / (8.76 ? CF) + VOM
```

Here `r = 0.08`, `n = 25`; `8.76 = 8760/1000` converts kWh/kW/year to MWh/kW/year.
Solar CF is `Level 1 daily PVOUT ? 365.25 / 8760`, using the source workbook.
Wind CF is `sum(CF_j ? area_j) / sum(area_j)`, using valid GeoTIFF cells whose
centres fall inside the country and outside mapped inland waters. Spherical cell
areas vary by latitude; the original 128-row raster routine is retained.

For each technology, global CAPEX is lognormal, calibrated to P05/P95:

```text
PV:   L = 383, H = 1211 USD 2025/kW
Wind: L = 632, H = 2208 USD 2025/kW
mu = [ln(L) + ln(H)] / 2
sigma = [ln(H) ? ln(L)] / [2 ? 1.6448536269514722]
CAPEX_global = exp(mu + sigma ? Z)
CAPEX_country = CAPEX_global ? central_CAPEX_country / central_CAPEX_global
```

The published central CAPEX is the scaling/point input; it is not forced to equal
the median or mean of this quantile-calibrated distribution. Country CF, FOM, VOM,
lifetime and discount rate remain fixed. `random.Random(20261024)` generates common
Gaussian draws, Solar PV then wind, with 10,000 realizations per country/technology.
A second Gaussian is consumed per draw to preserve the inherited stream position;
it is **not** used to vary the final CF. This reconstruction was checked against all
100,000 archived CAPEX inputs (maximum relative difference about 2e-15).

For each technology, five sets of 10,000 LCOE values are pooled: 50,000 values with
**20% weight per country**, not weights by capacity or generation. Mean, median,
P05, P25, P75 and P95 use NumPy linear-interpolation quantiles of the pooled values.
The boxes span P25?P75, whiskers P05?P95; black lines are medians and diamonds means.

## 6. Installation

Validated with **CPython 3.13.1 on Windows**. All direct and required transitive
Python dependencies are pinned in `requirements.txt`. A licensed installation of
**Times New Roman Bold** is required; `data/expected_font.json` records the exact
font file fingerprint used for the approved figure. Fonts are not redistributed.
A missing or different font fails rather than silently changing the layout.

From the repository root, PowerShell:

```powershell
py -3.13 -m venv .venv
.venv/Scripts/python.exe -m pip install -r requirements.txt
```

On systems with an equivalent Python/font installation:

```sh
python3.13 -m venv .venv
.venv/bin/python -m pip install -r requirements.txt
```

Windows is the tested platform; other platforms may render differently despite
identical numerical results. See [data acquisition](data/raw/DOWNLOADS.md) before
a full run: the five large wind rasters are not tracked by Git.

## 7. Reproducing the Results

After placing the five hash-matching GeoTIFFs in `data/raw/`, run from the root:

```powershell
.venv/Scripts/python.exe scripts/reproduce.py
.venv/Scripts/python.exe -m unittest discover -s tests -v
```

The first command verifies input hashes and the font, reprocesses the primary solar
workbook and wind rasters, regenerates Monte Carlo draws, calculates all statistics,
and renders Figure 3. It does not import or read the previous working project.

Two independent full runs and their comparison:

```powershell
.venv/Scripts/python.exe scripts/reproduce.py --output-dir .validation/run_a
.venv/Scripts/python.exe scripts/reproduce.py --output-dir .validation/run_b
.venv/Scripts/python.exe scripts/compare_runs.py .validation/run_a .validation/run_b
```

Without the wind rasters, an explicitly limited route is available:

```powershell
.venv/Scripts/python.exe scripts/reproduce.py --from-processed
```

This regenerates Monte Carlo/LCOE from the documented processed CF values. It is
**not** a raw-resource reproduction. Missing or changed raw inputs never trigger
this fallback automatically. The raw wind test reports a skip if rasters are absent.
The default full command fails with a list of missing/mismatched files.

## 8. Outputs

| File | Contents |
|---|---|
| `results/country_summary.csv` | Ten country?technology estimates: CF, point estimate, Mean, Median, P05/P25/P75/P95, N, seed |
| `results/regional_summary.csv` | Two pooled technology distributions: six statistics, 50,000 realizations, 0.2 country weight |
| `results/resource_audit.csv` | Recomputed solar PVOUT/CF, wind CF, valid pixel counts and area; full runs only |
| `results/mc_draws.csv` | 100,000 regenerated CAPEX/CF/LCOE realizations; generated locally and not committed |
| `results/run_metadata.json` | Reproduction mode, Python/library versions and output hashes |
| `figures/Figure_3.png`, `figures/Figure_3.pdf` | Approved publication layout; PNG 10800 ? 6000 pixels, 600 dpi |

LCOE statistics and point estimates are USD 2025/MWh. CAPEX is USD 2025/kW, annual
fixed O&M USD 2025/kW/year; CF and country weights are dimensionless.

## 9. Validation and Reproducibility

Tests check all archived CAPEX inputs; seed determinism; all country and pooled
statistics; an independent discounted-cash-flow implementation; weights and draw
counts; primary solar CF; and independent wind raster processing using different
371-row blocks, geometry masks and cosine-latitude weights. They also check positive,
finite values and the original approved figure fingerprints.

Input hashes are in `data/input_checksums.csv` and `data/raw/external_inputs.csv`.
Numerical regression tolerance is `rtol=2e-12, atol=2e-10` for LCOE summaries.
Two independent runs require byte-identical CSVs and PNG; PDFs are compared after
removing **CreationDate only**. Exact comparison with the approved PNG and normalized
PDF is required on the validated environment. Full recorded results and any small
floating-point differences are in `docs/VALIDATION.md` and `results/validation_report.json`.

## 10. Limitations

- Resource CFs describe long-term country scenarios, not measured net project CFs.
  Wind averaging includes low-resource/difficult terrain and uses gross CF before
  wake, availability and curtailment losses. Solar Level 1 is a screened land resource.
- The GWA files' exact release and retrieval date were not recorded. Current downloads
  may differ from the pinned hashes; historical public archival availability is unresolved.
- Cost inputs include global and regional proxies. CAPEX lognormal intervals are
  scenario assumptions constrained by published global quantiles, not fitted national
  project-cost distributions. Final CFs do not vary with weather between draws.
- Equal-country pooling is a distribution of model scenarios, not a regional tariff,
  generation-weighted cost, confidence interval for a regional mean, or forecast.
- Original 2025 cost-PDF/MUV source files and the legacy generator were absent. Active
  values and attribution were recovered from the provided workbook; the generator's
  numerical equivalence is tested, while a fresh audit of those primary cost documents
  remains outstanding. Solar raster scale checks unrelated to Level 1 CF are excluded.

## 11. Citation and Data Availability

Associated manuscript: **?RENEWABLE ENERGY PROSPECTS AND CHALLENGES IN CENTRAL ASIA?**.
Author list, publication status, journal, DOI and a software licence were not supplied
and are not invented here. Cite the manuscript when bibliographic details are assigned
and identify this repository branch and the exact commit used.

Repository: https://github.com/hotsouse/supplementary-materials
Branch: `3-figure-LCOE-central-asia`. Included source data retain their provider terms;
no blanket licence is assigned to third-party inputs. Solar workbook/masks and all
processed parameters are available here; wind source acquisition and provenance
limitations are documented in `data/raw/DOWNLOADS.md`.
