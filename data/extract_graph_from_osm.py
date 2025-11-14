import argparse
import json
import math
import os
from pathlib import Path

import pandas as pd
import geopandas as gpd
from shapely.geometry import Point

import osmnx as ox
from osmnx import graph as ox_graph
from osmnx import features as ox_features
from osmnx import distance as ox_distance


def haversine_m(lat1, lon1, lat2, lon2):
    """Haversine distance in meters."""
    R = 6371000.0
    phi1, phi2 = math.radians(lat1), math.radians(lat2)
    dphi = math.radians(lat2 - lat1)
    dlambda = math.radians(lon2 - lon1)
    a = (
        math.sin(dphi / 2.0) ** 2
        + math.cos(phi1) * math.cos(phi2) * math.sin(dlambda / 2.0) ** 2
    )
    return 2 * R * math.atan2(math.sqrt(a), math.sqrt(1 - a))


def geom_centroid_latlon(geom):
    pt = geom if geom.geom_type == "Point" else geom.centroid
    return float(pt.y), float(pt.x)


def extract_from_osm(
    osm_path: str,
    landmark_tags: dict = None,
    filter_highways: set = None,
    simplify_graph: bool = True,
    retain_all: bool = False,
    bidirectional: bool = True,
):
    """
    Parameters:
      osm_path: path to local .osm XML file
      landmark_tags: dict of tags to feed to features_from_xml (see OSMnx tags format)
      filter_highways: if filter the highways keep only walkable edges
      simplify_graph: whether to simplify graph topology after reading
      retain_all: pass to graph_from_xml to keep disconnected components if True
      bidirectional: pass to graph_from_xml to add reverse edges for one-way ways
    """

    if not os.path.exists(osm_path):
        raise FileNotFoundError(f"{osm_path} not found")

    allowed_edge_highways = None
    if filter_highways:
        allowed_edge_highways = set(
            [
                "footway",
                "path",
                "pedestrian",
                "residential",
                "tertiary",
                "living_street",
                "service",
                "track",
                "unclassified",
            ]
        )

    # 1. read features from the OSM XML file
    if landmark_tags is None:
        landmark_tags = {
            "building": True,
            "leisure": ["park", "garden"],
            "amenity": [
                "university",
                "college",
                "library",
                "school",
                "theatre",
                "hospital",
            ],
            "tourism": True,
            "office": True,
        }

    print("Loading OSM features (landmarks) from XML...")
    gdf = ox_features.features_from_xml(osm_path, tags=landmark_tags)
    gdf = gdf.reset_index(level=[0, 1]).rename(
        columns={"level_0": "element_type", "level_1": "osm_id"}
    )

    # keep only rows with a geometry
    gdf = gdf[~gdf.geometry.isna()].copy()
    print(f"Found {len(gdf)} feature geometries (pre-filter)")

    # collect the landmarks
    records = []
    for idx, row in gdf.iterrows():
        osm_id = row.get("id", idx)

        landmark_type = None
        for k in ("building", "leisure", "amenity", "tourism", "office"):
            v = row.get(k)
            if not pd.isnull(v):
                landmark_type = "building" if v == "yes" else v
                break

        name = row.get("name")
        if not name or pd.isnull(name):
            continue
        lat, lon = geom_centroid_latlon(row["geometry"])

        records.append(
            {
                "osm_id": int(osm_id),
                "name": name,
                "type": landmark_type if landmark_type is not None else "",
                "latitude": lat,
                "longitude": lon,
            }
        )

    landmarks_df = pd.DataFrame.from_records(records).sort_values(by="name")
    landmarks_df.drop_duplicates(subset=["name"], keep="first", inplace=True)

    # 2. build the walkable graph from the OSM XML file
    print("Loading graph from OSM XML...")
    G = ox_graph.graph_from_xml(
        osm_path,
        bidirectional=bidirectional,
        simplify=simplify_graph,
        retain_all=retain_all,
    )
    print(f"Graph loaded: {len(G.nodes)} nodes, {len(G.edges)} edges (raw).")

    # filter edges by highway types (if provided): collect only edges whose "highway" tag is in allowed set.
    if allowed_edge_highways is not None:
        print("Filtering edges by allowed highway types...")
        filtered_edges = []
        for u, v, key, data in G.edges(keys=True, data=True):
            hw = data.get("highway")
            if hw is not None:
                if isinstance(hw, (list, tuple, set)):
                    if any(str(h).lower() in allowed_edge_highways for h in hw):
                        filtered_edges.append((u, v, key, data))
                elif str(hw).lower() in allowed_edge_highways:
                    filtered_edges.append((u, v, key, data))

        print(f"Keeping {len(filtered_edges)} edges after highway filter.")
    else:
        filtered_edges = list(G.edges(keys=True, data=True))

    # 3. produce edges.csv with distances
    edge_rows = []
    nodes = {}

    for u, v, key, data in filtered_edges:
        node_u = G.nodes[u]
        node_v = G.nodes[v]
        lat_u, lon_u = float(node_u.get("y")), float(node_u.get("x"))
        lat_v, lon_v = float(node_v.get("y")), float(node_v.get("x"))
        nodes[u] = [lat_u, lon_u]
        nodes[v] = [lat_v, lon_v]
        length = data.get("length")
        if length is None:
            length = haversine_m(lat_u, lon_u, lat_v, lon_v)
        edge_rows.append({"u": u, "v": v, "distance_m": float(length)})

    edges_df = pd.DataFrame(edge_rows)
    nodes_df = pd.DataFrame(
        [{"node": k, "lat": v[0], "long": v[1]} for k, v in nodes.items()]
    )

    # 4. find nearest graph node for each landmark (so landmarks attach to graph)
    print("Matching landmarks to nearest graph nodes...")
    lons = landmarks_df["longitude"].tolist()
    lats = landmarks_df["latitude"].tolist()
    nearest_node_ids = ox_distance.nearest_nodes(G, lons, lats)
    landmarks_df["nearest_node"] = nearest_node_ids

    # 5. save CSVs
    landmarks_df.to_csv("landmarks.csv", index=False)
    edges_df.to_csv("edges.csv", index=False)
    nodes_df.to_csv("nodes.csv", index=False)

    print(f"Saved landmarks: landmarks.csv ({len(landmarks_df)})")
    print(f"Saved edges: edges.csv ({len(edges_df)})")
    print(f"Saved nodes: nodes.csv ({len(nodes_df)})")

    return landmarks_df, edges_df, nodes_df, G


def main():
    parser = argparse.ArgumentParser(
        description="Extract landmarks and walkable edges from a .osm file"
    )
    parser.add_argument("osm_file", help="path to .osm XML file")
    parser.add_argument(
        "--no-simplify", action="store_true", help="don't simplify graph topology"
    )
    parser.add_argument(
        "--retain-all",
        action="store_true",
        help="retain all graph components including disconnected nodes",
    )
    parser.add_argument(
        "--no-bidirectional",
        action="store_true",
        help="do not force bidirectional edges for one-way ways",
    )
    parser.add_argument(
        "--filter-highways",
        action="store_true",
        help="filter edges to walkable highway types (footway,path,pedestrian,residential,tertiary)",
    )
    args = parser.parse_args()

    landmark_tags = {
        "building": True,
        "leisure": ["park", "garden"],
        "amenity": [
            "university",
            "college",
            "library",
            "school",
            "theatre",
            "hospital",
        ],
        "tourism": True,
        "office": True,
    }

    extract_from_osm(
        args.osm_file,
        landmark_tags=landmark_tags,
        filter_highways=args.filter_highways,
        simplify_graph=not args.no_simplify,
        retain_all=args.retain_all,
        bidirectional=not args.no_bidirectional,
    )


if __name__ == "__main__":
    main()
