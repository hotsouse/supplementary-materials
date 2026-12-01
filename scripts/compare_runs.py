"""Compare deterministic scientific outputs from two independent processes."""
import argparse
import re
from common import ROOT,sha

def main():
    p=argparse.ArgumentParser();p.add_argument('first');p.add_argument('second');args=p.parse_args()
    first=ROOT/args.first;second=ROOT/args.second
    for name in ('country_summary.csv','regional_summary.csv','mc_draws.csv','resource_audit.csv'):
        a=first/'results'/name;b=second/'results'/name
        assert a.is_file() and b.is_file(),name
        assert sha(a)==sha(b),name
        print('IDENTICAL SHA256',name,sha(a))
    assert sha(first/'figures/Figure_3.png')==sha(second/'figures/Figure_3.png')
    clean=lambda p:re.sub(rb'/CreationDate\s*\([^)]*\)',b'/CreationDate (REMOVED)',p.read_bytes())
    assert clean(first/'figures/Figure_3.pdf')==clean(second/'figures/Figure_3.pdf')
    print('PASS: PNG byte-identical; PDF identical after removing CreationDate only.')
if __name__=='__main__':main()
