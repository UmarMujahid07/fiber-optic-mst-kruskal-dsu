"""Command-line runner for the CS332 fiber-optic MST project."""
from __future__ import annotations

import argparse
from pathlib import Path

from src.algorithm_core import kruskal_dsu, kruskal_naive, prim_heap
from src.analysis_module import run_benchmarks, validate_small_graphs
from src.input_module import edge_case_graphs, graph_from_csv, graph_from_json
from src.output_module import print_benchmark_table, print_result, print_trace, print_validation


def main() -> None:
    parser = argparse.ArgumentParser(description="Minimum-cost fiber-optic network planning")
    parser.add_argument("--validate", action="store_true", help="Run brute-force and Prim validation")
    parser.add_argument("--benchmark", action="store_true", help="Run sparse/dense empirical benchmarks")
    parser.add_argument("--file", type=str, help="Read an undirected graph from JSON or CSV")
    parser.add_argument("--edge-cases", action="store_true", help="Run built-in edge and scenario cases")
    parser.add_argument("--compare", action="store_true", help="Compare all three algorithms on the input graph")
    parser.add_argument("--n", type=int, help="Vertex count for --file CSV input")
    args = parser.parse_args()

    if not any((args.validate, args.benchmark, args.file, args.edge_cases)):
        parser.print_help()
        return

    if args.validate:
        rows = validate_small_graphs()
        print_validation(rows)
        if not all(row["pass"] for row in rows):
            raise SystemExit("Validation failed.")

    if args.edge_cases:
        for name, graph in edge_case_graphs().items():
            print(f"\n===== {name} =====")
            result = kruskal_dsu(graph, keep_trace=True)
            print_result(result, graph)
            print_trace(result)

    if args.file:
        path = Path(args.file)
        graph = graph_from_json(path) if path.suffix.lower() == ".json" else graph_from_csv(path, args.n)
        algorithms = (kruskal_dsu, kruskal_naive, prim_heap) if args.compare else (kruskal_dsu,)
        for algorithm in algorithms:
            result = algorithm(graph, keep_trace=True)
            print_result(result, graph)
            print_trace(result)

    if args.benchmark:
        rows = run_benchmarks("results")
        print_benchmark_table(rows)
        print("\nCSV and plots written to results/.")


if __name__ == "__main__":
    main()
