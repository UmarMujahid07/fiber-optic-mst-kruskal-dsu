from __future__ import annotations

import csv
import io
import json
import math
import heapq
import re
import tempfile
from collections import Counter
from pathlib import Path
from typing import Any

import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import streamlit as st

from src.algorithm_core import kruskal_dsu, kruskal_naive, prim_heap
from src.analysis_module import run_benchmarks
from src.input_module import Edge, Graph, graph_from_csv, graph_from_json, validate_graph


ROOT = Path(__file__).resolve().parent
DATA_DIR = ROOT / "data"
RESULTS_DIR = ROOT / "results"

st.set_page_config(
    page_title="FiberMST | Network Planning Studio",
    page_icon="🔗",
    layout="wide",
    initial_sidebar_state="expanded",
)

st.markdown(
    """
    <style>
    :root {
        --navy: #0b1730;
        --navy-2: #122747;
        --cyan: #06b6d4;
        --cyan-bright: #22d3ee;
        --ink: #152238;
        --muted: #64748b;
        --line: #e4ebf3;
    }
    .stApp { background: #f4f7fb; color: var(--ink); }
    [data-testid="stHeader"] { background: transparent; box-shadow: none; }
    /* Keep Streamlit toolbar visible: it contains the sidebar expand/collapse control. */
    [data-testid="stDecoration"] { display: none; }
    [data-testid="stSidebar"] { background: linear-gradient(180deg, #0b1730 0%, #122747 100%); }
    [data-testid="stSidebar"] * { color: #f4f8ff; }
    [data-testid="stSidebar"] .stCaption { color: #b8c7dc !important; }
    [data-testid="stSidebar"] [data-testid="stVerticalBlockBorderWrapper"] {
        border: 1px solid rgba(148,163,184,.25) !important;
        border-radius: 12px !important;
        background: rgba(255,255,255,.045) !important;
        padding: 12px 14px !important;
        box-shadow: none !important;
    }
    [data-testid="stSidebar"] [data-testid="stVerticalBlock"] { gap: 12px; }
    [data-testid="stSidebar"] .sidebar-brand { display:flex; align-items:center; gap:10px; color:#f8fbff; font-size:1.16rem; font-weight:850; margin:0 0 5px; }
    [data-testid="stSidebar"] .sidebar-brand-icon { display:inline-flex; align-items:center; justify-content:center; width:32px; height:32px; border-radius:9px; background:rgba(6,182,212,.14); border:1px solid rgba(34,211,238,.3); color:#67e8f9; }
    [data-testid="stSidebar"] .sidebar-subtitle { color:#c5d3e5; font-size:.8rem; line-height:1.4; margin:0; }
    [data-testid="stSidebar"] .sidebar-card-title { color:#f8fbff; font-size:.9rem; font-weight:750; margin:0 0 8px; }
    [data-testid="stSidebar"] [data-testid="stRadio"] [role="radiogroup"] { gap:6px !important; }
    [data-testid="stSidebar"] [data-testid="stRadio"] [role="radiogroup"] label { border:1px solid rgba(148,163,184,.2); border-radius:9px; padding:7px 9px; background:rgba(15,32,57,.42); }
    [data-testid="stSidebar"] [data-testid="stRadio"] [role="radiogroup"] label:has(input:checked) { border-color:rgba(34,211,238,.75); background:rgba(6,182,212,.14); }
    [data-testid="stSidebar"] [data-testid="stRadio"] [role="radiogroup"] label:hover { border-color:rgba(34,211,238,.55); }
    [data-testid="stSidebar"] [data-testid="stExpander"] { border:1px solid rgba(148,163,184,.25); border-radius:10px; background:rgba(255,255,255,.04); }
    [data-testid="stSidebar"] .fact-row { display:flex; flex-direction:column; gap:3px; padding:7px 0; border-bottom:1px solid rgba(148,163,184,.16); }
    [data-testid="stSidebar"] .fact-row:last-child { border-bottom:0; padding-bottom:0; }
    [data-testid="stSidebar"] .fact-name { color:#e5eefb; font-size:.82rem; font-weight:650; }
    [data-testid="stSidebar"] .fact-complexity { color:#67e8f9; font-family:ui-monospace,SFMono-Regular,Menlo,Consolas,monospace; font-size:.78rem; font-variant-numeric:tabular-nums; }
    .block-container { padding-top: .75rem; padding-bottom: 2.2rem; max-width: 1540px; }
    .hero { background:linear-gradient(112deg,#0b1730 0%,#173b62 70%,#087e98 100%); border:1px solid rgba(32,199,223,.25); border-radius:16px; padding:15px 22px; color:white; margin:0 0 13px; box-shadow:0 8px 22px rgba(11,23,48,.10); }
    .hero h1 { color:white; font-size:1.55rem; line-height:1.15; margin:0 0 4px; }
    .hero p { color:#d8e9f7; margin:0; font-size:.88rem; }
    .eyebrow { color:#7ce8f5; font-size:.65rem; font-weight:800; letter-spacing:.15em; text-transform:uppercase; margin-bottom:4px; }
    .kpi { background:white; border:1px solid var(--line); border-radius:13px; padding:12px 14px; min-height:86px; box-shadow:0 3px 12px rgba(20,42,72,.035); }
    .kpi-label { color:#64748b; font-size:.7rem; font-weight:750; text-transform:uppercase; letter-spacing:.06em; }
    .kpi-value { color:#10213c; font-size:1.55rem; font-weight:850; margin-top:3px; font-variant-numeric:tabular-nums; }
    .kpi-note { color:#718096; font-size:.72rem; margin-top:1px; }
    .section-title { color:#10213c; font-size:1.08rem; font-weight:800; margin:3px 0 8px; }
    .info-card { background:white; border:1px solid var(--line); border-radius:13px; padding:13px 15px; height:100%; }
    .info-card h4 { color:#122747; margin:0 0 5px; font-size:.94rem; }
    .info-card p { color:#5b6b80; margin:0; font-size:.84rem; }
    .small-muted { color:#718096; font-size:.8rem; }
    div[data-testid="stMetric"] { background:white; border:1px solid var(--line); border-radius:12px; padding:10px 12px; }
    .stTabs [data-baseweb="tab-list"] { gap:7px; }
    .stTabs [data-baseweb="tab"] { background:white; border:1px solid #e4ebf3; border-radius:9px 9px 0 0; padding:8px 13px; }
    .stTabs [aria-selected="true"] { color:#087e98 !important; border-bottom:3px solid #06b6d4 !important; }
    [data-baseweb="radio"] div[role="radio"] > div:first-child { border-color:#0891b2 !important; }
    [data-baseweb="radio"] div[role="radio"][aria-checked="true"] > div:first-child { background:#06b6d4 !important; border-color:#06b6d4 !important; }
    button[kind="primary"] { background:#0891b2; border-color:#0891b2; }
    </style>
    """,
    unsafe_allow_html=True,
)


def _parse_upload(raw: bytes, suffix: str, csv_n: int | None) -> Graph:
    """Use the project's existing file loaders without duplicating their parsing rules."""
    suffix = suffix.lower()
    with tempfile.NamedTemporaryFile(suffix=suffix, delete=False) as handle:
        handle.write(raw)
        temp_path = Path(handle.name)
    try:
        if suffix == ".json":
            return graph_from_json(temp_path)
        if suffix == ".csv":
            return graph_from_csv(temp_path, csv_n)
        raise ValueError("Please upload a .json or .csv graph file.")
    finally:
        temp_path.unlink(missing_ok=True)


@st.cache_data(show_spinner=False)
def _cached_upload(raw: bytes, suffix: str, csv_n: int | None) -> Graph:
    return _parse_upload(raw, suffix, csv_n)


@st.cache_data(show_spinner=False)
def _cached_sample(path_text: str) -> Graph:
    path = Path(path_text)
    if path.suffix.lower() == ".json":
        return graph_from_json(path)
    return graph_from_csv(path)


def _graph_key(graph: Graph) -> tuple[int, tuple[tuple[int, int, float], ...]]:
    return graph.n, tuple((e.u, e.v, float(e.weight)) for e in graph.edges)


@st.cache_data(show_spinner=False)
def _compute_algorithms(n: int, edge_rows: tuple[tuple[int, int, float], ...]) -> dict[str, Any]:
    graph = Graph(n, [Edge(u, v, w) for u, v, w in edge_rows])
    return {
        "graph": graph,
        "Kruskal + DSU": kruskal_dsu(graph),
        "Prim + Min-Heap": prim_heap(graph),
    }


@st.cache_data(show_spinner=False)
def _cached_naive(n: int, edge_rows: tuple[tuple[int, int, float], ...]) -> Any:
    graph = Graph(n, [Edge(u, v, w) for u, v, w in edge_rows])
    return kruskal_naive(graph)


def _component_count(graph: Graph) -> int:
    """Count components for display only; algorithm execution remains in src.algorithm_core."""
    if graph.n == 0:
        return 0
    adjacency = graph.adjacency()
    visited: set[int] = set()
    count = 0
    for start in range(graph.n):
        if start in visited:
            continue
        count += 1
        stack = [start]
        visited.add(start)
        while stack:
            u = stack.pop()
            for v, _ in adjacency[u]:
                if v not in visited:
                    visited.add(v)
                    stack.append(v)
    return count


def _parallel_edge_count(graph: Graph) -> int:
    pairs = Counter((min(e.u, e.v), max(e.u, e.v)) for e in graph.edges)
    return sum(count - 1 for count in pairs.values() if count > 1)


def _isolated_vertices(graph: Graph) -> list[int]:
    degree = [0] * graph.n
    for edge in graph.edges:
        degree[edge.u] += 1
        degree[edge.v] += 1
    return [i for i, value in enumerate(degree) if value == 0]


def _result_frame(result: Any) -> pd.DataFrame:
    return pd.DataFrame(
        [{"From": e.u, "To": e.v, "Weight": e.weight} for e in result.selected_edges],
        columns=["From", "To", "Weight"],
    )


def _download_payload(result: Any, graph: Graph) -> dict[str, Any]:
    components = _component_count(graph)
    return {
        "algorithm": result.algorithm,
        "result_type": "minimum_spanning_forest" if components > 1 else "minimum_spanning_tree",
        "vertices": graph.n,
        "input_edges": len(graph.edges),
        "selected_edges": [
            {"u": e.u, "v": e.v, "weight": e.weight} for e in result.selected_edges
        ],
        "total_weight": result.total_weight,
        "components": components,
    }


def _network_figure(graph: Graph, selected: list[Edge] | None = None) -> go.Figure:
    """Circular-layout interactive graph; selected MST/MSF edges are highlighted."""
    selected_pairs = {
        (min(e.u, e.v), max(e.u, e.v), float(e.weight))
        for e in (selected or [])
    }
    if graph.n == 0:
        fig = go.Figure()
        fig.add_annotation(text="No vertices in this graph", showarrow=False, font=dict(size=16))
        fig.update_layout(height=390, margin=dict(l=10, r=10, t=10, b=10))
        return fig

    radius = 1.0
    coords = {
        node: (
            radius * math.cos(2 * math.pi * node / max(graph.n, 1) - math.pi / 2),
            radius * math.sin(2 * math.pi * node / max(graph.n, 1) - math.pi / 2),
        )
        for node in range(graph.n)
    }

    fig = go.Figure()
    ordinary_x: list[float | None] = []
    ordinary_y: list[float | None] = []
    selected_x: list[float | None] = []
    selected_y: list[float | None] = []

    for edge in graph.edges:
        x0, y0 = coords[edge.u]
        x1, y1 = coords[edge.v]
        pair = (min(edge.u, edge.v), max(edge.u, edge.v), float(edge.weight))
        target_x, target_y = (selected_x, selected_y) if pair in selected_pairs else (ordinary_x, ordinary_y)
        target_x.extend([x0, x1, None])
        target_y.extend([y0, y1, None])

    if ordinary_x:
        fig.add_trace(go.Scatter(
            x=ordinary_x, y=ordinary_y, mode="lines",
            line=dict(color="#a8b6c8", width=1.7),
            hoverinfo="skip", name="Candidate edges",
        ))
    if selected_x:
        fig.add_trace(go.Scatter(
            x=selected_x, y=selected_y, mode="lines",
            line=dict(color="#12b8d4", width=5),
            hoverinfo="skip", name="Selected MST/MSF edges",
        ))

    edge_mid_x = [(coords[e.u][0] + coords[e.v][0]) / 2 for e in graph.edges]
    edge_mid_y = [(coords[e.u][1] + coords[e.v][1]) / 2 for e in graph.edges]
    edge_text = [f"Edge {e.u} — {e.v}<br>Weight: {e.weight:g}" for e in graph.edges]
    fig.add_trace(go.Scatter(
        x=edge_mid_x, y=edge_mid_y, mode="markers",
        marker=dict(size=13, color="rgba(255,255,255,0.01)"),
        text=edge_text, hovertemplate="%{text}<extra></extra>",
        name="Edge details",
    ))

    node_x = [coords[i][0] for i in range(graph.n)]
    node_y = [coords[i][1] for i in range(graph.n)]
    fig.add_trace(go.Scatter(
        x=node_x, y=node_y, mode="markers+text",
        marker=dict(size=30, color="#102747", line=dict(color="#20c7df", width=2)),
        text=[str(i) for i in range(graph.n)],
        textposition="middle center",
        textfont=dict(color="white", size=11, family="Arial"),
        customdata=[[f"Vertex {i}"] for i in range(graph.n)],
        hovertemplate="%{customdata[0]}<extra></extra>",
        name="Vertices",
    ))
    fig.update_layout(
        height=440, margin=dict(l=20, r=20, t=20, b=20),
        paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(0,0,0,0)",
        xaxis=dict(visible=False, range=[-1.25, 1.25]),
        yaxis=dict(visible=False, range=[-1.25, 1.25], scaleanchor="x", scaleratio=1),
        legend=dict(orientation="h", yanchor="bottom", y=1.02, xanchor="left", x=0),
        hovermode="closest",
    )
    return fig



def _kruskal_walkthrough(graph: Graph) -> list[dict[str, Any]]:
    """Read the real Kruskal trace produced by the project's implementation."""
    result = kruskal_dsu(graph, keep_trace=True)
    events: list[dict[str, Any]] = []
    pattern = re.compile(r"(ACCEPT|REJECT) (\d+)-(\d+) weight=([0-9.eE+-]+)(?: \(cycle\))?")
    for index, line in enumerate(result.trace, start=1):
        match = pattern.search(line)
        if not match:
            continue
        action, u, v, weight = match.groups()[:4]
        accepted = action == "ACCEPT"
        events.append({
            "step": index,
            "edge": Edge(int(u), int(v), float(weight)),
            "accepted": accepted,
            "status": "Accepted" if accepted else "Rejected",
            "reason": "Joins two different components; no cycle is created." if accepted else "Both endpoints are already connected; adding this edge would create a cycle.",
        })
    return events


def _prim_walkthrough(graph: Graph) -> list[dict[str, Any]]:
    """Build display-only heap decisions; the final result still comes from prim_heap()."""
    adjacency = graph.adjacency()
    visited = [False] * graph.n
    events: list[dict[str, Any]] = []
    step = 0
    for root in range(graph.n):
        if visited[root]:
            continue
        heap: list[tuple[float, int, int]] = [(0.0, root, -1)]
        while heap:
            weight, vertex, parent = heapq.heappop(heap)
            if visited[vertex]:
                if parent != -1:
                    step += 1
                    edge = Edge(min(parent, vertex), max(parent, vertex), weight)
                    events.append({"step":step,"edge":edge,"accepted":False,"status":"Skipped","reason":f"Vertex {vertex} was already visited when this heap entry was popped; it would close a cycle."})
                continue
            visited[vertex] = True
            if parent != -1:
                step += 1
                edge = Edge(min(parent, vertex), max(parent, vertex), weight)
                events.append({"step":step,"edge":edge,"accepted":True,"status":"Accepted","reason":f"This is the cheapest available frontier edge reaching unvisited vertex {vertex}."})
            for neighbor, edge_weight in adjacency[vertex]:
                if not visited[neighbor]:
                    heapq.heappush(heap, (edge_weight, neighbor, vertex))
    return events


def _walkthrough_figure(graph: Graph, events: list[dict[str, Any]], upto: int) -> go.Figure:
    accepted = [event["edge"] for event in events[:upto] if event["accepted"]]
    return _network_figure(graph, accepted)


def _show_walkthrough(graph: Graph) -> None:
    st.markdown('<div class="section-title">Algorithm decision walkthrough</div>', unsafe_allow_html=True)
    st.caption("Move through the decisions to see which connections are selected and why. The displayed final result is still calculated by the original src algorithm functions.")
    algorithm = st.selectbox("Choose algorithm", ["Kruskal + DSU", "Prim + Min-Heap"], key="walkthrough_algorithm")
    events = _kruskal_walkthrough(graph) if algorithm == "Kruskal + DSU" else _prim_walkthrough(graph)
    if not events:
        st.info("There are no edge decisions to display for this graph.")
        return
    step_key = "walkthrough_step_kruskal" if algorithm == "Kruskal + DSU" else "walkthrough_step_prim"
    max_step = len(events)
    if step_key not in st.session_state:
        st.session_state[step_key] = 1
    st.session_state[step_key] = min(max(1, int(st.session_state[step_key])), max_step)
    play_col, reset_col = st.columns([1, 1])
    with play_col:
        if st.button("▶ Play / Next", key=f"play_{step_key}", use_container_width=True):
            st.session_state[step_key] = min(max_step, st.session_state[step_key] + 1)
    with reset_col:
        if st.button("Reset", key=f"reset_{step_key}", use_container_width=True):
            st.session_state[step_key] = 1
    current = st.slider("Decision step", min_value=1, max_value=max_step, key=step_key)
    event = events[current - 1]
    left, right = st.columns([1.35, 1])
    with left:
        st.plotly_chart(_walkthrough_figure(graph, events, current), use_container_width=True, key=f"walkthrough_graph_{step_key}")
    with right:
        st.metric("Decision", f"{current} / {max_step}")
        st.metric("Edge", f"{event['edge'].u} — {event['edge'].v}")
        st.metric("Weight", f"{event['edge'].weight:g}")
        if event["accepted"]:
            st.success(f"{event['status']} · {event['reason']}")
        else:
            st.warning(f"{event['status']} · {event['reason']}")
    with st.expander("Show all decisions"):
        decision_frame = pd.DataFrame([{
            "Step": item["step"], "Edge": f"{item['edge'].u}-{item['edge'].v}",
            "Weight": item["edge"].weight, "Decision": item["status"], "Reason": item["reason"],
        } for item in events])
        st.dataframe(decision_frame, use_container_width=True, hide_index=True)

def _load_benchmark_csv() -> pd.DataFrame:
    path = RESULTS_DIR / "empirical_results.csv"
    if not path.exists():
        return pd.DataFrame()
    try:
        return pd.read_csv(path)
    except (OSError, pd.errors.ParserError):
        return pd.DataFrame()


def _artifact_status() -> list[tuple[str, bool]]:
    names = [
        "empirical_results.csv",
        "validation_results.csv",
        "runtime_sparse.png",
        "runtime_dense.png",
        "theoretical_comparison.png",
        "operation_counts.png",
    ]
    return [(name, (RESULTS_DIR / name).exists()) for name in names]


def _kpi(label: str, value: str, note: str = "") -> None:
    st.markdown(
        f'<div class="kpi"><div class="kpi-label">{label}</div>'
        f'<div class="kpi-value">{value}</div><div class="kpi-note">{note}</div></div>',
        unsafe_allow_html=True,
    )


def _show_benchmarks() -> None:
    st.markdown('<div class="section-title">Benchmark laboratory</div>', unsafe_allow_html=True)
    left, right = st.columns([3, 1])
    with left:
        st.caption("View the saved empirical dataset or run the project's existing benchmark routine.")
    with right:
        run_now = st.button("Run benchmarks", type="primary", use_container_width=True)
    if run_now:
        with st.spinner("Running the existing benchmark suite and regenerating result artifacts..."):
            rows = run_benchmarks(RESULTS_DIR)
            st.session_state["benchmark_notice"] = f"Benchmark completed: {len(rows)} result rows generated."
        st.rerun()
    if st.session_state.get("benchmark_notice"):
        st.success(st.session_state.pop("benchmark_notice"))

    frame = _load_benchmark_csv()
    if frame.empty:
        st.info("No benchmark CSV found yet. Run the benchmark suite to generate it.")
        return

    measured = frame[frame["status"] == "measured"].copy()
    measured["runtime_ms"] = pd.to_numeric(measured["runtime_seconds"], errors="coerce") * 1000
    c1, c2, c3 = st.columns(3)
    with c1:
        _kpi("Benchmark rows", str(len(frame)), "including safety-cap rows")
    with c2:
        _kpi("Measured runs", str(len(measured)), "actual recorded measurements")
    with c3:
        _kpi("Graph regimes", str(frame["regime"].nunique()), "sparse and dense")

    regimes = st.multiselect(
        "Graph regime", sorted(frame["regime"].dropna().unique().tolist()),
        default=sorted(frame["regime"].dropna().unique().tolist()),
    )
    chart_data = measured[measured["regime"].isin(regimes)]
    if not chart_data.empty:
        fig = px.line(
            chart_data, x="n", y="runtime_ms", color="algorithm", symbol="algorithm",
            facet_col="regime" if len(regimes) > 1 else None,
            markers=True, title="Measured runtime by graph size",
            labels={"n": "Vertices (V)", "runtime_ms": "Runtime (ms)", "algorithm": "Algorithm"},
        )
        fig.update_layout(
            paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="white",
            legend_title_text="", margin=dict(l=15, r=15, t=55, b=15),
        )
        st.plotly_chart(fig, use_container_width=True, key="benchmark_runtime_chart")

        if "dfs_visits" in chart_data.columns:
            operations = chart_data.copy()
            for col in ("comparisons", "find_ops", "union_ops", "dfs_visits"):
                operations[col] = pd.to_numeric(operations[col], errors="coerce")
            op_long = operations.melt(
                id_vars=["n", "algorithm", "regime"],
                value_vars=["comparisons", "find_ops", "union_ops", "dfs_visits"],
                var_name="Counter", value_name="Operations",
            ).dropna()
            if not op_long.empty:
                fig_ops = px.bar(
                    op_long, x="algorithm", y="Operations", color="Counter",
                    facet_col="regime" if len(regimes) > 1 else None,
                    barmode="group", title="Recorded operation counters",
                    labels={"algorithm": "Algorithm"},
                )
                fig_ops.update_layout(paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="white")
                st.plotly_chart(fig_ops, use_container_width=True, key="benchmark_operations_chart")

    with st.expander("View complete benchmark dataset"):
        st.dataframe(frame, use_container_width=True, hide_index=True)
        st.download_button(
            "Download benchmark CSV",
            data=frame.to_csv(index=False).encode("utf-8"),
            file_name="empirical_results.csv",
            mime="text/csv",
        )

    st.caption(
        "Safety-cap rows are shown as skipped, not as zero-time measurements. "
        "The existing benchmark module limits expensive naive and dense runs."
    )


st.markdown(
    """
    <div class="hero">
      <div class="eyebrow">CS332 • Design & Analysis of Algorithms</div>
      <h1>FiberMST Network Planning Studio</h1>
      <p>Design a minimum-cost fiber network and explore the algorithms behind the plan.</p>
    </div>
    """,
    unsafe_allow_html=True,
)

with st.sidebar:
    with st.container(border=True):
        st.markdown(
            """
            <div class="sidebar-brand">
              <span class="sidebar-brand-icon">⛓</span>
              <span>FiberMST</span>
            </div>
            <p class="sidebar-subtitle">Minimum-cost fiber-optic network planner</p>
            """,
            unsafe_allow_html=True,
        )

    with st.container(border=True):
        st.markdown('<div class="sidebar-card-title">Graph source</div>', unsafe_allow_html=True)
        source = st.radio("Graph source", ["Sample JSON", "Sample CSV", "Upload file"], index=0, label_visibility="collapsed")
        csv_vertex_count: int | None = None
        uploaded = None
        if source == "Upload file":
            uploaded = st.file_uploader("Upload graph", type=["json", "csv"])
            if uploaded is not None and uploaded.name.lower().endswith(".csv"):
                csv_vertex_count = st.number_input(
                    "Vertex count (optional)", min_value=0, value=0, step=1,
                    help="Use this to preserve isolated vertices. Leave 0 to infer from edge endpoints.",
                )
                if csv_vertex_count == 0:
                    csv_vertex_count = None

    with st.expander("Algorithm facts", expanded=False):
        st.markdown(
            """
            <div class="fact-row"><span class="fact-name">Kruskal + DSU</span><span class="fact-complexity">O(E log E)</span></div>
            <div class="fact-row"><span class="fact-name">DSU amortized</span><span class="fact-complexity">O(α(V))</span></div>
            <div class="fact-row"><span class="fact-name">Prim + Min-Heap</span><span class="fact-complexity">O((V + E) log V)</span></div>
            <div class="fact-row"><span class="fact-name">Naive baseline</span><span class="fact-complexity">DFS/BFS cycles</span></div>
            """, unsafe_allow_html=True,
        )

graph: Graph | None = None
source_label = source
load_error: str | None = None

try:
    if source == "Sample JSON":
        sample_path = DATA_DIR / "sample_graph.json"
        if sample_path.exists():
            graph = _cached_sample(str(sample_path))
        else:
            raise FileNotFoundError(f"Missing sample file: {sample_path}")
    elif source == "Sample CSV":
        sample_path = DATA_DIR / "sample_edges.csv"
        if sample_path.exists():
            graph = _cached_sample(str(sample_path))
        else:
            raise FileNotFoundError(f"Missing sample file: {sample_path}")
    elif uploaded is not None:
        graph = _cached_upload(
            uploaded.getvalue(),
            Path(uploaded.name).suffix,
            int(csv_vertex_count) if csv_vertex_count is not None else None,
        )
        source_label = uploaded.name
    else:
        st.info("Upload a JSON or CSV graph to begin.")
except Exception as exc:
    load_error = str(exc)

if load_error:
    st.error(f"Graph could not be loaded: {load_error}")

if graph is not None:
    try:
        validate_graph(graph)
        components = _component_count(graph)
        isolated = _isolated_vertices(graph)
        parallel_count = _parallel_edge_count(graph)
        results = _compute_algorithms(*_graph_key(graph))
        primary = results["Kruskal + DSU"]
    except Exception as exc:
        st.error(f"Graph validation or processing failed: {exc}")
        st.stop()

    st.caption(f"Active dataset: **{source_label}** · Vertices are zero-indexed")
    tab_overview, tab_graph, tab_mst, tab_compare, tab_bench, tab_walk = st.tabs(
        ["Overview", "Network view", "MST / MSF result", "Algorithm comparison", "Benchmarks", "Algorithm walkthrough"]
    )

    with tab_overview:
        total_input_cost = sum(edge.weight for edge in graph.edges)
        cost_saved = total_input_cost - primary.total_weight
        k1, k2, k3, k4, k5 = st.columns(5)
        with k1: _kpi("Vertices", str(graph.n), "network nodes")
        with k2: _kpi("Input edges", str(len(graph.edges)), "candidate connections")
        with k3: _kpi("Components", str(components), "connected groups")
        with k4: _kpi("Minimum cost", f"{primary.total_weight:g}", "Kruskal + DSU")
        with k5: _kpi("Cost saved", f"{cost_saved:g}", "input total − MST/MSF cost")
        st.markdown("")
        preview, diagnostics = st.columns([1.5, 1])
        with preview:
            st.markdown('<div class="section-title">Network preview · selected MST / MSF</div>', unsafe_allow_html=True)
            st.plotly_chart(_network_figure(graph, primary.selected_edges), use_container_width=True, key="overview_network_preview")
            st.caption("Cyan connections belong to the minimum spanning tree/forest; muted connections were not selected.")
        with diagnostics:
            st.markdown('<div class="section-title">Network diagnostics</div>', unsafe_allow_html=True)
            if graph.n == 0:
                st.info("Empty graph: no network connections to select.")
            elif components > 1:
                st.warning(f"Disconnected graph: {components} components. The result is a minimum spanning forest.")
            else:
                st.success("Connected graph: a minimum spanning tree is available.")
            if parallel_count:
                st.info(f"{parallel_count} additional parallel edge(s) retained as candidates.")
            if isolated:
                st.info(f"Isolated vertices: {', '.join(map(str, isolated))}")
            st.markdown('<div class="section-title">Plan summary</div>', unsafe_allow_html=True)
            st.metric("Selected connections", len(primary.selected_edges))
            st.metric("Input edge cost", f"{total_input_cost:g}")
            st.metric("Cost saved", f"{cost_saved:g}")
        with st.expander("How the planner works · viva notes"):
            st.markdown("""
            1. **Load and validate:** read an undirected weighted graph from JSON or CSV.
            2. **Sort candidate edges:** Kruskal processes edges in non-decreasing weight order.
            3. **Detect cycles:** DSU uses path compression and union by rank.
            4. **Produce the plan:** return an MST, or an MSF when the input is disconnected.
            """)
        with st.expander("Inspect input edge list"):
            st.dataframe(pd.DataFrame([{"From": e.u, "To": e.v, "Weight": e.weight} for e in graph.edges]), use_container_width=True, hide_index=True)

    with tab_graph:
        st.markdown('<div class="section-title">Interactive weighted network</div>', unsafe_allow_html=True)
        mode = st.radio(
            "Edge display",
            ["All candidate edges", "Highlight Kruskal MST / MSF"],
            horizontal=True,
            label_visibility="collapsed",
        )
        chosen_edges = primary.selected_edges if mode.startswith("Highlight") else []
        st.plotly_chart(_network_figure(graph, chosen_edges), use_container_width=True, key="input_network_chart")
        st.caption("Hover over edge markers to inspect endpoint and weight. Cyan lines are selected MST/MSF edges.")
        with st.expander("View all input edges"):
            st.dataframe(
                pd.DataFrame([{"From": e.u, "To": e.v, "Weight": e.weight} for e in graph.edges]),
                use_container_width=True, hide_index=True,
            )

    with tab_mst:
        label = "Minimum Spanning Forest" if components > 1 else "Minimum Spanning Tree"
        st.markdown(f'<div class="section-title">{label} · Kruskal + DSU</div>', unsafe_allow_html=True)
        left, right = st.columns([1.35, 1])
        with left:
            st.plotly_chart(_network_figure(graph, primary.selected_edges), use_container_width=True, key="mst_result_network_chart")
        with right:
            st.metric("Minimum total fiber cost", f"{primary.total_weight:g}")
            st.metric("Selected connections", len(primary.selected_edges))
            st.metric("Connected components", components)
            if components > 1:
                st.warning("This is an MSF: a single spanning tree does not exist.")
            elif graph.n == 1:
                st.success("Single-vertex graph: the trivial MST has zero edges.")
            elif graph.n == 0:
                st.info("Empty graph: no MST edges.")
            else:
                st.success("A spanning tree connects all vertices.")
        st.markdown("**Selected edges**")
        selected_frame = _result_frame(primary)
        st.dataframe(selected_frame, use_container_width=True, hide_index=True)
        payload = _download_payload(primary, graph)
        d1, d2 = st.columns(2)
        with d1:
            st.download_button(
                "Download result JSON",
                data=json.dumps(payload, indent=2).encode("utf-8"),
                file_name="mst_result.json",
                mime="application/json",
                use_container_width=True,
            )
        with d2:
            st.download_button(
                "Download selected edges CSV",
                data=selected_frame.to_csv(index=False).encode("utf-8"),
                file_name="mst_edges.csv",
                mime="text/csv",
                use_container_width=True,
            )

    with tab_compare:
        st.markdown('<div class="section-title">Algorithm comparison on the active graph</div>', unsafe_allow_html=True)
        ordered = [results["Kruskal + DSU"], results["Prim + Min-Heap"]]
        edge_key = _graph_key(graph)
        if len(graph.edges) <= 3000:
            with st.spinner("Running the naive DFS/BFS comparison on this graph..."):
                naive_result = _cached_naive(*edge_key)
            ordered.insert(1, naive_result)
        else:
            st.warning(
                "The naive DFS/BFS baseline can be expensive on large graphs. "
                "It is not run automatically above 3,000 edges to keep the UI responsive. "
                "Kruskal + DSU and Prim are still compared below."
            )
            if st.button("Run naive DFS/BFS anyway", type="secondary"):
                with st.spinner("Running the naive DFS/BFS baseline..."):
                    naive_result = _cached_naive(*edge_key)
                st.session_state["naive_result_key"] = (graph.n, len(graph.edges), hash(edge_key))
                st.session_state["naive_result"] = naive_result
                st.rerun()
            saved_key = (graph.n, len(graph.edges), hash(edge_key))
            if st.session_state.get("naive_result_key") == saved_key:
                ordered.insert(1, st.session_state["naive_result"])
        comparison_rows = []
        for result in ordered:
            comparison_rows.append({
                "Algorithm": result.algorithm,
                "Total cost": result.total_weight,
                "Selected edges": len(result.selected_edges),
                "Runtime (ms)": result.runtime_seconds * 1000,
                "Comparisons / heap pops": result.comparisons,
                "Find ops": result.find_ops,
                "Union ops": result.union_ops,
                "DFS visits": result.dfs_visits,
            })
        compare_df = pd.DataFrame(comparison_rows)
        costs_match = all(math.isclose(r.total_weight, primary.total_weight, rel_tol=1e-9, abs_tol=1e-9) for r in ordered)
        if costs_match:
            st.success("All algorithms currently shown produced the same minimum total cost.")
        else:
            st.error("Cost mismatch detected. Review the graph and algorithm outputs.")
        st.dataframe(
            compare_df.style.format({"Total cost": "{:g}", "Runtime (ms)": "{:.4f}"}),
            use_container_width=True, hide_index=True,
        )
        runtime_fig = px.bar(
            compare_df, x="Algorithm", y="Runtime (ms)", color="Algorithm",
            color_discrete_sequence=["#06b6d4", "#0f766e", "#94a3b8"],
            title="Kruskal vs Prim vs naive runtime on the active graph",
            text_auto=".4f",
        )
        runtime_fig.update_layout(showlegend=False, paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="white")
        st.plotly_chart(runtime_fig, use_container_width=True, key="algorithm_runtime_comparison_chart")
        st.caption(
            "Counters are algorithm-specific: Kruskal comparisons count examined edges, "
            "Prim comparisons count heap pops, and DFS visits count traversal visits."
        )
        with st.expander("Inspect algorithm outputs"):
            for result in ordered:
                st.markdown(f"**{result.algorithm}**")
                st.dataframe(_result_frame(result), use_container_width=True, hide_index=True)

    with tab_bench:
        _show_benchmarks()

    with tab_walk:
        _show_walkthrough(graph)

else:
    st.markdown(
        """
        <div class="info-card">
          <h4>Get started</h4>
          <p>Select one of the bundled sample graphs or upload your own JSON/CSV graph from the sidebar.
          The application uses the existing project loaders and algorithm implementations.</p>
        </div>
        """,
        unsafe_allow_html=True,
    )

st.markdown("---")
st.caption("CS332 CCP · Minimum-Cost Fiber-Optic Network Planning · UI layer calls the existing src modules.")
