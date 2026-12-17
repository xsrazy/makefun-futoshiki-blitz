"""Futoshiki Blitz solver.

Reads a batch of Futoshiki puzzles from the single file in /input and
writes the solved grids to the matching file in /output. When no input
file exists it falls back to stdin/stdout for local sample checks.

Method: bitmask domains per cell, queue-driven propagation (singleton
removal from row/column peers plus inequality bound pruning through
empty cells), hidden singles in dirty rows/columns via a ones/twos bit
trick, and MRV branching with dynamic-degree tie-breaking. Value order
is descending on inequality-heavy puzzles and ascending otherwise,
which is what won the head-to-head benchmark against the plain
queue-propagation variant.
"""

import os
import sys

_cache = {}


def _tables(n):
    t = _cache.get(n)
    if t is None:
        peers = []
        units = []
        for r in range(n):
            units.append(tuple(r * n + c for c in range(n)))
        for c in range(n):
            units.append(tuple(r * n + c for r in range(n)))
        for r in range(n):
            for c in range(n):
                peers.append(tuple(
                    [r * n + cc for cc in range(n) if cc != c] +
                    [rr * n + c for rr in range(n) if rr != r]
                ))
        unit_mask = tuple(
            (1 << r) | (1 << (n + c)) for r in range(n) for c in range(n)
        )
        t = (tuple(peers), tuple(units), unit_mask)
        _cache[n] = t
    return t


def solve_one(n, givens, ineq):
    peers, units, unit_mask = _tables(n)
    nn = n * n
    full = (1 << n) - 1
    dom = [full] * nn
    greater = [[] for _ in range(nn)]
    smaller = [[] for _ in range(nn)]
    for a, b in ineq:
        greater[a].append(b)
        smaller[b].append(a)
    greater = [tuple(x) for x in greater]
    smaller = [tuple(x) for x in smaller]
    # Benchmarked: descending value order wins on inequality-heavy /
    # few-given puzzles, ascending wins on given-heavy ones.
    desc = len(ineq) >= 25 or sum(1 for v in givens if v) <= 8
    stack = []
    seen = bytearray(nn)
    for i, v in enumerate(givens):
        if v:
            dom[i] = 1 << (v - 1)
            seen[i] = 1
            stack.append(i)
    for a, b in ineq:
        if not seen[a]:
            seen[a] = 1
            stack.append(a)
        if not seen[b]:
            seen[b] = 1
            stack.append(b)

    def propagate(dom, stack, dirty):
        inq = bytearray(nn)
        for i in stack:
            inq[i] = 1
        while True:
            while stack:
                i = stack.pop()
                inq[i] = 0
                d = dom[i]
                if not d:
                    return False
                if d & (d - 1) == 0:
                    nd = ~d
                    for p in peers[i]:
                        pd = dom[p]
                        if pd & d:
                            pd &= nd
                            if not pd:
                                return False
                            dom[p] = pd
                            dirty |= unit_mask[p]
                            if not inq[p]:
                                inq[p] = 1
                                stack.append(p)
                if greater[i]:
                    keep = ~(((d & -d) << 1) - 1)
                    for j in greater[i]:
                        jd = dom[j]
                        nj = jd & keep
                        if nj != jd:
                            if not nj:
                                return False
                            dom[j] = nj
                            dirty |= unit_mask[j]
                            if not inq[j]:
                                inq[j] = 1
                                stack.append(j)
                if smaller[i]:
                    keep = (1 << (d.bit_length() - 1)) - 1
                    for j in smaller[i]:
                        jd = dom[j]
                        nj = jd & keep
                        if nj != jd:
                            if not nj:
                                return False
                            dom[j] = nj
                            dirty |= unit_mask[j]
                            if not inq[j]:
                                inq[j] = 1
                                stack.append(j)
            # Hidden singles in dirty units only: a value that fits in
            # exactly one cell of a row/column must go there. The
            # ones/twos bit trick finds such values in one pass.
            scan = dirty
            dirty = 0
            changed = False
            while scan:
                lb = scan & -scan
                scan ^= lb
                unit = units[lb.bit_length() - 1]
                once = 0
                twice = 0
                for i in unit:
                    d = dom[i]
                    twice |= once & d
                    once |= d
                if once != full:
                    return False
                hs = once & ~twice
                while hs:
                    bit = hs & -hs
                    hs ^= bit
                    for i in unit:
                        if dom[i] & bit:
                            if dom[i] != bit:
                                dom[i] = bit
                                changed = True
                                dirty |= unit_mask[i]
                                if not inq[i]:
                                    inq[i] = 1
                                    stack.append(i)
                            break
            if not changed:
                return True

    def search(dom):
        # MRV, ties broken by most unsolved peers (dynamic degree).
        best_cnt = n + 1
        cands = []
        for i, d in enumerate(dom):
            c = d.bit_count()
            if 1 < c < best_cnt:
                best_cnt = c
                cands = [i]
            elif c == best_cnt:
                cands.append(i)
        if not cands:
            return dom
        best = cands[0]
        if len(cands) > 1:
            best_deg = -1
            for i in cands:
                deg = 0
                for p in peers[i]:
                    pd = dom[p]
                    if pd & (pd - 1):
                        deg += 1
                if deg > best_deg:
                    best_deg = deg
                    best = i
        bits = []
        d = dom[best]
        while d:
            bit = d & -d
            d ^= bit
            bits.append(bit)
        if desc:
            bits.reverse()
        for bit in bits:
            nd = dom[:]
            nd[best] = bit
            if propagate(nd, [best], unit_mask[best]):
                r = search(nd)
                if r is not None:
                    return r
        return None

    if not propagate(dom, stack, (1 << (2 * n)) - 1):
        return dom
    r = search(dom)
    return r if r is not None else dom


def solve_bytes(data):
    nums = list(map(int, data.split()))
    if not nums:
        return b""
    t = nums[0]
    pos = 1
    out = []
    for _ in range(t):
        n = nums[pos]
        k = nums[pos + 1]
        pos += 2
        givens = nums[pos:pos + n * n]
        pos += n * n
        ineq = []
        for _ in range(k):
            r1, c1, r2, c2 = nums[pos:pos + 4]
            pos += 4
            ineq.append((r1 * n + c1, r2 * n + c2))
        dom = solve_one(n, givens, ineq)
        for r in range(n):
            out.append(" ".join(str(dom[r * n + c].bit_length()) for c in range(n)))
    return ("\n".join(out) + "\n").encode()


def main():
    try:
        names = sorted(x for x in os.listdir("/input") if x.endswith(".in"))
    except OSError:
        names = []
    if names:
        os.umask(0o022)
        for name in names:
            with open("/input/" + name, "rb") as f:
                data = f.read()
            out_path = "/output/" + name[:-3] + ".out"
            with open(out_path, "wb") as f:
                f.write(solve_bytes(data))
            os.chmod(out_path, 0o644)
    else:
        data = sys.stdin.buffer.read()
        if data.strip():
            sys.stdout.buffer.write(solve_bytes(data))


if __name__ == "__main__":
    main()
