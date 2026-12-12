"""Check the input, archived output and full null distribution by a separate counting method."""
import hashlib
import json
from collections import Counter
from pathlib import Path

from score_finches import analyse, label_distribution, read_counts


def verify():
    path = Path(__file__).with_name("finches.csv")
    digest = "4252f6c5dd1ac7a682c15cafe232834e3eff55ae9b817acc79d7ec38f6f895ba"
    if hashlib.sha256(path.read_bytes()).hexdigest() != digest:
        raise ValueError("Fig. 2F transcription changed")
    total, alive, dead = read_counts(path)
    result = analyse(total, alive, dead)
    if result != json.loads(path.with_name("results.json").read_text(encoding="utf-8")):
        raise ValueError("Archived results differ")

    # Coefficients of the product of (1 + x * y**dosage) over birds.
    ways = [Counter() for _ in range(38)]
    ways[0][0] = 1
    for dosage in [0] * 20 + [1] * 32 + [2] * 19:
        for k in range(37, 0, -1):
            for t, w in ways[k - 1].items():
                ways[k][t + dosage] += w
    if ways[37] != label_distribution(total, 37):
        raise ArithmeticError("Individual recursion and grouped enumeration differ")
    extreme = sum(w for t, w in ways[37].items() if t <= 27 or t >= 45)
    if result["bird_permutation"]["absolute_centered_tail_allocations"] != extreme:
        raise ArithmeticError("Tail count differs")
    print("Verified finch counts, replay, full allocation distribution and tail.")


if __name__ == "__main__":
    verify()
