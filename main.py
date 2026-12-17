import os
import sys

# Futoshiki Blitz solver.
#
# Domains are bitmasks (bit v-1 set <=> value v still possible).
# Propagation is queue-driven: a singleton leaves its row and column,
# and each inequality a < b trims a below b's largest value and b above
# a's smallest value. A peer removal only re-queues the peer when it
# creates a singleton or moves a bound -- a middle value vanishing can
# propagate nothing further.
#
# On top of that, hidden singles: in any row or column a value that
# fits in exactly one cell is assigned there. Only units whose cells
# changed since the last check are re-examined (dirty-unit tracking),
# which keeps the check cheap deep in the search tree. Hidden singles
# cut the node count by an order of magnitude on minimal-clue puzzles.
#
# Branching picks the cell with fewest values left (MRV); scanning in
# decreasing inequality-degree order makes the first minimum found the
# highest-degree one, and the scan stops at the first 2-value cell.
# Values are tried largest first (measured faster on the practice
# batch: 139 search nodes against 215 ascending).

POP = [bin(m).count("1") for m in range(256)]
MINV = [0] * 256
MAXV = [0] * 256
for _m in range(1, 256):
    MINV[_m] = (_m & -_m).bit_length()
    MAXV[_m] = _m.bit_length()
ABOVE = [0xFF << v & 0xFF for v in range(9)]  # ABOVE[v]: values > v
BELOW = [(1 << (v - 1)) - 1 if v else 0 for v in range(9)]  # values < v

STRUCTS = {}


def structs_for(n):
    got = STRUCTS.get(n)
    if got is None:
        peers = []
        for r in range(n):
            for c in range(n):
                ps = [r * n + cc for cc in range(n) if cc != c]
                ps += [rr * n + c for rr in range(n) if rr != r]
                peers.append(tuple(ps))
        units = [tuple(r * n + c for c in range(n)) for r in range(n)]
        units += [tuple(r * n + c for r in range(n)) for c in range(n)]
        unit_mask = tuple((1 << (i // n)) | (1 << (n + i % n))
                          for i in range(n * n))
        got = (tuple(peers), tuple(units), unit_mask)
        STRUCTS[n] = got
    return got


def solve(n, givens, ineqs):
    nn = n * n
    full = (1 << n) - 1
    dom0 = [full] * nn
    for i, g in enumerate(givens):
        if g:
            dom0[i] = 1 << (g - 1)
    # less[x]: cells y with x < y. greater[x]: cells y with x > y.
    less = [[] for _ in range(nn)]
    greater = [[] for _ in range(nn)]
    deg = [0] * nn
    for a, b in ineqs:
        less[a].append(b)
        greater[b].append(a)
        deg[a] += 1
        deg[b] += 1
    peers, units, unit_mask = structs_for(n)
    order = sorted(range(nn), key=lambda i: -deg[i])
    pop = POP
    minv = MINV
    maxv = MAXV
    above = ABOVE
    below = BELOW

    def propagate(dom, stack):
        """Apply singleton and inequality-bound rules to a fixed point.
        Returns a bitmask of units whose cells changed, or -1 on a
        contradiction."""
        dirty = 0
        while stack:
            x = stack.pop()
            dx = dom[x]
            if dx & (dx - 1) == 0:
                for p in peers[x]:
                    dp = dom[p]
                    if dp & dx:
                        ndp = dp & ~dx
                        if ndp == 0:
                            return -1
                        dom[p] = ndp
                        dirty |= unit_mask[p]
                        if (ndp & (ndp - 1) == 0 or dx == (dp & -dp)
                                or dx == (1 << (dp.bit_length() - 1))):
                            stack.append(p)
            bound = above[minv[dx]]
            for y in less[x]:
                dy = dom[y]
                ny = dy & bound
                if ny != dy:
                    if ny == 0:
                        return -1
                    dom[y] = ny
                    dirty |= unit_mask[y]
                    stack.append(y)
            bound = below[maxv[dx]]
            for y in greater[x]:
                dy = dom[y]
                ny = dy & bound
                if ny != dy:
                    if ny == 0:
                        return -1
                    dom[y] = ny
                    dirty |= unit_mask[y]
                    stack.append(y)
        return dirty

    def hidden_singles(dom, dirty):
        """Assign values that fit in exactly one cell of a dirty unit.
        Returns (stack of assigned cells, their unit mask), or None on
        a contradiction (a value fits nowhere in its unit)."""
        stack = []
        extra = 0
        while dirty:
            low = dirty & -dirty
            dirty ^= low
            unit = units[low.bit_length() - 1]
            seen = 0
            twice = 0
            for i in unit:
                d = dom[i]
                twice |= seen & d
                seen |= d
            if seen != full:
                return None
            singles = seen & ~twice
            while singles:
                bit = singles & -singles
                singles ^= bit
                for i in unit:
                    if dom[i] & bit:
                        if dom[i] != bit:
                            dom[i] = bit
                            stack.append(i)
                            extra |= unit_mask[i]
                        break
        return stack, extra

    def search(dom, stack, dirty):
        while True:
            changed = propagate(dom, stack)
            if changed < 0:
                return None
            dirty |= changed
            got = hidden_singles(dom, dirty)
            if got is None:
                return None
            stack, dirty = got
            if not stack:
                break
        best = -1
        best_pop = 9
        for i in order:
            d = dom[i]
            if d & (d - 1):
                p = pop[d]
                if p < best_pop:
                    best_pop = p
                    best = i
                    if p == 2:
                        break
        if best < 0:
            return dom
        d = dom[best]
        while d:
            bit = 1 << (d.bit_length() - 1)  # largest value first
            d ^= bit
            nd = dom[:]
            nd[best] = bit
            got = search(nd, [best], unit_mask[best])
            if got is not None:
                return got
        return None

    # Seed: givens (singletons) and every cell in an inequality --
    # even a full domain trims the other end's extreme value.
    seed = [i for i, g in enumerate(givens) if g]
    seen = set(seed)
    for a, b in ineqs:
        if a not in seen:
            seen.add(a)
            seed.append(a)
        if b not in seen:
            seen.add(b)
            seed.append(b)
    solved = search(dom0, seed, (1 << (2 * n)) - 1)
    return [maxv[d] for d in solved]


def main():
    in_dir = os.environ.get("MAKEFUN_INPUT_DIR", "/input")
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    try:
        names = [f for f in os.listdir(in_dir) if f.endswith(".in")]
    except OSError:
        names = []
    if names:
        name = names[0]
        with open(os.path.join(in_dir, name), "rb") as fh:
            data = fh.read()
    else:
        name = "stdin.in"
        data = sys.stdin.buffer.read()
    nums = list(map(int, data.split()))
    pos = 1
    out_lines = []
    for _ in range(nums[0]):
        n = nums[pos]
        k = nums[pos + 1]
        pos += 2
        nn = n * n
        givens = nums[pos:pos + nn]
        pos += nn
        ineqs = []
        for _ in range(k):
            r1, c1, r2, c2 = nums[pos:pos + 4]
            pos += 4
            ineqs.append((r1 * n + c1, r2 * n + c2))
        grid = solve(n, givens, ineqs)
        for r in range(n):
            out_lines.append(" ".join(map(str, grid[r * n:(r + 1) * n])))
    text = "\n".join(out_lines) + "\n"
    if names:
        os.makedirs(out_dir, exist_ok=True)
        with open(os.path.join(out_dir, name[:-3] + ".out"), "w") as fh:
            fh.write(text)
    else:
        sys.stdout.write(text)


if __name__ == "__main__":
    main()
