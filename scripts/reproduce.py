"""Run from repository root. Default: primary-resource processing plus regenerated Monte Carlo."""
import argparse
import json
import platform
from pathlib import Path
from importlib.metadata import version
from common import ROOT, sha, verify_inputs
from calculate import calculate
from figure3 import render

def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--from-processed',action='store_true',help='Explicitly skip source-resource processing; this is not a full raw-data run.')
    parser.add_argument('--output-dir',default='.',help='Output directory, relative to repository root by default.')
    args=parser.parse_args()
    output=Path(args.output_dir)
    if not output.is_absolute():output=ROOT/output
    verify_inputs(include_rasters=not args.from_processed)
    if args.from_processed: cf=None
    else:
        from prepare_resources import prepare
        cf=prepare(output)
    country,regional=calculate(output,cf)
    render(output/'results/regional_summary.csv',output/'figures')
    report={'resource_mode':'processed CF only' if args.from_processed else 'primary solar workbook and five raw wind GeoTIFFs','monte_carlo':'regenerated random.Random Gaussian stream, verified against archived CAPEX','python':platform.python_version(),'versions':{n:version(n) for n in ('numpy','matplotlib','openpyxl','rasterio','pyshp','pillow')},'output_sha256':{p.relative_to(output).as_posix():sha(p) for folder in ('results','figures') for p in sorted((output/folder).glob('*')) if p.is_file() and p.name!='run_metadata.json'}}
    (output/'results/run_metadata.json').write_text(json.dumps(report,indent=2)+'\n',encoding='utf-8')
    print(json.dumps(regional,indent=2),flush=True)
    print('Completed:',report['resource_mode'],flush=True)
if __name__=='__main__':main()
