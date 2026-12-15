"""Exploratory decomposition of leader loss into miss frequency and severity."""
from math import isclose
from predict import read, table
import sys


def analyze():
    for f in ['leader_summary','iowa_summary']:
        for d in read(f):
            if d.get('omit_by',d.get('omit'))!='none':
                continue
            a,b,h,g = (float(d[k]) for k in ('loss_one','loss_three','hit_one','hit_three'))
            x,y = a/(1-h),b/(1-g)
            hit_term = (x+y)*(g-h)/2
            size_term = (x-y)*(1-(g+h)/2)
            assert isclose(hit_term+size_term,a-b,abs_tol=1e-12)
            yield dict(trait=d.get('trait','Iowa oats'),group=d.get('phase',d.get('lag')),
                       hit_one=h,hit_three=g,miss_size_one=x,miss_size_three=y,
                       from_hit_rate=hit_term,from_size=size_term,total_saved=a-b)


if __name__=='__main__':
    table('misses',list(analyze()),'--write' in sys.argv)
