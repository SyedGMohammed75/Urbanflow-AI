from collections import deque
from core.search_utils import (
    SearchResult,
    calculate_path_cost,
    is_transition_allowed,
    timed_search,
)


def bfs_search(start_node, goal_node, graph_manager, constraints_checker=None):
    """
    Uninformed Search: Breadth-First Search (BFS).
    Explores the graph layer by layer (FIFO).
    Optimal for minimum hop count, then evaluates true congestion-weighted road cost.
    """

    def _run():
        queue = deque([(start_node, [start_node])])
        visited = {start_node}
        nodes_explored = 0
        explored_order = []
        rejected_map = {}

        while queue:
            current_node, path = queue.popleft()
            nodes_explored += 1
            explored_order.append(current_node)

            if current_node == goal_node:
                cost = calculate_path_cost(path, graph_manager, constraints_checker)
                return SearchResult(
                    algorithm="BFS",
                    path=path,
                    cost=cost,
                    nodes_explored=nodes_explored,
                    rejected_edges=list(rejected_map.items()),
                    explored_order=explored_order,
                )

            for neighbor in graph_manager.get_neighbors(current_node):
                if not is_transition_allowed(
                    current_node, neighbor, constraints_checker, rejected_map
                ):
                    continue

                if neighbor not in visited:
                    visited.add(neighbor)
                    queue.append((neighbor, path + [neighbor]))

        return SearchResult(
            algorithm="BFS",
            path=None,
            cost=float("inf"),
            nodes_explored=nodes_explored,
            rejected_edges=list(rejected_map.items()),
            explored_order=explored_order,
        )

    return timed_search("BFS", _run)
