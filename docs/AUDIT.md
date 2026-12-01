# Scientific and dependency audit

## Scope and approved target

Only the five Central Asian countries, Solar PV and Onshore Wind enter the final
calculation. The approved target is the most recent regional figure in the task
history: orange/blue boxes, 30 pt font, no title, country list or IRENA benchmark.
Older country panels including hydropower, and the existing GitHub `3-figure-LCOE`
branch, are not scientific inputs to this package. No old CIS/global scenario is
substituted for the approved country-resource method.

## Exact active dependency chain

1. Original World Bank/Solargis country-ranking workbook -> Level 1 daily PVOUT ->
   annual PVOUT (365.25 days) -> fixed solar CF (8760-hour denominator).
2. Five original IEC II capacity-factor GeoTIFFs + Natural Earth countries/lakes ->
   centre-of-cell land masks -> spherical area weighting -> fixed gross wind CF.
3. Active cost/lifetime parameters extracted from the supplied calculation workbook,
   with page-level attribution -> quantile-calibrated lognormal global CAPEX stream ->
   country CAPEX scale factors; fixed FOM/VOM/life/rate.
4. 10,000 realizations per country/technology -> country LCOE -> equal-country pool ->
   50,000 values per technology -> six summary statistics -> approved Figure 3 renderer.
5. Frozen country/regional summaries, archived CAPEX inputs and figure fingerprints
   are independent regression references; they do not drive simulated LCOE values.

## Missing legacy dependency and justified recovery

The supplied `rebuild.py` imports `FINAL_VERIFIED_LCOE/code/build.py` and `workbook.py`
and refers to prior CSVs in missing sibling folders. The original build module was
not found in the working folder, relevant local files/archives, or the examined
GitHub LCOE branch. That GitHub branch uses a different, older scientific model and
was deliberately not reused.

The provided workbook preserves the actual active parameters, 100,000 CAPEX inputs
and final results. A recovered Python random.Random(20261024) stream (two Gaussians
consumed per realization, Solar PV before wind) reproduces every active CAPEX input
to about 2e-15 relative precision. The second Gaussian is discarded, not used to
vary the final CF. This is a numerically validated replacement for the unavailable
implementation, not a claim that the missing original source was recovered.
No model parameter, distribution, random seed, weights or approved figure style was
changed to simplify packaging. Floating-point differences are reported, not hidden.

## Provenance boundaries and inconsistencies retained

- The original metadata/methodology label several country-panel files as final,
  whereas the latest approved figure is a two-technology regional figure. This is
  resolved by the explicit latest user-approved target, not by the old filenames.
- The prior cost-provenance table includes global CFs and CF uncertainty bounds used
  in older scenarios. These inactive rows/columns are excluded from active parameters;
  final CF values come exclusively from Level 1 PVOUT and IEC II wind resources.
- The 2025 IRENA PDF and original MUV workbook are not in the supplied files. Their
  inherited values, source names and pages are preserved; the 2025 publication page
  returned HTTP 403 during the audit. Primary-document verification of those cost
  numbers is therefore not newly established. No substitute values are introduced.
- Exact GWA release/retrieval dates are not established. All five local originals
  match the frozen SHA-256 manifest, but a stable public archive of that exact
  historical version is not provided. Full local verification does not solve this
  external availability limitation.
- The old `collect()` additionally required unfiltered GSA solar rasters for a scale
  diagnostic. They do not determine Level 1 CF, so they are not mandatory dependencies
  here. This is disclosed rather than representing processed CFs as primary data.
- The original dependency pins target an older environment, while the approved regional
  renderer was produced with NumPy 2.4.6 / Matplotlib 3.10.9. Tested pinned dependencies
  reproduce the approved PNG exactly. Other platforms/fonts are not asserted identical.

## Source folder preservation and exclusion audit

The source working folder is read only throughout assembly. Its file inventory and
SHA-256 values are recorded in `source_inventory.csv`; a final preservation check is
recorded in validation. `extraction_provenance.json` records workbook and source-code
hashes. Exclusion decisions below were based on code/data use, not names alone.

| Excluded material | Reason |
|---|---|
| Original full calculation XLSX | Only active parameter/provenance and archived CAPEX regression inputs are extracted; no Excel dependency for LCOE generation |
| Old publication PNG/PDF/SVG and 3-technology country panels | Superseded layout/scope; latest approved regional figure preserved |
| Comparison CSV, historical CF data, Hydro_Raw and hydropower bootstrap | Previous-scenario diagnostics and technologies outside the requested final scope |
| Robustness outputs/workbook/scripts | Alternative global-cost/P75-siting experiments, not the approved main scenario |
| Full wind-block/histogram exports | Intermediate diagnostics; raw rasters regenerate the main CF and independent checks validate it |
| Unfiltered solar rasters and Level 2 alternatives | Ancillary/alternative resource diagnostics, not the primary Level 1 CF source |
| Word methodology files | Narrative duplicates; the repository has concise technical documentation and the exact active equations |
| Old audit/reproduction claims and archive packer | Refer to missing legacy dependencies and older country-panel figures; current tests provide fresh evidence |
| Source registers for unrelated hydro/context projects | Do not supply active PV/wind model inputs; relevant primary source roles are retained |
| Operating-system metadata, caches, old archives and helper logs | Not computational dependencies |
| Five wind GeoTIFFs from tracked Git files | One exceeds 100 MiB; originals retained locally, ignored by Git, with checksums and provider acquisition instructions |
| Proprietary Times New Roman font file | Exact required fingerprint recorded; font itself not redistributed |

Natural Earth ZIP files are retained because their shapefile components are necessary
raw GIS inputs. They are not discarded merely because they are archives.
