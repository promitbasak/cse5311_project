import math
import random
from typing import Tuple, List, Dict
import pandas as pd


def build_graph_from_csv(
    nodes_csv: str, edges_csv: str, landmarks_csv: str
) -> Tuple[dict, dict, dict]:
    nodes = pd.read_csv(nodes_csv)
    edges = pd.read_csv(edges_csv)
    landmarks = pd.read_csv(landmarks_csv)

    graph = {}
    edges = list(
        zip(
            edges.iloc[:, 0].tolist(),
            edges.iloc[:, 1].tolist(),
            edges.iloc[:, 2].tolist(),
        )
    )
    for u, v, w in edges:
        graph.setdefault(u, []).append((v, w))
        graph.setdefault(v, []).append((u, w))  # undirected by default
    nodes = nodes.to_dict(orient="records")
    landmarks = landmarks.to_dict(orient="records")
    return nodes, landmarks, graph


def build_graph_from_dict(
    nodes_dict, edges_list, undirected=True
) -> Tuple[dict, dict, list]:
    graph = {}
    for u, v, w in edges_list:
        graph.setdefault(u, []).append((v, w))
        if undirected:
            graph.setdefault(v, []).append((u, w))
    node_list = list(nodes_dict.keys())
    return nodes_dict, graph, node_list


def euclidean_distance(a, b):
    return math.hypot(a[0] - b[0], a[1] - b[1])


def generate_random_graph(
    num_nodes: int, num_edges: int, weighted: bool = True, seed: int = None
) -> Dict[str, List[Tuple[str, float]]]:
    """
    Generate a connected undirected random graph in the format used across the project:
    """
    if seed is not None:
        random.seed(seed)

    if num_nodes <= 0:
        return {}

    min_edges = max(0, num_nodes - 1)
    if num_edges < min_edges:
        num_edges = min_edges

    nodes = [f"N{i}" for i in range(num_nodes)]

    graph: Dict[str, List[Tuple[str, float]]] = {nid: [] for nid in nodes}

    edges_set = set()

    shuffled = nodes[:]
    random.shuffle(shuffled)
    for i in range(num_nodes - 1):
        u = shuffled[i]
        v = shuffled[i + 1]
        if weighted:
            w = random.uniform(1.0, 10.0)
        else:
            w = 1.0
        # add undirected edge
        graph[u].append((v, w))
        graph[v].append((u, w))
        edges_set.add((min(u, v), max(u, v)))

    possible_pairs = [
        (nodes[i], nodes[j]) for i in range(num_nodes) for j in range(i + 1, num_nodes)
    ]
    random.shuffle(possible_pairs)

    idx = 0
    while len(edges_set) < num_edges and idx < len(possible_pairs):
        u, v = possible_pairs[idx]
        idx += 1
        key = (min(u, v), max(u, v))
        if key in edges_set:
            continue
        w = random.uniform(1.0, 10.0) if weighted else 1.0
        graph[u].append((v, w))
        graph[v].append((u, w))
        edges_set.add(key)

    return graph
