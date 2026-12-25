"""Two exact finite enumerators for the five-unit construction puzzle."""
from collections import Counter
from itertools import permutations
from math import factorial
import json
from pathlib import Path

# A terminal is either capped (1) or open ('+'); an ordered pair is a branch unit.
UNITS = {"H": (1, "+"), "C": ("+", "+"), "S": (1, 1), "D": ("+", 1)}
TARGET = (1, ((1, 1), ((1, 1), 1)))
LABELS = "HCSDS"  # H, C, left S, D, right S, in target preorder
EDGES = ((0, 1), (1, 2), (1, 3), (3, 4))

def insert(tree, unit):
    """Replace exactly one open terminal by unit; leave every other node fixed."""
    if tree == "+":
        yield unit
    elif isinstance(tree, tuple):
        left, right = tree
        for new_left in insert(left, unit):
            yield (new_left, right)
        for new_right in insert(right, unit):
            yield (left, new_right)

def joins(tree, unit):
    """Grow at an open terminal or wrap the current root in a new unit."""
    yield from insert(tree, unit)
    yield from insert(unit, tree)

def valid_by_attachments(word):
    states = {UNITS[word[0]]}
    for symbol in word[1:]:
        states = {new for tree in states for new in joins(tree, UNITS[symbol])}
    return TARGET in states

def connected_orders():
    edges = [set(edge) for edge in EDGES]
    for p in permutations(range(5)):
        if all(any({v, other} in edges for other in p[:i])
               for i, v in enumerate(p) if i):
            yield p

def rooted_count(root):
    """Tree hook-length count: ancestor-before-descendant orders."""
    adjacency = {v: set() for v in range(5)}
    for a, b in EDGES:
        adjacency[a].add(b)
        adjacency[b].add(a)
    def visit(v, parent):
        size, product = 1, 1
        for child in adjacency[v] - {parent}:
            child_size, child_product = visit(child, v)
            size += child_size
            product *= child_product
        return size, size * product
    n, product = visit(root, None)
    return factorial(n) // product

def report():
    words = sorted({"".join(p) for p in permutations(LABELS)})
    direct = {w for w in words if valid_by_attachments(w)}
    orders = list(connected_orders())
    fibers = Counter("".join(LABELS[i] for i in p) for p in orders)
    rooted = [rooted_count(i) for i in range(5)]
    assert len(words) == 60
    assert direct == set(fibers)
    assert len(orders) == sum(rooted) == 28
    assert rooted == [3, 12, 3, 8, 2]
    assert [sum(p[0] == i for p in orders) for i in range(5)] == rooted
    assert Counter(fibers.values()) == {1: 12, 2: 8}
    assert Counter(w[0] for w in direct) == {"H": 2, "C": 8, "S": 5, "D": 5}
    return {"target": TARGET, "all_words": len(words), "valid": len(direct),
            "labelled_orders": len(orders), "rooted_counts": rooted,
            "multiplicity_histogram": dict(sorted(Counter(fibers.values()).items())),
            "valid_by_first": {s: sorted(w for w in direct if w[0] == s) for s in "HCSD"},
            "multiplicities": dict(sorted(fibers.items()))}

if __name__ == "__main__":
    print(json.dumps(report(), indent=2))
