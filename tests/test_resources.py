"""Independent raw-resource verification, separate geometry masks and block size."""
import math
import sys
import unittest
from pathlib import Path
import numpy as np
import openpyxl
import rasterio
from rasterio.features import geometry_mask
from rasterio.windows import Window
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'scripts'))
from common import COUNTRIES,read,verify_inputs
from resource_core import geometries

class RawResourceTests(unittest.TestCase):
    def test_solar_level1_from_primary_workbook(self):
        w=openpyxl.load_workbook(ROOT/'data/raw/solargis_pvpotential_countryranking_2020_data.xlsx',read_only=True,data_only=True)
        rows={r[0]:r for r in w['Country indicators'].iter_rows(max_col=12,values_only=True) if r[0] in COUNTRIES};w.close()
        for expected in read(ROOT/'tests/reference/solar_resources.csv'):
            row=rows[expected['ISO3']]
            self.assertAlmostEqual(row[11]*365.25/8760,float(expected['L1 CF']),places=14)
            self.assertAlmostEqual(row[7],float(expected['Level 1 fraction']),places=14)

    @unittest.skipUnless(all((ROOT/'data/raw'/(c+'_capacity-factor_IEC2.tif')).is_file() for c in COUNTRIES),'Five pinned original GeoTIFFs required; see DOWNLOADS.md')
    def test_independent_wind_from_all_five_original_rasters(self):
        verify_inputs(include_rasters=True)
        outlines={r['ADM0_A3']:g for r,_,g in geometries('ne_10m_admin_0_countries') if r['ADM0_A3'] in COUNTRIES}
        water=geometries('ne_10m_lakes')
        for expected in read(ROOT/'tests/reference/wind_resources.csv'):
            iso=expected['ISO3'];print('Independent raster audit:',iso,flush=True)
            with rasterio.open(ROOT/'data/raw'/(iso+'_capacity-factor_IEC2.tif')) as raster:
                west,south,east,north=raster.bounds
                lakes=[g for _,(x0,y0,x1,y1),g in water if x0<east and x1>west and y0<north and y1>south]
                areas=[];weighted=[];count=0
                for first in range(0,raster.height,371):
                    win=Window(0,first,raster.width,min(371,raster.height-first))
                    grid=raster.read(1,window=win)
                    options=dict(out_shape=grid.shape,transform=raster.window_transform(win))
                    include=geometry_mask([outlines[iso]],invert=True,**options)
                    if lakes:include &= geometry_mask(lakes,**options)
                    include &= np.isfinite(grid)
                    lat=north+raster.transform.e*(np.arange(grid.shape[0])+first+.5)
                    weight=np.cos(np.deg2rad(lat))
                    count+=int(include.sum())
                    areas.append(float(np.sum(include.sum(axis=1)*weight)))
                    weighted.append(float(np.sum(np.where(include,np.maximum(grid,0),0).sum(axis=1,dtype='float64')*weight)))
                cf=math.fsum(weighted)/math.fsum(areas)
                self.assertEqual(count,int(expected['Valid pixels']))
                self.assertTrue(math.isclose(cf,float(expected['Gross CF']),rel_tol=2e-12))
                dx,dy=map(math.radians,(raster.transform.a,-raster.transform.e))
                area=math.fsum(areas)*2*6371.0088**2*dx*math.sin(dy/2)
                self.assertTrue(math.isclose(area,float(expected['Valid km2']),rel_tol=2e-12))
if __name__=='__main__':unittest.main()
