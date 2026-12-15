from core.search_utils import best_first_search


def greedy_search(start_node, goal_node, graph_manager, constraints_checker=None):
    """
    Informed Search: Greedy Best-First Search.
    Expands the node closest to the goal according to heuristic h(n) only: f(n) = h(n).
    Fast in open graphs, but not guaranteed to find the lowest-cost path.
    """
    return best_first_search(
        start_node,
        goal_node,
        graph_manager,
        constraints_checker=constraints_checker,
        mode="greedy",
        algorithm_name="Greedy",
    )
