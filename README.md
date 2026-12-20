# Minimum-Cost Fiber-Optic Network Planning
### Design and Analysis of Algorithms — Course Completion Project

A graph-based solution for designing a minimum-cost fiber-optic network using **Kruskal's Minimum Spanning Tree (MST) algorithm**, Disjoint Set Union (DSU), and alternative algorithmic approaches.

The project compares algorithm correctness, performance, and operation counts across different graph sizes and densities. It supports JSON and CSV input, disconnected graphs, edge-case testing, and empirical benchmarking.

---

## Table of Contents

1. [Project Overview](#project-overview)
2. [Key Features](#key-features)
3. [Algorithms Implemented](#algorithms-implemented)
4. [Project Structure](#project-structure)
5. [Technologies Used](#technologies-used)
6. [Environment Setup](#environment-setup)
7. [Usage](#usage)
8. [Input Formats](#input-formats)
9. [Complexity Analysis](#complexity-analysis)
10. [Experimental Results](#experimental-results)
11. [Benchmark Methodology](#benchmark-methodology)
12. [Testing and Validation](#testing-and-validation)
13. [Execution Screenshots](#execution-screenshots)
14. [Project Report](#project-report)

---

## Project Overview

Fiber-optic network planning involves connecting multiple locations while minimizing the overall installation cost.

This problem can be modeled as a **weighted, undirected graph**:

- **Vertices:** Locations that need network connectivity.
- **Edges:** Possible fiber-optic connections between locations.
- **Weights:** Installation costs associated with connections.

The objective is to find a Minimum Spanning Tree (MST) that connects all vertices with the minimum possible total edge weight, without introducing cycles.

The project implements and compares three approaches:

- Kruskal's algorithm with Disjoint Set Union (DSU).
- Kruskal's algorithm with naive DFS/BFS cycle detection.
- Prim's algorithm using a Min-Heap.

For disconnected graphs, the implementation produces a Minimum Spanning Forest (MSF) instead of incorrectly claiming that a complete MST exists.

## Key Features

- Minimum Spanning Tree construction using Kruskal's algorithm.
- Efficient cycle detection using Disjoint Set Union.
- Naive DFS/BFS-based Kruskal implementation for comparison.
- Prim's algorithm using a Min-Heap.
- JSON and CSV graph input support.
- Disconnected graph and Minimum Spanning Forest handling.
- Input validation and edge-case testing.
- Performance benchmarking on sparse and dense graphs.
- Algorithm comparison using execution time and operation counters.
- Automatic CSV result generation and performance visualizations.

## Algorithms Implemented

### 1. Kruskal's Algorithm with DSU

Kruskal's algorithm sorts all edges by weight and selects the cheapest edge that does not create a cycle.

A Disjoint Set Union data structure efficiently tracks connected components using:

- Path compression.
- Union by rank or size.

This provides efficient cycle detection during MST construction.

### 2. Kruskal's Algorithm with Naive DFS/BFS

This implementation also processes edges in increasing order of weight.

However, instead of DSU, it uses graph traversal (DFS/BFS) to determine whether adding an edge would create a cycle.

It serves as a baseline for comparing the efficiency of DSU-based cycle detection.

### 3. Prim's Algorithm with Min-Heap

Prim's algorithm grows a spanning tree from a starting vertex.

A Min-Heap efficiently selects the next minimum-weight edge connecting the current tree to an unvisited vertex.

It provides an alternative MST approach for comparing algorithmic performance.

## Project Structure

```text
CS332_CCP_Fiber_MST/
│
├── main.py
├── README.md
├── requirements.txt
│
├── report/
│   ├── CCP_Report.pdf
│   └── CCP_Report.md
│
├── src/
│   ├── __init__.py
│   ├── input_module.py
│   ├── algorithm_core.py
│   ├── analysis_module.py
│   └── output_module.py
│
├── data/
│   ├── sample_graph.json
│   └── sample_edges.csv
│
├── results/
│   ├── empirical_results.csv
│   ├── validation_results.csv
│   ├── sample_execution.txt
│   ├── runtime_sparse.png
│   ├── runtime_dense.png
│   ├── theoretical_comparison.png
│   └── operation_counts.png
│
└── screenshots/
    ├── README.md
    ├── test1-validation.png
    ├── test2-average.png
    ├── test2-best.png
    ├── test2-disconnected.png
    ├── test2-empty.png
    ├── test2-maximum.png
    ├── test2-parallel.png
    ├── test2-single.png
    ├── test2-worst.png
    ├── test3-commands.png
    ├── test4-benchmark.png
    ├── test5a-json-1.png
    ├── test5a-json-2.png
    ├── test5b-csv-1.png
    └── test5b-csv-2.png
```

## Technologies Used

| Technology | Purpose |
|---|---|
| Python 3 | Core implementation |
| Disjoint Set Union | Efficient cycle detection |
| Heap / Min-Heap | Prim's algorithm |
| DFS/BFS | Naive cycle detection |
| Matplotlib | Performance visualizations |
| CSV | Benchmark data and graph input |
| JSON | Graph input |
| Git and GitHub | Version control |

## Environment Setup

The following instructions are for Windows PowerShell.

### 1. Clone the repository

```powershell
git clone https://github.com/UmarMujahid07/fiber-optic-mst-kruskal-dsu.git
cd CS332_CCP_Fiber_MST
```

### 2. Create a virtual environment

```powershell
py -3 -m venv .venv
```

### 3. Activate the environment

```powershell
.\.venv\Scripts\Activate.ps1
```

### 4. Install dependencies

```powershell
python -m pip install -r requirements.txt
```

## Usage

Run all commands from the project root directory.

### Validate Algorithm Correctness

```powershell
python main.py --validate
```

### Run Edge-Case Tests

```powershell
python main.py --edge-cases
```

### Compare Algorithms Using JSON Input

```powershell
python main.py --file data/sample_graph.json --compare
```

### Compare Algorithms Using CSV Input

```powershell
python main.py --file data/sample_edges.csv --n 5 --compare
```

### Run Performance Benchmarks

```powershell
python main.py --benchmark
```

### Display Available Commands

```powershell
python main.py --help
```

## Input Formats

### JSON Input

Example:

```json
{
  "n": 4,
  "directed": false,
  "edges": [
    {"u": 0, "v": 1, "weight": 4},
    {"u": 1, "v": 2, "weight": 2},
    {"u": 2, "v": 3, "weight": 3}
  ]
}
```

### CSV Input

CSV files must contain the following header:

```csv
u,v,weight
0,1,4
1,2,2
2,3,3
```

Use the `--n` argument when isolated vertices are present or when the vertex count cannot be inferred from edge endpoints.

### Input Constraints

- Vertices are zero-indexed.
- Graphs must be undirected.
- Edge weights must be non-negative.
- Self-loops and directed graphs are rejected.
- Parallel edges are accepted and handled correctly.
- Disconnected graphs produce a Minimum Spanning Forest (MSF) warning.

## Complexity Analysis

Let:

- \(V\) = Number of vertices.
- \(E\) = Number of edges.

| Algorithm | Time Complexity | Main Operation |
|---|---|---|
| Kruskal + DSU | \(O(E \log E)\) | Edge sorting and DSU |
| Kruskal + DFS/BFS | Up to \(O(E(V+E))\) | Repeated graph traversal |
| Prim + Min-Heap | \(O((V+E)\log V)\) | Heap operations |

The Kruskal + DSU implementation benefits from efficient cycle detection through path compression and union by rank/size.

The naive DFS/BFS approach performs additional traversal work for candidate edges, making it less efficient on larger graphs.

## Experimental Results

The benchmark module generates four visualizations to evaluate algorithm performance across sparse and dense graphs.

### 1. Sparse Graph Runtime

Execution time comparison for sparse graphs with relatively few edges.

![Sparse Graph Runtime](./results/runtime_sparse.png)

### 2. Dense Graph Runtime

Execution time comparison for dense graphs with a significantly larger number of edges.

![Dense Graph Runtime](./results/runtime_dense.png)

### 3. Theoretical Complexity Comparison

Comparison of empirical performance trends against theoretical complexity growth.

![Theoretical Complexity Comparison](./results/theoretical_comparison.png)

### 4. Operation Counts

Comparison of algorithm-specific operation counters, including edge examinations, heap pops, DSU operations, and traversal visits.

![Operation Counts](./results/operation_counts.png)

### Additional Benchmark Data

- `results/empirical_results.csv`
- `results/validation_results.csv`
- `results/sample_execution.txt`

## Benchmark Methodology

The benchmark evaluates algorithms on sparse and dense graphs of different sizes.

### Sparse Graphs

Measured vertex counts:

- 100
- 500
- 1,000
- 2,500
- 5,000
- 10,000

### Dense Graphs

Kruskal and Prim are measured up to 1,000 vertices.

The naive traversal baseline is restricted to smaller instances:

- Sparse graphs: up to 1,000 vertices.
- Dense graphs: up to 100 vertices.

This avoids unnecessarily expensive repeated traversals.

### Memory-Safety Policy

Dense graphs have a quadratic growth in the number of possible edges.

Larger dense instances are explicitly marked as `skipped_memory_safety_cap` in the empirical CSV when they exceed the configured safety limit.

Skipped instances are not treated as measured execution times.

### Operation Counter Interpretation

The `comparisons` counter represents different algorithm-specific operations:

- Kruskal: Edge examinations.
- Prim: Heap pops.

These counters are not directly equivalent to primitive CPU instructions.

DSU `find_ops`, `union_ops`, and naive traversal `dfs_visits` are reported separately.

## Testing and Validation

The project includes correctness validation and edge-case testing.

Test coverage includes:

- Algorithm correctness validation.
- Empty graph.
- Single vertex.
- Disconnected graph.
- Parallel edges.
- Maximum small graph.
- Best-case input.
- Average-case input.
- Worst-case input.
- JSON input comparison.
- CSV input comparison.
- Performance benchmarking.

Run the following commands to execute the tests:

```powershell
python main.py --validate
python main.py --edge-cases
```

## Execution Screenshots

The following screenshots document the implementation, testing, algorithm comparison, and benchmarking process.

### Test 1 — Algorithm Correctness Validation

![Algorithm Correctness Validation](./screenshots/test1-validation.png)

### Test 2 — Edge-Case Testing

**Average Case**

![Average Case](./screenshots/test2-average.png)

**Best Case**

![Best Case](./screenshots/test2-best.png)

**Disconnected Graph**

![Disconnected Graph](./screenshots/test2-disconnected.png)

**Empty Graph**

![Empty Graph](./screenshots/test2-empty.png)

**Maximum Small Graph**

![Maximum Small Graph](./screenshots/test2-maximum.png)

**Parallel Edges**

![Parallel Edges](./screenshots/test2-parallel.png)

**Single Vertex**

![Single Vertex](./screenshots/test2-single.png)

**Worst Case**

![Worst Case](./screenshots/test2-worst.png)

### Test 3 — Available Command-Line Options

![Available Commands](./screenshots/test3-commands.png)

### Test 4 — Performance Benchmarking

![Performance Benchmarking](./screenshots/test4-benchmark.png)

### Test 5A — Algorithm Comparison Using JSON

![JSON Comparison 1](./screenshots/test5a-json-1.png)

![JSON Comparison 2](./screenshots/test5a-json-2.png)

### Test 5B — Algorithm Comparison Using CSV

![CSV Comparison 1](./screenshots/test5b-csv-1.png)

![CSV Comparison 2](./screenshots/test5b-csv-2.png)

## Project Report

The complete project documentation is available in the `report/` directory:

- `report/CCP_Report.pdf` — Final project report.
- `report/CCP_Report.md` — Markdown version of the report.

---
