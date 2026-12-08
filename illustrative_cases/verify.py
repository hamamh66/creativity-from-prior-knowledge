"""Exhaustive checks of the two illustrative constructions.

Every bit string of a fixed length is fed to each sampler. A string that is
used up before the sampler returns is counted as unfinished. The checks are
exact: they compare integer counts, with no statistical tolerance.

Run:  python3 illustrative_cases/verify.py
"""
import json
import random
from itertools import product
from pathlib import Path

from samplers import frontier_widths, sample_uniform, sample_weighted


def run_all(sampler, depth):
    counts, unfinished = {}, 0
    for bits in product((0, 1), repeat=depth):
        it = iter(bits)
        try:
            out = sampler(lambda: next(it))
        except StopIteration:
            unfinished += 1
        else:
            counts[out] = counts.get(out, 0) + 1
    return counts, unfinished


def check_uniform(max_n=32, depth=12):
    runs = 0
    for n in range(1, max_n + 1):
        counts, unfinished = run_all(lambda f: sample_uniform(n, f), depth)
        assert all(counts.get(v, 0) == 2**depth // n for v in range(n)), n
        assert unfinished == (2**depth % n if n > 1 else 0), n
        runs += 2**depth
    return {"ranges": max_n, "depth": depth, "executions": runs}


def check_weighted(depth=12):
    vectors = [(1, 2, 3), (3, 5), (1, 3), (2, 7, 11, 4), (1, 1, 1, 1, 1), (5, 0, 9, 2), (7,)]
    rows = []
    for w in vectors:
        total = sum(w)
        counts, unfinished = run_all(lambda f: sample_weighted(w, f), depth)
        single = sum(1 for x in w if x > 0) == 1
        for i, wi in enumerate(w):
            expected = 2**depth if (single and wi > 0) else 2**depth * wi // total
            assert counts.get(i, 0) == expected, (w, i)
        assert sum(counts.values()) + unfinished == 2**depth
        rows.append({"weights": list(w), "depth": depth,
                     "counts": [counts.get(i, 0) for i in range(len(w))],
                     "unfinished": unfinished})
    return rows


def check_width_bound(trials=300, depth=24, seed=0):
    """m_k = (1/W) * sum_i (2^k w_i mod W) <= s - 1 for k >= 1, s >= 2."""
    rng = random.Random(seed)
    comparisons, worst = 0, None
    for _ in range(trials):
        w = [rng.randint(0, 50) for _ in range(rng.randint(2, 8))]
        s = sum(1 for x in w if x > 0)
        if s < 2:
            continue
        total = sum(w)
        widths = frontier_widths(w, depth)
        for k in range(1, depth + 1):
            direct = sum((2**k * x) % total for x in w)
            assert direct % total == 0 and direct // total == widths[k], (w, k)
            assert widths[k] <= s - 1, (w, k)
            slack = (s - 1) - widths[k]
            worst = slack if worst is None else min(worst, slack)
            comparisons += 1
    return {"comparisons": comparisons, "depth": depth, "min_slack": worst}


if __name__ == "__main__":
    results = {"uniform": check_uniform(), "weighted": check_weighted(),
               "width_bound": check_width_bound()}
    out = Path(__file__).with_name("verification_results.json")
    out.write_text(json.dumps(results, indent=2) + "\n")
    print(json.dumps(results, indent=2))
    print("All checks passed.")
