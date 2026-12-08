"""Exact discrete sampling from independent fair bits.

Two constructions used as illustrative cases in the article:

* Case A (uniform): draw uniformly from {0, ..., n-1}, retaining the residual
  uniformity of a rejected draw instead of restarting.
* Case B (weighted): draw index i with probability w_i / W by walking a
  lazily generated binary tree whose levels are produced from the integer
  residues 2^k * w_i mod W.

Only integer arithmetic is used on the sampling paths. `flip` is any
zero-argument callable returning 0 or 1.
"""


def sample_uniform(n, flip):
    """Case A. Return a value uniform on {0, ..., n-1}."""
    if not isinstance(n, int) or isinstance(n, bool) or n < 1:
        raise ValueError("n must be a positive integer")
    size, value = 1, 0
    while n > 1:
        size, value = 2 * size, 2 * value + flip()
        if size >= n:
            if value < n:
                return value
            size, value = size - n, value - n
    return 0


def frontier_widths(weights, depth):
    """Return [m_0, ..., m_depth], the number of unresolved nodes per level."""
    w = _check(weights)
    total = sum(w)
    residues, widths = list(w), [1]
    for _ in range(depth):
        ones = 0
        for i, r in enumerate(residues):
            r *= 2
            if r >= total:
                r -= total
                ones += 1
            residues[i] = r
        widths.append(2 * widths[-1] - ones)
    return widths


def sample_weighted(weights, flip):
    """Case B. Return index i with probability weights[i] / sum(weights)."""
    w = _check(weights)
    total = sum(w)
    support = [i for i, x in enumerate(w) if x > 0]
    if len(support) == 1:
        return support[0]  # deterministic: no random bits are used
    residues, width, node = list(w), 1, 0
    while True:
        node = 2 * node + flip()
        leaves = []
        for i, r in enumerate(residues):
            r *= 2
            if r >= total:
                r -= total
                leaves.append(i)
            residues[i] = r
        width = 2 * width - len(leaves)
        if node >= width:
            return leaves[node - width]


def _check(weights):
    w = list(weights)
    if any((not isinstance(x, int)) or isinstance(x, bool) or x < 0 for x in w):
        raise ValueError("weights must be non-negative integers")
    if sum(w) <= 0:
        raise ValueError("at least one weight must be positive")
    return w
