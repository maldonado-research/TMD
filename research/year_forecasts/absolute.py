"""Exploratory loss and weighting checks using exact finite-record averages."""
import argparse
import numpy as np
from data import emit, inputs, panels, METHODS


def loss(values, weights, targets):
    # Expected absolute and squared errors for independent draws from two lists.
    # Sort possible forecasts once and sum distances on either side of each target.
    order = values.argsort()
    v, w = values[order], weights[order]
    w = w / w.sum()
    left = v.searchsorted(targets)
    sums = np.r_[0., np.cumsum(v*w)]
    mass = np.r_[0., np.cumsum(w)]
    mae = targets*(2*mass[left]-1)+sums[-1]-2*sums[left]
    mse = (v*v)@w-2*(v@w)*targets+targets**2
    return mae.mean(), mse.mean()


def panel(p):
    groups = [(d,a[:,0]*100) for d,a in zip(p.ids,p.current) if len(a)>=2]
    if len(groups)<10:
        return []
    vals = np.concatenate([a for d,a in groups])
    district = np.concatenate([np.full(len(a),i) for i,(d,a) in enumerate(groups)])
    weights = np.concatenate([np.full(len(a),1/len(a)) for d,a in groups])
    j,k = np.triu_indices(len(vals),1)
    mask = district[j]!=district[k]
    j,k = j[mask],k[mask]
    avg = (vals[j]+vals[k])/2
    weight = weights[j]*weights[k]
    rows = []
    for i,(d,a) in enumerate(groups):
        outside = district!=i
        two = outside[j] & outside[k]
        mae1,mse1 = loss(vals[outside],weights[outside],a)
        mae2,mse2 = loss(avg[two],weight[two],a)
        delta = np.abs(a[:,None]-a)[~np.eye(len(a),dtype=bool)]
        rows.append(dict(method=p.series,year=p.year,district=d,n=len(a),
                         local_mae=delta.mean(),other_mae=mae1,two_other_mae=mae2,
                         local_mse=(delta**2).mean(),other_mse=mse1,two_other_mse=mse2))
    return rows


def run(write):
    by_site, summary = [], []
    data = inputs()
    for key in sorted(METHODS):
        for p in panels(key,data[key],[]):
            rows = panel(p)
            if not rows:
                continue
            by_site.extend(rows)
            def arr(field):
                return np.array([r[field] for r in rows])
            avg = {k:arr(k).mean() for k in list(rows[0])[4:]}
            assert abs(avg["other_mse"]*.75-avg["two_other_mse"])<1e-8
            gain = arr("local_mse")-arr("two_other_mse")
            summary.append(dict(method=key,year=p.year,districts=len(rows),**avg,
                                two_mae_gain=avg["local_mae"]-avg["two_other_mae"],
                                two_mse_gain=avg["local_mse"]-avg["two_other_mse"],
                                median_district_mse_gain=np.median(gain)))
    emit("loss_by_district",by_site,write)
    emit("loss",summary,write)


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--write",action="store_true")
    run(parser.parse_args().write)
