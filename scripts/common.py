"""Portable I/O and integrity checks."""
import csv
import hashlib
from pathlib import Path
ROOT = Path(__file__).resolve().parents[1]
COUNTRIES = ('KAZ','KGZ','TJK','TKM','UZB')
TECHNOLOGIES = ('Solar PV','Onshore Wind')
N, SEED, RATE, HOURS, DAYS = 10000, 20261024, .08, 8760, 365.25
STATS = ('Mean','Median','P05','P25','P75','P95')
def read(path):
    with Path(path).open(encoding='utf-8-sig',newline='') as f:
        return list(csv.DictReader(f))
def write(path, fields, rows):
    path=Path(path); path.parent.mkdir(parents=True,exist_ok=True)
    with path.open('w',encoding='utf-8',newline='') as f:
        w=csv.DictWriter(f,fieldnames=fields,lineterminator='\n'); w.writeheader(); w.writerows(rows)
def sha(path):
    h=hashlib.sha256()
    with Path(path).open('rb') as f:
        for b in iter(lambda:f.read(1048576),b''):h.update(b)
    return h.hexdigest()
def verify_inputs(include_rasters=False):
    errors=[]
    for r in read(ROOT/'data/input_checksums.csv'):
        p=ROOT/r['File']
        if not p.is_file() or sha(p)!=r['SHA256']:
            errors.append('Missing or changed input: '+r['File'])
    if include_rasters:
        for r in read(ROOT/'data/raw/external_inputs.csv'):
            p=ROOT/'data/raw'/r['File']
            if not p.is_file(): errors.append('Missing raster: data/raw/'+r['File'])
            elif p.stat().st_size!=int(r['Bytes']) or sha(p)!=r['SHA256']:
                errors.append('Raster checksum mismatch: '+r['File'])
    from matplotlib import font_manager
    import json
    expected=json.loads((ROOT/'data/expected_font.json').read_text())
    try:
        font=font_manager.findfont(font_manager.FontProperties(family=expected['family'],weight=expected['weight']),fallback_to_default=False)
        if sha(font)!=expected['sha256']: errors.append('Times New Roman Bold font file differs from approved version; see README.')
    except ValueError:
        errors.append('Times New Roman Bold is required; install the licensed font before rendering.')
    if errors:
        raise SystemExit('\n'.join(errors)+'\nSee data/raw/DOWNLOADS.md. Inputs are never silently replaced.')
