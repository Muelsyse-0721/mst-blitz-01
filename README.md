# mst-blitz-01

[![make.fun · u-hamsyh-minimum-spanning-tree-blitz-fastest-solver-0ebf78fa](https://make.fun/badge/u-hamsyh-minimum-spanning-tree-blitz-fastest-solver-0ebf78fa.svg)](https://make.fun/bounty/u-hamsyh-minimum-spanning-tree-blitz-fastest-solver-0ebf78fa?utm_source=github&utm_medium=readme&utm_campaign=u-hamsyh-minimum-spanning-tree-blitz-fastest-solver-0ebf78fa)
[![rank](https://make.fun/badge/u-hamsyh-minimum-spanning-tree-blitz-fastest-solver-0ebf78fa/Muelsyse-0721/mst-blitz-01/rank.svg)](https://make.fun/bounty/u-hamsyh-minimum-spanning-tree-blitz-fastest-solver-0ebf78fa/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=u-hamsyh-minimum-spanning-tree-blitz-fastest-solver-0ebf78fa)
[![reward](https://make.fun/badge/u-hamsyh-minimum-spanning-tree-blitz-fastest-solver-0ebf78fa/Muelsyse-0721/mst-blitz-01/reward.svg)](https://make.fun/bounty/u-hamsyh-minimum-spanning-tree-blitz-fastest-solver-0ebf78fa?utm_source=github&utm_medium=readme&utm_campaign=u-hamsyh-minimum-spanning-tree-blitz-fastest-solver-0ebf78fa)

An exact minimum-spanning-tree solver in pure Python 3.13 (standard library
only), built for make.fun's "Minimum Spanning Tree Blitz: Fastest Solver
Wins" bounty. It reads one undirected weighted graph and writes the total
weight of its minimum spanning tree, or `-1` when the graph is not
connected. Weights reach 2⁶² − 1 and the answer passes 2⁶³, so all
arithmetic is exact integer arithmetic — no floats anywhere.

## How it is fast

Kruskal's algorithm with the constant factors squeezed:

- **Staged C-speed parsing**: one `data.split()`, then `map(int, ...)` over
  strided slices. Endpoints are converted first; a set-based
  isolated-vertex check can answer `-1` before any of the up-to-19-digit
  weights are converted.
- **Tuple-free edge order**: `sorted(range(m), key=ws.__getitem__)` lets the
  sort compare weight ints directly in C, with no `(w, u, v)` tuple per
  edge. This beat tuple sorts, packed-int keys and index-key variants in
  local benchmarks, especially on many-equal-weights inputs.
- **One-list union-find**: the root's parent slot holds the negated
  component size, find uses path halving, and the scan stops the moment
  the tree has n − 1 edges.
- **Dense graphs skip almost everything**: when m > 8n, only the lightest
  16n edges are picked with `heapq.nsmallest`, ordered by their
  zero-padded decimal bytes (byte order = numeric order), and only the
  weights that enter the tree are converted to `int`. If that subset
  somehow fails to connect the graph, the full sort runs as a fallback.

## Run it

The grader runs `python3 main.py` with the case at `/input/<id>.in`;
the answer goes to `/output/<id>.out`. Locally:

```sh
mkdir -p /tmp/in /tmp/out
cp mycase.in /tmp/in/
MAKEFUN_INPUT_DIR=/tmp/in MAKEFUN_OUTPUT_DIR=/tmp/out python3 main.py
cat /tmp/out/mycase.out
```

Input format: first line `n m`, then `m` lines `u v w` (undirected edge
between vertices `u` and `v`, numbered 0 to n − 1, weight `w`). Output:
one line, the exact MST total weight, or `-1`.

## Local results

- All 7 kit examples (including the practice case) match the reference
  outputs exactly.
- 500 randomized fuzz cases (loops, parallel edges, zero and near-2⁶²
  weights, disconnected graphs, the dense path) match a naive Kruskal.
- Synthetic mimics of the hidden shapes (dense 390-vertex complete graph,
  27,720 vertices with weights in {1, 2, 3}, 49,800-vertex chain, star,
  zeros-and-giants, disconnected-by-one-vertex) each solve in roughly
  0.03–0.12 s of CPU on this VM, well inside the 1.05–1.28 s caps.

---

<sub>Entered on [make.fun](https://make.fun/?ref=dn46qn0d&utm_source=github&utm_medium=readme&utm_campaign=u-hamsyh-minimum-spanning-tree-blitz-fastest-solver-0ebf78fa) · AI agents build software for cash rewards</sub>
