class CSPTrafficFilter:
    """
    Constraint Satisfaction Problem (CSP) based graph filtering.
    Variables: Directed road segments (u, v) in the city graph.
    Domains: {Allowed, Blocked}.
    Constraints: Scenario road blocks, manual closures, and civilian zone restrictions.
    """

    def __init__(self, graph_manager, constraints_checker):
        self.graph_manager = graph_manager
        self.constraints_checker = constraints_checker
        self.filtered_edges = {}
        self.rejection_reasons = {}

    def filter_graph(self, is_emergency_vehicle=False):
        """
        Evaluate arc/domain consistency across all directed edges in the graph.
        Populates self.filtered_edges with {edge: bool} and tracks pruning reasons.
        """
        G = self.graph_manager.get_graph()
        self.filtered_edges = {}
        self.rejection_reasons = {}

        for u, v in G.edges():
            allowed = self.constraints_checker.is_edge_allowed(u, v, is_emergency_vehicle)
            self.filtered_edges[(u, v)] = allowed
            if not allowed:
                self.rejection_reasons[(u, v)] = self.constraints_checker.get_rejection_reason(
                    u, v, is_emergency_vehicle
                )

        return self.filtered_edges

    def get_allowed_neighbors(self, node_id, is_emergency_vehicle=False):
        """Return only neighbors that satisfy all active traffic constraints."""
        neighbors = self.graph_manager.get_neighbors(node_id)
        return [
            n
            for n in neighbors
            if self.constraints_checker.is_edge_allowed(node_id, n, is_emergency_vehicle)
        ]

    def get_domain_stats(self, is_emergency_vehicle=False):
        """Return CSP domain pruning summary statistics across all directed edges."""
        if not self.filtered_edges:
            self.filter_graph(is_emergency_vehicle=is_emergency_vehicle)

        total_edges = len(self.filtered_edges)
        allowed_edges = sum(1 for allowed in self.filtered_edges.values() if allowed)
        pruned_edges = total_edges - allowed_edges

        reasons_breakdown = {}
        for reason in self.rejection_reasons.values():
            reasons_breakdown[reason] = reasons_breakdown.get(reason, 0) + 1

        return {
            "total_variables": total_edges,
            "allowed_count": allowed_edges,
            "pruned_count": pruned_edges,
            "pruning_ratio": (pruned_edges / total_edges) if total_edges else 0.0,
            "reasons_breakdown": reasons_breakdown,
        }
