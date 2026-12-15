from core.search_utils import (
    SearchResult,
    calculate_path_cost,
    is_transition_allowed,
    timed_search,
)


def dfs_search(start_node, goal_node, graph_manager, constraints_checker=None):
    """
    Uninformed Search: Depth-First Search (DFS).
    Explores as far as possible along each branch before backtracking (LIFO stack).
    Not guaranteed optimal in cost or hops; computes true weighted cost of found path.
    """

    def _run():
        stack = [(start_node, [start_node])]
        visited = set()
        nodes_explored = 0
        explored_order = []
        rejected_map = {}

        while stack:
            current_node, path = stack.pop()

            if current_node in visited:
                continue

            visited.add(current_node)
            nodes_explored += 1
            explored_order.append(current_node)

            if current_node == goal_node:
                cost = calculate_path_cost(path, graph_manager, constraints_checker)
                return SearchResult(
                    algorithm="DFS",
                    path=path,
                    cost=cost,
                    nodes_explored=nodes_explored,
                    rejected_edges=list(rejected_map.items()),
                    explored_order=explored_order,
                )

            neighbors = graph_manager.get_neighbors(current_node)
            for neighbor in reversed(neighbors):
                if not is_transition_allowed(
                    current_node, neighbor, constraints_checker, rejected_map
                ):
                    continue

                if neighbor not in visited:
                    stack.append((neighbor, path + [neighbor]))

        return SearchResult(
            algorithm="DFS",
            path=None,
            cost=float("inf"),
            nodes_explored=nodes_explored,
            rejected_edges=list(rejected_map.items()),
            explored_order=explored_order,
        )

    return timed_search("DFS", _run)
