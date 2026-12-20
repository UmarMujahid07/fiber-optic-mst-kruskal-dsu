# CS332 CCP: Minimum-Cost Fiber-Optic Network Planning

**Course:** CS332 — Design & Analysis of Algorithms  
**Semester:** Fall 2026  
**Instructor:** Dr. Saman Riaz  
**Student:** Muhammad Umar  
**Registration ID:** F2024SE001
**Due:** 29 December 2026

## Project structure

```text
CS332_CCP_Fiber_MST/
├── main.py
├── README.md
├── requirements.txt
├── report/
│   ├── CCP_Report.pdf
│   └── CCP_Report.md
├── src/
│   ├── __init__.py
│   ├── input_module.py
│   ├── algorithm_core.py
│   ├── analysis_module.py
│   └── output_module.py
├── data/
│   ├── sample_graph.json
│   └── sample_edges.csv
├── results/
│   ├── empirical_results.csv
│   ├── runtime_sparse.png
│   ├── runtime_dense.png
│   ├── theoretical_comparison.png
│   └── operation_counts.png
└── screenshots/
    └── README.txt
```

## Environment and setup (Windows PowerShell)

```powershell
py -3 -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
```

Run commands from the project root:

```powershell
python main.py --validate
python main.py --edge-cases
python main.py --file data/sample_graph.json --compare
python main.py --file data/sample_edges.csv --n 5 --compare
python main.py --benchmark
```

## Input formats

JSON format:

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

CSV format requires the header `u,v,weight`. Supply `--n` if isolated vertices are present or if the vertex count cannot be inferred from edge endpoints.

Vertices are zero-indexed. Weights must be non-negative. Self-loops and directed graphs are rejected. Parallel edges are accepted and handled correctly; the cheapest useful parallel edge can be selected. Disconnected graphs produce an MSF warning rather than claiming an MST exists.

## Benchmark policy

Sparse graphs are measured at V = 100, 500, 1,000, 2,500, 5,000, and 10,000. The naive traversal baseline is measured only on bounded smaller cases (sparse through V = 1,000; dense through V = 100) to avoid intentionally expensive repeated traversals. Dense graphs for Kruskal/Prim are measured through V = 1,000. Larger dense instances are explicitly marked `skipped_memory_safety_cap` in the CSV because E grows quadratically and the edge-list representation becomes memory-intensive. No skipped value is represented as a measured runtime.

`comparisons` means edge examinations for Kruskal and heap pops for Prim; these are algorithm-specific counters, not directly equivalent primitive CPU instructions. DSU `find_ops` and `union_ops` and naive traversal `dfs_visits` are separately reported.

## Submission checklist

- [ ] Replace the registration-ID field in the report with the official ID.
- [ ] Run validation and benchmark commands on the submission computer.
- [ ] Capture genuine VS Code/terminal screenshots and save them in `screenshots/`.
- [ ] Review the generated CSV and plots; use actual run results in the report.
- [ ] Ensure the PDF report is no more than five pages, excluding screenshots and graphs.
- [ ] Zip this entire folder and upload the ZIP and report to the assignment portal.

## Screenshot instructions

Save genuine screenshots of:
1. `python main.py --validate` showing all PASS results.
2. `python main.py --file data/sample_graph.json --compare` showing selected edges and costs.
3. `python main.py --benchmark` showing benchmark output and generated files.
4. The plots opened from the `results/` folder.

Do not fabricate or edit terminal output to imply a run that did not occur.
