from core.search_utils import best_first_search


def ucs_search(start_node, goal_node, graph_manager, constraints_checker=None):
    """
    Uninformed Search: Uniform Cost Search (UCS / Dijkstra).
    Expands nodes strictly in order of cumulative path cost g(n).
    Guaranteed optimal for positive edge weights, without heuristic guidance.
    """
    return best_first_search(
        start_node,
        goal_node,
        graph_manager,
        constraints_checker=constraints_checker,
        mode="ucs",
        algorithm_name="UCS",
    )
