from pathlib import Path
import sys
from typing import List, Optional, Tuple

from fastapi import FastAPI, HTTPException
from fastapi.responses import HTMLResponse
from pydantic import BaseModel, Field

BASE_DIR = Path(__file__).resolve().parent.parent
if str(BASE_DIR) not in sys.path:
    sys.path.insert(0, str(BASE_DIR))

from agents.emergency_agent import EmergencyAgent
from agents.traffic_control_agent import TrafficControlAgent
from agents.traveler_agent import TravelerAgent
from api.web_ui import DASHBOARD_HTML
from core.environment import Environment
from core.graph_manager import GraphManager

CITY_MAP_PATH = BASE_DIR / "data" / "city_map.json"
SCENARIOS_PATH = BASE_DIR / "data" / "scenarios.json"

ALGORITHM_META = {
    "A*": {
        "paradigm": "Informed",
        "optimal": "Yes",
        "description": "Balances path cost g(n) and admissible scaled Euclidean heuristic h(n).",
    },
    "UCS": {
        "paradigm": "Uninformed",
        "optimal": "Yes",
        "description": "Expands lowest cumulative cost g(n) first (Dijkstra-style).",
    },
    "Greedy": {
        "paradigm": "Informed",
        "optimal": "No",
        "description": "Expands lowest heuristic h(n) first; fast but not cost-optimal.",
    },
    "BFS": {
        "paradigm": "Uninformed",
        "optimal": "Hops Only",
        "description": "Minimizes number of hops layer-by-layer, ignoring road weights.",
    },
    "DFS": {
        "paradigm": "Uninformed",
        "optimal": "No",
        "description": "Explores deeply along branches via LIFO stack.",
    },
}

app = FastAPI(
    title="UrbanFlow AI",
    description="Multi-Agent Constraint-Aware Smart Traffic Navigation API & Dashboard",
    version="1.0.0",
)


class RouteRequest(BaseModel):
    source: str = "A"
    destination: str = "C"
    algorithm: str = "A*"
    scenario: str = "Normal"
    emergency_mode: bool = False
    em_source: Optional[str] = "H"
    em_dest: Optional[str] = "K"
    manual_blocks: List[str] = Field(default_factory=list)


def _serialize_result(res):
    return {
        "algorithm": res.algorithm,
        "found": res.found,
        "path": res.path,
        "cost": round(res.cost, 2) if res.found else None,
        "hops": res.hops if res.found else None,
        "nodes_explored": res.nodes_explored,
        "explored_order": res.explored_order,
        "execution_time_ms": round(res.execution_time_ms, 3),
        "rejected_edges": [
            {"from": edge[0], "to": edge[1], "reason": reason}
            for edge, reason in res.rejected_edges
        ],
    }


def _parse_manual_blocks(raw_blocks: List[str]) -> List[Tuple[str, str]]:
    parsed = []
    for item in raw_blocks:
        parts = [p.strip() for p in item.split("-") if p.strip()]
        if len(parts) == 2:
            parsed.append((parts[0], parts[1]))
    return parsed


@app.get("/", response_class=HTMLResponse)
def serve_dashboard():
    """Serve the interactive UrbanFlow AI web dashboard."""
    return HTMLResponse(content=DASHBOARD_HTML)


@app.get("/api/health")
def health_check():
    """Health check endpoint for Vercel monitoring."""
    return {"status": "ok", "service": "UrbanFlow AI"}


@app.get("/api/init")
def get_initial_state():
    """Return city topology, scenarios, and available search algorithms."""
    gm = GraphManager(str(CITY_MAP_PATH))
    env = Environment(str(SCENARIOS_PATH))
    return {
        "nodes": gm.data["nodes"],
        "edges": gm.data["edges"],
        "unique_edge_labels": gm.get_unique_undirected_edges(),
        "scenarios": env.scenarios,
        "algorithms": TravelerAgent.available_algorithms(),
        "algorithm_meta": ALGORITHM_META,
    }


@app.post("/api/route")
def compute_route(req: RouteRequest):
    """Run multi-agent routing, CSP domain pruning, benchmarking, and coordination."""
    gm = GraphManager(str(CITY_MAP_PATH))
    env = Environment(str(SCENARIOS_PATH))

    valid_nodes = set(gm.get_graph().nodes())
    if req.source not in valid_nodes or req.destination not in valid_nodes:
        raise HTTPException(status_code=400, detail="Invalid source or destination node ID.")
    if req.algorithm not in TravelerAgent.available_algorithms():
        raise HTTPException(status_code=400, detail=f"Unsupported algorithm: {req.algorithm}")
    if req.scenario not in env.scenarios:
        raise HTTPException(status_code=400, detail=f"Unknown scenario: {req.scenario}")

    traveler_agent = TravelerAgent("Traveler-1", gm)
    traffic_agent = TrafficControlAgent(env)
    emergency_agent = EmergencyAgent(gm)

    traffic_agent.update_scenario(req.scenario)
    traffic_agent.block_roads(_parse_manual_blocks(req.manual_blocks))
    checker = traffic_agent.get_current_constraints()
    csp_report = traffic_agent.get_csp_report(gm)

    traveler_res = traveler_agent.find_route(req.source, req.destination, req.algorithm, checker)
    comparison = traveler_agent.compare_algorithms(req.source, req.destination, checker)

    emergency_res = None
    priority_gain = None
    if req.emergency_mode:
        em_src = req.em_source or "H"
        em_dst = req.em_dest or "K"
        if em_src not in valid_nodes or em_dst not in valid_nodes:
            raise HTTPException(status_code=400, detail="Invalid emergency origin or target node.")
        emergency_res = emergency_agent.find_priority_route(em_src, em_dst, checker)
        gain_data = emergency_agent.measure_priority_gain(em_src, em_dst, checker)
        priority_gain = {
            "cost_saved": (
                round(gain_data["cost_saved"], 2)
                if gain_data["cost_saved"] is not None
                else None
            )
        }

    coordination = traffic_agent.analyze_coordination(traveler_res, emergency_res)
    scenario_details = env.get_current_scenario_details()
    cong = scenario_details.get("congestion_multiplier", 1.0)

    road_states = []
    for u, v in sorted(gm.get_graph().edges()):
        base_w = gm.get_edge_weight(u, v)
        allowed = checker.is_edge_allowed(u, v)
        road_states.append(
            {
                "from": u,
                "from_name": gm.get_node_name(u),
                "to": v,
                "to_name": gm.get_node_name(v),
                "base_weight": base_w,
                "effective_cost": round(base_w * cong, 2) if allowed else None,
                "allowed": allowed,
                "status": "Allowed" if allowed else checker.get_rejection_reason(u, v),
                "one_way": gm.is_one_way(u, v),
            }
        )

    return {
        "scenario": {
            "name": req.scenario,
            "description": scenario_details.get("description", ""),
            "congestion_multiplier": cong,
            "restricted_zones": sorted(checker.restricted_zones),
            "blocked_edges": [list(edge) for edge in sorted(checker.blocked_edges)],
        },
        "traveler": _serialize_result(traveler_res),
        "comparison": [_serialize_result(r) for r in comparison],
        "emergency": _serialize_result(emergency_res) if emergency_res else None,
        "priority_gain": priority_gain,
        "coordination": coordination,
        "csp_report": csp_report,
        "road_states": road_states,
    }
