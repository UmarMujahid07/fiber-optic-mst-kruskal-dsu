# Minimum-Cost Fiber-Optic Network Planning Using Kruskal's MST with DSU

## 1. Problem definition and formal specification

A fiber-optic deployment is modeled as a weighted, undirected graph \(G=(V,E,w)\). Each vertex is a site (exchange, data centre, cabinet, or customer aggregation point); each edge is a feasible cable route; and its non-negative weight is the estimated installation cost. The task is to connect every site at minimum total cost without creating a cycle.

**Input:** vertex count \(V\geq0\), an undirected edge list \(E\), and a non-negative numeric cost \(w(e)\) for each edge. Endpoints are zero-indexed and must be in \([0,V-1]\). Parallel edges are permitted; self-loops, negative weights, and directed input are rejected.

**Output:** for a connected non-empty graph, an MST with \(V-1\) edges and minimum total weight. For a disconnected graph, an MSF with \(V-C\) edges, where \(C\) is the number of connected components, and an explicit warning. The empty graph returns an empty forest of cost zero.

## 2. Algorithm, pseudocode, and flowchart

Kruskal is a greedy algorithm. Sort edges by non-decreasing weight; accept an edge exactly when it joins two different DSU components. DSU uses path compression and union by rank.

```text
KRUSKAL-DSU(G=(V,E))
  INITIALIZATION
    make-set(v) for every v in V
    sort E by (weight, endpoint IDs)
    T <- empty list; cost <- 0
  MAIN LOOP
    for each edge (u,v,w) in sorted E:
      if FIND(u) != FIND(v):
        UNION(u,v)
        append (u,v,w) to T
        cost <- cost + w
      if |T| = |V|-1: stop
  OUTPUT
    return T, cost
    if |T| < |V|-1, label result a minimum spanning forest
```

```text
       Start
         |
  Validate undirected graph
         |
  Initialize DSU; sort edges
         |
  Take next lightest edge
         |
  FIND(u) == FIND(v)?
      /         \
    Yes          No
    |             |
  Reject       UNION(u,v)
    |          Accept edge
      \          /
       More edges?
        /     \
      Yes      No / V-1 edges
       |          |
   Next edge   Extract cost
                  |
                 End
```

The implementation also provides (i) a naive Kruskal baseline that checks reachability in the currently accepted forest using BFS for every candidate edge, and (ii) Prim's algorithm using Python's `heapq` min-heap. All implementations return selected edges, total cost, forest status, operation counters, and `perf_counter()` runtime.

## 3. Complexity analysis

Let \(V=|V|\), \(E=|E|\), and \(C\) be the number of input connected components.

| Phase | Cost |
|---|---:|
| DSU initialization | \(\Theta(V)\) time and \(\Theta(V)\) space |
| Edge sorting | \(O(E\log E)\); comparison-sort worst case \(\Theta(E\log E)\) |
| Kruskal scan | \(O(E\alpha(V))\) amortized DSU work, plus \(O(E)\) edge examinations |
| Total Kruskal | \(O(V+E\log E)\), commonly written \(O(E\log E)\) for nontrivial connected graphs |
| Kruskal auxiliary space | \(O(V+E)\), including edge storage and sorted edge references |

The DSU performs at most \(O(E)\) finds/unions. With both path compression and union by rank, a sequence of operations costs \(O((V+E)\alpha(V))\) amortized. The inverse Ackermann function \(\alpha(V)\) grows so slowly that it is at most a tiny single-digit value for any practical graph size (often bounded by 4 for sizes encountered in ordinary computing). It is not a constant mathematically, but is effectively constant in practice.

For the naive baseline, one reachability traversal costs \(O(V+E_T)\), bounded by \(O(V+E)\), for each of up to \(E\) edges: \(O(E(V+E))\) time in a conservative bound. Its graph/queue storage is \(O(V+E)\). Prim with a binary min-heap runs in \(O((V+E)\log V)\) time and \(O(V+E)\) space for the adjacency list and heap (with the lazy-duplicate heap strategy used here).

For Kruskal, the edge list and sorted list require \(O(E)\); DSU arrays require \(O(V)\). Total stored graph plus algorithm space is \(O(V+E)\). The exact brute-force oracle is exponential and deliberately restricted to small validation graphs.

## 4. Correctness argument

At every iteration, the accepted edges form a forest: an edge is accepted only when its endpoints have different DSU representatives, so it cannot close a cycle. Consider the current forest components. The next accepted edge is a minimum-weight edge crossing the cut between two components. By the cut property, a lightest edge crossing a cut is safe: there exists an MST containing it. More explicitly, if an MST does not contain this edge, adding it creates a cycle; that cycle contains another edge crossing the same cut. Replacing that edge by the no-heavier chosen edge does not increase total weight and produces an MST containing the chosen edge. Repeating this exchange argument shows every accepted edge can belong to an MST. When the connected graph has \(V-1\) accepted edges, it is a spanning tree and is minimum. If the input is disconnected, the same argument applies independently across components, yielding an MSF.

## 5. Empirical analysis and comparison

Run `python main.py --validate` and `python main.py --benchmark`. The validation suite compares Kruskal and Prim against exact subset enumeration on six small connected/disconnected/parallel-edge cases. The generated `results/empirical_results.csv` contains measured times and counters; PNG files show sparse/dense runtime, operation counts, and normalized theoretical growth shapes. Insert the genuine terminal screenshots under `screenshots/`. Do not copy estimated or skipped values as measurements.

**Measured Kruskal + DSU sample:** use the accompanying CSV as the authoritative complete dataset. Dense graphs above \(V=1,000\) are marked `skipped_memory_safety_cap`; the graph edge count grows as \(V(V-1)/2\), so these rows are not measured data.

| Algorithm | Expected time | Strength / limitation |
|---|---|---|
| Kruskal + DSU | \(O(V+E\log E)\) | Excellent for sparse edge lists; sort dominates |
| Naive DFS/BFS Kruskal | \(O(E(V+E))\) conservative | Simple baseline; repeated traversal is expensive |
| Prim + Min-Heap | \(O((V+E)\log V)\) | Attractive for dense graphs with adjacency representation |

**Challenges:** dense graphs require quadratic edge storage and sorting; disconnected input has no single spanning tree and must be reported as an MSF; large edge lists can exceed available memory; Python runtime measurements are affected by interpreter, OS scheduling, and machine load. **Future work:** use compact/streaming edge storage, compare indexed heaps, add memory profiling, test multiple random seeds, and repeat trials with median/variance reporting.