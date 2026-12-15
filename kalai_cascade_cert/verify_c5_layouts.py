"""Coordinate-support certificate for five selected facets."""
from collections import Counter
from itertools import combinations, combinations_with_replacement, permutations

EDGES = tuple((i, (i + 1) % 5) for i in range(5))
SUPPORT = tuple((i,) for i in range(5)) + EDGES


def full_rank(group, missing, types):
    """Find a universally nonzero 4-minor, not a generic matching rank."""
    rows = tuple(i for i in range(5) if i != missing)
    assert all(missing not in SUPPORT[types[j]] for j in group)
    for indices in combinations(group, 4):
        columns = [SUPPORT[types[j]] for j in indices]
        if not any(all(r in c for r, c in zip(order, columns))
                   for order in permutations(rows)):
            continue
        todo = set(rows)
        while todo:
            component = {min(todo)}
            while True:
                more = component.union(*(c for c in columns if component.intersection(c)))
                if more == component:
                    break
                component = more
            todo -= component
            local = [c for c in columns if component.intersection(c)]
            edges = [c for c in local if len(c) == 2]
            # Underlying edges form a subpath. A tree with a singleton
            # has a forced matching; an extra parallel edge leaves a
            # 2x2 determinant of two distinct, strictly ordered marks.
            assert len(local) == len(component)
            assert len(set(edges)) == len(component) - 1
            assert len(edges) in (len(component) - 1, len(component))
        return True
    return False


def layouts(n):
    # There is a required mark on each open cycle edge. Remove one of
    # each to encode it by n-5 extra types. Endpoint types occur at most
    # once; marks on one open edge are indexed in their actual order.
    # The five coordinate-zero sets must all be facets. Checking their
    # rank leaves 140/410 labelled-cycle layouts (no symmetry quotient).
    for extra in combinations_with_replacement(range(10), n - 5):
        if any(extra.count(i) > 1 for i in range(5)):
            continue
        types = tuple(sorted((*range(5, 10), *extra)))
        yield types, all(full_rank(tuple(j for j, t in enumerate(types)
                                        if r not in SUPPORT[t]), r, types)
                         for r in range(5))


def partitions(types):
    n = len(types)
    labels = set(range(n))
    found = set()
    for a, b in combinations(range(5), 2):
        if (b - a) in (1, 4):
            continue
        positive = {j for j, t in enumerate(types) if a in SUPPORT[t]}
        negative = {j for j, t in enumerate(types) if b in SUPPORT[t]}
        free = sorted(labels - positive - negative)
        bridge = next(i for i, e in enumerate(EDGES) if not {a, b}.intersection(e))
        order = [j for t in (bridge, 5 + bridge, (bridge + 1) % 5)
                 for j in free if types[j] == t]
        for size in sorted({4, n - 4}):
            if size < len(positive):
                continue
            for extra in combinations(free, size - len(positive)):
                A = positive | set(extra)
                B = labels - A
                signs = [j in A for j in order]
                if sum(x != y for x, y in zip(signs, signs[1:])) > 1:
                    continue
                # The isolated free coordinate is independent of the bridge.
                # After choosing those free signs, take the coefficient at a
                # large positive and solve for b to vanish at the center.
                if full_rank(tuple(sorted(A)), b, types) and full_rank(tuple(sorted(B)), a, types):
                    found.add(tuple(sorted((tuple(sorted(A)), tuple(sorted(B))))))
    return found


def verify():
    results = []
    for n, expected, lower in ((8, 140, 2), (9, 410, 4)):
        states = 0
        counts = Counter()
        for types, eligible in layouts(n):
            states += 1
            if eligible:
                counts[len(partitions(types))] += 1
        admissible = sum(counts.values())
        passed = admissible - counts[0]
        assert admissible == passed == expected
        assert min(counts) >= lower
        results.append((f"C5/K={n}", states, f"{passed}/{admissible} (100%)",
                        f"min splits={min(counts)}"))
    return results


if __name__ == "__main__":
    for result in verify():
        print(*result)
