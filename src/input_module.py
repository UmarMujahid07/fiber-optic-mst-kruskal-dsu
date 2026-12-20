"""Graph input, validation, and deterministic test-graph generation."""
from __future__ import annotations

import csv
import json
import random
from dataclasses import dataclass
from pathlib import Path
from typing import Iterable


@dataclass(frozen=True)
class Edge:
    u: int
    v: int
    weight: float


@dataclass
class Graph:
    n: int
    edges: list[Edge]
    directed: bool = False

    def adjacency(self) -> list[list[tuple[int, float]]]:
        adj: list[list[tuple[int, float]]] = [[] for _ in range(self.n)]
        for edge in self.edges:
            adj[edge.u].append((edge.v, edge.weight))
            adj[edge.v].append((edge.u, edge.weight))
        return adj


def validate_graph(graph: Graph, allow_disconnected: bool = True) -> None:
    if graph.directed:
        raise ValueError("MST input must be an undirected graph.")
    if graph.n < 0:
        raise ValueError("Vertex count cannot be negative.")
    if graph.n == 0 and graph.edges:
        raise ValueError("An empty graph cannot contain edges.")
    for edge in graph.edges:
        if not (0 <= edge.u < graph.n and 0 <= edge.v < graph.n):
            raise ValueError(f"Vertex out of bounds in edge {edge}.")
        if edge.u == edge.v:
            raise ValueError(f"Self-loops are not accepted: {edge}.")
        if edge.weight < 0:
            raise ValueError(f"Negative edge weight is not accepted: {edge}.")
    if not allow_disconnected and graph.n > 0 and not is_connected(graph):
        raise ValueError("Graph is disconnected; an MST does not exist (an MSF does).")


def is_connected(graph: Graph) -> bool:
    if graph.n <= 1:
        return True
    adj = graph.adjacency()
    seen = {0}
    stack = [0]
    while stack:
        u = stack.pop()
        for v, _ in adj[u]:
            if v not in seen:
                seen.add(v)
                stack.append(v)
    return len(seen) == graph.n


def graph_from_json(path: str | Path) -> Graph:
    raw = json.loads(Path(path).read_text(encoding="utf-8"))
    graph = Graph(
        n=int(raw["n"]),
        edges=[Edge(int(e["u"]), int(e["v"]), float(e["weight"])) for e in raw["edges"]],
        directed=bool(raw.get("directed", False)),
    )
    validate_graph(graph)
    return graph


def graph_from_csv(path: str | Path, n: int | None = None) -> Graph:
    edges: list[Edge] = []
    inferred = -1
    with Path(path).open("r", newline="", encoding="utf-8") as handle:
        reader = csv.DictReader(handle)
        required = {"u", "v", "weight"}
        if not required.issubset(reader.fieldnames or []):
            raise ValueError("CSV header must contain u,v,weight.")
        for row in reader:
            u, v = int(row["u"]), int(row["v"])
            inferred = max(inferred, u, v)
            edges.append(Edge(u, v, float(row["weight"])))
    graph = Graph(n if n is not None else inferred + 1, edges)
    validate_graph(graph)
    return graph


def graph_from_cli(n: int, edge_rows: Iterable[str]) -> Graph:
    edges: list[Edge] = []
    for row in edge_rows:
        parts = row.split(",")
        if len(parts) != 3:
            raise ValueError("Each edge must be u,v,weight.")
        edges.append(Edge(int(parts[0]), int(parts[1]), float(parts[2])))
    graph = Graph(n, edges)
    validate_graph(graph)
    return graph


def generate_graph(n: int, m: int, seed: int = 42, mode: str = "average") -> Graph:
    """Generate a graph with exactly m distinct endpoint pairs where feasible.

    Modes: best (ascending-friendly weights), average (random weights),
    worst (descending-friendly weights), and dense (high edge density).
    """
    if n < 0 or m < 0:
        raise ValueError("n and m must be non-negative.")
    max_edges = n * (n - 1) // 2
    if m > max_edges:
        raise ValueError(f"Simple undirected graph permits at most {max_edges} edges.")
    if n <= 1:
        if m:
            raise ValueError("A graph with fewer than two vertices has no edges.")
        return Graph(n, [])
    rng = random.Random(seed)
    pairs: list[tuple[int, int]] = []
    if m >= n - 1:
        pairs.extend((i, i + 1) for i in range(n - 1))
    chosen = set(pairs)
    while len(pairs) < m:
        u = rng.randrange(n)
        v = rng.randrange(n)
        if u == v:
            continue
        pair = (min(u, v), max(u, v))
        if pair not in chosen:
            chosen.add(pair)
            pairs.append(pair)
    if mode == "best":
        weights = list(range(1, m + 1))
    elif mode == "worst":
        weights = list(range(m, 0, -1))
    else:
        weights = [rng.randint(1, max(10, m * 2)) for _ in range(m)]
    edges = [Edge(u, v, float(w)) for (u, v), w in zip(pairs, weights)]
    graph = Graph(n, edges)
    validate_graph(graph)
    return graph


def edge_case_graphs() -> dict[str, Graph]:
    return {
        "empty": Graph(0, []),
        "single_vertex": Graph(1, []),
        "disconnected": Graph(5, [Edge(0, 1, 2), Edge(3, 4, 1)]),
        "parallel_edges": Graph(3, [Edge(0, 1, 8), Edge(0, 1, 2), Edge(1, 2, 3), Edge(0, 2, 9)]),
        "maximum_small": generate_graph(12, 66, seed=7, mode="average"),
        "best_case": generate_graph(10, 15, seed=3, mode="best"),
        "average_case": generate_graph(10, 20, seed=4, mode="average"),
        "worst_case": generate_graph(10, 30, seed=5, mode="worst"),
    }
