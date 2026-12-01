# Primary resource inputs

The solar workbook and the two Natural Earth shapefile ZIP containers are included.
Their SHA-256 values and byte sizes are in `../input_checksums.csv`. The World Bank
catalogue identifies the country-ranking dataset as CC BY 4.0:
https://datacatalog.worldbank.org/search/dataset/0038379/global-photovoltaic-power-potential-by-country
Natural Earth data are public domain: https://www.naturalearthdata.com/about/terms-of-use/ .
These ZIPs are necessary GIS source containers, not obsolete project archives.

## Five wind rasters (required for a full run; not committed)

Official download interface: https://globalwindatlas.info/download/gis-files .
Select each country and the **Capacity Factor ? IEC Class II** layer, GeoTIFF,
corresponding to the 100 m Vestas V126-3.45 MW scenario. Save the original files as:

- `data/raw/KAZ_capacity-factor_IEC2.tif`
- `data/raw/KGZ_capacity-factor_IEC2.tif`
- `data/raw/TJK_capacity-factor_IEC2.tif`
- `data/raw/TKM_capacity-factor_IEC2.tif`
- `data/raw/UZB_capacity-factor_IEC2.tif`

Exact byte sizes and SHA-256 values are in `external_inputs.csv`. All five original
local files were found and hash-verified during package preparation. Kazakhstan's
file is 184,628,227 bytes, exceeding GitHub's 100 MiB limit. All five are omitted
from Git consistently; provider raster redistribution terms were not independently
established. No token, signed URL, or undocumented endpoint is needed by this package.

The exact GWA release and original retrieval date are **not recorded** in the supplied
GeoTIFFs or manifest. Do not label them as a verified GWA 4.0 snapshot. Current official
downloads may differ. A checksum mismatch fails explicitly; do not rename another
wind-speed or turbine-class layer to bypass this check. Byte-exact reruns require the
pinned originals. Their public long-term archival location remains to be supplied by
the authors if current provider downloads no longer match. The hashes identify files;
they cannot make a missing historical provider version downloadable.

## Solar input

Original country-ranking workbook:
https://datacatalogfiles.worldbank.org/ddh-published/0038379/1/DR0046831/solargis_pvpotential_countryranking_2020_data.xlsx

The five Level 1 PVOUT values are read from `Country indicators` and checked against
`Summary statistics`. Annual yield = daily yield ? 365.25; CF = annual yield / 8760.
No processed CF substitutes for this source workbook in a full run.

The old project's unfiltered solar `PVOUT.tif` files were an ancillary scale check.
They do not generate the approved Level 1 CF and are not required here. This package
does not claim to recreate Solargis's proprietary irradiation/PV modelling or the
underlying Level 1 land-screening workflow from first principles.

## Cost source availability

`archived_mc_inputs.csv` contains only the 100,000 CAPEX and fixed-O&M input values
extracted from the supplied calculation workbook. It is a regression fixture, not
an input to the regenerated Monte Carlo calculation. `parameters.csv` and
`parameter_provenance.csv` preserve the active cost assumptions and source attribution.
The original 2025 cost PDF, original MUV workbook, and missing legacy generator are
not silently represented as available primary documents. See `docs/AUDIT.md`.
