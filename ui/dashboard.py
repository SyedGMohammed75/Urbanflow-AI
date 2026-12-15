import pandas as pd
import streamlit as st
from agents.traveler_agent import TravelerAgent
from ui.components import metric_card, status_badge
from ui.graph_view import draw_benchmark_chart, draw_city_graph


ALGORITHM_DESCRIPTIONS = {
    "A*": "Informed & Optimal — uses f(n) = g(n) + h(n) with an admissible Euclidean heuristic.",
    "UCS": "Uninformed & Optimal — expands lowest cumulative path cost g(n) first (Dijkstra).",
    "Greedy": "Informed & Non-Optimal — expands lowest heuristic h(n) first; fast but may overshoot.",
    "BFS": "Uninformed & Hop-Optimal — minimizes number of turns/junctions, ignoring road weights.",
    "DFS": "Uninformed & Non-Optimal — dives deep along branches; useful as a baseline contrast.",
}

ALGORITHM_METADATA = {
    "A*": ("Informed", "Yes"),
    "UCS": ("Uninformed", "Yes"),
    "Greedy": ("Informed", "No"),
    "BFS": ("Uninformed", "Hops Only"),
    "DFS": ("Uninformed", "No"),
}


def render_sidebar(environment, graph_manager):
    """
    Render sidebar controls (the agent's percept interface) for configuring
    endpoints, search algorithm, city scenario, emergency dispatch, and roadblocks.
    """
    with st.sidebar:
        st.title("UrbanFlow AI")
        st.caption("Constraint-Aware Multi-Agent Traffic Navigation")

        nodes = sorted(graph_manager.get_graph().nodes())

        def _fmt_node(node_id):
            return f"{node_id} — {graph_manager.get_node_name(node_id)}"

        with st.expander("City Map Legend"):
            for node_id in nodes:
                st.markdown(f"- **{node_id}**: {graph_manager.get_node_name(node_id)}")

        st.markdown("---")
        st.markdown("### Traveler Configuration")

        default_src_idx = 0
        default_dst_idx = min(2, len(nodes) - 1)
        source = st.selectbox("Source Junction", nodes, index=default_src_idx, format_func=_fmt_node)
        destination = st.selectbox(
            "Goal Junction", nodes, index=default_dst_idx, format_func=_fmt_node
        )

        algorithm = st.selectbox("Search Algorithm", TravelerAgent.available_algorithms())
        st.caption(ALGORITHM_DESCRIPTIONS.get(algorithm, ""))

        st.markdown("---")
        st.markdown("### City Scenario")
        scenarios = environment.get_all_scenario_names()
        current_scenario = st.selectbox("Traffic Mode", scenarios)

        st.markdown("---")
        st.markdown("### Emergency Dispatch")
        emergency_mode = st.checkbox("Enable Emergency Priority", value=False)

        em_source, em_dest = None, None
        if emergency_mode:
            em_src_idx = nodes.index("H") if "H" in nodes else 0
            em_dst_idx = nodes.index("K") if "K" in nodes else min(1, len(nodes) - 1)
            em_source = st.selectbox(
                "Emergency Origin", nodes, index=em_src_idx, format_func=_fmt_node
            )
            em_dest = st.selectbox(
                "Emergency Target", nodes, index=em_dst_idx, format_func=_fmt_node
            )

        st.markdown("---")
        st.markdown("### Dynamic Road Blocks")
        all_edges = graph_manager.get_unique_undirected_edges()
        manual_blocks = st.multiselect("Close Road Segments", all_edges)

        st.markdown("---")
        st.caption(
            "AI Paradigms: Problem-Solving Agents · Admissible A* Search · "
            "CSP Domain Filtering · Priority Coordination"
        )

    return {
        "source": source,
        "destination": destination,
        "algorithm": algorithm,
        "scenario": current_scenario,
        "emergency_mode": emergency_mode,
        "em_source": em_source,
        "em_dest": em_dest,
        "manual_blocks": [tuple(b.split("-")) for b in manual_blocks],
    }


def _format_named_path(path, graph_manager):
    if not path:
        return "No valid path"
    return " -> ".join(f"{n} ({graph_manager.get_node_name(n)})" for n in path)


def render_main_area(
    graph_manager,
    traveler_result,
    emergency_result,
    comparison_results,
    csp_report,
    coordination_report,
    constraints_checker,
    scenario_details,
    config,
    priority_gain=None,
):
    """Render the interactive multi-tab dashboard for routing, benchmarking, and CSP inspection."""
    st.title("UrbanFlow AI — Smart Traffic Dashboard")

    scenario_name = scenario_details.get("name", "Normal")
    desc = scenario_details.get("description", "")
    cong = scenario_details.get("congestion_multiplier", 1.0)
    blocked_count = csp_report["summary"]["total_blocked_roads"]

    st.info(f"**Scenario — {scenario_name} ({cong}x congestion):** {desc}")

    # Top KPI Row
    m1, m2, m3, m4 = st.columns(4)
    with m1:
        metric_card(
            "Travel Cost",
            f"{traveler_result.cost:.2f}" if traveler_result.found else "N/A",
            delta=f"{traveler_result.hops} hops" if traveler_result.found else "Unreachable",
            help_text="Total congestion-adjusted path cost from source to goal.",
        )
    with m2:
        metric_card(
            "Nodes Explored",
            traveler_result.nodes_explored,
            delta=f"{traveler_result.execution_time_ms:.2f} ms",
            help_text="Number of graph junctions expanded before reaching the goal.",
        )
    with m3:
        if traveler_result.found:
            status_badge(f"Route Found ({traveler_result.algorithm})", "success")
        else:
            status_badge("Path Blocked", "error")
    with m4:
        metric_card(
            "Congestion & Blocks",
            f"{cong:.1f}x",
            delta=f"{blocked_count} closed road(s)",
            delta_color="off",
        )

    tab_map, tab_bench, tab_csp = st.tabs(
        ["Live Route & AI Thinking", "Algorithm Benchmark", "Network & CSP Inspector"]
    )

    with tab_map:
        ctrl_col1, ctrl_col2 = st.columns([1, 2])
        with ctrl_col1:
            show_explored = st.checkbox("Highlight Explored Frontier", value=True)
        explored_slice = None
        if show_explored and traveler_result.explored_order:
            total_steps = len(traveler_result.explored_order)
            with ctrl_col2:
                if total_steps > 1:
                    step_limit = st.slider(
                        "Search Expansion Playback Step",
                        min_value=1,
                        max_value=total_steps,
                        value=total_steps,
                    )
                    explored_slice = traveler_result.explored_order[:step_limit]
                else:
                    explored_slice = traveler_result.explored_order

        fig = draw_city_graph(
            graph_manager,
            traveler_path=traveler_result.path,
            emergency_path=emergency_result.path if emergency_result else None,
            constraints_checker=constraints_checker,
            explored_nodes=explored_slice,
            source=config["source"],
            destination=config["destination"],
            em_source=config["em_source"],
            em_dest=config["em_dest"],
        )
        st.plotly_chart(fig, width="stretch")

        c1, c2 = st.columns(2)
        with c1:
            st.subheader("Traveler Route & CSP Pruning")
            if traveler_result.found:
                st.success(f"**Path:** {' -> '.join(traveler_result.path)}")
                st.caption(_format_named_path(traveler_result.path, graph_manager))
                st.write(
                    f"**Algorithm:** `{traveler_result.algorithm}` | "
                    f"**Cost:** `{traveler_result.cost:.2f}` | "
                    f"**Hops:** `{traveler_result.hops}`"
                )
            else:
                st.error("No valid civilian route exists under the current roadblocks/restrictions.")

            if traveler_result.explored_order:
                st.write(
                    f"**Exploration Order ({len(traveler_result.explored_order)}):** "
                    + " -> ".join(traveler_result.explored_order)
                )

            if traveler_result.rejected_edges:
                with st.expander(
                    f"Rejected Transitions Encountered ({len(traveler_result.rejected_edges)})"
                ):
                    for edge, reason in traveler_result.rejected_edges:
                        st.text(f"{edge[0]} -> {edge[1]}: {reason}")

        with c2:
            st.subheader("Emergency Priority & Coordination")
            if config["emergency_mode"] and emergency_result:
                if emergency_result.found:
                    st.markdown(f"**Emergency Path:** `{' -> '.join(emergency_result.path)}`")
                    st.caption(_format_named_path(emergency_result.path, graph_manager))
                    saved_str = ""
                    if priority_gain and priority_gain.get("cost_saved") is not None:
                        saved_str = f" | **Priority Savings:** `{priority_gain['cost_saved']:.2f}`"
                    st.write(
                        f"**Emergency Cost:** `{emergency_result.cost:.2f}` "
                        f"({emergency_result.hops} hops){saved_str}"
                    )
                else:
                    st.error("No valid emergency route available due to physical road closures.")

                if coordination_report["active"]:
                    st.info(f"**Traffic Control Advisory:** {coordination_report['advisory']}")
            else:
                st.write("Emergency priority dispatch is inactive. Enable it in the sidebar to simulate multi-agent corridor preemption.")

    with tab_bench:
        st.subheader(
            f"Live Search Comparison: {config['source']} -> {config['destination']} ({scenario_name})"
        )
        rows = []
        for res in comparison_results:
            category, optimal = ALGORITHM_METADATA.get(res.algorithm, ("Search", "N/A"))
            rows.append(
                {
                    "Algorithm": res.algorithm,
                    "Paradigm": category,
                    "Cost Optimal": optimal,
                    "Route Found": "Yes" if res.found else "No",
                    "Total Cost": round(res.cost, 2) if res.found else None,
                    "Hops": res.hops if res.found else None,
                    "Nodes Explored": res.nodes_explored,
                    "Time (ms)": round(res.execution_time_ms, 3),
                    "Path": " -> ".join(res.path) if res.found else "Blocked",
                }
            )

        st.dataframe(pd.DataFrame(rows), width="stretch", hide_index=True)
        st.plotly_chart(draw_benchmark_chart(comparison_results), width="stretch")

        astar_res = next((r for r in comparison_results if r.algorithm == "A*"), None)
        ucs_res = next((r for r in comparison_results if r.algorithm == "UCS"), None)
        if astar_res and ucs_res and astar_res.found and ucs_res.found:
            saved_nodes = ucs_res.nodes_explored - astar_res.nodes_explored
            st.caption(
                f"A* matched UCS's optimal cost ({astar_res.cost:.2f}) while exploring "
                f"{saved_nodes} fewer junction(s) than uninformed UCS."
            )

    with tab_csp:
        st.subheader("Constraint Satisfaction (CSP) Domain Summary")
        s1, s2, s3 = st.columns(3)
        s1.metric("Directed Road Variables", csp_report["total_variables"])
        s2.metric("Allowed Transitions", csp_report["allowed_count"])
        s3.metric(
            "Pruned Transitions",
            csp_report["pruned_count"],
            delta=f"{csp_report['pruning_ratio'] * 100:.1f}% pruned",
            delta_color="off",
        )

        if csp_report["reasons_breakdown"]:
            st.write("**Pruning Breakdown by Constraint Type:**")
            for reason, count in csp_report["reasons_breakdown"].items():
                st.write(f"- **{reason}**: {count} directed transition(s)")

        st.subheader("City Road Network State")
        road_rows = []
        G = graph_manager.get_graph()
        for u, v in sorted(G.edges()):
            base_w = graph_manager.get_edge_weight(u, v)
            allowed = constraints_checker.is_edge_allowed(u, v)
            road_rows.append(
                {
                    "From": f"{u} ({graph_manager.get_node_name(u)})",
                    "To": f"{v} ({graph_manager.get_node_name(v)})",
                    "Base Weight": base_w,
                    "Effective Cost": round(base_w * cong, 2) if allowed else None,
                    "CSP Status": "Allowed" if allowed else constraints_checker.get_rejection_reason(u, v),
                }
            )
        st.dataframe(pd.DataFrame(road_rows), width="stretch", hide_index=True)
