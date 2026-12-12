"""Assemble balanced ecological panels. Rows are gardens, columns are sources."""
import csv
import hashlib
from dataclasses import dataclass, replace
from pathlib import Path
import numpy as np

ROOT = Path(__file__).resolve().parent


def read(name):
    with (ROOT/name).open(encoding="utf-8-sig") as f:
        return list(csv.DictReader(f))


def check_inputs():
    for line in (ROOT/"inputs.sha256").read_text().splitlines():
        digest, path = line.split("  ")
        if hashlib.sha256((ROOT/path).read_bytes()).hexdigest() != digest:
            raise ValueError(f"Unexpected input {path}")


@dataclass
class Panel:
    name: str
    ids: list
    groups: np.ndarray
    weight: np.ndarray
    geo: np.ndarray
    gardens: list
    countries: np.ndarray
    output: np.ndarray
    starts: float

    def __post_init__(self):
        n,k = self.output.shape
        assert n == len(set(self.gardens)) == len(self.countries)
        assert k == len(set(self.ids)) == len(self.groups) == len(self.weight) == len(self.geo)
        assert np.isfinite(self.output).all() and self.output.min()>=0
        assert self.weight.min()>0 and np.isfinite(self.geo).all()

    def subset(self, keep):
        return replace(self, ids=list(np.array(self.ids)[keep]), groups=self.groups[keep],
                       weight=self.weight[keep], geo=self.geo[keep], output=self.output[:,keep])


def birch():
    data = read('birch/birch_field.csv')
    ids = sorted({r['family_id'] for r in data})
    regions = np.array([i.split('_')[0] for i in ids])
    gardens = ['Germany','Spain']
    cells = {(r['family_id'],r['garden'],int(r['block'])):r for r in data}
    assert len(cells)==len(data)==330 and len(ids)==55
    weight = []
    output = []
    for i in ids:
        z = {float(cells[i,g,b]['seed_weight_raw']) for g in gardens for b in (1,2,3)}
        assert len(z)==1
        weight.append(z.pop())
    for g in gardens:
        output.append([np.mean([float(cells[i,g,b]['emergence_pct']) for b in (1,2,3)]) for i in ids])
    geo = np.column_stack([regions==a for a in sorted(set(regions))]).astype(float)
    return Panel("birch",ids,regions,np.array(weight),geo,gardens,np.array(gardens),np.array(output),1.)


def forest(name, endpoint='germinated_2022', repo=False):
    code = {'fir':'AA_', 'beech':'FS_'}[name]
    paper = {r['provenance']:r for r in read('forest/published.csv') if r['provenance'].startswith(code)}
    ids = sorted(paper)
    sites = {int(r['garden_id']):r['country'] for r in read('forest/countries.csv')}
    gardens = sorted(sites)
    data = [r for r in read('forest/field.csv') if r['provenance'] in ids]
    cells = {(int(r['garden_id']),r['provenance']):r for r in data}
    assert len(ids)==6 and len(cells)==len(data)==102
    assert len(gardens)==17 and len(set(sites.values()))==8
    assert all(int(r['n_sown'])==50 for r in cells.values())
    position = np.array([[float(paper[i][j]) for j in ('latitude','longitude')] for i in ids])
    groups = np.where(position[:,1]<14,'west','east')
    assert sum(groups=='west')==3
    weights = []
    for i in ids:
        other = {float(cells[g,i]['seed_weight_repo']) for g in gardens}
        assert len(other)==1
        weights.append(other.pop() if repo else float(paper[i]['grams_per_100']))
    output = np.array([[float(cells[g,i][endpoint]) for i in ids] for g in gardens])
    return Panel(name,ids,groups,np.array(weights),position,gardens,
                 np.array([sites[g] for g in gardens]),output,50.)
