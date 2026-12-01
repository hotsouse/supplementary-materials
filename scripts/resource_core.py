"""Extract published PV Level 1 zonal statistics and audit atlas GeoTIFFs."""
from pathlib import Path
from zipfile import ZipFile

import numpy as np
import openpyxl
import rasterio
from rasterio.features import rasterize
from rasterio.windows import Window
import shapefile

ROOT = Path(__file__).resolve().parents[1]
INPUT = ROOT / 'data' / 'raw'
COUNTRIES = dict(KAZ='Kazakhstan', KGZ='Kyrgyzstan', TJK='Tajikistan',
                 TKM='Turkmenistan', UZB='Uzbekistan')
SOLAR_NAMES = dict(COUNTRIES, KGZ='Kyrgyz-Republic')
SOLAR_FILE = INPUT / 'solargis_pvpotential_countryranking_2020_data.xlsx'
DAYS, HOURS = 365.25, 8760
EARTH_RADIUS_KM = 6371.0088


def geometries(name):
    with ZipFile(INPUT / f'{name}.zip') as archive:
        with archive.open(f'{name}.shp') as shp, archive.open(f'{name}.dbf') as dbf:
            reader = shapefile.Reader(shp=shp, dbf=dbf, encoding='utf-8')
            return [(item.record.as_dict(), item.shape.bbox, item.shape.__geo_interface__)
                    for item in reader.iterShapeRecords()]


def intersects(a, b):
    return a[0] < b[2] and a[2] > b[0] and a[1] < b[3] and a[3] > b[1]


def pixel_area(transform, rows):
    radians = np.deg2rad
    upper = transform.f + transform.e * rows
    lower = upper + transform.e
    return EARTH_RADIUS_KM**2 * radians(transform.a) * (np.sin(radians(upper)) - np.sin(radians(lower)))


def wind_stats(path, country, lakes):
    blocks = []
    bins = np.linspace(0, 1, 1001)
    histogram = np.zeros(len(bins)-1)
    with rasterio.open(path) as src:
        assert src.crs.to_epsg() == 4326 and src.count == 1
        assert src.transform.a > 0 and src.transform.e < 0
        assert src.scales == (1.0,) and src.offsets == (0.0,)
        lakes = [(b, g) for _, b, g in lakes if intersects(b, src.bounds)]
        for start in range(0, src.height, 128):
            window = Window(0, start, src.width, min(128, src.height-start))
            transform = src.window_transform(window)
            values = src.read(1, window=window, masked=True).filled(np.nan)
            bounds = rasterio.windows.bounds(window, src.transform)
            shapes = [(country, 1), *((g, 0) for b, g in lakes if intersects(b, bounds))]
            land = rasterize(shapes, out_shape=values.shape, transform=transform, dtype='uint8') == 1
            finite = np.isfinite(values)
            valid = land & finite
            weights = pixel_area(transform, np.arange(values.shape[0]))
            selected = values[valid]
            low = float(selected.min()) if len(selected) else None
            high = float(selected.max()) if len(selected) else None
            # Interpolation in the atlas introduces small negative values near zero.
            if len(selected) and (low < -.01 or high > 1):
                raise ValueError(f'Unexpected CF range in {path.name}: {low}, {high}')
            clipped = np.maximum(selected, 0).astype('float64')
            selected_weights = np.broadcast_to(weights[:, None], values.shape)[valid]
            area = float(selected_weights.sum())
            weighted_cf = float(np.sum(clipped * selected_weights))
            histogram += np.bincount(np.minimum((clipped * 1000).astype(int), 999),
                                     weights=selected_weights, minlength=1000)
            blocks.append((start, int(valid.sum()), float(np.sum(land.sum(axis=1) * weights)),
                           area, weighted_cf, int((selected < 0).sum()), low, high,
                           int((finite & ~land).sum())))
    vector = np.array([row[1:6] for row in blocks]).sum(axis=0)
    cells, mask_area, area, weighted_cf, negatives = vector
    assert area / mask_area > .98 and np.isclose(histogram.sum(), area, rtol=1e-8)
    cumulative = histogram.cumsum()
    quantiles = []
    for q in (.1, .25, .5, .75, .9):
        j = np.searchsorted(cumulative, q*area)
        below = cumulative[j-1] if j else 0
        quantiles.append(float(bins[j] + (q*area-below)/histogram[j]/1000))
    stats = (int(cells), float(mask_area), float(area), float(weighted_cf),
             float(weighted_cf/area), *quantiles, int(negatives),
             min(r[6] for r in blocks if r[6] is not None),
             max(r[7] for r in blocks if r[7] is not None),
             sum(r[8] for r in blocks))
    return stats, blocks, histogram
