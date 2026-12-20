"""Human-readable result and validation reporting."""
from __future__ import annotations

from typing import Any

from .algorithm_core import AlgorithmResult
from .input_module import Graph


def print_result(result: AlgorithmResult, graph: Graph) -> None:
    label = "Minimum Spanning Forest" if result.is_forest else "Minimum Spanning Tree"
    print(f"\n{result.algorithm}: {label}")
    for edge in result.selected_edges:
        print(f"  {edge.u} -- {edge.v}  cost={edge.weight:g}")
    print(f"Total fiber cost: {result.total_weight:g}")
    print(f"Selected edges: {len(result.selected_edges)}")
    print(f"Operations: comparisons={result.comparisons}, find_ops={result.find_ops}, "
          f"union_ops={result.union_ops}, dfs_visits={result.dfs_visits}")
    print(f"Runtime: {result.runtime_seconds:.8f} seconds")
    if result.is_forest:
        print("WARNING: Input is disconnected; output is a minimum spanning forest.")


def print_trace(result: AlgorithmResult) -> None:
    if result.trace:
        print("\nIntermediate state trace:")
        for line in result.trace:
            print(f"  {line}")


def print_validation(rows: list[dict[str, Any]]) -> None:
    print("\nCorrectness validation (exact subset oracle + Prim cross-check)")
    for row in rows:
        status = "PASS" if row["pass"] else "FAIL"
        print(f"Case {row['case']}: V={row['vertices']} E={row['edges']} "
              f"oracle={row['oracle']:g} Kruskal={row['kruskal']:g} "
              f"Prim={row['prim']:g} [{status}]")
    print(f"Summary: {sum(bool(r['pass']) for r in rows)}/{len(rows)} passed")


def print_benchmark_table(rows: list[dict[str, Any]]) -> None:
    print("\nBenchmark results")
    print(f"{'V':>6} {'regime':>8} {'E':>10} {'algorithm':<24} {'seconds':>12} {'status':<24}")
    for row in rows:
        print(f"{str(row['n']):>6} {row['regime']:>8} {str(row['m']):>10} "
              f"{row['algorithm']:<24} {str(row['runtime_seconds']):>12} {row['status']:<24}")
