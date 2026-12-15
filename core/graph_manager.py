import json
import math
import networkx as nx


class GraphManager:
    """
    Manages the 'State Space' of the city graph.
    The graph nodes represent states (junctions), and edges represent potential actions (roads).
    """

    def __init__(self, city_map_path):
        with open(city_map_path, "r", encoding="utf-8") as f:
            self.data = json.load(f)

        self.G = nx.DiGraph()
        self.positions = {}
        self.node_names = {}

        for node in self.data["nodes"]:
            self.G.add_node(node["id"], pos=(node["x"], node["y"]), name=node["name"])
            self.positions[node["id"]] = (node["x"], node["y"])
            self.node_names[node["id"]] = node["name"]

        for edge in self.data["edges"]:
            u, v = edge["u"], edge["v"]
            one_way = edge.get("one_way", False)
            self.G.add_edge(u, v, weight=edge["weight"], one_way=one_way)
            if not one_way:
                self.G.add_edge(v, u, weight=edge["weight"], one_way=False)

        self.min_cost_per_unit_distance = self._compute_admissible_scale()

    def _compute_admissible_scale(self):
        """
        Compute min(edge_weight / euclidean_distance) across all edges.
        Scaling Euclidean distance by this factor ensures h(n) never overestimates
        true shortest-path cost (admissible & consistent heuristic for A*).
        """
        ratios = []
        for u, v, attrs in self.G.edges(data=True):
            dist = self.get_euclidean_distance(u, v)
            if dist > 0:
                ratios.append(attrs["weight"] / dist)
        return min(ratios) if ratios else 0.0

    def get_graph(self):
        """Returns the core NetworkX DiGraph."""
        return self.G

    def get_positions(self):
        """Returns {node_id: (x, y)} coordinates for heuristic calculation and UI rendering."""
        return self.positions

    def get_node_name(self, node_id):
        """Returns a human-friendly name for a junction ID."""
        return self.node_names.get(node_id, node_id)

    def get_euclidean_distance(self, node1, node2):
        """Calculates raw Euclidean distance between two junctions."""
        pos1 = self.positions[node1]
        pos2 = self.positions[node2]
        return math.hypot(pos1[0] - pos2[0], pos1[1] - pos2[1])

    def get_heuristic(self, node1, node2, congestion_multiplier=1.0):
        """
        Admissible & consistent heuristic h(n) for A* and Greedy search.
        Scales Euclidean distance into road-cost units and applies current congestion.
        """
        return (
            self.get_euclidean_distance(node1, node2)
            * self.min_cost_per_unit_distance
            * congestion_multiplier
        )

    def get_neighbors(self, node_id):
        """Returns sorted neighbor junction IDs reachable from node_id for deterministic search."""
        return sorted(self.G.neighbors(node_id))

    def get_edge_weight(self, u, v):
        """Returns the base cost (weight) of a road segment from u to v."""
        return self.G[u][v]["weight"]

    def is_one_way(self, u, v):
        """Returns True if the road from u to v is strictly one-way."""
        return bool(self.G[u][v].get("one_way", False)) and not self.G.has_edge(v, u)

    def get_unique_undirected_edges(self):
        """Returns unique physical road segments as sorted (u, v) strings 'u-v'."""
        seen = set()
        labels = []
        for u, v in sorted(self.G.edges()):
            key = tuple(sorted((u, v)))
            if key not in seen:
                seen.add(key)
                labels.append(f"{key[0]}-{key[1]}")
        return labels
