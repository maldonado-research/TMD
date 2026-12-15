"""Exploratory checks documented in FOLLOWUP.md."""
from collections import defaultdict
import statistics as st
import sys

from predict import blocks, read, table
from score import direction, average, close


def read_scores():
    labels = ['crop', 'site', 'direction', 'choose']
    return [{k: v if k in labels else float(v) for k, v in row.items() if v}
            for row in read('scores.csv')]


def fourth():
    data = blocks('crop_test')
    extra = defaultdict(dict)
    for d in read('data/block4.csv'):
        extra[d['site'], int(d['year'])][d['origin']] = float(d['yield4']), 0., 1
    scores = []
    for d in read('predictions.csv'):
        if d['crop'] != 'wheat':
            continue
        t, y = d['site'], int(d['year'])
        target = extra[t, y]
        if len(target) < 5:
            continue
        losses = []
        w = float(d['weight'])
        for b in [1, 2, 3]:
            x = {s: data['wheat',t,y,b][s] for s in target}
            losses.append(average(direction(x, target, 1, w, d['choose'], False).values()))
        z = average(losses)
        scores.append(dict(crop='wheat', site=t, year=y, r=1, direction='to4', n=len(target),
                           weight=w, C=z['single']-z['match'], **z))
    return scores


def gaps(rows):
    data = blocks('beech_test')
    indexed = {(d['site'], d['direction'], d['r']): d for d in rows if d['crop']=='beech'}
    results = []
    for (crop, site, y, b), x in sorted(data.items()):
        if b != 2:
            continue
        z = data[crop, site, y, 3]
        variance = st.variance(x[s][0]-z[s][0] for s in sorted(x))
        correction = sum(st.mean(v/n for m,v,n in group.values()) for group in [x,z])
        gaps = {}
        for r in range(1, 7):
            def advantage(tag):
                d = indexed[site, tag, r]
                return d['pair']-d['match']
            gaps[r] = [(advantage('2to2')-advantage('2to3')),
                       (advantage('3to3')-advantage('3to2'))]
            close(st.mean(gaps[r]), variance-correction)
            for g, h in zip(gaps[1], gaps[r]):
                close(g,h)
        results.append(dict(site=site, variance=variance, correction=correction, gap=variance-correction,
                            from2=gaps[3][0], from3=gaps[3][1]))
    return results


def risk(z, w):
    return 1 - w*z['c'] - w*(1-w)*z['p']


def compare(rows, supplementary):
    groups, weights = defaultdict(list), defaultdict(dict)
    omit = {d['site'] for d in read('data/keys.csv')
            if d['records']!=d['origin_tree'] or int(d['missing_tree'])>0}
    for d in rows + supplementary:
        crop, r, tag = d['crop'], int(d['r']), d['direction']
        weights[crop,r][d['site']] = d['weight']
        z = dict(site=d['site'], weight=d['weight'], c=d['C']/d['single'], p=d['P']/d['single'],
                 choice=d['choice']/d['single'], pair=d['pair']/d['single'])
        close(risk(z,z['weight']), d['learned']/d['single'])
        groups[crop,r,tag,'all'].append(z)
        if crop=='beech' and d['site'] not in omit:
            groups[crop,r,tag,'unique'].append(z)
    results, sites = [], []
    for (crop,r,tag,sample), g in sorted(groups.items()):
        common = st.mean(weights[crop,r].values())
        by_site = defaultdict(list)
        for z in g:
            by_site[z['site']].append(z)
        def analyze(name, subset):
            h = st.mean(s['c'] for s in subset)/st.mean(s['p'] for s in subset)
            hindsight = max(0,min(1,(1+h)/2))
            return dict(crop=crop, direction=tag, r=r, sample=sample, group=name, n=len(subset),
                        common_w=common, optimum_w=hindsight,
                        **average([dict(choice=s['choice'], pair=s['pair'], match=risk(s,1),
                                        half=risk(s,.5), fixed=risk(s,.75), common=risk(s,common),
                                        learned=risk(s,s['weight']), optimum=risk(s,hindsight))
                                   for s in subset]))
        results.append(analyze('all',g))
        for site, subset in by_site.items():
            sites.append(analyze(site,subset))
        if crop!='beech':
            pooled = [average([{k:v for k,v in z.items() if k!='site'} for z in subset])
                      for subset in by_site.values()]
            results.append(analyze('by_site',pooled))
    return results, sites


if __name__=='__main__':
    rows = read_scores()
    wheat = fourth()
    aggregate, sites = compare(rows, wheat)
    for name, data in [('gaps',gaps(rows)),('fourth',wheat),('weights',aggregate),('sites',sites)]:
        table(name+'.csv',data,'--write' in sys.argv)
