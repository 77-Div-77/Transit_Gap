"""Shortest paths between projected points and directional OSM edges."""
from dataclasses import dataclass
import heapq

import numpy as np
from scipy.sparse import coo_matrix
from scipy.sparse.csgraph import dijkstra
from scipy.spatial import cKDTree


@dataclass
class Snaps:
    edge: np.ndarray
    fraction: np.ndarray
    offset: np.ndarray

    def select(self, selector):
        return Snaps(self.edge[selector], self.fraction[selector], self.offset[selector])


class Network:
    def __init__(self, path, eligible=None):
        with np.load(path) as graph:
            self.xy = graph["xy"]
            self.edges = graph["edges"]
            self.length = graph["length_m"]
            self.direction = graph["direction"]
        u, v = self.edges.T
        self.start = self.xy[u]
        self.delta = self.xy[v] - self.start
        self.midpoint = self.start + self.delta / 2
        lengths = self.length
        allowed = np.ones(len(lengths), dtype=bool) if eligible is None else eligible
        self.bins = []
        lower = 0
        for upper in (15, 35, 80, 180, 400, float("inf")):
            ids = np.flatnonzero(allowed & (lengths > lower) & (lengths <= upper))
            if len(ids):
                self.bins.append((ids, cKDTree(self.midpoint[ids]), lengths[ids].max() / 2))
            lower = upper
        forward, backward = self.direction >= 0, self.direction <= 0
        src = np.r_[u[forward], v[backward]]
        dst = np.r_[v[forward], u[backward]]
        weight = np.r_[lengths[forward], lengths[backward]]
        order = np.lexsort((weight, dst, src))
        src, dst, weight = src[order], dst[order], weight[order]
        keep = np.r_[True, (src[1:] != src[:-1]) | (dst[1:] != dst[:-1])]
        n = len(self.xy)
        self.graph = coo_matrix((weight[keep], (src[keep], dst[keep])), shape=(n, n)).tocsr()
        self.reverse = self.graph.T.tocsr()

    def snap(self, xy, limit):
        """Find the exact nearest eligible segment within the stated offset."""
        best_edge = np.full(len(xy), -1, dtype=int)
        best_t = np.zeros(len(xy))
        best = np.full(len(xy), limit**2, dtype=float)
        for ids, tree, radius in self.bins:
            # Midpoint distance is bounded by the snap offset plus half the segment length.
            nearby = tree.query_ball_point(xy, np.sqrt(best) + radius + 1e-8, workers=4)
            counts = np.fromiter(map(len, nearby), dtype=int, count=len(xy))
            if not counts.sum():
                continue
            point = np.repeat(np.arange(len(xy)), counts)
            edge = ids[np.concatenate(nearby[counts > 0]).astype(int)]
            diff = xy[point] - self.start[edge]
            delta = self.delta[edge]
            t = np.clip(np.einsum("ij,ij->i", diff, delta) / self.length[edge]**2, 0, 1)
            remaining = diff - t[:, None] * delta
            squared = np.einsum("ij,ij->i", remaining, remaining)
            order = np.lexsort((edge, squared, point))
            chosen = order[np.r_[True, point[order][1:] != point[order][:-1]]]
            p = point[chosen]
            better = (squared[chosen] < best[p]) | ((squared[chosen] == best[p]) &
                       ((best_edge[p] < 0) | (edge[chosen] < best_edge[p])))
            chosen = chosen[better]
            p = point[chosen]
            best[p], best_edge[p], best_t[p] = squared[chosen], edge[chosen], t[chosen]
        return Snaps(best_edge, best_t, np.where(best_edge >= 0, np.sqrt(best), np.inf))

    def endpoints(self, snaps, arriving):
        e = snaps.edge
        t = snaps.fraction
        nodes = self.edges[e]
        cost = np.column_stack((t, 1 - t)) * self.length[e, None]
        direction = self.direction[e] * (1 if arriving else -1)
        admissible = np.column_stack((direction >= 0, direction <= 0)) | (cost < 1e-8)
        return nodes, np.where(admissible & (e[:, None] >= 0), cost + snaps.offset[:, None], np.inf)

    def distances_to(self, origins, targets, limit=np.inf, local=False):
        """Include origin connectors, same-edge paths and target connectors."""
        seeds, cost = self.endpoints(targets, arriving=True)
        origins_nodes, origins_cost = self.endpoints(origins, arriving=False)
        if local:
            # A transfer touches a small subgraph, so reuse the CSR without copying it.
            distances = self.bounded_distances(seeds.ravel(), cost.ravel(), limit)
            values = np.fromiter((distances.get(n, np.inf) for n in origins_nodes.ravel()),
                                 dtype=float).reshape(origins_nodes.shape)
        else:
            best = np.full(len(self.xy), np.inf)
            np.minimum.at(best, seeds.ravel(), cost.ravel())
            selected = np.flatnonzero(np.isfinite(best))
            if not len(selected):
                return np.full(len(origins.edge), np.inf)
            augmented = coo_matrix(
                (best[selected], (np.full(len(selected), len(self.xy)), selected)),
                shape=(len(self.xy)+1, len(self.xy)+1)).tocsr()
            reverse = self.reverse.tocoo()
            augmented += coo_matrix((reverse.data, (reverse.row, reverse.col)),
                                    shape=augmented.shape).tocsr()
            # Sparse addition drops zero-weight links, so retain an insignificant positive cost.
            zeros = selected[best[selected] == 0]
            if len(zeros):
                augmented += coo_matrix((np.full(len(zeros), 1e-9),
                                        (np.full(len(zeros), len(self.xy)), zeros)),
                                       shape=augmented.shape).tocsr()
            values = dijkstra(augmented, directed=True, indices=len(self.xy),
                              limit=limit)[origins_nodes]
        distances = np.min(values + origins_cost, axis=1)
        same_edge = {}
        for e, t, offset in zip(targets.edge, targets.fraction, targets.offset):
            if e >= 0:
                same_edge.setdefault(e, []).append((t, offset))
        for i in np.flatnonzero(origins.edge >= 0):
            e = origins.edge[i]
            for t, offset in same_edge.get(e, ()):
                delta = t - origins.fraction[i]
                if abs(delta) < 1e-10 or self.direction[e] * delta >= 0:
                    distances[i] = min(distances[i], offset + origins.offset[i] +
                                       abs(delta) * self.length[e])
        return np.where(distances <= limit + 1e-8, distances, np.inf)

    def bounded_distances(self, nodes, costs, limit):
        graph = self.reverse
        distance = {}
        queue = []
        for node, cost in zip(nodes, costs):
            if cost <= limit and cost < distance.get(node, np.inf):
                distance[node] = cost
                heapq.heappush(queue, (cost, node))
        while queue:
            cost, node = heapq.heappop(queue)
            if cost > distance[node]:
                continue
            for index in range(graph.indptr[node], graph.indptr[node+1]):
                nxt = graph.indices[index]
                new_cost = cost + graph.data[index]
                if new_cost <= limit and new_cost < distance.get(nxt, np.inf):
                    distance[nxt] = new_cost
                    heapq.heappush(queue, (new_cost, nxt))
        return distance
