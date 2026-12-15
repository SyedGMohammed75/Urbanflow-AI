from dataclasses import dataclass, field
import heapq
import time
from typing import Callable, Dict, List, Optional, Tuple


Edge = Tuple[str, str]
RejectedEdge = Tuple[Edge, str]


@dataclass
class SearchResult:
    """Structured outcome of a graph search algorithm."""

    algorithm: str
    path: Optional[List[str]]
    cost: float
    nodes_explored: int
    rejected_edges: List[RejectedEdge] = field(default_factory=list)
    explored_order: List[str] = field(default_factory=list)
    execution_time_ms: float = 0.0

    @property
    def hops(self) -> int:
        """Number of road segments in the path (0 if unreachable or trivial)."""
        if not self.path or len(self.path) < 2:
            return 0
        return len(self.path) - 1

    @property
    def found(self) -> bool:
        """Whether a valid route to the goal was found."""
        return self.path is not None

    def __iter__(self):
        """Allow backward-compatible 4-tuple unpacking (path, cost, nodes, rejected)."""
        return iter((self.path, self.cost, self.nodes_explored, self.rejected_edges))


def calculate_path_cost(path: Optional[List[str]], graph_manager, constraints_checker=None) -> float:
    """Compute the true congestion-adjusted travel cost along a node sequence."""
    if not path:
        return float("inf")
    if len(path) == 1:
        return 0.0

    multiplier = constraints_checker.get_congestion_multiplier() if constraints_checker else 1.0
    total = 0.0
    for i in range(len(path) - 1):
        total += graph_manager.get_edge_weight(path[i], path[i + 1]) * multiplier
    return total


def is_transition_allowed(
    u: str,
    v: str,
    constraints_checker,
    rejected_map: Dict[Edge, str],
) -> bool:
    """Check edge constraints and record each rejected transition once."""
    if not constraints_checker or constraints_checker.is_edge_allowed(u, v):
        return True
    edge = (u, v)
    if edge not in rejected_map:
        rejected_map[edge] = constraints_checker.get_rejection_reason(u, v)
    return False


def timed_search(algorithm_name: str, search_fn: Callable[[], SearchResult]) -> SearchResult:
    """Execute a search callable and attach wall-clock runtime in milliseconds."""
    start_ts = time.perf_counter()
    result = search_fn()
    result.execution_time_ms = (time.perf_counter() - start_ts) * 1000.0
    result.algorithm = algorithm_name
    return result


def best_first_search(
    start_node: str,
    goal_node: str,
    graph_manager,
    constraints_checker=None,
    mode: str = "astar",
    algorithm_name: str = "A*",
) -> SearchResult:
    """
    Shared best-first search engine for A*, Uniform Cost Search (UCS), and Greedy Best-First.

    Modes:
        - 'astar': f(n) = g(n) + h(n) (admissible heuristic, optimal)
        - 'ucs':   f(n) = g(n)        (uninformed, optimal)
        - 'greedy': f(n) = h(n)       (informed, non-optimal)
    """

    def _run() -> SearchResult:
        multiplier = constraints_checker.get_congestion_multiplier() if constraints_checker else 1.0

        def _heuristic(node: str) -> float:
            if mode == "ucs":
                return 0.0
            return graph_manager.get_heuristic(node, goal_node, multiplier)

        start_h = _heuristic(start_node)
        frontier = [(start_h, 0.0, start_node, [start_node])]
        best_g: Dict[str, float] = {start_node: 0.0}
        visited = set()
        nodes_explored = 0
        explored_order: List[str] = []
        rejected_map: Dict[Edge, str] = {}

        while frontier:
            _, g, current_node, path = heapq.heappop(frontier)

            if mode == "greedy":
                if current_node in visited:
                    continue
                visited.add(current_node)
            elif g > best_g.get(current_node, float("inf")):
                continue

            nodes_explored += 1
            explored_order.append(current_node)

            if current_node == goal_node:
                return SearchResult(
                    algorithm=algorithm_name,
                    path=path,
                    cost=g,
                    nodes_explored=nodes_explored,
                    rejected_edges=list(rejected_map.items()),
                    explored_order=explored_order,
                )

            for neighbor in graph_manager.get_neighbors(current_node):
                if not is_transition_allowed(current_node, neighbor, constraints_checker, rejected_map):
                    continue

                step_cost = graph_manager.get_edge_weight(current_node, neighbor) * multiplier
                new_g = g + step_cost

                if mode == "greedy":
                    if neighbor not in visited:
                        priority = _heuristic(neighbor)
                        heapq.heappush(frontier, (priority, new_g, neighbor, path + [neighbor]))
                elif new_g < best_g.get(neighbor, float("inf")):
                    best_g[neighbor] = new_g
                    priority = new_g + _heuristic(neighbor)
                    heapq.heappush(frontier, (priority, new_g, neighbor, path + [neighbor]))

        return SearchResult(
            algorithm=algorithm_name,
            path=None,
            cost=float("inf"),
            nodes_explored=nodes_explored,
            rejected_edges=list(rejected_map.items()),
            explored_order=explored_order,
        )

    return timed_search(algorithm_name, _run)
