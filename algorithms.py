import math
import time
from typing import Tuple

from structures import MinHeap, Deque


def timeit(func):
    def wrapper(*args, **kwargs):
        t0 = time.perf_counter()
        res = func(*args, **kwargs)
        t1 = time.perf_counter()
        return res, (t1 - t0)

    return wrapper


def reconstruct_path(prev, source, target):
    """Reconstruct path from prev map (node -> predecessor)."""
    if target not in prev and source != target:
        # no path
        return []
    path = []
    cur = target
    while cur is not None:
        path.append(cur)
        if cur == source:
            break
        cur = prev.get(cur, None)
        if cur is None and path[-1] != source:
            # not connected
            return []
    path.reverse()
    return path


@timeit
def bfs_shortest_path(graph: dict, source: int, target: int) -> Tuple[list, float]:
    """
    BFS for unweighted graphs. Returns (path, distance).
    """
    if source == target:
        return ([source], 0)

    visited = set([source])
    q = Deque([source])
    prev = {source: None}
    dist = {source: 0}

    while q:
        u = q.popleft()
        for v, _w in graph.get(u, []):
            if v not in visited:
                visited.add(v)
                prev[v] = u
                dist[v] = dist[u] + 1
                if v == target:
                    path = reconstruct_path(prev, source, target)
                    return (path, dist[target])
                q.append(v)
    return ([], math.inf)


@timeit
def dijkstra(graph, source, target) -> Tuple[list, float]:
    """
    Dijkstra's algorithm using a min-heap.
    Graph is adjacency dict: node -> list of (neighbor, weight)
    Returns (path, total_weight). If no path return ([], math.inf)
    """
    # distances and predecessors
    dist = {source: 0}
    prev = {source: None}
    heap = MinHeap()
    heap.heappush((0, source))
    visited = set()

    while heap:
        d_u, u = heap.heappop()
        if u in visited:
            continue
        visited.add(u)

        if u == target:
            path = reconstruct_path(prev, source, target)
            return (path, d_u)

        for v, w in graph.get(u, []):
            if v in visited:
                continue
            nd = d_u + w
            if nd < dist.get(v, math.inf):
                dist[v] = nd
                prev[v] = u
                heap.heappush((nd, v))

    return ([], math.inf)


@timeit
def bellman_ford(graph, nodes, source, target) -> Tuple[list, float]:
    """
    Bellman-Ford algorithm.
    graph: adjacency dict node -> list of (neighbor, weight)
    nodes: iterable of all nodes
    Returns (path, distance). If a negative cycle reachable from source and on path to target,
    returns ([], -inf) to signal negative cycle effect.
    """
    dist = {v: math.inf for v in nodes}
    prev = {v: None for v in nodes}
    dist[source] = 0

    n = len(list(nodes))
    # relax edges repeatedly
    for i in range(n - 1):
        updated = False
        for u in graph:
            du = dist.get(u, math.inf)
            if du == math.inf:
                continue
            for v, w in graph.get(u, []):
                if du + w < dist.get(v, math.inf):
                    dist[v] = du + w
                    prev[v] = u
                    updated = True
        if not updated:
            break

    # check for negative-weight cycles reachable from source
    for u in graph:
        du = dist.get(u, math.inf)
        if du == math.inf:
            continue
        for v, w in graph.get(u, []):
            if du + w < dist.get(v, math.inf):
                # negative cycle detected that affects reachable node v
                return ([], -math.inf)

    if dist.get(target, math.inf) == math.inf:
        return ([], math.inf)
    path = reconstruct_path(prev, source, target)
    return (path, dist[target])
