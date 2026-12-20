"""MST/MSF algorithms and operation-count instrumentation."""
from __future__ import annotations

import heapq
import time
from collections import deque
from dataclasses import dataclass
from typing import Callable

from .input_module import Edge, Graph, validate_graph


@dataclass
class AlgorithmResult:
    algorithm: str
    total_weight: float
    selected_edges: list[Edge]
    is_forest: bool
    comparisons: int
    find_ops: int
    union_ops: int
    dfs_visits: int
    runtime_seconds: float
    trace: list[str]


class DSU:
    def __init__(self, n: int) -> None:
        self.parent = list(range(n))
        self.rank = [0] * n
        self.find_ops = 0
        self.union_ops = 0

    def find(self, x: int) -> int:
        self.find_ops += 1
        if self.parent[x] != x:
            self.parent[x] = self.find(self.parent[x])
        return self.parent[x]

    def union(self, a: int, b: int) -> bool:
        self.union_ops += 1
        root_a, root_b = self.find(a), self.find(b)
        if root_a == root_b:
            return False
        if self.rank[root_a] < self.rank[root_b]:
            root_a, root_b = root_b, root_a
        self.parent[root_b] = root_a
        if self.rank[root_a] == self.rank[root_b]:
            self.rank[root_a] += 1
        return True


def _result(name: str, graph: Graph, chosen: list[Edge], comparisons: int,
            find_ops: int, union_ops: int, dfs_visits: int,
            started: float, trace: list[str]) -> AlgorithmResult:
    weight = sum(e.weight for e in chosen)
    components = graph.n - len(chosen)
    return AlgorithmResult(name, weight, chosen, components > 1, comparisons,
                           find_ops, union_ops, dfs_visits,
                           time.perf_counter() - started, trace)


def kruskal_dsu(graph: Graph, keep_trace: bool = False) -> AlgorithmResult:
    validate_graph(graph)
    started = time.perf_counter()
    # Initialization phase
    dsu = DSU(graph.n)
    sorted_edges = sorted(graph.edges, key=lambda e: (e.weight, e.u, e.v))
    chosen: list[Edge] = []
    comparisons = 0
    trace: list[str] = []
    # Main loop phase
    for edge in sorted_edges:
        comparisons += 1
        if dsu.union(edge.u, edge.v):
            chosen.append(edge)
            if keep_trace:
                trace.append(f"ACCEPT {edge.u}-{edge.v} weight={edge.weight:g}")
        elif keep_trace:
            trace.append(f"REJECT {edge.u}-{edge.v} weight={edge.weight:g} (cycle)")
        if len(chosen) == max(0, graph.n - 1):
            break
    # Output extraction phase
    return _result("Kruskal + DSU", graph, chosen, comparisons, dsu.find_ops,
                   dsu.union_ops, 0, started, trace)


def _reachable(adj: list[list[tuple[int, float]]], start: int, target: int) -> tuple[bool, int]:
    seen = {start}
    queue = deque([start])
    visits = 0
    while queue:
        u = queue.popleft()
        visits += 1
        if u == target:
            return True, visits
        for v, _ in adj[u]:
            if v not in seen:
                seen.add(v)
                queue.append(v)
    return False, visits


def kruskal_naive(graph: Graph, keep_trace: bool = False) -> AlgorithmResult:
    validate_graph(graph)
    started = time.perf_counter()
    # Initialization phase
    adj: list[list[tuple[int, float]]] = [[] for _ in range(graph.n)]
    sorted_edges = sorted(graph.edges, key=lambda e: (e.weight, e.u, e.v))
    chosen: list[Edge] = []
    comparisons = 0
    dfs_visits = 0
    trace: list[str] = []
    # Main loop phase
    for edge in sorted_edges:
        comparisons += 1
        connected, visits = _reachable(adj, edge.u, edge.v)
        dfs_visits += visits
        if not connected:
            chosen.append(edge)
            adj[edge.u].append((edge.v, edge.weight))
            adj[edge.v].append((edge.u, edge.weight))
            if keep_trace:
                trace.append(f"ACCEPT {edge.u}-{edge.v} weight={edge.weight:g}")
        elif keep_trace:
            trace.append(f"REJECT {edge.u}-{edge.v} weight={edge.weight:g} (cycle)")
        if len(chosen) == max(0, graph.n - 1):
            break
    # Output extraction phase
    return _result("Naive DFS/BFS Kruskal", graph, chosen, comparisons, 0, 0,
                   dfs_visits, started, trace)


def prim_heap(graph: Graph, keep_trace: bool = False) -> AlgorithmResult:
    validate_graph(graph)
    started = time.perf_counter()
    # Initialization phase
    adj = graph.adjacency()
    visited = [False] * graph.n
    chosen: list[Edge] = []
    comparisons = 0
    trace: list[str] = []
    # Main loop phase; restart at each unvisited vertex to obtain a forest
    for root in range(graph.n):
        if visited[root]:
            continue
        heap: list[tuple[float, int, int]] = [(0.0, root, -1)]
        while heap:
            weight, u, parent = heapq.heappop(heap)
            comparisons += 1
            if visited[u]:
                continue
            visited[u] = True
            if parent != -1:
                edge = Edge(min(parent, u), max(parent, u), weight)
                chosen.append(edge)
                if keep_trace:
                    trace.append(f"ACCEPT {edge.u}-{edge.v} weight={edge.weight:g}")
            for v, w in adj[u]:
                if not visited[v]:
                    heapq.heappush(heap, (w, v, u))
    # Output extraction phase
    return _result("Prim + Min-Heap", graph, chosen, comparisons, 0, 0, 0,
                   started, trace)
