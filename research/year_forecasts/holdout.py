"""Separate observed arithmetic from transfer across disjoint tray groups."""
import argparse
from collections import defaultdict
import numpy as np
from data import table, emit
from precision import distances, direct


def run(write):
    data = defaultdict(lambda:defaultdict(list))
    for row in table("iberodes/seeds.csv"):
        data[int(row["year"]),row["soil"]][int(row["source"]),int(row["tray"])].append(int(row["status"]))
    res = []
    for (year, soil), panel in sorted(data.items()):
        test = {}
        for side in [0,1]:
            trays = sorted(set(t for i,t in panel if t%2==side))
            assert len(trays)==10
            x = np.array([[sum(panel[i,t]) for t in trays] for i in range(1,6)])
            e,d = distances(x)
            for r in [1,2,3]:
                local, outside = e/r, 3*(d-e+e/r)/4
                check = direct(x*50.,r)
                assert np.allclose(check[[0,2]],[float(local),float(outside)],atol=1e-9,rtol=1e-12)
                assert abs(check[3]-float(outside/3+local/2)) < 1e-9
                test[side,r] = local,outside
        for (side,r),(local,outside) in test.items():
            a,b = test[1-side,r]
            select = a < b
            score = local if select else outside
            res.append(dict(year=year,soil=soil,held_parity=side,r=r,ref_local_gain=float(b-a),
                            choose_local=int(select),held_local_gain=float(outside-local),
                            local=float(local),outside=float(outside),rule=float(score),
                            tie=int(local==outside),regret=float(score-min(local,outside)),
                            mixed=float(outside/3 + local/2),two_local=float(3*local/4)))
    emit("holdout",res,write)


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--write",action="store_true")
    run(parser.parse_args().write)
