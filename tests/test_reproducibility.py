"""Independent regression checks against frozen approved outputs and archived inputs."""
import csv
import hashlib
import json
import math
import re
import sys
import unittest
from pathlib import Path
import numpy as np
from PIL import Image
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'scripts'))
from common import read,sha,verify_inputs,COUNTRIES,TECHNOLOGIES,N
from calculate import simulate,summary

class ReproducibilityTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.params=read(ROOT/'data/processed/parameters.csv')
        cls.draws=simulate(cls.params)
        cls.reference={(r['ISO3'],r['Technology']):r for r in read(ROOT/'tests/reference/country_summary.csv')}
        cls.meta=json.loads((ROOT/'docs/extraction_provenance.json').read_text())

    def test_input_hashes(self): verify_inputs()

    def test_country_technology_coverage(self):
        self.assertEqual(set(self.draws),{(c,t) for c in COUNTRIES for t in TECHNOLOGIES})
        self.assertEqual(len(self.params),10)

    def test_all_100000_archived_capex_and_fom(self):
        records=read(ROOT/'data/raw/archived_mc_inputs.csv')
        self.assertEqual(len(records),100000)
        for key,(cap,_) in self.draws.items():
            group=[r for r in records if (r['ISO3'],r['Technology'])==key]
            self.assertEqual([int(r['Draw']) for r in group],list(range(1,N+1)))
            np.testing.assert_allclose(cap,[float(r['CAPEX']) for r in group],rtol=1e-13,atol=2e-11)
            p=next(p for p in self.params if (p['ISO3'],p['Technology'])==key)
            self.assertTrue(all(float(r['Fixed O&M'])==float(p['Fixed O&M']) for r in group))

    def test_seed_determinism(self):
        other=simulate(self.params)
        for key in self.draws:
            np.testing.assert_array_equal(self.draws[key][0],other[key][0])
            np.testing.assert_array_equal(self.draws[key][1],other[key][1])

    def test_units_and_independent_discounted_cash_flow(self):
        for p in self.params:
            r=float(p['Rate']);life=int(p['Life years']);cf=float(p['New point CF'])
            discount=math.fsum((1+r)**(-y) for y in range(1,life+1))
            cap,values=self.draws[p['ISO3'],p['Technology']]
            generation=8760*cf/1000
            independent=(cap+float(p['Fixed O&M'])*discount)/(generation*discount)+float(p['Variable O&M USD 2025/MWh'])
            np.testing.assert_allclose(values,independent,rtol=1e-13,atol=1e-11)
            self.assertTrue(np.isfinite(values).all() and (values>0).all())

    def test_all_country_statistics(self):
        for key,(_,values) in self.draws.items():
            p=next(p for p in self.params if (p['ISO3'],p['Technology'])==key)
            r=float(p['Rate']);n=int(p['Life years']);cf=float(p['New point CF'])
            crf=r/(1-(1+r)**(-n))
            point=(float(p['CAPEX USD 2025/kW'])*crf+float(p['Fixed O&M']))/(8.76*cf)+float(p['Variable O&M USD 2025/MWh'])
            self.assertTrue(math.isclose(point,float(self.reference[key]['Point']),rel_tol=2e-12,abs_tol=2e-10))
            for stat,value in summary(values).items():
                self.assertTrue(math.isclose(value,float(self.reference[key][stat]),rel_tol=2e-12,abs_tol=2e-10),(key,stat))

    def test_equal_country_weights_and_pooled_quantiles(self):
        for r in read(ROOT/'tests/reference/regional_summary.csv'):
            values=np.concatenate([self.draws[c,r['Technology']][1] for c in COUNTRIES])
            self.assertEqual(len(values),50000)
            self.assertEqual(float(r['Country weight']),.2)
            for stat,value in summary(values).items():
                self.assertTrue(math.isclose(value,float(r[stat]),rel_tol=2e-12,abs_tol=2e-10),stat)
            ordered=sorted(map(float,values))
            for p,name in ((.05,'P05'),(.25,'P25'),(.5,'Median'),(.75,'P75'),(.95,'P95')):
                h=(len(ordered)-1)*p;k=math.floor(h)
                q=ordered[k]+(ordered[math.ceil(h)]-ordered[k])*(h-k)
                self.assertAlmostEqual(q,summary(values)[name],places=11)

    def test_approved_figure_and_dimensions(self):
        self.assertEqual(sha(ROOT/'figures/Figure_3.png'),self.meta['approved_png_sha256'])
        with Image.open(ROOT/'figures/Figure_3.png') as image:
            self.assertEqual(image.size,(10800,6000))
            self.assertAlmostEqual(image.info['dpi'][0],600,places=1)
        pdf=(ROOT/'figures/Figure_3.pdf').read_bytes()
        normalized=re.sub(rb'/CreationDate\s*\([^)]*\)',b'/CreationDate (REMOVED)',pdf)
        self.assertEqual(hashlib.sha256(normalized).hexdigest(),self.meta['approved_pdf_without_creationdate_sha256'])

    def test_no_reference_data_used_by_calculation(self):
        source=(ROOT/'scripts/calculate.py').read_text()
        self.assertNotIn('archived_mc_inputs',source)
        self.assertNotIn('tests/reference',source)
        self.assertNotIn('openpyxl',source)

if __name__=='__main__':unittest.main()
