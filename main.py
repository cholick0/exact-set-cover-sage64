"""Exact minimum set cover for batches of small instances.

Method: reduce the family (drop empty, duplicate and dominated subsets),
take a greedy cover as an upper bound and a packing bound as a lower
bound, then run iterative-deepening decision searches for a cover with
that many subsets, one more, and so on.  Each search branches on the
uncovered element contained in the fewest subsets, tries the subsets
covering it from largest gain down, and skips a subset whose newly
covered elements are already covered by an earlier candidate.

The pruning bound is the sum of the d largest gains (newly covered
elements) over all subsets: if even those cannot reach the number of
uncovered elements, d subsets cannot suffice.  Gains for every subset
are maintained packed one byte per subset in a single integer (SWAR),
so the bound is a few big-integer operations instead of a scan over
all subsets at every node.

Input/output follow the grader: one file in /input/<id>.in, the answer
in /output/<id>.out.  With no such file, standard input/output are used
so the sample from the brief can be checked locally.
"""

from os import listdir
from sys import stdin, stdout


def solve_one(universe_size, subsets):
    """Minimum number of subsets covering the universe, or -1."""
    if universe_size == 0:
        return 0
    full = (1 << universe_size) - 1
    masks = list({mask for mask in subsets if mask})
    covered = 0
    for mask in masks:
        covered |= mask
    if covered != full:
        return -1
    if full in masks:
        return 1

    # Largest first; a subset contained in an earlier one is never
    # needed in a minimum cover.
    masks.sort(key=int.bit_count, reverse=True)
    kept = []
    for mask in masks:
        for other in kept:
            if mask & ~other == 0:
                break
        else:
            kept.append(mask)
    masks = kept
    sizes = [mask.bit_count() for mask in masks]
    max_size = sizes[0]

    # Subsets containing each element, and the conflict mask of an
    # element: every element sharing a subset with it.
    containing = [[] for _ in range(universe_size)]
    conflict = [0] * universe_size
    for index, mask in enumerate(masks):
        rest = mask
        while rest:
            bit = rest & -rest
            element = bit.bit_length() - 1
            containing[element].append(index)
            conflict[element] |= mask
            rest ^= bit
    # Rarest elements first: they branch least and pack best.
    order = sorted(range(universe_size), key=lambda e: len(containing[e]))
    ordered_bits = [1 << element for element in order]
    ordered_conflicts = [conflict[element] for element in order]
    ordered_pairs = list(zip(order, ordered_bits))

    # Greedy upper bound.
    uncovered = full
    upper = 0
    while uncovered:
        gains = [(mask & uncovered).bit_count() for mask in masks]
        uncovered &= ~masks[gains.index(max(gains))]
        upper += 1

    # Packing lower bound: greedily pick uncovered elements no two of
    # which share a subset; each picked element needs its own subset.
    lower = -(-universe_size // max_size)
    remaining = full
    packing = 0
    for bit, blocked in zip(ordered_bits, ordered_conflicts):
        if remaining & bit:
            packing += 1
            remaining &= ~blocked
            if not remaining:
                break
    if packing > lower:
        lower = packing
    if lower >= upper:
        return upper

    # Packed gains: byte j of the integer is the current gain of
    # subset j.  Taking a subset subtracts, for each element it newly
    # covers, a packed vector with a 1 in the byte of every subset
    # containing that element.  No byte can borrow from its neighbour
    # because a gain never drops below zero.
    count = len(masks)
    packed = 0
    for index, size in enumerate(sizes):
        packed |= size << (8 * index)
    decrement = []
    for element in range(universe_size):
        vector = 0
        for index in containing[element]:
            vector |= 1 << (8 * index)
        decrement.append(vector)
    ones = ((1 << (8 * count)) - 1) // 255
    high_bits = 128 * ones
    thresholds = [t * ones for t in range(max_size + 1)]

    failed = {}

    def search(uncovered, budget, packed_gains):
        """Can `uncovered` be covered with at most `budget` subsets?"""
        if not uncovered:
            return True
        if budget == 0:
            return False
        left = uncovered.bit_count()
        if left > budget * max_size:
            return False
        if budget == 1:
            for mask, size in zip(masks, sizes):
                if size < left:
                    break
                if uncovered & ~mask == 0:
                    return True
            return False
        if failed.get(uncovered, -1) >= budget:
            return False

        # Sum of the `budget` largest gains, from the packed bytes.
        # For a threshold t, ((packed | high) - t*ones) & high has the
        # high bit of byte j set exactly when gain j >= t, so its bit
        # count is how many subsets gain at least t.  Walking t down,
        # the top-budget sum is the counts above the budget-th gain
        # plus budget times that gain.
        flagged = packed_gains | high_bits
        total = 0
        for t in range(max_size, 0, -1):
            reaching = ((flagged - thresholds[t]) & high_bits).bit_count()
            if reaching >= budget:
                total += budget * t
                break
            total += reaching
            if total >= left:
                break
        if total < left:
            failed[uncovered] = budget
            return False

        # Branch on the rarest uncovered element: every cover uses at
        # least one of the subsets containing it.
        for element, bit in ordered_pairs:
            if uncovered & bit:
                break
        candidates = sorted(
            [((packed_gains >> (8 * index)) & 255, index)
             for index in containing[element]]
        )
        tried = []
        for gain, index in reversed(candidates):
            if left - gain > (budget - 1) * max_size:
                break
            mask = masks[index]
            newly = mask & uncovered
            if any(newly & ~earlier == 0 for earlier in tried):
                continue
            tried.append(newly)
            child = uncovered & ~mask
            if child and budget > 2:
                child_gains = packed_gains
                rest = newly
                while rest:
                    bit = rest & -rest
                    child_gains -= decrement[bit.bit_length() - 1]
                    rest ^= bit
            else:
                child_gains = 0
            if search(child, budget - 1, child_gains):
                return True
        failed[uncovered] = budget
        return False

    for budget in range(lower, upper):
        if search(full, budget, packed):
            return budget
    return upper


def solve(data):
    numbers = iter(map(int, data.split()))
    total = next(numbers, 0)
    answers = []
    for _ in range(total):
        universe_size = next(numbers)
        subset_count = next(numbers)
        subsets = []
        for _ in range(subset_count):
            mask = 0
            for _ in range(next(numbers)):
                mask |= 1 << next(numbers)
            subsets.append(mask)
        answers.append(str(solve_one(universe_size, subsets)))
    return "\n".join(answers) + ("\n" if answers else "")


def main():
    try:
        names = [name for name in listdir("/input") if name.endswith(".in")]
    except OSError:
        names = []
    if names:
        name = sorted(names)[0]
        with open("/input/" + name, "rb") as handle:
            data = handle.read()
        with open("/output/" + name[:-3] + ".out", "w") as handle:
            handle.write(solve(data))
    else:
        stdout.write(solve(stdin.buffer.read()))


if __name__ == "__main__":
    main()
