# UrbanFlow AI: Multi-Agent Constraint-Aware Smart Traffic Navigation System

UrbanFlow AI is an interactive smart-city traffic navigation and AI search visualization platform. It models an urban road network as a weighted directed graph where **Problem-Solving**, **Traffic Control (Rational)**, and **Emergency Priority** agents interact under real-time **Constraint Satisfaction (CSP)** rules.

---

## Key Features

- **Multi-Agent Architecture**
  - **Traveler Agent (`TravelerAgent`)**: Goal-based problem-solving agent supporting **A\***, **Uniform Cost Search (UCS)**, **Greedy Best-First**, **BFS**, and **DFS**, plus live side-by-side benchmarking.
  - **Traffic Control Agent (`TrafficControlAgent`)**: Rational agent managing scenario congestion, road closures, CSP domain pruning (`CSPTrafficFilter`), and green-wave signal preemption conflict analysis.
  - **Emergency Agent (`EmergencyAgent`)**: Priority A\* agent that bypasses civilian-only restricted zones and applies a `0.5x` siren congestion advantage while respecting physical road closures.
- **Provably Admissible A\* Heuristic**: Scales Euclidean distance by $\min_{(u,v) \in E} \frac{w(u,v)}{\text{dist}(u,v)} \cdot m$ (where $m$ is the active congestion multiplier), ensuring $h(n)$ is both admissible and consistent so A\* guarantees optimal paths while expanding fewer junctions than UCS.
- **Live Algorithm Benchmark**: Evaluates all five search algorithms simultaneously on the active route and constraints, comparing **Total Cost**, **Hop Count**, **Nodes Explored**, and **Execution Time (ms)** in a table and side-by-side Plotly bar chart.
- **AI Thinking & Frontier Playback**: Step-by-step slider showing the exact order junctions are expanded across the city graph.
- **CSP Domain Inspector**: Quantifies how many directed road transitions remain `Allowed` vs `Blocked` (`Scenario Block`, `Manual Road Block`, `Restricted Zone`) before and during search.
- **Dynamic Traffic Scenarios**: Instant switching between **Normal**, **Peak Hour**, **Accident**, **Rainy**, and **Emergency** modes, plus manual road closures.

---

## Architecture

```mermaid
flowchart LR
    UI["Streamlit Dashboard (ui/)"] -->|Percepts: Route, Algo, Scenario, Blocks| TCA["TrafficControlAgent"]
    TCA -->|Updates| ENV["Environment & Scenarios (data/)"]
    ENV -->|Builds| CSP["ConstraintsChecker & CSPTrafficFilter"]
    CSP -->|Pruned State Space| TA["TravelerAgent (A*, UCS, Greedy, BFS, DFS)"]
    CSP -->|Emergency Permissions| EA["EmergencyAgent (Priority A*)"]
    GM["GraphManager (NetworkX DiGraph)"] --> TA
    GM --> EA
    TA --> COORD["Corridor Conflict & Preemption Analysis"]
    EA --> COORD
    TCA --> COORD
    COORD --> UI
```

---

## AI Concepts & Algorithm Comparison

| Algorithm | Category | Cost Optimal | Hop Optimal | Priority Function |
| :--- | :--- | :--- | :--- | :--- |
| **A\*** | Informed Search | Yes | No | $f(n) = g(n) + h(n)$ (scaled Euclidean heuristic) |
| **UCS** | Uninformed Search | Yes | No | $f(n) = g(n)$ (Dijkstra-style cumulative cost) |
| **Greedy Best-First** | Informed Search | No | No | $f(n) = h(n)$ |
| **BFS** | Uninformed Search | No | Yes | FIFO frontier (layer-by-layer) |
| **DFS** | Uninformed Search | No | No | LIFO stack frontier |

---

## Project Structure

```text
UrbanFlow AI/
├── app.py                        # Streamlit application entry point
├── api/
│   ├── index.py                  # Vercel FastAPI serverless entry point (app)
│   └── web_ui.py                 # Interactive HTML5/SVG web dashboard for Vercel
├── pyproject.toml                # Vercel Python entrypoint & package metadata
├── vercel.json                   # Vercel FastAPI framework config
├── requirements.txt              # Python dependencies
├── .streamlit/
│   └── config.toml               # Dark theme UI configuration
├── agents/
│   ├── traveler_agent.py         # Goal-based routing & algorithm benchmarking
│   ├── traffic_control_agent.py  # Environment control, CSP stats, & coordination
│   └── emergency_agent.py        # Priority routing & civilian baseline comparison
├── core/
│   ├── graph_manager.py          # NetworkX DiGraph wrapper & admissible heuristic
│   ├── search_utils.py           # Shared SearchResult, cost calc, & best-first engine
│   ├── astar.py                  # A* Search
│   ├── ucs.py                    # Uniform Cost Search
│   ├── greedy.py                 # Greedy Best-First Search
│   ├── bfs.py                    # Breadth-First Search
│   ├── dfs.py                    # Depth-First Search
│   ├── constraints.py            # Traffic rules & rejection reason tracking
│   ├── csp_filter.py             # CSP variable/domain pruning & stats
│   └── environment.py            # Traffic scenario state manager
├── ui/
│   ├── dashboard.py              # Multi-tab Streamlit layout & sidebar percepts
│   ├── graph_view.py             # Plotly city map & benchmark visualizations
│   └── components.py             # Metric cards & status badges
├── data/
│   ├── city_map.json             # 12-junction city topology & coordinates
│   └── scenarios.json            # Congestion multipliers, blocks, & restricted zones
└── tests/
    └── test_urbanflow.py         # Unit tests for optimality, CSP, & FastAPI routes
```

---

## Setup & Usage

1. **Clone the repository**:
   ```bash
   git clone https://github.com/SyedGMohammed75/Urbanflow-AI.git
   cd Urbanflow-AI
   ```

2. **Install dependencies**:
   ```bash
   pip install -r requirements.txt
   ```

3. **Run locally (choose either UI)**:
   - **Streamlit Dashboard**:
     ```bash
     streamlit run app.py
     ```
   - **FastAPI Web Dashboard** (same UI served on Vercel):
     ```bash
     uvicorn api.index:app --reload
     ```

4. **Deploy to Vercel**:
   - Connect the GitHub repository to Vercel (or run `vercel --prod`).
   - `pyproject.toml` (`[tool.vercel] entrypoint = "api.index:app"`) and `vercel.json` route all traffic to the FastAPI serverless app while keeping `app.py` intact for Streamlit / Streamlit Community Cloud.

5. **Run the test suite**:
   ```bash
   python -m unittest discover -s tests -v
   ```

---

## License

MIT License
