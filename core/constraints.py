class ConstraintsChecker:
    """
    Acts as the constraint logic for our Constraint Satisfaction Problem (CSP).
    Determines if a potential transition (road segment) violates any traffic rules.
    """

    def __init__(self, scenario_data, current_scenario_name, manual_blocked_edges=None):
        """Initialize constraints based on the active scenario and manual roadblocks."""
        self.scenario_name = current_scenario_name
        self.scenario = scenario_data.get(current_scenario_name, {})
        self.scenario_blocked_edges = set()
        self.manual_blocked_edges = set()

        for edge in self.scenario.get("blocked_edges", []):
            u, v = edge
            self.scenario_blocked_edges.add(tuple(sorted((u, v))))

        if manual_blocked_edges:
            for edge in manual_blocked_edges:
                u, v = edge
                self.manual_blocked_edges.add(tuple(sorted((u, v))))

        self.blocked_edges = self.scenario_blocked_edges | self.manual_blocked_edges
        self.restricted_zones = set(self.scenario.get("restricted_zones", []))
        self.congestion_multiplier = self.scenario.get("congestion_multiplier", 1.0)
        self.emergency_mode = current_scenario_name == "Emergency"

    def is_edge_allowed(self, u, v, is_emergency_vehicle=False):
        """
        Test whether moving from u to v satisfies all active CSP constraints.
        Physical blocks apply to all vehicles; restricted zones block civilians only.
        """
        if tuple(sorted((u, v))) in self.blocked_edges:
            return False

        if not is_emergency_vehicle:
            if u in self.restricted_zones or v in self.restricted_zones:
                return False

        return True

    def get_rejection_reason(self, u, v, is_emergency_vehicle=False):
        """Return the specific constraint violated by transition (u, v)."""
        edge_key = tuple(sorted((u, v)))
        if edge_key in self.manual_blocked_edges:
            return "Manual Road Block"
        if edge_key in self.scenario_blocked_edges:
            return f"Scenario Block ({self.scenario_name})"
        if not is_emergency_vehicle:
            if u in self.restricted_zones or v in self.restricted_zones:
                return "Restricted Zone (Emergency Priority)"
        return "Allowed"

    def get_congestion_multiplier(self):
        """Return the active environmental traffic cost multiplier."""
        return self.congestion_multiplier

    def get_active_summary(self):
        """Return structured metadata describing active CSP constraints."""
        return {
            "scenario": self.scenario_name,
            "scenario_blocks": len(self.scenario_blocked_edges),
            "manual_blocks": len(self.manual_blocked_edges),
            "total_blocked_roads": len(self.blocked_edges),
            "restricted_zones": sorted(self.restricted_zones),
            "congestion_multiplier": self.congestion_multiplier,
        }
