"""Minimum spanning tree weight, as fast as plain Python allows.

Kruskal with union-find (union by size, path halving). Two edge orderings,
picked by average bytes per edge in the input file:

- Large weights (the usual case): every edge is packed into one integer,
  (w << 32) | (u << 16) | v, so the built-in sort orders edges by weight
  with plain integer compares and the scan unpacks u/v with shifts.
  Vertex ids fit in 16 bits because n <= 50,000 < 65,536, and the weight
  stays exact (arbitrary precision), so totals past 2**63 are fine.
- Small weights (short lines): sorting edge indices by weight through
  list.__getitem__ beats packing, because the sort keys are small ints
  with many repeats.

Parsing is one bytes.split plus map(int, ...), both C loops. The answer
is -1 when fewer than n-1 edges join distinct components (a single
vertex needs 0 edges and answers 0).
"""

from os import _exit, listdir


def main():
    name = listdir("/input")[0]
    with open("/input/" + name, "rb") as f:
        data = f.read()
    toks = data.split()
    nums = list(map(int, toks))
    n = nums[0]
    parent = list(range(n))
    size = [1] * n
    total = 0
    taken = 0
    need = n - 1
    if nums[1] < need:
        # Fewer edges than a spanning tree needs: disconnected for sure,
        # so skip the sort and the scan entirely.
        pass
    elif len(data) < 17 * nums[1]:
        us = nums[2::3]
        vs = nums[3::3]
        ws = nums[4::3]
        for i in sorted(range(len(ws)), key=ws.__getitem__):
            u = us[i]
            v = vs[i]
            ru = u
            while parent[ru] != ru:
                parent[ru] = parent[parent[ru]]
                ru = parent[ru]
            rv = v
            while parent[rv] != rv:
                parent[rv] = parent[parent[rv]]
                rv = parent[rv]
            if ru != rv:
                if size[ru] < size[rv]:
                    ru, rv = rv, ru
                parent[rv] = ru
                size[ru] += size[rv]
                total += ws[i]
                taken += 1
                if taken == need:
                    break
    else:
        it = iter(nums[2:])
        edges = [(w << 32) | (u << 16) | v for u, v, w in zip(it, it, it)]
        edges.sort()
        for e in edges:
            u = (e >> 16) & 65535
            v = e & 65535
            ru = u
            while parent[ru] != ru:
                parent[ru] = parent[parent[ru]]
                ru = parent[ru]
            rv = v
            while parent[rv] != rv:
                parent[rv] = parent[parent[rv]]
                rv = parent[rv]
            if ru != rv:
                if size[ru] < size[rv]:
                    ru, rv = rv, ru
                parent[rv] = ru
                size[ru] += size[rv]
                total += e >> 32
                taken += 1
                if taken == need:
                    break
    ans = total if taken == need else -1
    out = open("/output/" + name[:-2] + "out", "w")
    out.write(str(ans))
    out.close()
    # The answer is written and closed; skip interpreter teardown so the
    # timed run does not pay to deallocate the token/edge lists.
    _exit(0)


main()
