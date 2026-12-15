from core.astar import astar_search


class _EmergencyConstraints:
    """Constraint adapter granting emergency priority access and siren speed advantage."""

    def __init__(self, base_checker):
        self.base_checker = base_checker

    def is_edge_allowed(self, u, v):
        if not self.base_checker:
            return True
        return self.base_checker.is_edge_allowed(u, v, is_emergency_vehicle=True)

    def get_congestion_multiplier(self):
        base_mult = self.base_checker.get_congestion_multiplier() if self.base_checker else 1.0
        # Siren effect: emergency vehicles cut through congestion at 0.5x effective penalty
        return base_mult * 0.5

    def get_rejection_reason(self, u, v):
        if not self.base_checker:
            return "Allowed"
        return self.base_checker.get_rejection_reason(u, v, is_emergency_vehicle=True)


class EmergencyAgent:
    """
    Priority Agent: A rational agent that bypasses civilian-only zone restrictions
    and uses siren signal preemption to reach incidents as fast as possible.
    """

    def __init__(self, graph_manager):
        self.graph_manager = graph_manager

    def find_priority_route(self, start, goal, constraints_checker):
        """
        Run A* Search with emergency-level permissions (bypassing restricted zones
        while still respecting physical road closures).
        """
        emergency_checker = _EmergencyConstraints(constraints_checker)
        result = astar_search(start, goal, self.graph_manager, emergency_checker)
        result.algorithm = "A* (Emergency Priority)"
        return result

    def measure_priority_gain(self, start, goal, constraints_checker):
        """
        Compare emergency priority route cost against a standard civilian A* route
        between the same endpoints to quantify priority dispatch savings.
        """
        emergency_res = self.find_priority_route(start, goal, constraints_checker)
        civilian_res = astar_search(start, goal, self.graph_manager, constraints_checker)
        return {
            "emergency": emergency_res,
            "civilian_baseline": civilian_res,
            "cost_saved": (
                civilian_res.cost - emergency_res.cost
                if emergency_res.found and civilian_res.found
                else None
            ),
        }
