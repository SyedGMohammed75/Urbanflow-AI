import json
import os
import tempfile
import unittest

from fastapi.testclient import TestClient

from agents.emergency_agent import EmergencyAgent
from agents.traffic_control_agent import TrafficControlAgent
from agents.traveler_agent import TravelerAgent
from api.index import app as fastapi_app
from core.astar import astar_search
from core.bfs import bfs_search
from core.csp_filter import CSPTrafficFilter
from core.dfs import dfs_search
from core.environment import Environment
from core.greedy import greedy_search
from core.ucs import ucs_search
from core.graph_manager import GraphManager


class UrbanFlowTestCase(unittest.TestCase):
    def setUp(self):
        self.gm = GraphManager("data/city_map.json")
        self.env = Environment("data/scenarios.json")
        self.traveler = TravelerAgent("TestTraveler", self.gm)
        self.traffic = TrafficControlAgent(self.env)
        self.emergency = EmergencyAgent(self.gm)

    def test_astar_matches_ucs_optimality_all_scenarios(self):
        nodes = sorted(self.gm.get_graph().nodes())
        for scenario in self.env.get_all_scenario_names():
            self.traffic.update_scenario(scenario)
            checker = self.traffic.get_current_constraints()
            for src in nodes:
                for dst in nodes:
                    a_res = astar_search(src, dst, self.gm, checker)
                    u_res = ucs_search(src, dst, self.gm, checker)
                    self.assertEqual(
                        a_res.found,
                        u_res.found,
                        f"Reachability mismatch in {scenario}: {src}->{dst}",
                    )
                    if a_res.found:
                        self.assertAlmostEqual(
                            a_res.cost,
                            u_res.cost,
                            places=6,
                            msg=f"A* suboptimal vs UCS in {scenario}: {src}->{dst}",
                        )
                        self.assertLessEqual(
                            a_res.nodes_explored,
                            u_res.nodes_explored,
                            msg=f"A* explored more nodes than UCS in {scenario}: {src}->{dst}",
                        )

    def test_bfs_and_dfs_compute_true_weighted_cost(self):
        self.traffic.update_scenario("Peak Hour")
        checker = self.traffic.get_current_constraints()
        bfs_res = bfs_search("A", "I", self.gm, checker)
        dfs_res = dfs_search("A", "I", self.gm, checker)
        ucs_res = ucs_search("A", "I", self.gm, checker)

        self.assertTrue(bfs_res.found)
        self.assertTrue(dfs_res.found)
        self.assertGreater(bfs_res.cost, 0.0)
        self.assertGreater(dfs_res.cost, 0.0)
        self.assertGreaterEqual(bfs_res.cost, ucs_res.cost - 1e-6)
        self.assertGreaterEqual(dfs_res.cost, ucs_res.cost - 1e-6)

    def test_greedy_returns_valid_path_and_unpacks_tuple(self):
        checker = self.traffic.get_current_constraints()
        res = greedy_search("A", "I", self.gm, checker)
        self.assertTrue(res.found)
        path, cost, nodes_explored, rejected = res
        self.assertEqual(path[0], "A")
        self.assertEqual(path[-1], "I")
        self.assertGreater(cost, 0.0)
        self.assertGreater(nodes_explored, 0)
        self.assertIsInstance(rejected, list)

    def test_csp_filter_and_restricted_zones(self):
        self.traffic.update_scenario("Emergency")
        self.traffic.block_roads([("A", "B")])
        checker = self.traffic.get_current_constraints()

        csp = CSPTrafficFilter(self.gm, checker)
        csp.filter_graph(is_emergency_vehicle=False)
        stats = csp.get_domain_stats(is_emergency_vehicle=False)

        self.assertEqual(stats["total_variables"], self.gm.get_graph().number_of_edges())
        self.assertGreater(stats["pruned_count"], 0)
        self.assertFalse(checker.is_edge_allowed("A", "B", is_emergency_vehicle=False))
        self.assertFalse(checker.is_edge_allowed("A", "B", is_emergency_vehicle=True))
        # Civilian blocked from restricted node E, emergency allowed
        self.assertFalse(checker.is_edge_allowed("J", "E", is_emergency_vehicle=False))
        self.assertTrue(checker.is_edge_allowed("J", "E", is_emergency_vehicle=True))

    def test_emergency_priority_and_coordination(self):
        self.traffic.update_scenario("Emergency")
        checker = self.traffic.get_current_constraints()

        t_res = self.traveler.find_route("A", "I", "A*", checker)
        e_res = self.emergency.find_priority_route("H", "K", checker)
        gain = self.emergency.measure_priority_gain("H", "K", checker)
        coord = self.traffic.analyze_coordination(t_res, e_res)

        self.assertTrue(t_res.found)
        self.assertNotIn("E", t_res.path)
        self.assertNotIn("K", t_res.path)
        self.assertTrue(e_res.found)
        self.assertEqual(e_res.path[-1], "K")
        self.assertIsNotNone(gain["emergency"].cost)
        self.assertTrue(coord["active"])
        self.assertTrue(len(coord["preempted_signals"]) > 0)

    def test_one_way_street_handling(self):
        sample_map = {
            "nodes": [
                {"id": "X", "x": 0, "y": 0, "name": "Start"},
                {"id": "Y", "x": 10, "y": 0, "name": "End"},
            ],
            "edges": [{"u": "X", "v": "Y", "weight": 5, "one_way": True}],
        }
        with tempfile.NamedTemporaryFile("w", suffix=".json", delete=False) as tf:
            json.dump(sample_map, tf)
            tmp_path = tf.name

        try:
            gm = GraphManager(tmp_path)
            self.assertTrue(gm.is_one_way("X", "Y"))
            self.assertTrue(astar_search("X", "Y", gm).found)
            self.assertFalse(astar_search("Y", "X", gm).found)
        finally:
            os.remove(tmp_path)

    def test_vercel_fastapi_endpoints(self):
        client = TestClient(fastapi_app)

        health = client.get("/api/health")
        self.assertEqual(health.status_code, 200)
        self.assertEqual(health.json()["status"], "ok")

        home = client.get("/")
        self.assertEqual(home.status_code, 200)
        self.assertIn("UrbanFlow AI", home.text)

        init_res = client.get("/api/init")
        self.assertEqual(init_res.status_code, 200)
        init_data = init_res.json()
        self.assertEqual(len(init_data["nodes"]), 12)
        self.assertIn("A*", init_data["algorithms"])

        route_res = client.post(
            "/api/route",
            json={
                "source": "A",
                "destination": "I",
                "algorithm": "A*",
                "scenario": "Emergency",
                "emergency_mode": True,
                "em_source": "H",
                "em_dest": "K",
                "manual_blocks": ["A-B"],
            },
        )
        self.assertEqual(route_res.status_code, 200)
        payload = route_res.json()
        self.assertTrue(payload["traveler"]["found"])
        self.assertTrue(payload["emergency"]["found"])
        self.assertEqual(len(payload["comparison"]), 5)
        self.assertTrue(payload["coordination"]["active"])
        self.assertGreater(payload["csp_report"]["pruned_count"], 0)


if __name__ == "__main__":
    unittest.main()
