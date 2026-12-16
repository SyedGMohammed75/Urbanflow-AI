DASHBOARD_HTML = """<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="UTF-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1.0" />
  <title>UrbanFlow AI — Smart Traffic Dashboard</title>
  <style>
    :root {
      --bg: #0e1117;
      --panel: #161b22;
      --panel-alt: #1c222b;
      --border: #2b3340;
      --text: #f0f6fc;
      --muted: #94a3b8;
      --cyan: #00d1ff;
      --magenta: #ff2bd6;
      --green: #22c55e;
      --amber: #f59e0b;
      --red: #ef4444;
      --indigo: #818cf8;
      --gold: #facc15;
    }
    * { box-sizing: border-box; }
    body {
      margin: 0;
      font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, sans-serif;
      background: var(--bg);
      color: var(--text);
      display: flex;
      min-height: 100vh;
    }
    aside {
      width: 310px;
      flex-shrink: 0;
      background: var(--panel);
      border-right: 1px solid var(--border);
      padding: 20px;
      overflow-y: auto;
    }
    main {
      flex: 1;
      padding: 24px 28px;
      overflow-y: auto;
      max-width: 1400px;
    }
    h1 { font-size: 1.55rem; margin: 0 0 6px 0; }
    h2 { font-size: 1.1rem; margin: 0 0 10px 0; }
    h3 { font-size: 0.95rem; margin: 16px 0 8px 0; color: #e2e8f0; }
    .subtitle { color: var(--muted); font-size: 0.85rem; margin-bottom: 16px; }
    label { display: block; font-size: 0.82rem; color: var(--muted); margin: 10px 0 4px; }
    select, input[type="range"] {
      width: 100%;
      background: var(--bg);
      color: var(--text);
      border: 1px solid var(--border);
      border-radius: 8px;
      padding: 8px 10px;
      font-size: 0.9rem;
    }
    .check-row {
      display: flex;
      align-items: center;
      gap: 8px;
      margin: 10px 0;
      font-size: 0.9rem;
      cursor: pointer;
    }
    .divider { border-top: 1px solid var(--border); margin: 16px 0; }
    .chip-grid {
      display: flex;
      flex-wrap: wrap;
      gap: 6px;
      margin-top: 6px;
    }
    .chip {
      font-size: 0.78rem;
      padding: 4px 9px;
      border-radius: 999px;
      border: 1px solid var(--border);
      background: var(--bg);
      color: var(--muted);
      cursor: pointer;
      user-select: none;
    }
    .chip.active {
      background: rgba(239, 68, 68, 0.2);
      border-color: var(--red);
      color: #fca5a5;
    }
    .banner {
      background: rgba(14, 165, 233, 0.12);
      border: 1px solid rgba(56, 189, 248, 0.35);
      border-radius: 10px;
      padding: 12px 16px;
      margin: 12px 0 18px;
      font-size: 0.92rem;
    }
    .kpis {
      display: grid;
      grid-template-columns: repeat(4, minmax(0, 1fr));
      gap: 14px;
      margin-bottom: 18px;
    }
    .kpi {
      background: var(--panel);
      border: 1px solid var(--border);
      border-radius: 12px;
      padding: 14px 16px;
    }
    .kpi-label { font-size: 0.8rem; color: var(--muted); }
    .kpi-val { font-size: 1.5rem; font-weight: 700; margin: 4px 0; }
    .kpi-sub { font-size: 0.8rem; color: var(--cyan); }
    .badge {
      display: inline-block;
      margin-top: 6px;
      padding: 4px 12px;
      border-radius: 999px;
      font-size: 0.85rem;
      font-weight: 600;
    }
    .badge.ok { background: #064e3b; color: #34d399; border: 1px solid #10b981; }
    .badge.err { background: #450a0a; color: #f87171; border: 1px solid #ef4444; }
    .tabs {
      display: flex;
      gap: 8px;
      border-bottom: 1px solid var(--border);
      margin-bottom: 16px;
    }
    .tab-btn {
      background: transparent;
      border: none;
      color: var(--muted);
      padding: 10px 16px;
      cursor: pointer;
      font-size: 0.92rem;
      font-weight: 600;
      border-bottom: 2px solid transparent;
    }
    .tab-btn.active {
      color: var(--cyan);
      border-bottom-color: var(--cyan);
    }
    .tab-panel { display: none; }
    .tab-panel.active { display: block; }
    .card {
      background: var(--panel);
      border: 1px solid var(--border);
      border-radius: 12px;
      padding: 16px;
      margin-bottom: 16px;
    }
    .grid-2 {
      display: grid;
      grid-template-columns: repeat(2, minmax(0, 1fr));
      gap: 16px;
    }
    .playback-bar {
      display: flex;
      align-items: center;
      gap: 14px;
      margin-bottom: 10px;
      flex-wrap: wrap;
    }
    .btn {
      background: var(--panel-alt);
      color: var(--text);
      border: 1px solid var(--border);
      border-radius: 8px;
      padding: 6px 12px;
      cursor: pointer;
      font-size: 0.85rem;
    }
    .btn:hover { border-color: var(--cyan); }
    svg.city-map {
      width: 100%;
      height: 440px;
      background: #0b0f16;
      border: 1px solid var(--border);
      border-radius: 12px;
    }
    .legend-row {
      display: flex;
      flex-wrap: wrap;
      gap: 14px;
      font-size: 0.8rem;
      color: var(--muted);
      margin-top: 8px;
    }
    .dot {
      display: inline-block;
      width: 10px;
      height: 10px;
      border-radius: 50%;
      margin-right: 5px;
    }
    table {
      width: 100%;
      border-collapse: collapse;
      font-size: 0.88rem;
    }
    th, td {
      padding: 9px 10px;
      border-bottom: 1px solid var(--border);
      text-align: left;
    }
    th { color: var(--muted); font-weight: 600; }
    .bar-row {
      display: flex;
      align-items: center;
      gap: 10px;
      margin: 8px 0;
      font-size: 0.85rem;
    }
    .bar-name { width: 64px; font-weight: 600; }
    .bar-track {
      flex: 1;
      height: 18px;
      background: var(--bg);
      border-radius: 6px;
      overflow: hidden;
      border: 1px solid var(--border);
    }
    .bar-fill { height: 100%; transition: width 0.25s ease; }
    .bar-val { width: 58px; text-align: right; color: var(--muted); }
    .mono { font-family: ui-monospace, SFMono-Regular, Menlo, monospace; font-size: 0.85rem; }
    .muted { color: var(--muted); font-size: 0.84rem; }
    details summary { cursor: pointer; color: var(--cyan); font-size: 0.88rem; }
    @media (max-width: 960px) {
      body { flex-direction: column; }
      aside { width: 100%; border-right: none; border-bottom: 1px solid var(--border); }
      .kpis, .grid-2 { grid-template-columns: 1fr; }
    }
  </style>
</head>
<body>
  <aside>
    <h1>UrbanFlow AI</h1>
    <div class="subtitle">Constraint-Aware Multi-Agent Traffic Navigation</div>

    <details>
      <summary>City Map Legend</summary>
      <div id="legendList" class="muted" style="margin-top:8px; line-height:1.5;"></div>
    </details>

    <div class="divider"></div>
    <h3>Traveler Configuration</h3>
    <label for="sourceSelect">Source Junction</label>
    <select id="sourceSelect"></select>

    <label for="destSelect">Goal Junction</label>
    <select id="destSelect"></select>

    <label for="algoSelect">Search Algorithm</label>
    <select id="algoSelect"></select>
    <div id="algoDesc" class="muted" style="margin-top:6px;"></div>

    <div class="divider"></div>
    <h3>City Scenario</h3>
    <label for="scenarioSelect">Traffic Mode</label>
    <select id="scenarioSelect"></select>

    <div class="divider"></div>
    <h3>Emergency Dispatch</h3>
    <label class="check-row">
      <input type="checkbox" id="emToggle" />
      <span>Enable Emergency Priority</span>
    </label>
    <div id="emControls" style="display:none;">
      <label for="emSourceSelect">Emergency Origin</label>
      <select id="emSourceSelect"></select>
      <label for="emDestSelect">Emergency Target</label>
      <select id="emDestSelect"></select>
    </div>

    <div class="divider"></div>
    <h3>Dynamic Road Blocks</h3>
    <div class="muted">Click road segments to close/reopen:</div>
    <div id="blockChips" class="chip-grid"></div>
  </aside>

  <main>
    <h1>UrbanFlow AI — Smart Traffic Dashboard</h1>
    <div id="scenarioBanner" class="banner">Loading network...</div>

    <div class="kpis">
      <div class="kpi">
        <div class="kpi-label">Travel Cost</div>
        <div class="kpi-val" id="kpiCost">—</div>
        <div class="kpi-sub" id="kpiHops">—</div>
      </div>
      <div class="kpi">
        <div class="kpi-label">Nodes Explored</div>
        <div class="kpi-val" id="kpiNodes">—</div>
        <div class="kpi-sub" id="kpiTime">—</div>
      </div>
      <div class="kpi">
        <div class="kpi-label">Route Status</div>
        <div id="kpiStatus"></div>
      </div>
      <div class="kpi">
        <div class="kpi-label">Congestion & Blocks</div>
        <div class="kpi-val" id="kpiCong">—</div>
        <div class="kpi-sub" id="kpiBlocks">—</div>
      </div>
    </div>

    <div class="tabs">
      <button class="tab-btn active" data-tab="mapTab">Live Route & AI Thinking</button>
      <button class="tab-btn" data-tab="benchTab">Algorithm Benchmark</button>
      <button class="tab-btn" data-tab="cspTab">Network & CSP Inspector</button>
    </div>

    <section id="mapTab" class="tab-panel active">
      <div class="card">
        <div class="playback-bar">
          <label class="check-row" style="margin:0;">
            <input type="checkbox" id="showExplored" checked />
            <span>Highlight Explored Frontier</span>
          </label>
          <button class="btn" id="playBtn" type="button">Play Expansion</button>
          <div style="flex:1; min-width:180px;">
            <input type="range" id="stepSlider" min="1" max="1" value="1" />
          </div>
          <span id="stepLabel" class="muted">Step 1 / 1</span>
        </div>

        <svg id="citySvg" class="city-map" viewBox="0 0 100 100" preserveAspectRatio="xMidYMid meet"></svg>

        <div class="legend-row">
          <span><span class="dot" style="background:var(--green)"></span>Source</span>
          <span><span class="dot" style="background:var(--gold)"></span>Goal</span>
          <span><span class="dot" style="background:var(--cyan)"></span>Traveler Route</span>
          <span><span class="dot" style="background:var(--magenta)"></span>Emergency Route</span>
          <span><span class="dot" style="background:var(--amber)"></span>Restricted Zone</span>
          <span><span class="dot" style="background:var(--red)"></span>Blocked Road</span>
          <span><span class="dot" style="background:var(--indigo)"></span>Explored Frontier</span>
        </div>
      </div>

      <div class="grid-2">
        <div class="card">
          <h2>Traveler Route & CSP Pruning</h2>
          <div id="travelerDetails"></div>
        </div>
        <div class="card">
          <h2>Emergency Priority & Coordination</h2>
          <div id="emergencyDetails"></div>
        </div>
      </div>
    </section>

    <section id="benchTab" class="tab-panel">
      <div class="card">
        <h2 id="benchTitle">Live Search Comparison</h2>
        <div style="overflow-x:auto;">
          <table>
            <thead>
              <tr>
                <th>Algorithm</th>
                <th>Paradigm</th>
                <th>Cost Optimal</th>
                <th>Found</th>
                <th>Total Cost</th>
                <th>Hops</th>
                <th>Nodes Explored</th>
                <th>Time (ms)</th>
                <th>Path</th>
              </tr>
            </thead>
            <tbody id="benchBody"></tbody>
          </table>
        </div>
      </div>

      <div class="grid-2">
        <div class="card">
          <h2>Total Route Cost (Lower is Better)</h2>
          <div id="costChart"></div>
        </div>
        <div class="card">
          <h2>Nodes Explored (Efficiency)</h2>
          <div id="nodesChart"></div>
        </div>
      </div>
      <div id="benchInsight" class="muted"></div>
    </section>

    <section id="cspTab" class="tab-panel">
      <div class="kpis" style="grid-template-columns: repeat(3, minmax(0, 1fr));">
        <div class="kpi">
          <div class="kpi-label">Directed Road Variables</div>
          <div class="kpi-val" id="cspTotal">—</div>
        </div>
        <div class="kpi">
          <div class="kpi-label">Allowed Transitions</div>
          <div class="kpi-val" id="cspAllowed">—</div>
        </div>
        <div class="kpi">
          <div class="kpi-label">Pruned Transitions</div>
          <div class="kpi-val" id="cspPruned">—</div>
          <div class="kpi-sub" id="cspRatio">—</div>
        </div>
      </div>
      <div class="card">
        <h2>Pruning Breakdown</h2>
        <div id="cspBreakdown" class="muted"></div>
      </div>
      <div class="card">
        <h2>City Road Network State</h2>
        <div style="overflow-x:auto;">
          <table>
            <thead>
              <tr>
                <th>From</th>
                <th>To</th>
                <th>Base Weight</th>
                <th>Effective Cost</th>
                <th>CSP Status</th>
              </tr>
            </thead>
            <tbody id="roadBody"></tbody>
          </table>
        </div>
      </div>
    </section>
  </main>

  <script>
    let initData = null;
    let routeData = null;
    let manualBlocks = new Set();
    let playTimer = null;

    const el = (id) => document.getElementById(id);

    async function loadInit() {
      const res = await fetch('/api/init');
      initData = await res.json();

      const legendHtml = initData.nodes
        .map(n => `<div><strong>${n.id}</strong>: ${n.name}</div>`)
        .join('');
      el('legendList').innerHTML = legendHtml;

      const nodeOpts = initData.nodes
        .map(n => `<option value="${n.id}">${n.id} — ${n.name}</option>`)
        .join('');
      ['sourceSelect', 'destSelect', 'emSourceSelect', 'emDestSelect'].forEach(id => {
        el(id).innerHTML = nodeOpts;
      });
      el('sourceSelect').value = 'A';
      el('destSelect').value = 'C';
      el('emSourceSelect').value = initData.nodes.some(n => n.id === 'H') ? 'H' : initData.nodes[0].id;
      el('emDestSelect').value = initData.nodes.some(n => n.id === 'K') ? 'K' : initData.nodes[1].id;

      el('algoSelect').innerHTML = initData.algorithms
        .map(a => `<option value="${a}">${a}</option>`)
        .join('');

      el('scenarioSelect').innerHTML = Object.keys(initData.scenarios)
        .map(s => `<option value="${s}">${s}</option>`)
        .join('');

      el('blockChips').innerHTML = initData.unique_edge_labels
        .map(lbl => `<span class="chip" data-edge="${lbl}">${lbl}</span>`)
        .join('');

      document.querySelectorAll('.chip').forEach(chip => {
        chip.addEventListener('click', () => {
          const edge = chip.dataset.edge;
          if (manualBlocks.has(edge)) {
            manualBlocks.delete(edge);
            chip.classList.remove('active');
          } else {
            manualBlocks.add(edge);
            chip.classList.add('active');
          }
          refreshRoute();
        });
      });

      ['sourceSelect', 'destSelect', 'algoSelect', 'scenarioSelect', 'emSourceSelect', 'emDestSelect'].forEach(id => {
        el(id).addEventListener('change', refreshRoute);
      });

      el('emToggle').addEventListener('change', () => {
        el('emControls').style.display = el('emToggle').checked ? 'block' : 'none';
        refreshRoute();
      });

      el('showExplored').addEventListener('change', renderMap);
      el('stepSlider').addEventListener('input', renderMap);
      el('playBtn').addEventListener('click', togglePlayback);

      document.querySelectorAll('.tab-btn').forEach(btn => {
        btn.addEventListener('click', () => {
          document.querySelectorAll('.tab-btn').forEach(b => b.classList.remove('active'));
          document.querySelectorAll('.tab-panel').forEach(p => p.classList.remove('active'));
          btn.classList.add('active');
          el(btn.dataset.tab).classList.add('active');
        });
      });

      await refreshRoute();
    }

    async function refreshRoute() {
      stopPlayback();
      const algo = el('algoSelect').value;
      el('algoDesc').textContent = initData.algorithm_meta[algo]?.description || '';

      const payload = {
        source: el('sourceSelect').value,
        destination: el('destSelect').value,
        algorithm: algo,
        scenario: el('scenarioSelect').value,
        emergency_mode: el('emToggle').checked,
        em_source: el('emSourceSelect').value,
        em_dest: el('emDestSelect').value,
        manual_blocks: Array.from(manualBlocks),
      };

      const res = await fetch('/api/route', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify(payload),
      });
      routeData = await res.json();

      const steps = routeData.traveler.explored_order.length || 1;
      el('stepSlider').max = steps;
      el('stepSlider').value = steps;

      renderAll();
    }

    function renderAll() {
      if (!routeData) return;
      const sc = routeData.scenario;
      const tr = routeData.traveler;

      el('scenarioBanner').innerHTML = `<strong>Scenario — ${sc.name} (${sc.congestion_multiplier}x congestion):</strong> ${sc.description}`;
      el('kpiCost').textContent = tr.found ? tr.cost.toFixed(2) : 'N/A';
      el('kpiHops').textContent = tr.found ? `${tr.hops} hops` : 'Unreachable';
      el('kpiNodes').textContent = tr.nodes_explored;
      el('kpiTime').textContent = `${tr.execution_time_ms.toFixed(2)} ms`;
      el('kpiStatus').innerHTML = tr.found
        ? `<span class="badge ok">Route Found (${tr.algorithm})</span>`
        : `<span class="badge err">Path Blocked</span>`;
      el('kpiCong').textContent = `${sc.congestion_multiplier.toFixed(1)}x`;
      el('kpiBlocks').textContent = `${routeData.csp_report.summary.total_blocked_roads} closed road(s)`;

      renderMap();
      renderDetails();
      renderBenchmark();
      renderCSP();
    }

    function renderMap() {
      if (!initData || !routeData) return;
      const svg = el('citySvg');
      const pos = {};
      const nodeName = {};
      initData.nodes.forEach(n => {
        pos[n.id] = { x: n.x, y: 100 - n.y };
        nodeName[n.id] = n.name;
      });

      const blockedSet = new Set(routeData.scenario.blocked_edges.map(e => [e[0], e[1]].sort().join('-')));
      const restrictedSet = new Set(routeData.scenario.restricted_zones);
      const tPath = routeData.traveler.path || [];
      const ePath = routeData.emergency?.path || [];
      const tSet = new Set(tPath);
      const eSet = new Set(ePath);

      const maxSteps = routeData.traveler.explored_order.length || 1;
      const stepVal = parseInt(el('stepSlider').value, 10) || maxSteps;
      el('stepLabel').textContent = `Step ${stepVal} / ${maxSteps}`;
      const exploredSlice = el('showExplored').checked
        ? new Set(routeData.traveler.explored_order.slice(0, stepVal))
        : new Set();

      const cong = routeData.scenario.congestion_multiplier;
      let parts = [`
        <defs>
          <marker id="arrow" viewBox="0 0 10 10" refX="8" refY="5" markerWidth="4" markerHeight="4" orient="auto-start-reverse">
            <path d="M 0 1 L 10 5 L 0 9 z" fill="#94a3b8" />
          </marker>
        </defs>
      `];

      const drawn = new Set();
      initData.edges.forEach(e => {
        const key = [e.u, e.v].sort().join('-');
        if (drawn.has(key) && !e.one_way) return;
        drawn.add(key);

        const p1 = pos[e.u];
        const p2 = pos[e.v];
        const mx = (p1.x + p2.x) / 2;
        const my = (p1.y + p2.y) / 2;
        const isBlocked = blockedSet.has(key);

        if (isBlocked) {
          parts.push(`<line x1="${p1.x}" y1="${p1.y}" x2="${p2.x}" y2="${p2.y}" stroke="#ef4444" stroke-width="0.9" stroke-dasharray="2,1.5" />`);
          parts.push(`<text x="${mx}" y="${my}" fill="#f87171" font-size="2.8" text-anchor="middle" dominant-baseline="middle">X</text>`);
        } else {
          const marker = e.one_way ? 'marker-end="url(#arrow)"' : '';
          parts.push(`<line x1="${p1.x}" y1="${p1.y}" x2="${p2.x}" y2="${p2.y}" stroke="#3b4252" stroke-width="0.8" ${marker} />`);
          const eff = cong !== 1 ? (e.weight * cong).toFixed(1) : e.weight;
          parts.push(`<text x="${mx}" y="${my - 1.2}" fill="#94a3b8" font-size="2.5" text-anchor="middle">${eff}</text>`);
        }
      });

      for (let i = 0; i < tPath.length - 1; i++) {
        const p1 = pos[tPath[i]];
        const p2 = pos[tPath[i + 1]];
        parts.push(`<line x1="${p1.x}" y1="${p1.y}" x2="${p2.x}" y2="${p2.y}" stroke="#00d1ff" stroke-width="1.8" stroke-linecap="round" />`);
      }

      for (let i = 0; i < ePath.length - 1; i++) {
        const p1 = pos[ePath[i]];
        const p2 = pos[ePath[i + 1]];
        parts.push(`<line x1="${p1.x}" y1="${p1.y}" x2="${p2.x}" y2="${p2.y}" stroke="#ff2bd6" stroke-width="1.5" stroke-dasharray="1.8,1.4" stroke-linecap="round" />`);
      }

      const src = el('sourceSelect').value;
      const dst = el('destSelect').value;

      initData.nodes.forEach(n => {
        const p = pos[n.id];
        if (exploredSlice.has(n.id)) {
          parts.push(`<circle cx="${p.x}" cy="${p.y}" r="4.6" fill="rgba(129,140,248,0.25)" stroke="#818cf8" stroke-width="0.6" />`);
        }

        let fill = '#94a3b8';
        let r = 2.6;
        if (n.id === src) { fill = '#22c55e'; r = 3.2; }
        else if (n.id === dst) { fill = '#facc15'; r = 3.2; }
        else if (restrictedSet.has(n.id)) { fill = '#f59e0b'; r = 2.9; }
        else if (eSet.has(n.id) && !tSet.has(n.id)) { fill = '#ff2bd6'; }
        else if (tSet.has(n.id)) { fill = '#00d1ff'; }

        parts.push(`
          <g>
            <title>${n.name} (${n.id})</title>
            <circle cx="${p.x}" cy="${p.y}" r="${r}" fill="${fill}" stroke="#0f172a" stroke-width="0.6" />
            <text x="${p.x}" y="${p.y - 4.2}" fill="#f8fafc" font-size="3.1" font-weight="600" text-anchor="middle">${n.id}</text>
          </g>
        `);
      });

      svg.innerHTML = parts.join('');
    }

    function renderDetails() {
      const tr = routeData.traveler;
      const rejectedHtml = tr.rejected_edges.length
        ? `<details style="margin-top:10px;"><summary>Rejected Transitions (${tr.rejected_edges.length})</summary><div class="mono" style="margin-top:6px;">${tr.rejected_edges.map(r => `${r.from} -> ${r.to}: ${r.reason}`).join('<br>')}</div></details>`
        : '';

      el('travelerDetails').innerHTML = tr.found
        ? `
          <div class="mono" style="color:var(--green); margin-bottom:8px;">Path: ${tr.path.join(' -> ')}</div>
          <div class="muted">Algorithm: <strong>${tr.algorithm}</strong> | Cost: <strong>${tr.cost.toFixed(2)}</strong> | Hops: <strong>${tr.hops}</strong></div>
          <div class="muted" style="margin-top:8px;">Exploration Order (${tr.explored_order.length}): <span class="mono">${tr.explored_order.join(' -> ')}</span></div>
          ${rejectedHtml}
        `
        : `<div style="color:var(--red);">No valid civilian route exists under the current roadblocks/restrictions.</div>${rejectedHtml}`;

      const em = routeData.emergency;
      if (em) {
        const saved = routeData.priority_gain?.cost_saved != null ? ` | Priority Savings: <strong>${routeData.priority_gain.cost_saved.toFixed(2)}</strong>` : '';
        el('emergencyDetails').innerHTML = em.found
          ? `
            <div class="mono" style="color:var(--magenta); margin-bottom:8px;">Emergency Path: ${em.path.join(' -> ')}</div>
            <div class="muted">Cost: <strong>${em.cost.toFixed(2)}</strong> (${em.hops} hops)${saved}</div>
            <div class="banner" style="margin-top:12px;"><strong>Traffic Control Advisory:</strong> ${routeData.coordination.advisory}</div>
          `
          : `<div style="color:var(--red);">No valid emergency route available due to physical road closures.</div>`;
      } else {
        el('emergencyDetails').innerHTML = `<div class="muted">Emergency priority dispatch is inactive. Enable it in the sidebar to simulate multi-agent corridor preemption.</div>`;
      }
    }

    function renderBenchmark() {
      const comp = routeData.comparison;
      el('benchTitle').textContent = `Live Search Comparison: ${el('sourceSelect').value} -> ${el('destSelect').value} (${routeData.scenario.name})`;

      el('benchBody').innerHTML = comp.map(r => {
        const meta = initData.algorithm_meta[r.algorithm] || { paradigm: 'Search', optimal: 'N/A' };
        return `
          <tr>
            <td><strong>${r.algorithm}</strong></td>
            <td>${meta.paradigm}</td>
            <td>${meta.optimal}</td>
            <td>${r.found ? 'Yes' : 'No'}</td>
            <td>${r.found ? r.cost.toFixed(2) : '—'}</td>
            <td>${r.found ? r.hops : '—'}</td>
            <td>${r.nodes_explored}</td>
            <td>${r.execution_time_ms.toFixed(3)}</td>
            <td class="mono">${r.found ? r.path.join(' -> ') : 'Blocked'}</td>
          </tr>
        `;
      }).join('');

      const maxCost = Math.max(1, ...comp.filter(r => r.found).map(r => r.cost));
      const maxNodes = Math.max(1, ...comp.map(r => r.nodes_explored));

      el('costChart').innerHTML = comp.map(r => {
        const pct = r.found ? (r.cost / maxCost) * 100 : 100;
        const color = r.found ? 'var(--cyan)' : 'var(--red)';
        return `
          <div class="bar-row">
            <span class="bar-name">${r.algorithm}</span>
            <div class="bar-track"><div class="bar-fill" style="width:${pct}%; background:${color};"></div></div>
            <span class="bar-val">${r.found ? r.cost.toFixed(1) : 'Blocked'}</span>
          </div>
        `;
      }).join('');

      el('nodesChart').innerHTML = comp.map(r => {
        const pct = (r.nodes_explored / maxNodes) * 100;
        return `
          <div class="bar-row">
            <span class="bar-name">${r.algorithm}</span>
            <div class="bar-track"><div class="bar-fill" style="width:${pct}%; background:var(--indigo);"></div></div>
            <span class="bar-val">${r.nodes_explored}</span>
          </div>
        `;
      }).join('');

      const astar = comp.find(r => r.algorithm === 'A*');
      const ucs = comp.find(r => r.algorithm === 'UCS');
      el('benchInsight').textContent = astar && ucs && astar.found && ucs.found
        ? `A* matched UCS's optimal cost (${astar.cost.toFixed(2)}) while exploring ${ucs.nodes_explored - astar.nodes_explored} fewer junction(s) than uninformed UCS.`
        : '';
    }

    function renderCSP() {
      const csp = routeData.csp_report;
      el('cspTotal').textContent = csp.total_variables;
      el('cspAllowed').textContent = csp.allowed_count;
      el('cspPruned').textContent = csp.pruned_count;
      el('cspRatio').textContent = `${(csp.pruning_ratio * 100).toFixed(1)}% pruned`;

      const entries = Object.entries(csp.reasons_breakdown);
      el('cspBreakdown').innerHTML = entries.length
        ? entries.map(([reason, count]) => `<div>• <strong>${reason}</strong>: ${count} directed transition(s)</div>`).join('')
        : 'All road transitions are currently allowed.';

      el('roadBody').innerHTML = routeData.road_states.map(r => `
        <tr>
          <td>${r.from} (${r.from_name})</td>
          <td>${r.to} (${r.to_name})</td>
          <td>${r.base_weight}</td>
          <td>${r.effective_cost != null ? r.effective_cost : '—'}</td>
          <td style="color:${r.allowed ? 'var(--green)' : 'var(--red)'}">${r.status}</td>
        </tr>
      `).join('');
    }

    function stopPlayback() {
      if (playTimer) {
        clearInterval(playTimer);
        playTimer = null;
      }
      el('playBtn').textContent = 'Play Expansion';
    }

    function togglePlayback() {
      if (playTimer) {
        stopPlayback();
        return;
      }
      const maxSteps = parseInt(el('stepSlider').max, 10) || 1;
      el('showExplored').checked = true;
      el('stepSlider').value = 1;
      renderMap();
      el('playBtn').textContent = 'Pause';
      playTimer = setInterval(() => {
        let cur = parseInt(el('stepSlider').value, 10);
        if (cur >= maxSteps) {
          stopPlayback();
          return;
        }
        el('stepSlider').value = cur + 1;
        renderMap();
      }, 450);
    }

    loadInit();
  </script>
</body>
</html>
"""
