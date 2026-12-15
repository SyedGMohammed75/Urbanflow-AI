from core.search_utils import best_first_search


def astar_search(start_node, goal_node, graph_manager, constraints_checker=None):
    """
    Informed Search: A* Search.
    Balances path cost g(n) and admissible scaled Euclidean heuristic h(n): f(n) = g(n) + h(n).
    Guaranteed optimal when edge weights are positive and h(n) is admissible.
    """
    return best_first_search(
        start_node,
        goal_node,
        graph_manager,
        constraints_checker=constraints_checker,
        mode="astar",
        algorithm_name="A*",
    )
