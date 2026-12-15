from core.astar import astar_search
from core.bfs import bfs_search
from core.dfs import dfs_search
from core.greedy import greedy_search
from core.ucs import ucs_search


ALGORITHM_REGISTRY = {
    "A*": astar_search,
    "UCS": ucs_search,
    "Greedy": greedy_search,
    "BFS": bfs_search,
    "DFS": dfs_search,
}


class TravelerAgent:
    """
    Goal-based Problem-Solving Agent that navigates the city network.
    Executes informed or uninformed graph search under active CSP traffic constraints.
    """

    def __init__(self, name, graph_manager):
        self.name = name
        self.graph_manager = graph_manager

    @staticmethod
    def available_algorithms():
        """Return supported search algorithm identifiers."""
        return list(ALGORITHM_REGISTRY.keys())

    def find_route(self, start, goal, algorithm="A*", constraints_checker=None):
        """
        Formulate a goal and search for a constraint-satisfying sequence of junctions.
        Returns a SearchResult containing path, cost, exploration trace, and timing.
        """
        search_fn = ALGORITHM_REGISTRY.get(algorithm)
        if search_fn is None:
            raise ValueError(
                f"Unknown algorithm: {algorithm}. Choose from {list(ALGORITHM_REGISTRY.keys())}"
            )
        return search_fn(start, goal, self.graph_manager, constraints_checker)

    def compare_algorithms(self, start, goal, constraints_checker=None, algorithms=None):
        """
        Benchmark multiple search strategies under identical constraints and state space.
        """
        selected = algorithms or self.available_algorithms()
        return [
            self.find_route(start, goal, algo, constraints_checker) for algo in selected
        ]
