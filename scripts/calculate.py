"""Regenerate the final CAPEX scenarios; calculate country and regional LCOE."""
import math
import random
from collections import defaultdict
import numpy as np
from common import ROOT, COUNTRIES, TECHNOLOGIES, N, SEED, RATE, STATS, read, write

def simulate(parameters):
    # Recovered paired Gaussian stream, validated against all 100,000 archived CAPEX values.
    # The second Gaussian preserves the inherited stream position; final CF stays fixed.
    rng=random.Random(SEED)
    draws={}
    for technology in TECHNOLOGIES:
        rows=[p for p in parameters if p['Technology']==technology]
        global_row=next(p for p in rows if p['ISO3']=='KGZ')
        low=float(global_row['CAPEX global lower calibration'])
        high=float(global_row['CAPEX global upper calibration'])
        mu=(math.log(low)+math.log(high))/2
        sigma=(math.log(high)-math.log(low))/(2*1.6448536269514722)
        base=[]
        for i in range(N):
            base.append(math.exp(mu+sigma*rng.gauss(0,1)))
            rng.gauss(0,1)
        base=np.asarray(base)
        for p in rows:
            assert p['ISO3'] in COUNTRIES
            assert float(p['Rate'])==RATE and int(p['Life years'])==25
            assert p['Fixed O&M unit']=='2025_USD_per_kW_year'
            cap=base*(float(p['CAPEX USD 2025/kW'])/float(global_row['CAPEX USD 2025/kW']))
            cf=float(p['New point CF']); assert 0<cf<=1
            fom=float(p['Fixed O&M']); vom=float(p['Variable O&M USD 2025/MWh'])
            crf=RATE/(1-(1+RATE)**(-int(p['Life years'])))
            values=(cap*crf+fom)/(8.76*cf)+vom
            assert len(values)==N and np.all(np.isfinite(values)) and np.all(values>0)
            draws[p['ISO3'],technology]=(cap,values)
    return draws

def summary(values):
    p05,p25,median,p75,p95=np.quantile(values,[.05,.25,.5,.75,.95],method='linear')
    return dict(zip(STATS,map(float,(values.mean(),median,p05,p25,p75,p95))))

def calculate(output_root, resource_cf=None):
    parameters=read(ROOT/'data/processed/parameters.csv')
    assert {(p['ISO3'],p['Technology']) for p in parameters}=={(c,t) for c in COUNTRIES for t in TECHNOLOGIES}
    if resource_cf is not None:
        for p in parameters:
            cf=resource_cf[p['ISO3'],p['Technology']]
            np.testing.assert_allclose(cf,float(p['New point CF']),rtol=2e-12,atol=1e-14)
            p['New point CF']=repr(cf)
    draws=simulate(parameters)
    country=[]
    for technology in TECHNOLOGIES:
        for iso in COUNTRIES:
            p=next(p for p in parameters if (p['ISO3'],p['Technology'])==(iso,technology))
            cap,values=draws[iso,technology]
            crf=RATE/(1-(1+RATE)**(-int(p['Life years'])))
            point=(float(p['CAPEX USD 2025/kW'])*crf+float(p['Fixed O&M']))/(8.76*float(p['New point CF']))+float(p['Variable O&M USD 2025/MWh'])
            country.append({'ISO3':iso,'Technology':technology,'Point CF':float(p['New point CF']),'Point':point,**summary(values),'N':N,'Seed':SEED})
    regional=[]
    for technology in ('Onshore Wind','Solar PV'):
        pooled=np.concatenate([draws[c,technology][1] for c in COUNTRIES])
        regional.append({'Technology':technology,**summary(pooled),'N':5*N,'Country weight':.2})
    out=output_root/'results'
    write(out/'country_summary.csv',country[0].keys(),country)
    write(out/'regional_summary.csv',regional[0].keys(),regional)
    rows=({'ISO3':c,'Technology':t,'Draw':i+1,'CAPEX':float(cap),'Fixed O&M':float(next(p['Fixed O&M'] for p in parameters if (p['ISO3'],p['Technology'])==(c,t))),'CF':float(next(p['New point CF'] for p in parameters if (p['ISO3'],p['Technology'])==(c,t))),'LCOE':float(value)} for t in TECHNOLOGIES for c in COUNTRIES for i,(cap,value) in enumerate(zip(*draws[c,t])))
    write(out/'mc_draws.csv',('ISO3','Technology','Draw','CAPEX','Fixed O&M','CF','LCOE'),rows)
    return country,regional
