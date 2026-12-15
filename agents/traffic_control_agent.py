from core.csp_filter import CSPTrafficFilter


class TrafficControlAgent:
    """
    Rational Agent: Manages the global city state, enforces CSP traffic constraints,
    prunes invalid road segments, and coordinates signal priority between agents.
    """

    def __init__(self, environment):
        self.environment = environment

    def update_scenario(self, scenario_name):
        """Update the environmental state (Normal, Peak Hour, Accident, Rainy, Emergency)."""
        self.environment.set_scenario(scenario_name)

    def block_roads(self, edges):
        """Inject dynamic manual road closures into the environment."""
        self.environment.set_manual_blocked_edges(edges)

    def get_current_constraints(self):
        """Return the active ConstraintsChecker for search agents."""
        return self.environment.get_constraints_checker()

    def get_csp_report(self, graph_manager, is_emergency_vehicle=False):
        """
        Run CSPTrafficFilter across the city graph to quantify domain pruning
        (Allowed vs Blocked road variables).
        """
        checker = self.get_current_constraints()
        csp_filter = CSPTrafficFilter(graph_manager, checker)
        csp_filter.filter_graph(is_emergency_vehicle=is_emergency_vehicle)
        stats = csp_filter.get_domain_stats(is_emergency_vehicle=is_emergency_vehicle)
        stats["summary"] = checker.get_active_summary()
        return stats

    @staticmethod
    def _path_edges(path):
        if not path or len(path) < 2:
            return set()
        return {tuple(sorted((path[i], path[i + 1]))) for i in range(len(path) - 1)}

    def analyze_coordination(self, traveler_result, emergency_result):
        """
        Coordinate civilian and emergency trajectories:
        detect shared junctions/corridors and assign green-wave signal preemption.
        """
        if not emergency_result or not emergency_result.found:
            return {
                "active": False,
                "shared_junctions": [],
                "shared_segments": [],
                "preempted_signals": [],
                "advisory": "Emergency agent inactive or no valid priority route.",
            }

        em_nodes = list(emergency_result.path)
        if not traveler_result or not traveler_result.found:
            return {
                "active": True,
                "shared_junctions": [],
                "shared_segments": [],
                "preempted_signals": em_nodes,
                "advisory": (
                    f"Green-wave preemption active along {len(em_nodes)} emergency junctions. "
                    "Civilian traveler currently has no valid route."
                ),
            }

        t_nodes = set(traveler_result.path)
        shared_junctions = [n for n in em_nodes if n in t_nodes]
        shared_segments = sorted(
            self._path_edges(traveler_result.path) & self._path_edges(emergency_result.path)
        )

        if shared_segments:
            seg_text = ", ".join(f"{u}-{v}" for u, v in shared_segments)
            advisory = (
                f"Corridor overlap on segment(s) {seg_text}: signal preemption holds civilian "
                "traffic at shared junctions until the emergency vehicle clears."
            )
        elif shared_junctions:
            advisory = (
                f"Intersection at junction(s) {', '.join(shared_junctions)}: Traffic Control Agent "
                "grants green-wave priority to Emergency Agent."
            )
        else:
            advisory = (
                "Disjoint corridors: Traveler and Emergency routes operate without signal conflict."
            )

        return {
            "active": True,
            "shared_junctions": shared_junctions,
            "shared_segments": shared_segments,
            "preempted_signals": em_nodes,
            "advisory": advisory,
        }
