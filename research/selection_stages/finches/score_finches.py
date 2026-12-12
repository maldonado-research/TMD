"""Reanalyse Lamichhaney et al. (2016), Fig. 2F, keeping each bird's two copies together."""
import csv
import json
from collections import Counter
from fractions import Fraction
from math import comb
from pathlib import Path


GENOTYPES = ("LL", "LS", "SS")


def read_counts(path):
    with path.open(encoding="utf-8", newline="") as source:
        reader = csv.DictReader(source)
        rows = list(reader)
    if (reader.fieldnames != ["genotype", "alive", "dead"]
            or tuple(r["genotype"] for r in rows) != GENOTYPES):
        raise ValueError("Expected Fig. 2F labels and order")
    alive, dead = ([int(r[k]) for r in rows] for k in ("alive", "dead"))
    total = [a + d for a, d in zip(alive, dead)]
    # Check margins against the article and rates against the printed percentages.
    if (min(alive + dead) < 0 or (sum(alive), sum(dead)) != (37, 34)
            or [round(Fraction(100 * a, n), 1) for a, n in zip(alive, total)]
            != [Fraction("30.0"), Fraction("53.1"), Fraction("73.7")]):
        raise ValueError("Counts disagree with published checks")
    return total, alive, dead


def s_copies(counts):
    return counts[1] + 2 * counts[2]


def composition(counts):
    n = sum(counts)
    s = s_copies(counts)
    return {"birds": n, "genotype_counts": dict(zip(GENOTYPES, counts)),
            "genotype_shares": {g: k / n for g, k in zip(GENOTYPES, counts)},
            "S_copies": s, "L_copies": 2 * n - s, "S_share": s / (2 * n)}


def label_distribution(total, k):
    """Number of k-bird survivor subsets giving each S-copy count."""
    ll, ls, ss = total
    ways = Counter()
    for x in range(ll + 1):
        for z in range(ss + 1):
            y = k - x - z
            if 0 <= y <= ls:
                ways[y + 2*z] += comb(ll, x) * comb(ls, y) * comb(ss, z)
    return ways


def trend(total, alive):
    n, k = sum(total), sum(alive)
    mu = Fraction(k * s_copies(total), n)
    observed = s_copies(alive)
    ways = label_distribution(total, k)
    mass = comb(n, k)
    if sum(ways.values()) != mass or sum(t * w for t, w in ways.items()) != mass * mu:
        raise ArithmeticError("Allocation count or mean failed")
    tail = sum(w for t, w in ways.items() if abs(t - mu) >= abs(observed - mu))
    return {"S_copies_observed": observed, "S_copies_null_mean": str(mu),
            "allocations": mass, "absolute_centered_tail_allocations": tail,
            "two_sided_p": tail / mass}


def analyse(total, alive, dead):
    pre, post, lost = map(composition, (total, alive, dead))
    s, l = pre["S_copies"], pre["L_copies"]
    a, b = post["S_copies"], post["L_copies"]
    relative = Fraction(a, s) / Fraction(b, l)
    if Fraction(s, l) * relative != Fraction(a, b):
        raise ArithmeticError("Odds decomposition failed")

    # Exploratory, specific to this sample. Weight each death by r relative to each survivor.
    margin = a - b
    excess_lost_L = lost["L_copies"] - lost["S_copies"]
    if not (0 < margin < excess_lost_L and margin % 2 == 0 and dead[0] > margin // 2):
        raise ValueError("Sensitivity calculations assume the published ordering and margins")
    return {
        "starting_sample": pre, "recorded_alive": post, "recorded_dead": lost,
        "alive_fraction_by_genotype": {g: a0 / n for g, a0, n in zip(GENOTYPES, alive, total)},
        "copy_retention": {"S": str(Fraction(a, s)), "L": str(Fraction(b, l)),
                           "starting_S_to_L": str(Fraction(s, l)),
                           "relative_retention_for_tie": str(Fraction(l, s)),
                           "observed_relative_retention": str(relative),
                           "survivor_S_to_L": str(Fraction(a, b))},
        "bird_permutation": trend(total, alive),
        "exploratory_sensitivity": {
            "alive_to_dead_inclusion_ratio_for_starting_tie": str(Fraction(margin, excess_lost_L)),
            "LL_dead_to_alive_for_survivor_tie": margin // 2,
            "LL_dead_to_alive_for_survivor_reversal": margin // 2 + 1},
    }


if __name__ == "__main__":
    counts = read_counts(Path(__file__).with_name("finches.csv"))
    print(json.dumps(analyse(*counts), indent=2))
