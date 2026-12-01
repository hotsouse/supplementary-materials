"""Recalculate primary solar CF from the source workbook and wind CF from GeoTIFFs."""
import numpy as np
import openpyxl
from common import ROOT, COUNTRIES, DAYS, HOURS, read, write
from resource_core import geometries, wind_stats

def prepare(output_root):
    raw=ROOT/'data/raw'
    w=openpyxl.load_workbook(raw/'solargis_pvpotential_countryranking_2020_data.xlsx',read_only=True,data_only=True)
    indicators={r[0]:r for r in w['Country indicators'].iter_rows(max_col=12,values_only=True) if r[0] in COUNTRIES}
    zonal={r[0]:r for r in w['Summary statistics'].iter_rows(values_only=True) if r[0] in COUNTRIES}
    w.close()
    admin=geometries('ne_10m_admin_0_countries');lakes=geometries('ne_10m_lakes')
    cf={};audit=[]
    expected_s={r['ISO3']:r for r in read(ROOT/'tests/reference/solar_resources.csv')}
    expected_w={r['ISO3']:r for r in read(ROOT/'tests/reference/wind_resources.csv')}
    for iso in COUNTRIES:
        row=indicators[iso];assert row[11]==zonal[iso][15] and 0<row[7]<1
        solar=row[11]*DAYS/HOURS
        np.testing.assert_allclose(solar,float(expected_s[iso]['L1 CF']),rtol=1e-13)
        cf[iso,'Solar PV']=solar
        (country,)=[g for record,_,g in admin if record['ADM0_A3']==iso]
        print('Recalculate wind raster:',iso,flush=True)
        stats,blocks,hist=wind_stats(raw/(iso+'_capacity-factor_IEC2.tif'),country,lakes)
        assert stats[0]==int(expected_w[iso]['Valid pixels'])
        np.testing.assert_allclose(stats[4],float(expected_w[iso]['Gross CF']),rtol=2e-12)
        np.testing.assert_allclose(stats[2],float(expected_w[iso]['Valid km2']),rtol=2e-12)
        cf[iso,'Onshore Wind']=stats[4]
        audit.append({'ISO3':iso,'Solar daily PVOUT':row[11],'Solar CF':solar,'Wind CF':stats[4],'Wind valid pixels':stats[0],'Wind valid km2':stats[2]})
    write(output_root/'results/resource_audit.csv',audit[0].keys(),audit)
    return cf
