"""Exact minimum spanning tree weight, as fast as pure Python allows.

Reads one graph from /input/<id>.in (first line ``n m``, then ``m`` lines
``u v w``) and writes the MST total weight, or -1 when the graph is not
connected, to /output/<id>.out.  Weights reach 2**62 - 1 and the answer
passes 2**63, so everything stays in exact Python integers.

Kruskal's algorithm, with the constant factors squeezed:

* Parsing is one ``data.split()`` plus C-speed ``map(int, ...)`` over
  strided slices.  Endpoints are converted first and an isolated-vertex
  check (two C-built sets) can answer -1 before any of the up-to-19-digit
  weights are converted at all.
* Edges are ordered by ``sorted(range(m), key=ws.__getitem__)``: the sort
  compares the weight ints directly in C, with no tuple per edge.
* Union-find stores the negated component size in the root's parent slot,
  so one list serves as parent and size, and find uses path halving.
  The scan stops the moment the tree has n - 1 edges.
* A dense graph (m > 8n) needs only its lightest few edges: those are
  picked with ``heapq.nsmallest`` over the weights still as decimal
  bytes, zero-padded to a common width so byte order is numeric order.
  Only the weights that enter the tree are ever converted to int.  If
  that subset somehow does not connect the graph, the full sort runs.
"""

import os
from heapq import nsmallest
from itertools import repeat


def kruskal(order, us, vs, ws, n):
    """MST weight scanning edge indices in weight order, or -1."""
    parent = [-1] * n  # root: negated size; otherwise: parent vertex
    total = 0
    taken = 0
    need = n - 1
    for i in order:
        ru = us[i]
        while parent[ru] >= 0:
            p = parent[ru]
            if parent[p] >= 0:
                parent[ru] = parent[p]  # path halving
            ru = p
        rv = vs[i]
        while parent[rv] >= 0:
            p = parent[rv]
            if parent[p] >= 0:
                parent[rv] = parent[p]
            rv = p
        if ru != rv:
            if parent[ru] > parent[rv]:  # smaller component under larger
                ru, rv = rv, ru
            parent[ru] += parent[rv]
            parent[rv] = ru
            total += ws[i]
            taken += 1
            if taken == need:
                return total
    return -1


def solve(data):
    head = data[: data.find(b"\n")].split()
    n = int(head[0])
    m = int(head[1])
    if n == 1:
        return 0
    if m < n - 1:
        return -1
    toks = data.split()
    us = list(map(int, toks[2::3]))
    vs = list(map(int, toks[3::3]))
    if m > 8 * n:
        # Dense: order the lightest edges by their padded decimal bytes
        # and convert only the weights the tree actually uses.
        wsb = toks[4::3]
        padded = list(map(bytes.rjust, wsb, repeat(19), repeat(b"0")))
        parent = [-1] * n
        total = 0
        taken = 0
        need = n - 1
        for i in nsmallest(min(m, 16 * n), range(m), key=padded.__getitem__):
            ru = us[i]
            while parent[ru] >= 0:
                p = parent[ru]
                if parent[p] >= 0:
                    parent[ru] = parent[p]
                ru = p
            rv = vs[i]
            while parent[rv] >= 0:
                p = parent[rv]
                if parent[p] >= 0:
                    parent[rv] = parent[p]
                rv = p
            if ru != rv:
                if parent[ru] > parent[rv]:
                    ru, rv = rv, ru
                parent[ru] += parent[rv]
                parent[rv] = ru
                total += int(wsb[i])
                taken += 1
                if taken == need:
                    return total
        # The lightest subset did not connect the graph; fall through
        # to the full sort below.
    elif len(set(us).union(vs)) < n:
        return -1  # some vertex is on no edge
    ws = list(map(int, toks[4::3]))
    return kruskal(sorted(range(m), key=ws.__getitem__), us, vs, ws, n)


def main():
    in_dir = os.environ.get("MAKEFUN_INPUT_DIR", "/input")
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    name = os.listdir(in_dir)[0]
    with open(os.path.join(in_dir, name), "rb") as f:
        data = f.read()
    ans = solve(data)
    out_name = name[:-3] + ".out" if name.endswith(".in") else name + ".out"
    with open(os.path.join(out_dir, out_name), "w") as f:
        f.write(str(ans))
        f.write("\n")


if __name__ == "__main__":
    main()
