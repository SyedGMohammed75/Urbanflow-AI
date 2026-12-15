import json
from core.constraints import ConstraintsChecker


class Environment:
    """
    Manages the 'Traffic Environment' (World Model) for the agents.
    Acts as the 'Knowledge Base' for scenarios and traffic conditions.
    """

    def __init__(self, scenarios_path):
        with open(scenarios_path, "r", encoding="utf-8") as f:
            self.scenarios = json.load(f)
        self.current_scenario_name = "Normal"
        self.manual_blocked_edges = []

    def set_scenario(self, scenario_name):
        """Set the active traffic scenario."""
        if scenario_name in self.scenarios:
            self.current_scenario_name = scenario_name

    def set_manual_blocked_edges(self, edges):
        """Set temporary road closures injected by the user."""
        self.manual_blocked_edges = edges or []

    def get_current_scenario_details(self):
        """Return a copy of the active scenario's parameters."""
        return dict(self.scenarios.get(self.current_scenario_name, {}))

    def get_all_scenario_names(self):
        """Return all available scenario names."""
        return list(self.scenarios.keys())

    def get_constraints_checker(self):
        """Build a ConstraintsChecker combining scenario rules and manual closures."""
        return ConstraintsChecker(
            self.scenarios, self.current_scenario_name, self.manual_blocked_edges
        )
