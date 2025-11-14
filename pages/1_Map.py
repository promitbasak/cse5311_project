import streamlit as st
from graph import build_graph_from_csv
from algorithms import bfs_shortest_path, dijkstra, bellman_ford
import os
import folium
from streamlit_folium import st_folium
from matplotlib import pyplot as plt
from folium import (
    FeatureGroup,
    LayerControl,
    Map,
    Marker,
    PolyLine,
    CircleMarker,
    Popup,
    Icon,
)
from folium.plugins import MiniMap, Fullscreen, MeasureControl, LocateControl
import pandas as pd
import numpy as np

# PATH CONFIG
DATA_DIR = os.path.join(os.path.dirname(__file__), "..", "data")
LANDMARKS_CSV = os.path.join(DATA_DIR, "landmarks.csv")
EDGES_CSV = os.path.join(DATA_DIR, "edges.csv")
NODES_CSV = os.path.join(DATA_DIR, "nodes.csv")

# STREAMLIT CONFIG
st.set_page_config(layout="wide", page_title="Walk@UTA")
st.title("Walk@UTA — UTA Shortest Walking Path Visualizer")

if not os.path.exists(NODES_CSV) or not os.path.exists(EDGES_CSV):
    st.warning("⚠️ Data not found. Run `cd data && python extract_graph_from_osm.py` first.")
    st.stop()

# LOAD DATA
nodes, landmarks, graph = build_graph_from_csv(NODES_CSV, EDGES_CSV, LANDMARKS_CSV)
labels = {lm["osm_id"]: lm["name"] for lm in landmarks}
landmark_list = [lm["osm_id"] for lm in landmarks]
node_dict = {node["node"]: [node["lat"], node["long"]] for node in nodes}
node_list = list(node_dict.keys())
nearest_nodes = {lm["osm_id"]: lm["nearest_node"] for lm in landmarks}

# SESSION STATE
if "results" not in st.session_state:
    st.session_state.results = []  # list of (name, path, dist, elapsed, color)
if "last_query" not in st.session_state:
    st.session_state.last_query = {}


# draw map feature groups
def build_base_map():
    avg_lat = sum([n["lat"] for n in nodes]) / len(nodes)
    avg_lon = sum([n["long"] for n in nodes]) / len(nodes)
    m = Map(location=[avg_lat, avg_lon], zoom_start=16, control_scale=True)
    # plugins
    MiniMap(toggle_display=True).add_to(m)
    Fullscreen().add_to(m)
    MeasureControl(position="bottomleft", primary_length_unit="meters").add_to(m)
    LocateControl().add_to(m)
    return m

st.subheader("Campus Map")

# Sidebar controls for Map
with st.sidebar:
    st.header("Map Controls")
    src = st.selectbox(
        "Source Landmark",
        landmark_list,
        format_func=lambda x: labels.get(x, str(x)),
        key="map_src",
    )
    tgt = st.selectbox(
        "Target Landmark",
        landmark_list,
        format_func=lambda x: labels.get(x, str(x)),
        key="map_tgt",
    )

    st.markdown("**Layers to add**")
    add_landmarks = st.checkbox("Add Landmarks layer", value=True)
    add_all_nodes = st.checkbox("Add All Graph Nodes layer", value=False)

    st.markdown("**Algorithms**")
    show_bfs = st.checkbox("BFS (unweighted)", value=True, key="map_bfs")
    show_dij = st.checkbox("Dijkstra", value=True, key="map_dij")
    show_bf = st.checkbox("Bellman-Ford", value=True, key="map_bf")

    col_a, col_b = st.columns([1, 1])
    run_btn = col_a.button("Compute", key="map_run", type="primary")
    clear_btn = col_b.button("Clear Paths", key="map_clear", type="secondary")

    st.markdown("---")
    st.caption("Tip: Use the Layer Control on the map to toggle visibility after layers are added.")

# Build map and feature groups
m = build_base_map()
fg_landmarks = FeatureGroup(name="Landmarks", show=add_landmarks)
fg_allnodes = FeatureGroup(name="All Graph Nodes", show=add_all_nodes)
fg_bfs = FeatureGroup(name="BFS Path", show=show_bfs)
fg_dij = FeatureGroup(name="Dijkstra Path", show=show_dij)
fg_bf = FeatureGroup(name="Bellman-Ford Path", show=show_bf)

# Add landmarks as individual markers
type_color = {
    "building": "cadetblue",
    "park": "green",
    "university": "purple",
    "college": "darkpurple",
    "library": "orange",
    "default": "cadetblue",
}

if add_landmarks:
    for lm in landmarks:
        lt, ln = lm["latitude"], lm["longitude"]
        ltype = (lm.get("type") or "").lower()
        color = type_color.get(ltype, type_color["default"])
        popup_html = f"<b>{lm['name']}</b><br><small>Type: {lm.get('type','')}</small><br><small>osm_id: {lm['osm_id']}</small>"
        Popup(popup_html, max_width=300).add_to(
            CircleMarker(
                location=[lt, ln],
                radius=6,
                color=color,
                fill=True,
                fill_opacity=0.9,
            )
        )
        CircleMarker(
            location=[lt, ln],
            radius=6,
            color=color,
            fill=True,
            fill_opacity=0.9,
            tooltip=lm["name"],
        ).add_to(fg_landmarks)

if add_all_nodes:
    # show every graph node as small faint dot
    for nid, (lat, lon) in node_dict.items():
        CircleMarker(location=[lat, lon], radius=2, color="#444", fill=True, fill_opacity=0.3).add_to(fg_allnodes)

# Compute shortest paths
if run_btn:
    st.session_state.results = []  
    true_src = nearest_nodes[src]
    true_tgt = nearest_nodes[tgt]
    st.session_state.last_query = {"src": src, "tgt": tgt}

    if show_bfs:
        (path_bfs, dist_bfs), t_bfs = bfs_shortest_path(graph, true_src, true_tgt)
        st.session_state.results.append(("BFS", path_bfs, dist_bfs, t_bfs, "#2B7CE9"))

    if show_dij:
        (path_dij, dist_dij), t_dij = dijkstra(graph, true_src, true_tgt)
        st.session_state.results.append(("Dijkstra", path_dij, dist_dij, t_dij, "#00A86B"))

    if show_bf:
        (path_bf, dist_bf), t_bf = bellman_ford(graph, node_list, true_src, true_tgt)
        st.session_state.results.append(("Bellman-Ford", path_bf, dist_bf, t_bf, "#E03C31"))

if clear_btn:
    st.session_state.results = []
    st.session_state.last_query = {}

# Draw stored results
for name, path, dist, elapsed, color in st.session_state.results:
    if not path:
        avg_lat = sum([n["lat"] for n in nodes]) / len(nodes)
        avg_lon = sum([n["long"] for n in nodes]) / len(nodes)
        Marker(location=[avg_lat, avg_lon], popup=f"{name}: No path found", icon=Icon(color="gray")).add_to(m)
        continue

    coords = [(node_dict[n][0], node_dict[n][1]) for n in path]

    glow = PolyLine(locations=coords, color=color, weight=12, opacity=0.25)
    main_line = PolyLine(locations=coords, color=color, weight=5, opacity=0.95)

    mid_idx = max(0, len(coords) // 2)
    mid_lat, mid_lon = coords[mid_idx]
    info_html = f"<b>{name}</b><br>Distance: {dist:.2f}<br>Time: {elapsed:.4f}s"
    popup = Popup(info_html, max_width=300)

    if name.lower().startswith("bfs"):
        glow.add_to(fg_bfs)
        main_line.add_to(fg_bfs)
        Marker(location=[mid_lat, mid_lon], popup=popup, icon=Icon(color="blue", icon="info-sign")).add_to(fg_bfs)
    elif name.lower().startswith("dijkstra"):
        glow.add_to(fg_dij)
        main_line.add_to(fg_dij)
        Marker(location=[mid_lat, mid_lon], popup=popup, icon=Icon(color="green", icon="info-sign")).add_to(fg_dij)
    else:
        glow.add_to(fg_bf)
        main_line.add_to(fg_bf)
        Marker(location=[mid_lat, mid_lon], popup=popup, icon=Icon(color="red", icon="info-sign")).add_to(fg_bf)

# Add start/end pins 
if st.session_state.last_query:
    try:
        src_id = st.session_state.last_query.get("src")
        tgt_id = st.session_state.last_query.get("tgt")
        src_lat, src_lon = [(lm["latitude"], lm["longitude"]) for lm in landmarks if lm["osm_id"] == src_id][0]
        tgt_lat, tgt_lon = [(lm["latitude"], lm["longitude"]) for lm in landmarks if lm["osm_id"] == tgt_id][0]
        Marker(location=[src_lat, src_lon], popup=Popup(f"<b>Start</b><br>{labels[src_id]}", max_width=200), icon=Icon(color="lightgray", icon="play")).add_to(m)
        Marker(location=[tgt_lat, tgt_lon], popup=Popup(f"<b>Target</b><br>{labels[tgt_id]}", max_width=200), icon=Icon(color="darkpurple", icon="stop")).add_to(m)
    except Exception:
        pass

# Add feature groups to map 
if add_landmarks:
    fg_landmarks.add_to(m)
if add_all_nodes:
    fg_allnodes.add_to(m)
# Always add path groups 
fg_bfs.add_to(m)
fg_dij.add_to(m)
fg_bf.add_to(m)

LayerControl(collapsed=False).add_to(m)

legend_html = """
<div style="
    position: fixed;
    bottom: 70px;
    left: 10px;
    width: 190px;
    z-index:9999;
    background-color: rgba(255,255,255,0.9);
    border-radius:6px;
    padding:8px;
    font-size:12px;">
    <b>Legend</b><br>
    Landmarks<br>
    Nodes<br>
    <span style="display:inline-block;width:12px;height:8px;background:#2B7CE9;margin-right:6px;"></span> BFS<br>
    <span style="display:inline-block;width:12px;height:8px;background:#00A86B;margin-right:6px;"></span> Dijkstra<br>
    <span style="display:inline-block;width:12px;height:8px;background:#E03C31;margin-right:6px;"></span> Bellman-Ford
</div>
"""
m.get_root().html.add_child(folium.Element(legend_html))

st_folium(m, width=900, height=700)

st.markdown("---")
st.header("Results")

if not st.session_state.results:
    st.info("No routes computed yet. Choose landmarks and click Compute.")
else:
    for name, path, dist, elapsed, color in st.session_state.results:
        if not path:
            st.error(f"{name}: No path found.")
            continue
        path_str = " → ".join(map(str, path))
        card_html = f"""
        <div style="background:#ffffff;border-left:6px solid {color};padding:10px;border-radius:8px;margin-bottom:8px;">
            <div style="display:flex;justify-content:space-between;align-items:center;">
                <div>
                    <b style="font-size:16px">{name}</b><br>
                    <span style="color:#666">Distance: {dist:.2f} • Time: {elapsed:.4f}s</span>
                </div>
                <div>
                </div>
            </div>
            <div style="margin-top:8px;color:#444;font-size:13px;">{path_str}</div>
        </div>
        """
        st.markdown(card_html, unsafe_allow_html=True)

st.markdown("---")
st.subheader("Utilities")
if st.button("Export last path as CSV"):
    if st.session_state.results:
        import io, csv

        last = st.session_state.results[-1]
        _, path, dist, elapsed, _ = last
        buf = io.StringIO()
        writer = csv.writer(buf)
        writer.writerow(["node_id", "lat", "lon"])
        for nid in path:
            lat, lon = node_dict[nid]
            writer.writerow([nid, lat, lon])
        st.download_button("⬇️ Download CSV", data=buf.getvalue(), file_name="route.csv", mime="text/csv")
    else:
        st.warning("No path to export.")

