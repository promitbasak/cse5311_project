import streamlit as st
import time
import numpy as np
import pandas as pd
from matplotlib import pyplot as plt

from graph import generate_random_graph
from algorithms import bfs_shortest_path, dijkstra, bellman_ford

st.set_page_config(layout="wide", page_title="Algorithm Comparison")
st.title("⚖️ Algorithm Runtime Comparison")


with st.sidebar:
    st.header("Comparison Settings")
    algos_to_compare = st.multiselect("Algorithms", ["BFS", "Dijkstra", "Bellman-Ford"], default=["Dijkstra", "Bellman-Ford"])
    size_range = st.slider("Input size range (nodes)", 10, 1200, (50, 450), step=50)
    step = st.number_input("Step size", min_value=10, max_value=500, value=100)
    density = st.slider("Graph density (edges ≈ density × nodes)", 1.0, 6.0, 2.5)
    seed = st.number_input("Random seed", value=42)
    run_comp = st.button("Run Comparison", key="comp_run", type="primary")

if run_comp:
    st.info("Running benchmarks... this may take some time depending on sizes and algorithms.")
    min_n, max_n = size_range
    sizes = list(range(min_n, max_n + 1, step))
    times = {algo: [] for algo in algos_to_compare}
    edges_counts = []
    graph_store = {}

    for n in sizes:
        num_edges = max(n - 1, int(density * n))
        g = generate_random_graph(n, num_edges, weighted=True, seed=seed)
        graph_store[n] = g
        ecount = sum(len(nei) for nei in g.values()) // 2
        edges_counts.append(ecount)
        src_node, tgt_node = list(g.keys())[0], list(g.keys())[-1]

        for algo in algos_to_compare:
            t0 = time.time()
            if algo == "BFS":
                bfs_shortest_path(g, src_node, tgt_node)
            elif algo == "Dijkstra":
                dijkstra(g, src_node, tgt_node)
            elif algo == "Bellman-Ford":
                bellman_ford(g, list(g.keys()), src_node, tgt_node)
            t1 = time.time()
            times[algo].append((t1 - t0) * 1000.0)  # ms

    df = pd.DataFrame(times, index=sizes)
    df.index.name = "Nodes"

    st.session_state["sizes"] = sizes
    st.session_state["edges"] = edges_counts
    st.session_state["df"] = df
    st.session_state["graphs"] = graph_store

    st.success("Done!")

if "df" in st.session_state:

    df = st.session_state["df"]
    sizes = st.session_state["sizes"]
    edges_counts = st.session_state["edges"]
    graphs = st.session_state["graphs"]

    # GRAPH VISUALIZATION
    st.header("📌 Graph Visualization")

    selected_n = st.selectbox("Pick a graph size:", sizes)

    graph = graphs[selected_n]
    nodes = list(graph.keys())

    # Simple X-Y coordinates (pure python)
    xs = np.linspace(0, 1, len(nodes))
    ys = np.random.rand(len(nodes))  # random layout

    node_positions = {node: (xs[i], ys[i]) for i, node in enumerate(nodes)}

    figG, axG = plt.subplots(figsize=(10, 7))

    for u in graph:
        for v, w in graph[u]:
            x1, y1 = node_positions[u]
            x2, y2 = node_positions[v]
            axG.plot([x1, x2], [y1, y2], linewidth=0.6)

    xn = [node_positions[n][0] for n in nodes]
    yn = [node_positions[n][1] for n in nodes]
    axG.scatter(xn, yn, s=25, color="black")

    start, end = nodes[0], nodes[-1]
    axG.scatter(
        [node_positions[start][0]], [node_positions[start][1]],
        s=90, color="green", label="Start"
    )
    axG.scatter(
        [node_positions[end][0]], [node_positions[end][1]],
        s=90, color="red", label="End"
    )

    axG.set_title(f"Graph with {selected_n} nodes")
    axG.axis("off")
    axG.legend()
    st.pyplot(figG)

    # BENCHMARK VISUALIZATION
    st.header("📊 Benchmark Visualization")

    plot_choice = st.selectbox(
        "Select benchmark plot:",
        [
            "Runtime vs Nodes",
            "Runtime vs Edges",
            "Normalized Runtime Ratio"
        ]
    )

    # Plot 1
    if plot_choice == "Runtime vs Nodes":
        fig1, ax1 = plt.subplots(figsize=(12, 7))
        for algo in df.columns:
            ax1.plot(df.index, df[algo], marker='o', label=algo)
        ax1.set_title("Runtime vs Nodes")
        ax1.set_xlabel("Nodes")
        ax1.set_ylabel("ms")
        ax1.grid(True)
        ax1.legend()
        st.pyplot(fig1)

    # Plot 2
    if plot_choice == "Runtime vs Edges":
        fig2, ax2 = plt.subplots(figsize=(12, 7))
        for algo in df.columns:
            ax2.plot(edges_counts, df[algo], marker='o', label=algo)
        ax2.set_title("Runtime vs Edges")
        ax2.set_xlabel("Edges")
        ax2.set_ylabel("ms")
        ax2.grid(True)
        ax2.legend()
        st.pyplot(fig2)

    # Plot 3
    if plot_choice == "Normalized Runtime Ratio":
        ratio = df.div(df.min(axis=1), axis=0)
        fig3, ax3 = plt.subplots(figsize=(12, 7))
        for algo in df.columns:
            ax3.plot(df.index, ratio[algo], marker='o', label=algo)
        ax3.set_title("Normalized Ratio")
        ax3.set_xlabel("Nodes")
        ax3.set_ylabel("Ratio")
        ax3.grid(True)
        ax3.legend()
        st.pyplot(fig3)
    
    # Analysis
    st.subheader("Summary Table (ms)")
    styled = df.style.highlight_min(axis=1, color="#d4edda").format("{:.3f}")
    st.dataframe(styled)

    st.subheader("Quick Analysis")
    avg_times = df.mean(axis=0)
    best = avg_times.idxmin()
    st.write(f"➡️ **Recommended algorithm**: **{best}**")
    avg_times.name = "Avg. time (ms)"
    st.dataframe(avg_times.round(3))

else:
    st.info("Configure and run the comparison first.")
