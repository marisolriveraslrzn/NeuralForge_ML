import http.server
import socketserver
import webbrowser
import threading
import time

PORT = 8050

HTML_CONTENT = r"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8">
<title>OmniQuant AI — Dynamic Multi-Agent Consensus Stack</title>
<style>
  :root {
    --bg: #eef2f6;
    --card: #ffffff;
    --border: #d8e0ea;
    --text: #1e293b;
    --dim: #64748b;
    --coral: #f96332;
    --indigo: #4f46e5;
    --teal: #0d9488;
    --magenta: #db2777;
    --amber: #d97706;
    --navy: #0b1126;
  }
  * { box-sizing: border-box; margin: 0; padding: 0; font-family: 'Courier New', Courier, monospace; }
  body {
    background: var(--bg);
    color: var(--text);
    height: 100vh;
    padding: 10px;
    display: flex;
    flex-direction: column;
    gap: 10px;
    overflow: hidden;
    user-select: none;
  }

  .row-top { display: grid; grid-template-columns: 1.48fr 1fr; gap: 10px; height: 39%; }
  .row-mid { display: grid; grid-template-columns: 1fr 1fr; gap: 10px; height: 33%; }
  .row-bot { display: grid; grid-template-columns: 0.9fr 1.2fr 1fr; gap: 10px; height: 28%; }

  .card {
    background: var(--card);
    border: 1px solid var(--border);
    border-radius: 6px;
    display: flex;
    flex-direction: column;
    overflow: hidden;
    box-shadow: 0 2px 6px rgba(15, 23, 42, 0.04);
    transition: border-color 0.25s;
  }
  .card:hover { border-color: #b8c4d4; }
  .card-header {
    height: 30px;
    padding: 0 12px;
    border-bottom: 1px solid var(--border);
    display: flex;
    align-items: center;
    justify-content: space-between;
    font-size: 11px;
    background: #fafbfd;
  }
  .header-left { display: flex; align-items: center; gap: 8px; }
  .badge-num {
    color: #fff;
    font-weight: bold;
    font-size: 10px;
    padding: 2px 5px;
    border-radius: 3px;
  }
  .card-title { font-weight: bold; letter-spacing: 0.5px; color: #0f172a; }
  .card-sub { color: var(--dim); font-size: 10px; }
  .header-right { display: flex; align-items: center; gap: 10px; font-size: 10px; color: var(--dim); }
  .status-ready { color: var(--teal); font-weight: bold; }
  .live-dot {
    display: inline-block; width: 6px; height: 6px; border-radius: 50%;
    background: var(--coral); margin-left: 4px;
    animation: pulse 1s infinite alternate;
  }
  @keyframes pulse { from { opacity: 0.3; transform: scale(0.85); } to { opacity: 1; transform: scale(1.2); } }

  .card-body { flex: 1; padding: 10px; position: relative; overflow: hidden; }

  /* PANEL 01: CLUSTER GRAPH + MINIMAP */
  .legend-box {
    position: absolute;
    top: 10px;
    left: 10px;
    background: rgba(255, 255, 255, 0.94);
    border: 1px solid var(--border);
    border-radius: 5px;
    padding: 7px 9px;
    font-size: 10px;
    z-index: 5;
    box-shadow: 0 3px 10px rgba(0,0,0,0.06);
    width: 176px;
  }
  .leg-row {
    display: flex;
    justify-content: space-between;
    align-items: center;
    padding: 2.5px 5px;
    border-radius: 3px;
    cursor: pointer;
    transition: all 0.2s;
  }
  .leg-row:hover, .leg-row.active { background: #f1f5f9; font-weight: bold; transform: translateX(2px); }
  .leg-dot { display: inline-block; width: 7px; height: 7px; border-radius: 50%; margin-right: 6px; }
  .leg-foot {
    margin-top: 5px; padding-top: 4px; border-top: 1px solid #e2e8f0;
    font-size: 8.5px; color: var(--dim);
  }
  .minimap-box {
    position: absolute;
    bottom: 24px;
    right: 12px;
    width: 68px;
    height: 44px;
    background: rgba(255,255,255,0.92);
    border: 1px solid #cbd5e1;
    border-radius: 4px;
    z-index: 5;
    box-shadow: 0 2px 6px rgba(0,0,0,0.06);
  }
  .graph-footer {
    position: absolute;
    bottom: 6px;
    width: 100%;
    text-align: center;
    font-size: 9.5px;
    color: var(--dim);
    pointer-events: none;
  }
  .brand-watermark {
    position: absolute;
    bottom: 6px;
    left: 12px;
    font-size: 10px;
    font-weight: bold;
    color: #334155;
  }
  canvas#clusterCanvas { width: 100%; height: 100%; display: block; cursor: grab; }
  canvas#clusterCanvas:active { cursor: grabbing; }

  /* PANEL 02: 5 ROLES GRID + TYPEWRITER SPEC */
  .roles-grid {
    display: grid;
    grid-template-columns: 1fr 1fr;
    gap: 6px;
    margin-bottom: 8px;
  }
  .role-tile {
    padding: 6px 8px;
    border-radius: 4px;
    border: 1px solid rgba(0,0,0,0.08);
    cursor: pointer;
    transition: all 0.2s;
    position: relative;
  }
  .role-tile:hover, .role-tile.selected {
    transform: translateY(-1px);
    box-shadow: 0 3px 8px rgba(0,0,0,0.09);
    border-color: #1e293b;
  }
  .rt-name { font-size: 10.5px; font-weight: bold; }
  .rt-meta { font-size: 9px; opacity: 0.78; margin-top: 1px; }

  .spec-box {
    background: #f8fafc;
    border: 1px solid var(--border);
    border-radius: 4px;
    padding: 8px 10px;
    font-size: 10px;
    line-height: 1.45;
    color: #1e293b;
    flex: 1;
    white-space: pre-wrap;
    overflow: hidden;
  }
  .cursor-blink {
    display: inline-block; width: 6px; height: 11px;
    background: var(--coral); vertical-align: middle;
    animation: blinkCursor 0.7s infinite;
  }
  @keyframes blinkCursor { 0%, 49% { opacity: 1; } 50%, 100% { opacity: 0; } }

  /* PANEL 03: EVIDENCE MATRIX */
  .p3-split { display: grid; grid-template-columns: 1.05fr 1fr; gap: 12px; height: 100%; }
  .p3-subhead {
    display: flex; justify-content: space-between; font-size: 9px; color: var(--dim);
    margin-bottom: 6px; padding-bottom: 3px; border-bottom: 1px solid #f1f5f9;
  }
  .sort-btn { color: var(--indigo); cursor: pointer; font-weight: bold; }
  .folder-row {
    display: flex; align-items: center; justify-content: space-between;
    font-size: 10px; margin-bottom: 5px; transition: all 0.3s;
  }
  .f-bar-wrap { width: 62px; height: 8px; background: #e2e8f0; border-radius: 2px; overflow: hidden; }
  .f-bar { height: 100%; border-radius: 2px; transition: width 0.5s ease; }

  .types-grid { display: grid; grid-template-columns: 1fr 1fr; gap: 6px; }
  .type-card {
    border: 1px solid var(--border); border-radius: 4px; padding: 5px 7px;
    display: flex; flex-direction: column; justify-content: space-between;
    transition: transform 0.2s;
  }
  .type-card:hover { transform: scale(1.02); }
  .tc-top { display: flex; justify-content: space-between; font-size: 9.5px; color: var(--dim); }
  .tc-num { font-size: 15px; font-weight: bold; margin-top: 2px; }
  .tc-line { height: 2.5px; width: 100%; background: #e2e8f0; margin-top: 3px; }
  .tc-fill { height: 100%; transition: width 0.5s ease; }

  /* PANEL 04: DARK DEBATE TERMINAL */
  .terminal-box {
    background: var(--navy);
    color: #cbd5e1;
    border-radius: 5px;
    padding: 10px 12px;
    height: 100%;
    font-size: 10.5px;
    line-height: 1.52;
    display: flex;
    flex-direction: column;
    justify-content: space-between;
    overflow: hidden;
  }
  .t-cmd { color: #38bdf8; font-weight: bold; }
  .t-dim { color: #64748b; }
  .t-warn { color: #fb923c; }
  .t-ok { color: #34d399; font-weight: bold; }
  .t-line { animation: slideIn 0.25s ease; }
  @keyframes slideIn { from { opacity: 0; transform: translateX(-6px); } to { opacity: 1; transform: translateX(0); } }

  /* PANEL 05: DONUT CONSENSUS RING */
  .donut-wrap { display: flex; align-items: center; justify-content: center; height: 100%; position: relative; }
  .donut-center { position: absolute; text-align: center; }
  .donut-big { font-size: 18px; font-weight: bold; color: #0f172a; }
  .donut-lbl { font-size: 9px; color: var(--dim); }

  /* PANEL 06: STRESS TEST METRICS */
  .stat-row {
    display: flex; justify-content: space-between; font-size: 10.5px;
    padding: 2px 0; border-bottom: 1px dashed #e2e8f0;
  }
  .stat-val { font-weight: bold; font-size: 12px; transition: color 0.3s; }

  /* PANEL 07: DECISION PROTOCOL + PROGRESS BAR */
  .check-list { display: flex; flex-direction: column; gap: 3px; }
  .check-item {
    display: flex; justify-content: space-between; align-items: center;
    font-size: 10px; padding: 2px 4px; border-radius: 3px; cursor: pointer;
    transition: background 0.2s;
  }
  .check-item.active { background: #fff7ed; font-weight: bold; color: #0f172a; }
  .chk-box {
    display: inline-block; width: 11px; height: 11px; border-radius: 2px;
    border: 1px solid #94a3b8; margin-right: 6px; text-align: center;
    line-height: 10px; font-size: 8px; color: #fff;
  }
  .chk-box.done { background: var(--teal); border-color: var(--teal); }
  .chk-box.curr { background: var(--coral); border-color: var(--coral); }

  .progress-track {
    width: 100%; height: 4px; background: #e2e8f0; border-radius: 2px;
    margin-top: auto; margin-bottom: 5px; overflow: hidden;
  }
  .progress-fill {
    height: 100%; background: var(--coral); width: 20%;
    transition: width 0.2s linear;
  }
  .prompt-bar {
    display: flex; justify-content: space-between; align-items: center;
    font-size: 9.5px; background: #f8fafc; border: 1px solid var(--border);
    padding: 4px 6px; border-radius: 3px;
  }
  .btn-group { display: flex; gap: 4px; }
  .btn-run {
    background: var(--coral); color: #fff; border: none;
    padding: 2px 7px; border-radius: 3px; font-size: 9px; font-weight: bold; cursor: pointer;
  }
  .btn-pause {
    background: #e2e8f0; color: #334155; border: none;
    padding: 2px 6px; border-radius: 3px; font-size: 9px; font-weight: bold; cursor: pointer;
  }
</style>
</head>
<body>

<!-- TOP ROW -->
<div class="row-top">
  <!-- 01: OMNIQUANT CONSENSUS TOPOLOGY -->
  <div class="card">
    <div class="card-header">
      <div class="header-left">
        <span class="badge-num" style="background:var(--coral)">01</span>
        <span class="card-title">OMNIQUANT-RESEARCH-LOOP</span>
        <span class="card-sub">· 5 roles around 1 question</span>
      </div>
      <div class="header-right">
        <span id="zoom-lbl">zoom 100%</span>
        <span class="status-ready" id="loop-status">✓ CONSENSUS</span>
      </div>
    </div>
    <div class="card-body" style="padding:0;">
      <div class="legend-box" id="legend-box"></div>
      <canvas id="clusterCanvas"></canvas>
      <div class="minimap-box"><canvas id="minimapCanvas" width="68" height="44"></canvas></div>
      <div class="brand-watermark">@omniquant.ai</div>
      <div class="graph-footer" id="graph-stats">zoom 100% · nodes 142 · links 318 · signals 61</div>
    </div>
  </div>

  <!-- 02: AGENT ROLES & SPEC -->
  <div class="card">
    <div class="card-header">
      <div class="header-left">
        <span class="badge-num" style="background:var(--indigo)">02</span>
        <span class="card-title">AGENT ROLES</span>
      </div>
      <div class="header-right"><span>5 active</span></div>
    </div>
    <div class="card-body" style="display:flex; flex-direction:column;">
      <div class="roles-grid" id="roles-grid"></div>
      <div class="spec-box" id="spec-viewer"></div>
    </div>
  </div>
</div>

<!-- MID ROW -->
<div class="row-mid">
  <!-- 03: EVIDENCE MATRIX -->
  <div class="card">
    <div class="card-header">
      <div class="header-left">
        <span class="badge-num" style="background:var(--teal)">03</span>
        <span class="card-title">EVIDENCE-MATRIX</span>
      </div>
      <div class="header-right">
        <span id="total-ev">418 signals</span>
        <span class="status-ready">✓ VERIFIED</span>
      </div>
    </div>
    <div class="card-body">
      <div class="p3-split">
        <div>
          <div class="p3-subhead">
            <span>roles/</span>
            <span class="sort-btn" onclick="toggleSort()" id="sort-lbl">sort: signals ▾</span>
          </div>
          <div id="evidence-bars"></div>
        </div>
        <div class="types-grid">
          <div class="type-card" style="background:#fff7ed;">
            <div class="tc-top"><span>onchain</span><span id="p-on">42%</span></div>
            <div class="tc-num" style="color:var(--coral)" id="n-on">176</div>
            <div class="tc-line"><div class="tc-fill" id="f-on" style="width:42%; background:var(--coral)"></div></div>
          </div>
          <div class="type-card" style="background:#eef2ff;">
            <div class="tc-top"><span>orderbook</span><span id="p-ob">28%</span></div>
            <div class="tc-num" style="color:var(--indigo)" id="n-ob">117</div>
            <div class="tc-line"><div class="tc-fill" id="f-ob" style="width:28%; background:var(--indigo)"></div></div>
          </div>
          <div class="type-card" style="background:#f0fdfa;">
            <div class="tc-top"><span>backtest</span><span id="p-bt">19%</span></div>
            <div class="tc-num" style="color:var(--teal)" id="n-bt">79</div>
            <div class="tc-line"><div class="tc-fill" id="f-bt" style="width:19%; background:var(--teal)"></div></div>
          </div>
          <div class="type-card" style="background:#fdf2f8;">
            <div class="tc-top"><span>risk-bound</span><span id="p-rb">11%</span></div>
            <div class="tc-num" style="color:var(--magenta)" id="n-rb">46</div>
            <div class="tc-line"><div class="tc-fill" id="f-rb" style="width:11%; background:var(--magenta)"></div></div>
          </div>
        </div>
      </div>
    </div>
  </div>

  <!-- 04: DISAGREEMENT RESOLUTION TERMINAL -->
  <div class="card">
    <div class="card-header">
      <div class="header-left">
        <span class="badge-num" style="background:var(--magenta)">04</span>
        <span class="card-title">PRE-EXECUTION-DEBATE</span>
      </div>
      <div class="header-right">
        <span id="conflict-count">0 unresolved</span>
        <span class="status-ready">✓ QUIET UI</span>
      </div>
    </div>
    <div class="card-body">
      <div class="terminal-box" id="debate-terminal"></div>
    </div>
  </div>
</div>

<!-- BOTTOM ROW -->
<div class="row-bot">
  <!-- 05: AGREEMENT RING -->
  <div class="card">
    <div class="card-header">
      <div class="header-left">
        <span class="badge-num" style="background:#6366f1">05</span>
        <span class="card-title">ROLE-AGREEMENT</span>
      </div>
      <div class="header-right"><span id="checks-lbl">1,283 checks</span></div>
    </div>
    <div class="card-body">
      <div class="donut-wrap">
        <canvas id="donutCanvas" width="120" height="120"></canvas>
        <div class="donut-center">
          <div class="donut-big" id="agree-pct">98.4%</div>
          <div class="donut-lbl">aligned</div>
        </div>
      </div>
    </div>
  </div>

  <!-- 06: STRESS TEST ACTIVITY -->
  <div class="card">
    <div class="card-header">
      <div class="header-left">
        <span class="badge-num" style="background:#0284c7">06</span>
        <span class="card-title">STRESS-TEST-METRICS</span>
      </div>
      <div class="header-right"><span>LIVE<span class="live-dot"></span></span></div>
    </div>
    <div class="card-body" style="display:flex; flex-direction:column; justify-content:space-between;">
      <div>
        <div class="stat-row"><span>hypotheses tested</span><span class="stat-val" style="color:var(--indigo)" id="st-hyp">118</span></div>
        <div class="stat-row"><span>assumptions refuted</span><span class="stat-val" style="color:var(--teal)" id="st-ref">34</span></div>
        <div class="stat-row"><span>blindspots caught</span><span class="stat-val" style="color:var(--magenta)" id="st-bli">12</span></div>
      </div>
      <canvas id="barChartCanvas" style="width:100%; height:50px;"></canvas>
    </div>
  </div>

  <!-- 07: DECISION PROTOCOL -->
  <div class="card">
    <div class="card-header">
      <div class="header-left">
        <span class="badge-num" style="background:var(--amber)">07</span>
        <span class="card-title">DECISION-PROTOCOL</span>
      </div>
      <div class="header-right"><span>5 roles</span></div>
    </div>
    <div class="card-body" style="display:flex; flex-direction:column;">
      <div class="check-list" id="check-list"></div>
      <div class="progress-track"><div class="progress-fill" id="loop-progress"></div></div>
      <div class="prompt-bar">
        <span id="prompt-text">$ omniquant "run team"</span>
        <div class="btn-group">
          <button class="btn-pause" id="btn-pause" onclick="togglePause()">❚❚</button>
          <button class="btn-run" onclick="triggerCycle()">RUN</button>
        </div>
      </div>
    </div>
  </div>
</div>

<script>
const ROLES = [
  {
    id: 0, name: "1. Plan", folder: "plan/", color: "#f96332", bg: "#ffedd5", count: 28, time: "0.4s",
    desc: "define the hypothesis",
    spec: "role: planner.agent\nobjective: \"Define falsifiable thesis\"\nbounds: max_drawdown <= 1.5%\nstatus: hypothesis locked",
    debate: "[PLAN] Hypothesis: Liquidity inflow precedes spot breakout on $SOL."
  },
  {
    id: 1, name: "2. Retrieve", folder: "retrieve/", color: "#0d9488", bg: "#ccfbf1", count: 42, time: "0.7s",
    desc: "gather the right evidence",
    spec: "role: retriever.agent\nsources: [orderbook_L3, wallet_clusters]\nnoise_filter: strict (SNR > 2.4)\nstatus: 42 clean signals gathered",
    debate: "[RETRIEVE] Gathered 14 smart-wallet inflows + 68% bid imbalance."
  },
  {
    id: 2, name: "3. Test", folder: "test/", color: "#4f46e5", bg: "#e0e7ff", count: 31, time: "1.1s",
    desc: "challenge the assumption",
    spec: "role: adversarial.tester\nmethod: Monte Carlo + regime stress\nnull_hypothesis: p-value = 0.012\nstatus: assumption survived stress",
    debate: "[TEST] Disagreement raised: Is bid wall spoofing? Stress-tested -> 91% fill."
  },
  {
    id: 3, name: "4. Review", folder: "review/", color: "#db2777", bg: "#fce7f3", count: 19, time: "1.4s",
    desc: "find what the test missed",
    spec: "role: blindspot.reviewer\ncheck: correlation & macro event risk\nfinding: FOMC window in 4h -> cap size\nstatus: blindspot mitigated",
    debate: "[REVIEW] Blindspot caught: Volatility event in 4h. Capping position bound."
  },
  {
    id: 4, name: "5. Execute", folder: "execute/", color: "#d97706", bg: "#fef3c7", count: 22, time: "1.6s",
    desc: "turn evidence into bounded decision",
    spec: "role: execution.router\naction: TWAP bounded entry (0.75x size)\nstop_condition: invalidation @ -1.2%\nstatus: consensus reached -> quiet UI",
    debate: "[EXECUTE] Disagreement resolved. Bounded decision dispatched cleanly."
  }
];

let activeRole = 0;
let cycleCount = 118;
let totalChecks = 1283;
let isPaused = false;
let sortDesc = true;
let zoomLevel = 1.0;
let panX = 0, panY = 0;
let isDragging = false, lastMouseX = 0, lastMouseY = 0;

// Typewriter state
let specTargetText = "";
let specCharIdx = 0;
setInterval(() => {
  if (specCharIdx < specTargetText.length) {
    specCharIdx += 3;
    const current = specTargetText.slice(0, specCharIdx);
    document.getElementById("spec-viewer").innerHTML = current + '<span class="cursor-blink"></span>';
  }
}, 18);

// 1. Populate Legend Box
const legendBox = document.getElementById("legend-box");
ROLES.forEach((r, idx) => {
  const row = document.createElement("div");
  row.className = "leg-row" + (idx === 0 ? " active" : "");
  row.id = `leg-${idx}`;
  row.onclick = () => selectRole(idx);
  row.innerHTML = `<span><span class="leg-dot" style="background:${r.color}"></span>${r.folder}</span><span id="lcnt-${idx}">${r.count}</span>`;
  legendBox.appendChild(row);
});
const legFoot = document.createElement("div");
legFoot.className = "leg-foot";
legFoot.innerText = "scroll to zoom · drag to pan";
legendBox.appendChild(legFoot);

// 2. Populate Roles Grid
const rolesGrid = document.getElementById("roles-grid");
ROLES.forEach((r, idx) => {
  const tile = document.createElement("div");
  tile.className = "role-tile" + (idx === 0 ? " selected" : "");
  tile.id = `tile-${idx}`;
  tile.style.background = r.bg;
  tile.onclick = () => selectRole(idx);
  tile.innerHTML = `<div class="rt-name" style="color:${r.color}">${r.name}</div><div class="rt-meta">${r.desc}</div>`;
  rolesGrid.appendChild(tile);
});
const coreTile = document.createElement("div");
coreTile.className = "role-tile";
coreTile.style.background = "#f1f5f9";
coreTile.onclick = () => triggerCycle();
coreTile.innerHTML = `<div class="rt-name" style="color:#0f172a">Consensus Core</div><div class="rt-meta">quiet interface</div>`;
rolesGrid.appendChild(coreTile);

// 3. Evidence Bars with Dynamic Sort
const SOURCES = [
  { name: "plan/thesis.yaml", val: 92, color: "#f96332" },
  { name: "retrieve/onchain/", val: 78, color: "#0d9488" },
  { name: "test/adversarial/", val: 65, color: "#4f46e5" },
  { name: "review/blindspots/", val: 54, color: "#db2777" },
  { name: "execute/bounds/", val: 86, color: "#d97706" }
];
function renderEvidenceBars() {
  const evBars = document.getElementById("evidence-bars");
  evBars.innerHTML = "";
  const sorted = [...SOURCES].sort((a, b) => sortDesc ? b.val - a.val : a.val - b.val);
  sorted.forEach(s => {
    const row = document.createElement("div");
    row.className = "folder-row";
    row.innerHTML = `<span>${s.name}</span><div class="f-bar-wrap"><div class="f-bar" style="width:${s.val}%; background:${s.color}"></div></div>`;
    evBars.appendChild(row);
  });
}
function toggleSort() {
  sortDesc = !sortDesc;
  document.getElementById("sort-lbl").innerText = sortDesc ? "sort: signals ▾" : "sort: signals ▴";
  renderEvidenceBars();
}
renderEvidenceBars();

// 4. Checklist
const checkList = document.getElementById("check-list");
ROLES.forEach((r, idx) => {
  const item = document.createElement("div");
  item.className = "check-item" + (idx === 0 ? " active" : "");
  item.id = `chk-${idx}`;
  item.onclick = () => selectRole(idx);
  item.innerHTML = `<span><span class="chk-box done" id="cbox-${idx}">✓</span>${r.name} — ${r.desc.split(" ")[0]}</span><span style="color:#64748b">${r.time}</span>`;
  checkList.appendChild(item);
});

// 5. Debate Terminal
const terminal = document.getElementById("debate-terminal");
function renderTerminal(upToIdx) {
  let html = `<div><span class="t-cmd">$ omniquant resolve --question "SOL-THESIS"</span><br><span class="t-dim">coordinating 5 specialized roles before execution...</span></div><div>`;
  for (let i = 0; i <= upToIdx; i++) {
    const cls = i === 2 ? "t-warn" : i === 4 ? "t-ok" : "";
    html += `<div class="t-line ${cls}">${ROLES[i].debate}</div>`;
  }
  html += `</div>`;
  terminal.innerHTML = html;

  const statusEl = document.getElementById("loop-status");
  const confEl = document.getElementById("conflict-count");
  if (upToIdx === 2 || upToIdx === 3) {
    statusEl.innerText = "⚡ DEBATING";
    statusEl.style.color = "#d97706";
    confEl.innerText = "1 conflict resolving";
  } else {
    statusEl.innerText = "✓ CONSENSUS";
    statusEl.style.color = "#0d9488";
    confEl.innerText = "0 unresolved";
  }
}

function selectRole(idx) {
  activeRole = idx;
  specTargetText = ROLES[idx].spec;
  specCharIdx = 0;
  renderTerminal(idx);

  document.getElementById("loop-progress").style.width = ((idx + 1) * 20) + "%";

  ROLES.forEach((_, i) => {
    document.getElementById(`leg-${i}`).classList.toggle("active", i === idx);
    document.getElementById(`tile-${i}`).classList.toggle("selected", i === idx);
    document.getElementById(`chk-${i}`).classList.toggle("active", i === idx);

    const box = document.getElementById(`cbox-${i}`);
    box.className = "chk-box";
    if (i < idx) { box.classList.add("done"); box.innerText = "✓"; }
    else if (i === idx) { box.classList.add("curr"); box.innerText = "●"; }
    else { box.innerText = ""; }
  });
}

function togglePause() {
  isPaused = !isPaused;
  document.getElementById("btn-pause").innerText = isPaused ? "▶" : "❚❚";
}

function triggerCycle() {
  cycleCount++;
  totalChecks += 5;
  document.getElementById("st-hyp").innerText = cycleCount;
  document.getElementById("st-ref").innerText = Math.floor(cycleCount * 0.29);
  document.getElementById("st-bli").innerText = Math.floor(cycleCount * 0.11);
  document.getElementById("checks-lbl").innerText = totalChecks.toLocaleString() + " checks";

  // Shift bar chart dynamically
  BAR_VALS.shift();
  BAR_VALS.push(18 + Math.floor(Math.random() * 28));
  drawBarChart();

  // Subtle jitter on evidence metrics
  const delta = Math.floor(Math.random() * 5) - 2;
  document.getElementById("n-on").innerText = 176 + delta;
  document.getElementById("n-ob").innerText = 117 - delta;

  selectRole(0);
}

// Auto-advance loop
setInterval(() => {
  if (isPaused) return;
  const next = (activeRole + 1) % ROLES.length;
  if (next === 0) {
    triggerCycle();
  } else {
    selectRole(next);
  }
}, 2300);

// ================= CANVAS 1: INTERACTIVE ORBITAL CLUSTER GRAPH =================
const cCanvas = document.getElementById("clusterCanvas");
const cCtx = cCanvas.getContext("2d");
const mCanvas = document.getElementById("minimapCanvas");
const mCtx = mCanvas.getContext("2d");

cCanvas.addEventListener("wheel", (e) => {
  e.preventDefault();
  zoomLevel = Math.min(1.6, Math.max(0.65, zoomLevel - e.deltaY * 0.0008));
  const pct = Math.round(zoomLevel * 100);
  document.getElementById("zoom-lbl").innerText = `zoom ${pct}%`;
  document.getElementById("graph-stats").innerText = `zoom ${pct}% · nodes 142 · links 318 · signals 61`;
});

cCanvas.addEventListener("mousedown", (e) => {
  isDragging = true;
  lastMouseX = e.clientX;
  lastMouseY = e.clientY;
});
window.addEventListener("mouseup", () => { isDragging = false; });
window.addEventListener("mousemove", (e) => {
  if (!isDragging) return;
  panX += e.clientX - lastMouseX;
  panY += e.clientY - lastMouseY;
  lastMouseX = e.clientX;
  lastMouseY = e.clientY;
});

function drawRoundedBox(ctx, x, y, w, h, r) {
  ctx.beginPath();
  ctx.moveTo(x + r, y);
  ctx.arcTo(x + w, y, x + w, y + h, r);
  ctx.arcTo(x + w, y + h, x, y + h, r);
  ctx.arcTo(x, y + h, x, y, r);
  ctx.arcTo(x, y, x + w, y, r);
  ctx.closePath();
}

function resizeCluster() {
  const dpr = window.devicePixelRatio || 1;
  const rect = cCanvas.parentElement.getBoundingClientRect();
  cCanvas.width = rect.width * dpr;
  cCanvas.height = rect.height * dpr;
  cCtx.setTransform(dpr, 0, 0, dpr, 0, 0);
}
window.addEventListener("resize", resizeCluster);
resizeCluster();

const BASE_CLUSTERS = [
  { rx: 0.72, ry: 0.24, orbitAngle: 0 },
  { rx: 0.80, ry: 0.56, orbitAngle: 1.2 },
  { rx: 0.62, ry: 0.78, orbitAngle: 2.5 },
  { rx: 0.38, ry: 0.72, orbitAngle: 3.8 },
  { rx: 0.34, ry: 0.34, orbitAngle: 5.0 }
];

const clusterDots = [];
BASE_CLUSTERS.forEach((cp, rIdx) => {
  for (let i = 0; i < 28; i++) {
    const angle = Math.random() * Math.PI * 2;
    const dist = 6 + Math.random() * 32;
    clusterDots.push({
      roleIdx: rIdx,
      dx: Math.cos(angle) * dist,
      dy: Math.sin(angle) * dist,
      size: 1.4 + Math.random() * 2.6,
      phase: Math.random() * Math.PI * 2,
      orbitSpeed: (Math.random() - 0.5) * 0.025
    });
  }
});

let frame = 0;
function drawClusterGraph() {
  if (!isPaused) frame++;
  const W = cCanvas.parentElement.clientWidth;
  const H = cCanvas.parentElement.clientHeight;
  cCtx.clearRect(0, 0, W, H);
  mCtx.clearRect(0, 0, 68, 44);

  cCtx.save();
  cCtx.translate(W * 0.54 + panX, H * 0.48 + panY);
  cCtx.scale(zoomLevel, zoomLevel);
  cCtx.translate(-W * 0.54, -H * 0.48);

  const hubX = W * 0.54;
  const hubY = H * 0.48;

  // Dynamic gentle orbital drift for the 5 role clusters
  const currentPos = BASE_CLUSTERS.map((cp, idx) => {
    const driftX = Math.cos(frame * 0.012 + cp.orbitAngle) * 10;
    const driftY = Math.sin(frame * 0.012 + cp.orbitAngle) * 8;
    return { x: W * cp.rx + driftX, y: H * cp.ry + driftY };
  });

  // Cross-role debate links (e.g. Test challenging Retrieve, Review checking Test)
  const crossPairs = [[0, 1], [1, 2], [2, 3], [3, 4], [2, 0]];
  crossPairs.forEach(([a, b]) => {
    const isDebating = (activeRole === a || activeRole === b);
    cCtx.beginPath();
    cCtx.moveTo(currentPos[a].x, currentPos[a].y);
    cCtx.lineTo(currentPos[b].x, currentPos[b].y);
    cCtx.strokeStyle = isDebating ? "rgba(79, 70, 229, 0.28)" : "rgba(203, 213, 225, 0.35)";
    cCtx.setLineDash([3, 3]);
    cCtx.lineWidth = isDebating ? 1.2 : 0.7;
    cCtx.stroke();
    cCtx.setLineDash([]);
  });

  // Primary Hub-to-Role Spokes + Bi-directional Signal Packets
  currentPos.forEach((pos, idx) => {
    const isAct = idx === activeRole;

    cCtx.beginPath();
    cCtx.moveTo(hubX, hubY);
    cCtx.lineTo(pos.x, pos.y);
    cCtx.strokeStyle = isAct ? ROLES[idx].color : "#cbd5e1";
    cCtx.lineWidth = isAct ? 2.2 : 1;
    cCtx.stroke();

    // Outbound signal
    const t1 = ((frame * 0.025) + idx * 0.2) % 1;
    cCtx.beginPath();
    cCtx.arc(hubX + (pos.x - hubX) * t1, hubY + (pos.y - hubY) * t1, isAct ? 3.8 : 2, 0, Math.PI * 2);
    cCtx.fillStyle = ROLES[idx].color;
    cCtx.fill();

    // Inbound feedback signal (when active)
    if (isAct) {
      const t2 = 1 - ((frame * 0.032) % 1);
      cCtx.beginPath();
      cCtx.arc(hubX + (pos.x - hubX) * t2, hubY + (pos.y - hubY) * t2, 2.8, 0, Math.PI * 2);
      cCtx.fillStyle = "#0f172a";
      cCtx.fill();
    }
  });

  // Sub-node particle clouds around each role
  clusterDots.forEach(d => {
    d.phase += d.orbitSpeed;
    const center = currentPos[d.roleIdx];
    const rx = d.dx * Math.cos(d.phase * 0.3) - d.dy * Math.sin(d.phase * 0.3);
    const ry = d.dx * Math.sin(d.phase * 0.3) + d.dy * Math.cos(d.phase * 0.3);
    const x = center.x + rx;
    const y = center.y + ry;

    cCtx.beginPath();
    cCtx.moveTo(center.x, center.y);
    cCtx.lineTo(x, y);
    cCtx.strokeStyle = "rgba(148, 163, 184, 0.22)";
    cCtx.lineWidth = 0.6;
    cCtx.stroke();

    cCtx.beginPath();
    cCtx.arc(x, y, d.size, 0, Math.PI * 2);
    cCtx.fillStyle = ROLES[d.roleIdx].color;
    cCtx.fill();
  });

  // Role Pill Badges
  currentPos.forEach((pos, idx) => {
    const isAct = idx === activeRole;
    const label = ROLES[idx].folder;

    cCtx.font = isAct ? "bold 10px Courier New" : "9.5px Courier New";
    const tw = cCtx.measureText(label).width + 12;
    cCtx.fillStyle = isAct ? ROLES[idx].color : "#ffffff";
    cCtx.strokeStyle = ROLES[idx].color;
    cCtx.lineWidth = 1.3;
    drawRoundedBox(cCtx, pos.x - tw / 2, pos.y - 9, tw, 18, 4);
    cCtx.fill();
    cCtx.stroke();

    cCtx.fillStyle = isAct ? "#ffffff" : "#0f172a";
    cCtx.textAlign = "center";
    cCtx.fillText(label, pos.x, pos.y + 3);
  });

  // Central Pulsing Hypothesis Core
  const pulseR = 13 + Math.sin(frame * 0.08) * 1.8;
  cCtx.beginPath();
  cCtx.arc(hubX, hubY, pulseR + 5, 0, Math.PI * 2);
  cCtx.fillStyle = "rgba(249, 99, 50, 0.14)";
  cCtx.fill();

  cCtx.beginPath();
  cCtx.arc(hubX, hubY, pulseR, 0, Math.PI * 2);
  cCtx.fillStyle = "#f96332";
  cCtx.fill();
  cCtx.strokeStyle = "#ffffff";
  cCtx.lineWidth = 2.5;
  cCtx.stroke();

  cCtx.fillStyle = "#ffffff";
  cCtx.font = "bold 11px Courier New";
  cCtx.textAlign = "center";
  cCtx.fillText("Q", hubX, hubY + 4);

  cCtx.fillStyle = "#ffffff";
  cCtx.strokeStyle = "#cbd5e1";
  cCtx.lineWidth = 1;
  drawRoundedBox(cCtx, hubX - 44, hubY + 18, 88, 16, 3);
  cCtx.fill();
  cCtx.stroke();
  cCtx.fillStyle = "#0f172a";
  cCtx.font = "bold 9px Courier New";
  cCtx.fillText("QUESTION CORE", hubX, hubY + 29);

  cCtx.restore();

  // Render live Minimap in bottom-right corner
  mCtx.fillStyle = "#f96332";
  mCtx.beginPath(); mCtx.arc(36, 22, 3, 0, Math.PI * 2); mCtx.fill();
  currentPos.forEach((pos, idx) => {
    const mx = (pos.x / W) * 68;
    const my = (pos.y / H) * 44;
    mCtx.strokeStyle = "#cbd5e1";
    mCtx.beginPath(); mCtx.moveTo(36, 22); mCtx.lineTo(mx, my); mCtx.stroke();
    mCtx.fillStyle = ROLES[idx].color;
    mCtx.beginPath(); mCtx.arc(mx, my, idx === activeRole ? 3 : 2, 0, Math.PI * 2); mCtx.fill();
  });

  requestAnimationFrame(drawClusterGraph);
}

// ================= CANVAS 2: ANIMATED DONUT CHART =================
const dCanvas = document.getElementById("donutCanvas");
const dCtx = dCanvas.getContext("2d");
let donutAngle = 0;
function drawDonut() {
  if (!isPaused) donutAngle += 0.01;
  const cx = 60, cy = 60, r = 46;
  dCtx.clearRect(0, 0, 120, 120);

  dCtx.beginPath();
  dCtx.arc(cx, cy, r, 0, Math.PI * 2);
  dCtx.strokeStyle = "#e2e8f0";
  dCtx.lineWidth = 11;
  dCtx.stroke();

  const start = -Math.PI / 2 + Math.sin(donutAngle) * 0.08;
  dCtx.beginPath();
  dCtx.arc(cx, cy, r, start, start + Math.PI * 1.62);
  dCtx.strokeStyle = "#0284c7";
  dCtx.lineWidth = 11;
  dCtx.stroke();

  dCtx.beginPath();
  dCtx.arc(cx, cy, r, start + Math.PI * 1.64, start + Math.PI * 1.95);
  dCtx.strokeStyle = "#f96332";
  dCtx.lineWidth = 11;
  dCtx.stroke();

  requestAnimationFrame(drawDonut);
}

// ================= CANVAS 3: BAR + LINE CHART =================
const bCanvas = document.getElementById("barChartCanvas");
const bCtx = bCanvas.getContext("2d");
const BAR_VALS = [18, 32, 26, 40, 22, 36, 44, 29, 34, 24, 19, 28];
function drawBarChart() {
  bCanvas.width = bCanvas.parentElement.clientWidth - 20;
  bCanvas.height = 50;
  const W = bCanvas.width, H = bCanvas.height;
  bCtx.clearRect(0, 0, W, H);

  const step = W / BAR_VALS.length;
  BAR_VALS.forEach((v, i) => {
    const bh = (v / 50) * (H - 12);
    bCtx.fillStyle = i === BAR_VALS.length - 1 ? "#ea580c" : "#fdba74";
    bCtx.fillRect(i * step + 3, H - bh, step - 6, bh);
  });

  bCtx.beginPath();
  bCtx.strokeStyle = "#4f46e5";
  bCtx.lineWidth = 1.5;
  BAR_VALS.forEach((v, i) => {
    const x = i * step + step / 2;
    const y = H - ((v + 6) / 55) * (H - 10);
    if (i === 0) bCtx.moveTo(x, y); else bCtx.lineTo(x, y);
  });
  bCtx.stroke();
}

selectRole(0);
drawClusterGraph();
drawDonut();
drawBarChart();
window.addEventListener("resize", drawBarChart);
</script>
</body>
</html>
"""

class Handler(http.server.SimpleHTTPRequestHandler):
    def do_GET(self):
        self.send_response(200)
        self.send_header("Content-type", "text/html; charset=utf-8")
        self.end_headers()
        self.wfile.write(HTML_CONTENT.encode("utf-8"))

    def log_message(self, format, *args):
        pass

def open_browser():
    time.sleep(0.8)
    webbrowser.open(f"http://localhost:{PORT}")
class ReusableTCPServer(socketserver.TCPServer):
    allow_reuse_address = True
if __name__ == "__main__":
    print(f"Iniciando OmniQuant AI Consensus Stack en http://localhost:{PORT} ...")
    threading.Thread(target=open_browser, daemon=True).start()
    with socketserver.TCPServer(("", PORT), Handler) as httpd:
        try:
            httpd.serve_forever()
        except KeyboardInterrupt:
            print("\nServidor detenido.")
