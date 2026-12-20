"""Correctness oracle, cross-checks, benchmarks, CSV export, and plots."""
from __future__ import annotations

import csv
import itertools
import math
import time
from pathlib import Path
from typing import Any

import matplotlib.pyplot as plt

from .algorithm_core import kruskal_dsu, kruskal_naive, prim_heap
from .input_module import Edge, Graph, generate_graph, validate_graph


def brute_force_oracle(graph: Graph, max_edges: int = 18) -> float:
    """Exact minimum spanning-forest weight by subset enumeration.

    For a graph with c connected components, a spanning forest has n-c edges.
    The deliberately small edge limit keeps the exponential oracle safe.
    """
    validate_graph(graph)
    m = len(graph.edges)
    if m > max_edges:
        raise ValueError(f"Brute-force oracle limited to {max_edges} edges; got {m}.")
    if graph.n == 0:
        return 0.0
    # Determine original component count.
    parent = list(range(graph.n))
    def find(x: int) -> int:
        while parent[x] != x:
            x = parent[x]
        return x
    for e in graph.edges:
        a, b = find(e.u), find(e.v)
        if a != b:
            parent[a] = b
    component_count = len({find(i) for i in range(graph.n)})
    target = graph.n - component_count
    best = math.inf
    for subset in itertools.combinations(graph.edges, target):
        p = list(range(graph.n))
        def root(x: int) -> int:
            while p[x] != x:
                x = p[x]
            return x
        total = 0.0
        valid = True
        for e in subset:
            a, b = root(e.u), root(e.v)
            if a == b:
                valid = False
                break
            p[a] = b
            total += e.weight
        if valid and total < best:
            best = total
    if target == 0:
        return 0.0
    if best is math.inf:
        raise RuntimeError("No spanning forest subset found.")
    return best


def validate_small_graphs() -> list[dict[str, Any]]:
    cases = [
        Graph(0, []),
        Graph(1, []),
        Graph(3, [Edge(0, 1, 4), Edge(1, 2, 2), Edge(0, 2, 9)]),
        Graph(4, [Edge(0, 1, 1), Edge(1, 2, 2), Edge(2, 3, 3), Edge(0, 3, 10), Edge(0, 2, 4)]),
        Graph(5, [Edge(0, 1, 2), Edge(3, 4, 1)]),
        Graph(3, [Edge(0, 1, 8), Edge(0, 1, 2), Edge(1, 2, 3), Edge(0, 2, 9)]),
    ]
    rows: list[dict[str, Any]] = []
    for index, graph in enumerate(cases, start=1):
        expected = brute_force_oracle(graph)
        k = kruskal_dsu(graph)
        p = prim_heap(graph)
        ok = math.isclose(k.total_weight, expected) and math.isclose(p.total_weight, expected)
        rows.append({"case": index, "vertices": graph.n, "edges": len(graph.edges),
                     "oracle": expected, "kruskal": k.total_weight,
                     "prim": p.total_weight, "pass": ok})
    return rows


def run_benchmarks(output_dir: str | Path) -> list[dict[str, Any]]:
    out = Path(output_dir)
    out.mkdir(parents=True, exist_ok=True)
    sizes = [100, 500, 1000, 2500, 5000, 10000]
    rows: list[dict[str, Any]] = []
    for n in sizes:
        sparse_m = min(3 * n, n * (n - 1) // 2)
        graph = generate_graph(n, sparse_m, seed=100 + n, mode="average")
        for algorithm, fn in (("Kruskal + DSU", kruskal_dsu),
                              ("Prim + Min-Heap", prim_heap)):
            result = fn(graph)
            rows.append({"n": n, "regime": "sparse", "m": sparse_m,
                         "algorithm": algorithm, "runtime_seconds": result.runtime_seconds,
                         "comparisons": result.comparisons, "find_ops": result.find_ops,
                         "union_ops": result.union_ops, "dfs_visits": result.dfs_visits,
                         "status": "measured"})
        if n <= 1000:
            result = kruskal_naive(graph)
            rows.append({"n": n, "regime": "sparse", "m": sparse_m,
                         "algorithm": "Naive DFS/BFS Kruskal", "runtime_seconds": result.runtime_seconds,
                         "comparisons": result.comparisons, "find_ops": result.find_ops,
                         "union_ops": result.union_ops, "dfs_visits": result.dfs_visits,
                         "status": "measured"})
        else:
            rows.append({"n": n, "regime": "sparse", "m": sparse_m,
                         "algorithm": "Naive DFS/BFS Kruskal", "runtime_seconds": "",
                         "comparisons": "", "find_ops": "", "union_ops": "",
                         "dfs_visits": "", "status": "skipped_runtime_safety_cap"})
        # Dense edge storage grows quadratically; cap the measured regime at n=1000.
        if n <= 1000:
            dense_m = min(n * (n - 1) // 2, max(n - 1, int(0.35 * n * (n - 1) / 2)))
            dense_graph = generate_graph(n, dense_m, seed=200 + n, mode="dense")
            for algorithm, fn in (("Kruskal + DSU", kruskal_dsu),
                                  ("Prim + Min-Heap", prim_heap)):
                result = fn(dense_graph)
                rows.append({"n": n, "regime": "dense", "m": dense_m,
                             "algorithm": algorithm, "runtime_seconds": result.runtime_seconds,
                             "comparisons": result.comparisons, "find_ops": result.find_ops,
                             "union_ops": result.union_ops, "dfs_visits": result.dfs_visits,
                             "status": "measured"})
            if n <= 100:
                result = kruskal_naive(dense_graph)
                rows.append({"n": n, "regime": "dense", "m": dense_m,
                             "algorithm": "Naive DFS/BFS Kruskal", "runtime_seconds": result.runtime_seconds,
                             "comparisons": result.comparisons, "find_ops": result.find_ops,
                             "union_ops": result.union_ops, "dfs_visits": result.dfs_visits,
                             "status": "measured"})
        else:
            rows.append({"n": n, "regime": "dense", "m": "quadratic",
                         "algorithm": "Kruskal + DSU / Prim + Min-Heap",
                         "runtime_seconds": "", "comparisons": "", "find_ops": "",
                         "union_ops": "", "dfs_visits": "",
                         "status": "skipped_memory_safety_cap"})
    csv_path = out / "empirical_results.csv"
    with csv_path.open("w", newline="", encoding="utf-8") as handle:
        writer = csv.DictWriter(handle, fieldnames=list(rows[0].keys()))
        writer.writeheader()
        writer.writerows(rows)
    _make_plots(rows, out)
    return rows


def _make_plots(rows: list[dict[str, Any]], out: Path) -> None:
    measured = [r for r in rows if r["status"] == "measured"]
    for regime in ("sparse", "dense"):
        subset = [r for r in measured if r["regime"] == regime]
        if not subset:
            continue
        plt.figure(figsize=(8, 5))
        for algorithm in sorted({r["algorithm"] for r in subset}):
            data = [r for r in subset if r["algorithm"] == algorithm]
            plt.plot([r["n"] for r in data], [r["runtime_seconds"] for r in data],
                     marker="o", label=algorithm)
        plt.xlabel("Vertices (V)")
        plt.ylabel("Runtime (seconds)")
        plt.title(f"Empirical runtime comparison ({regime} regime)")
        plt.grid(True, alpha=0.3)
        plt.legend()
        plt.tight_layout()
        plt.savefig(out / f"runtime_{regime}.png", dpi=160)
        plt.close()

    # Normalize theoretical curves to the largest measured sparse input for shape comparison.
    sparse = [r for r in measured if r["regime"] == "sparse" and r["algorithm"] == "Kruskal + DSU"]
    if sparse:
        ns = [r["n"] for r in sparse]
        es = [r["m"] for r in sparse]
        empirical = [r["runtime_seconds"] for r in sparse]
        max_e, max_n, max_t = max(es), max(ns), max(empirical) or 1.0
        curves = {
            "O(E log E)": [((m * math.log2(max(m, 2))) / (max_e * math.log2(max(max_e, 2)))) * max_t for m in es],
            "O((V+E) log V)": [(((n + m) * math.log2(max(n, 2))) / ((max_n + max_e) * math.log2(max(max_n, 2)))) * max_t for n, m in zip(ns, es)],
            "O(E(V+E))": [((m * (n + m)) / (max_e * (max_n + max_e))) * max_t for n, m in zip(ns, es)],
        }
        plt.figure(figsize=(8, 5))
        plt.plot(ns, empirical, marker="o", label="Kruskal empirical")
        for label, values in curves.items():
            plt.plot(ns, values, marker=".", linestyle="--", label=label)
        plt.xlabel("Vertices (V)")
        plt.ylabel("Normalized time / seconds")
        plt.title("Empirical runtime and theoretical growth-shape comparison")
        plt.grid(True, alpha=0.3)
        plt.legend()
        plt.tight_layout()
        plt.savefig(out / "theoretical_comparison.png", dpi=160)
        plt.close()

    plt.figure(figsize=(8, 5))
    for algorithm in ("Kruskal + DSU", "Prim + Min-Heap"):
        data = [r for r in measured if r["regime"] == "sparse" and r["algorithm"] == algorithm]
        plt.plot([r["n"] for r in data], [r["comparisons"] for r in data],
                 marker="o", label=f"{algorithm}: comparisons")
    plt.xlabel("Vertices (V)")
    plt.ylabel("Recorded comparison / heap-pop count")
    plt.title("Operation-count trend (sparse graphs)")
    plt.grid(True, alpha=0.3)
    plt.legend()
    plt.tight_layout()
    plt.savefig(out / "operation_counts.png", dpi=160)
    plt.close()
