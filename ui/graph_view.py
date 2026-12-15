import plotly.graph_objects as go
from plotly.subplots import make_subplots


def draw_city_graph(
    graph_manager,
    traveler_path=None,
    emergency_path=None,
    constraints_checker=None,
    explored_nodes=None,
    source=None,
    destination=None,
    em_source=None,
    em_dest=None,
):
    """
    Visualize the city's state space (junctions & roads), CSP constraints (blocked roads,
    restricted zones), search exploration frontier, and chosen agent trajectories.
    """
    G = graph_manager.get_graph()
    positions = graph_manager.get_positions()
    multiplier = constraints_checker.get_congestion_multiplier() if constraints_checker else 1.0
    blocked_edges = constraints_checker.blocked_edges if constraints_checker else set()
    restricted_zones = constraints_checker.restricted_zones if constraints_checker else set()
    explored_set = set(explored_nodes or [])

    # 1. Base Roads + Edge Cost Midpoint Annotations
    edge_x, edge_y = [], []
    blocked_x, blocked_y = [], []
    mid_x, mid_y, mid_text, mid_hover = [], [], [], []
    one_way_annotations = []

    drawn_edges = set()
    for u, v in G.edges():
        edge_key = tuple(sorted((u, v)))
        if edge_key in drawn_edges:
            continue
        drawn_edges.add(edge_key)

        x0, y0 = positions[u]
        x1, y1 = positions[v]
        mx, my = (x0 + x1) / 2.0, (y0 + y1) / 2.0
        base_w = graph_manager.get_edge_weight(u, v)
        eff_w = base_w * multiplier

        is_blocked = edge_key in blocked_edges
        if is_blocked:
            blocked_x.extend([x0, x1, None])
            blocked_y.extend([y0, y1, None])
            reason = (
                constraints_checker.get_rejection_reason(u, v)
                if constraints_checker
                else "Blocked"
            )
            mid_text.append("X")
            mid_hover.append(f"{u}-{v}: BLOCKED ({reason})")
        else:
            edge_x.extend([x0, x1, None])
            edge_y.extend([y0, y1, None])
            mid_text.append(f"{eff_w:.1f}" if multiplier != 1.0 else f"{base_w}")
            mid_hover.append(
                f"{u} <-> {v}<br>Base Weight: {base_w}<br>Effective Cost: {eff_w:.1f}"
            )

        mid_x.append(mx)
        mid_y.append(my)

        if graph_manager.is_one_way(u, v):
            one_way_annotations.append(
                dict(
                    ax=x0,
                    ay=y0,
                    x=x1,
                    y=y1,
                    xref="x",
                    yref="y",
                    axref="x",
                    ayref="y",
                    showarrow=True,
                    arrowhead=2,
                    arrowsize=1.2,
                    arrowwidth=1.5,
                    arrowcolor="#94a3b8",
                )
            )

    edge_trace = go.Scatter(
        x=edge_x,
        y=edge_y,
        line=dict(width=2, color="#3b4252"),
        hoverinfo="none",
        mode="lines",
        name="Open Roads",
    )

    blocked_edge_trace = go.Scatter(
        x=blocked_x,
        y=blocked_y,
        line=dict(width=3, color="#ef4444", dash="dash"),
        hoverinfo="none",
        mode="lines",
        name="Blocked Roads (CSP)",
    )

    edge_label_trace = go.Scatter(
        x=mid_x,
        y=mid_y,
        mode="text",
        text=mid_text,
        hovertext=mid_hover,
        hoverinfo="text",
        textfont=dict(size=10, color="#94a3b8"),
        name="Road Costs",
        showlegend=False,
    )

    # 2. Traveler Route Trace
    path_x, path_y = [], []
    if traveler_path and len(traveler_path) > 1:
        for i in range(len(traveler_path) - 1):
            u, v = traveler_path[i], traveler_path[i + 1]
            x0, y0 = positions[u]
            x1, y1 = positions[v]
            path_x.extend([x0, x1, None])
            path_y.extend([y0, y1, None])

    path_trace = go.Scatter(
        x=path_x,
        y=path_y,
        line=dict(width=5, color="#00d1ff"),
        hoverinfo="none",
        mode="lines",
        name="Traveler Route",
    )

    # 3. Emergency Priority Route Trace
    em_x, em_y = [], []
    if emergency_path and len(emergency_path) > 1:
        for i in range(len(emergency_path) - 1):
            u, v = emergency_path[i], emergency_path[i + 1]
            x0, y0 = positions[u]
            x1, y1 = positions[v]
            em_x.extend([x0, x1, None])
            em_y.extend([y0, y1, None])

    emergency_trace = go.Scatter(
        x=em_x,
        y=em_y,
        line=dict(width=4, color="#ff2bd6", dash="dot"),
        hoverinfo="none",
        mode="lines",
        name="Emergency Route",
    )

    # 4. Explored Frontier Nodes Trace (optional search visualization)
    exp_x, exp_y, exp_hover = [], [], []
    for node in explored_set:
        if node in positions:
            x, y = positions[node]
            exp_x.append(x)
            exp_y.append(y)
            step_idx = explored_nodes.index(node) + 1
            exp_hover.append(
                f"Explored #{step_idx}: {graph_manager.get_node_name(node)} ({node})"
            )

    explored_trace = go.Scatter(
        x=exp_x,
        y=exp_y,
        mode="markers",
        hovertext=exp_hover,
        hoverinfo="text",
        marker=dict(
            size=30,
            color="rgba(129, 140, 248, 0.25)",
            line=dict(width=2, color="#818cf8"),
        ),
        name="Explored Nodes",
        visible=True if explored_nodes else False,
    )

    # 5. Junction Nodes
    node_x, node_y, node_hover, node_colors, node_sizes, node_symbols = (
        [],
        [],
        [],
        [],
        [],
        [],
    )
    t_set = set(traveler_path or [])
    e_set = set(emergency_path or [])

    for node in G.nodes():
        x, y = positions[node]
        node_x.append(x)
        node_y.append(y)

        roles = []
        if node == source:
            roles.append("Traveler Start")
        if node == destination:
            roles.append("Traveler Goal")
        if node == em_source:
            roles.append("Emergency Start")
        if node == em_dest:
            roles.append("Emergency Goal")
        if node in restricted_zones:
            roles.append("Restricted Zone (Emergency Only)")
        if node in t_set:
            roles.append("On Traveler Route")
        if node in e_set:
            roles.append("On Emergency Route")
        if not roles:
            roles.append("Junction")

        node_hover.append(
            f"<b>{graph_manager.get_node_name(node)} ({node})</b><br>"
            + "<br>".join(roles)
        )

        if node == source:
            node_colors.append("#22c55e")
            node_sizes.append(24)
            node_symbols.append("diamond")
        elif node == destination:
            node_colors.append("#facc15")
            node_sizes.append(24)
            node_symbols.append("star")
        elif node in restricted_zones:
            node_colors.append("#f59e0b")
            node_sizes.append(22)
            node_symbols.append("hexagon")
        elif node in e_set and node not in t_set:
            node_colors.append("#ff2bd6")
            node_sizes.append(20)
            node_symbols.append("circle")
        elif node in t_set:
            node_colors.append("#00d1ff")
            node_sizes.append(20)
            node_symbols.append("circle")
        else:
            node_colors.append("#94a3b8")
            node_sizes.append(18)
            node_symbols.append("circle")

    node_trace = go.Scatter(
        x=node_x,
        y=node_y,
        mode="markers+text",
        hovertext=node_hover,
        hoverinfo="text",
        text=list(G.nodes()),
        textposition="top center",
        textfont=dict(size=12, color="#f8fafc"),
        marker=dict(
            showscale=False,
            color=node_colors,
            size=node_sizes,
            symbol=node_symbols,
            line=dict(width=2, color="#0f172a"),
        ),
        name="Junctions",
    )

    fig = go.Figure(
        data=[
            edge_trace,
            blocked_edge_trace,
            explored_trace,
            path_trace,
            emergency_trace,
            edge_label_trace,
            node_trace,
        ],
        layout=go.Layout(
            title=None,
            showlegend=True,
            legend=dict(
                orientation="h",
                yanchor="bottom",
                y=1.02,
                xanchor="left",
                x=0,
            ),
            hovermode="closest",
            margin=dict(b=15, l=5, r=5, t=40),
            xaxis=dict(showgrid=False, zeroline=False, showticklabels=False, range=[0, 100]),
            yaxis=dict(showgrid=False, zeroline=False, showticklabels=False, range=[0, 100]),
            template="plotly_dark",
            plot_bgcolor="rgba(0,0,0,0)",
            paper_bgcolor="rgba(0,0,0,0)",
            annotations=one_way_annotations,
        ),
    )

    return fig


def draw_benchmark_chart(comparison_results):
    """
    Create side-by-side Plotly bar charts comparing Total Travel Cost and Nodes Explored
    across all evaluated search algorithms.
    """
    algos = [r.algorithm for r in comparison_results]
    costs = [r.cost if r.found else 0.0 for r in comparison_results]
    nodes = [r.nodes_explored for r in comparison_results]

    fig = make_subplots(
        rows=1,
        cols=2,
        subplot_titles=("Total Route Cost (Lower is Better)", "Nodes Explored (Efficiency)"),
    )

    fig.add_trace(
        go.Bar(
            x=algos,
            y=costs,
            marker_color=["#00d1ff" if r.found else "#ef4444" for r in comparison_results],
            text=[f"{r.cost:.1f}" if r.found else "Blocked" for r in comparison_results],
            textposition="auto",
            name="Route Cost",
        ),
        row=1,
        col=1,
    )

    fig.add_trace(
        go.Bar(
            x=algos,
            y=nodes,
            marker_color="#818cf8",
            text=nodes,
            textposition="auto",
            name="Nodes Explored",
        ),
        row=1,
        col=2,
    )

    fig.update_layout(
        template="plotly_dark",
        showlegend=False,
        height=340,
        margin=dict(b=20, l=20, r=20, t=45),
        plot_bgcolor="rgba(0,0,0,0)",
        paper_bgcolor="rgba(0,0,0,0)",
    )
    return fig
