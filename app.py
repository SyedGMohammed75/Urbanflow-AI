import streamlit as st
from agents.emergency_agent import EmergencyAgent
from agents.traffic_control_agent import TrafficControlAgent
from agents.traveler_agent import TravelerAgent
from core.environment import Environment
from core.graph_manager import GraphManager
from ui.dashboard import render_main_area, render_sidebar


st.set_page_config(
    page_title="UrbanFlow AI",
    layout="wide",
    initial_sidebar_state="expanded",
)


def main():
    """
    Main execution loop of UrbanFlow AI.
    Initializes the city graph, environment, and multi-agent system, gathers
    percepts from the UI, runs search/CSP/coordination, and renders the dashboard.
    """
    graph_manager = GraphManager("data/city_map.json")
    environment = Environment("data/scenarios.json")

    traveler_agent = TravelerAgent("Traveler-1", graph_manager)
    traffic_agent = TrafficControlAgent(environment)
    emergency_agent = EmergencyAgent(graph_manager)

    # 1. Gather user percepts from sidebar
    config = render_sidebar(environment, graph_manager)

    # 2. Traffic Control Agent enforces scenario and manual CSP constraints
    traffic_agent.update_scenario(config["scenario"])
    traffic_agent.block_roads(config["manual_blocks"])
    constraints_checker = traffic_agent.get_current_constraints()
    csp_report = traffic_agent.get_csp_report(graph_manager)

    # 3. Traveler Agent executes selected search + full benchmark comparison
    traveler_result = traveler_agent.find_route(
        config["source"],
        config["destination"],
        config["algorithm"],
        constraints_checker,
    )
    comparison_results = traveler_agent.compare_algorithms(
        config["source"],
        config["destination"],
        constraints_checker,
    )

    # 4. Emergency Priority Agent & Multi-Agent Coordination
    emergency_result = None
    priority_gain = None
    if config["emergency_mode"]:
        emergency_result = emergency_agent.find_priority_route(
            config["em_source"],
            config["em_dest"],
            constraints_checker,
        )
        priority_gain = emergency_agent.measure_priority_gain(
            config["em_source"],
            config["em_dest"],
            constraints_checker,
        )

    coordination_report = traffic_agent.analyze_coordination(
        traveler_result, emergency_result
    )

    # 5. Render Dashboard
    scenario_details = environment.get_current_scenario_details()
    scenario_details["name"] = config["scenario"]

    render_main_area(
        graph_manager=graph_manager,
        traveler_result=traveler_result,
        emergency_result=emergency_result,
        comparison_results=comparison_results,
        csp_report=csp_report,
        coordination_report=coordination_report,
        constraints_checker=constraints_checker,
        scenario_details=scenario_details,
        config=config,
        priority_gain=priority_gain,
    )


if __name__ == "__main__":
    main()
