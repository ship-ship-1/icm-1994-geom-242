"""Exact support enumeration by prefix-class splits and row bitmasks."""
from collections import Counter
from functools import lru_cache
from itertools import combinations, permutations, product


def union(items):
    result = 0
    for item in items:
        result |= item
    return result


@lru_cache(maxsize=None)
def certifies_independence(rows):
    """No two disjoint nonempty equal unions => every positive realization independent."""
    seen = {}
    unions = [0]
    for i, row in enumerate(rows):
        extension = []
        for subset, support in enumerate(unions):
            u, mask = support | row, subset | (1 << i)
            if any(mask & other == 0 for other in seen.get(u, ())):
                return False
            seen.setdefault(u, []).append(mask)
            extension.append(u)
        unions += extension
    return True


def row_search(n, length, cycle):
    """Split equal column-prefix classes; no genuine assignment is lost."""
    states = 0
    complete = set()

    def visit(history, depth):
        nonlocal states
        states += 1
        previous = [sum(1 << j for j, h in enumerate(history) if h >> i & 1)
                    for i in reversed(range(depth))]
        if depth == length:
            complete.add(columns_to_rows(history, length))
            return
        # The next facet is disjoint from its predecessor. Columns sharing
        # a prefix are interchangeable, so only their split sizes matter.
        classes = ([(h * 2,) * (m - k) + (h * 2 + 1,) * k
                    for k in range(1 if h & 1 else m + 1)]
                   for h, m in sorted(Counter(history).items()))
        for blocks in product(*classes):
            new = sum(blocks, ())
            row = sum(1 << j for j, h in enumerate(new) if h & 1)
            # A singleton cannot meet two consecutive nonneighbors.
            if not 2 <= row.bit_count() <= n - 4:
                continue
            if any(((row & old) in (row, old)) or
                   (bool(row & old) != (not (cycle and i == 0 and depth == length - 1)))
                   for i, old in enumerate(previous[:-1])):
                continue
            for size in (4, 5, 6):
                bad = False
                for group in combinations(previous, size - 1):
                    rows = tuple(sorted((*group, row)))
                    if (size == 6 or n - union(rows).bit_count() > 5 - size) and certifies_independence(rows):
                        bad = True
                        break
                if bad:
                    break
            else:
                visit(new, depth + 1)
    visit((0,) * n, 0)
    return states, complete


def columns_to_rows(columns, length):
    return tuple(sum(1 << j for j, h in enumerate(columns) if h >> i & 1)
                 for i in reversed(range(length)))


@lru_cache(maxsize=None)
def independent_by_submasks(rows):
    """Second implementation: test disjoint row submasks directly."""
    values = [0]
    for row in rows:
        values += [old | row for old in values]
    full = len(values) - 1
    for a in range(1, full):
        spare = full ^ a
        b = spare
        while b:
            if b < a and values[b] == values[a]:
                return False
            b = (b - 1) & spare
    return True


def mask_search(n, length, cycle):
    """Build rows as submasks; independent of prefix-class split generation."""
    full = (1 << n) - 1
    states, complete = 0, set()
    rows = []
    allowed = tuple(
        tuple(m for m in range(1 << n)
              if 2 <= m.bit_count() <= n - 4 and m & r == 0)
        for r in range(1 << n)
    )

    def visit(history):
        nonlocal states
        states += 1
        if len(rows) == length:
            complete.add(tuple(rows))
            return
        final = cycle and len(rows) == length - 1
        equal = sum(1 << i for i in range(n - 1) if history[i] == history[i + 1])
        # Lists of compatible submasks are precomputed per predecessor.
        for mask in allowed[rows[-1] if rows else 0]:
            if mask & ~(mask >> 1) & equal:
                continue
            intersections = tuple(mask & r for r in rows)
            required = tuple(i < len(rows) - 1 and not (final and i == 0)
                             for i in range(len(rows)))
            if tuple(map(bool, intersections)) != required:
                continue
            if any(q in (mask, r) for q, r in zip(intersections, rows)):
                continue
            for size in (4, 5, 6):
                if any((size == 6 or n - union((*T, mask)).bit_count() >= 6 - size)
                       and independent_by_submasks(tuple(sorted((*T, mask))))
                       for T in combinations(rows, size - 1)):
                    break
            else:
                rows.append(mask)
                visit(tuple(2 * h + (mask >> j & 1) for j, h in enumerate(history)))
                rows.pop()

    visit((0,) * n)
    return states, complete


def bits(mask):
    while mask:
        lowest = mask & -mask
        yield lowest.bit_length() - 1
        mask ^= lowest


def gale_check(rows):
    """Necessary positive-circuit test on the seven-mark rank-two Gale diagram."""
    triples = [tuple(bits(r)) for r in rows]
    assert all(len(t) == 3 for t in triples)
    tried = survivors = 0
    witness = None
    # Every selected triple is a strict positive circuit, so none of its
    # brackets is zero. Perturbing the diagram to make all seven lines
    # distinct preserves these finitely many strict signs; no other
    # property of the perturbed Gale diagram is required here.
    for order in permutations(range(1, 7)):
        tried += 1
        position = [0] * 7
        for i, j in enumerate(order, 1):
            position[j] = i
        # Oriented representatives of the underlying lines in one
        # open half-plane are ordered projectively. A positive triple
        # has equal signs on its endpoints and the opposite middle sign.
        neighbours = [set() for _ in range(7)]
        for triple in triples:
            a, b, c = sorted(triple, key=position.__getitem__)
            for u, v, parity in ((a, b, 1), (b, c, 1), (a, c, 0)):
                neighbours[u].add((v, parity))
                neighbours[v].add((u, parity))
        colour = {}
        consistent = True
        for root in range(7):
            if root in colour:
                continue
            colour[root] = 0
            queue = [root]
            while queue and consistent:
                u = queue.pop()
                for v, parity in neighbours[u]:
                    sign = colour[u] ^ parity
                    if v not in colour:
                        colour[v] = sign
                        queue.append(v)
                    elif colour[v] != sign:
                        consistent = False
                        break
            if not consistent:
                break
        survivors += consistent
        if consistent and witness is None:
            signs = tuple((-1) ** colour[j] for j in range(7))
            # Strict pair-bracket signs are exact for these integer rays.
            g = tuple((signs[j], signs[j] * position[j]) for j in range(7))
            weights = [0] * 7
            for a, b, c in triples:
                def det(i, j):
                    return g[i][0] * g[j][1] - g[i][1] * g[j][0]
                d = (det(b, c), det(c, a), det(a, b))
                assert min(d) > 0 or max(d) < 0
                for j, value in zip((a, b, c), d):
                    weights[j] += abs(value)
            assert min(weights) > 0
            witness = tuple((w * x, w * y) for w, (x, y) in zip(weights, g))
            assert all(sum(col) == 0 for col in zip(*witness))
            assert all(a[0] * b[1] != a[1] * b[0]
                       for a, b in combinations(witness, 2))
    return tried, survivors, witness


def verify():
    results = []
    witness = None
    for length, cycle in ((9, True), (10, False)):
        name = "C9" if cycle else "P10"
        for n in range(5, 10):  # Four-dimensional marks require at least five.
            row_states, row_models = row_search(n, length, cycle)
            mask_states, mask_models = mask_search(n, length, cycle)
            assert row_models == mask_models
            survivors = 0
            gale_states = 0
            if n == 7:
                for rows in sorted(row_models):
                    tried, found, example = gale_check(rows)
                    gale_states += tried
                    survivors += bool(found)
                    if found and witness is None and not cycle:
                        witness = (rows, example)
            else:
                assert not row_models
            if n == 7 and not cycle:
                assert survivors > 0
            else:
                assert survivors == 0
            results.append((f"{name}/K={n}", row_states + mask_states + gale_states,
                            "agree", f"support={len(row_models)}; solutions={survivors}"))
    assert witness is not None
    return results, witness


if __name__ == "__main__":
    summary, witness = verify()
    for result in summary:
        print(*result)
    print("P10/K=7 exact witness:", witness)
