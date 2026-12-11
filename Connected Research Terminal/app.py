import http.server
import socketserver
import webbrowser
import threading
import time

PORT = 8050

HTML_CONTENT = """<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8">
<title>OmniQuant AI — Connected Research Terminal v2.4</title>
<style>
  :root {
    --bg: #050505;
    --panel: #0b0b0b;
    --panel-alt: #101010;
    --border: #222222;
    --orange: #ff6a00;
    --orange-bright: #ff9447;
    --orange-glow: rgba(255, 106, 0, 0.35);
    --text: #d8d8d8;
    --dim: #666666;
  }
  * { box-sizing: border-box; margin: 0; padding: 0; font-family: 'Courier New', monospace; }
  body {
    background: var(--bg);
    color: var(--text);
    height: 100vh;
    display: flex;
    flex-direction: column;
    overflow: hidden;
    user-select: none;
  }

  /* SCANLINE SUBTLE OVERLAY */
  body::after {
    content: "";
    position: fixed;
    inset: 0;
    background: repeating-linear-gradient(
      0deg,
      rgba(0, 0, 0, 0.12),
      rgba(0, 0, 0, 0.12) 1px,
      transparent 1px,
      transparent 3px
    );
    pointer-events: none;
    z-index: 999;
  }

  /* TOP BAR */
  header {
    height: 42px;
    border-bottom: 1px solid var(--border);
    display: flex;
    align-items: center;
    justify-content: space-between;
    padding: 0 16px;
    font-size: 12px;
    background: #090909;
    gap: 12px;
  }
  .brand-group { display: flex; align-items: center; gap: 12px; }
  .brand { color: var(--orange); font-weight: bold; letter-spacing: 1.5px; }
  .pulse-dot {
    width: 8px; height: 8px; border-radius: 50%;
    background: var(--orange);
    box-shadow: 0 0 8px var(--orange);
    animation: blink 1s infinite alternate;
  }
  @keyframes blink { from { opacity: 0.3; } to { opacity: 1; } }

  .controls { display: flex; align-items: center; gap: 8px; }
  select, button {
    background: #121212;
    color: var(--text);
    border: 1px solid #333;
    padding: 4px 10px;
    font-size: 11px;
    cursor: pointer;
    transition: all 0.2s;
  }
  select:hover, button:hover {
    border-color: var(--orange);
    color: var(--orange);
  }
  button.active-btn {
    background: var(--orange);
    color: #000;
    border-color: var(--orange);
    font-weight: bold;
  }
  .timer { color: var(--orange); font-weight: bold; min-width: 105px; text-align: right; }

  /* MAIN WORKSPACE */
  .workspace {
    flex: 1;
    display: grid;
    grid-template-columns: 265px 150px 1fr;
    height: calc(100vh - 187px);
  }

  /* LEFT COLUMN: MODULES */
  .left-col {
    border-right: 1px solid var(--border);
    padding: 8px;
    display: flex;
    flex-direction: column;
    justify-content: space-between;
    gap: 6px;
  }
  .module-item {
    border: 1px solid var(--border);
    background: var(--panel);
    padding: 7px 9px;
    transition: all 0.25s ease;
    cursor: pointer;
    position: relative;
  }
  .module-item:hover { border-color: #444; }
  .module-item.active {
    border-color: var(--orange);
    background: #120c07;
    box-shadow: 0 0 18px var(--orange-glow);
  }
  .module-header {
    display: flex;
    justify-content: space-between;
    font-size: 11px;
    margin-bottom: 5px;
    padding: 2px 5px;
  }
  .module-item.active .module-header {
    background: var(--orange);
    color: #000;
    font-weight: bold;
  }
  .module-sub {
    display: flex;
    justify-content: space-between;
    font-size: 9px;
    color: var(--dim);
    margin-bottom: 4px;
  }
  .bars {
    display: flex;
    align-items: flex-end;
    gap: 2px;
    height: 16px;
  }
  .bar {
    flex: 1;
    background: #2e2e2e;
    transition: height 0.2s ease, background 0.2s ease;
  }
  .module-item.active .bar { background: var(--orange); }

  /* CENTER NEURAL BUS CANVAS */
  .bus-col {
    position: relative;
    border-right: 1px solid var(--border);
    background: radial-gradient(circle at center, #180c04 0%, #050505 100%);
  }
  .bus-label {
    position: absolute;
    bottom: 8px;
    width: 100%;
    text-align: center;
    font-size: 9px;
    color: var(--dim);
    letter-spacing: 1px;
    pointer-events: none;
  }
  canvas { display: block; width: 100%; height: 100%; }

  /* RIGHT GRID: RESEARCH LOOP CARDS */
  .right-grid {
    padding: 8px;
    display: grid;
    grid-template-columns: 1fr 1fr;
    grid-template-rows: repeat(3, 1fr);
    gap: 8px;
  }
  .card {
    border: 1px solid var(--border);
    background: var(--panel);
    padding: 10px 12px;
    display: flex;
    flex-direction: column;
    justify-content: space-between;
    transition: all 0.3s ease;
    cursor: pointer;
    overflow: hidden;
  }
  .card:hover { border-color: #3a3a3a; }
  .card.active {
    border: 1.5px solid var(--orange);
    background: #0f0a06;
    box-shadow: inset 0 0 25px rgba(255, 106, 0, 0.1);
  }
  .card-top {
    display: flex;
    justify-content: space-between;
    font-size: 11px;
    border-bottom: 1px solid #1c1c1c;
    padding-bottom: 5px;
  }
  .card.active .card-top { color: var(--orange); font-weight: bold; }
  .card-content {
    display: grid;
    grid-template-columns: 1.15fr 0.85fr;
    gap: 8px;
    align-items: center;
    flex: 1;
    padding: 6px 0;
  }
  .card-body { font-size: 11px; line-height: 1.45; color: #aaa; }
  .card-footer {
    font-size: 10px;
    color: var(--dim);
    border-top: 1px dashed #1f1f1f;
    padding-top: 4px;
    display: flex;
    justify-content: space-between;
  }
  .card.active .card-footer { color: #ccc; }
  .highlight { color: var(--orange); font-weight: bold; }

  .pill-row { display: flex; gap: 4px; margin: 5px 0; }
  .pill { padding: 2px 6px; border: 1px solid #333; font-size: 10px; }
  .pill.on { background: var(--orange); color: #000; border-color: var(--orange); font-weight: bold; }

  /* MINI VISUALS INSIDE CARDS */
  .mini-box {
    height: 68px;
    border: 1px solid #1d1d1d;
    background: #070707;
    position: relative;
    overflow: hidden;
  }
  .wallet-grid {
    display: grid;
    grid-template-columns: repeat(6, 1fr);
    gap: 3px;
    padding: 6px;
    height: 100%;
  }
  .w-cell {
    background: #1a1a1a;
    border: 1px solid #262626;
    transition: all 0.3s;
  }
  .w-cell.hot {
    background: var(--orange);
    box-shadow: 0 0 6px var(--orange);
  }
  .w-cell.warm { background: #6b2d00; }

  .depth-bars {
    display: flex;
    flex-direction: column;
    justify-content: space-around;
    height: 100%;
    padding: 6px;
  }
  .d-row { display: flex; align-items: center; gap: 4px; font-size: 9px; }
  .d-fill { height: 7px; background: var(--orange); transition: width 0.4s ease; }
  .d-fill.ask { background: #444; }

  /* BOTTOM DOCK */
  footer {
    height: 145px;
    border-top: 1px solid var(--border);
    display: grid;
    grid-template-columns: 44% 32% 24%;
    background: #080808;
  }
  .dock-box {
    border-right: 1px solid var(--border);
    padding: 9px 14px;
    font-size: 11px;
    overflow: hidden;
  }
  .dock-title {
    color: var(--dim);
    margin-bottom: 6px;
    letter-spacing: 1px;
    font-size: 10px;
    display: flex;
    justify-content: space-between;
  }
  .log-line { margin-bottom: 4px; white-space: nowrap; animation: fadeIn 0.3s ease; }
  @keyframes fadeIn { from { opacity: 0; transform: translateY(-3px); } to { opacity: 1; transform: translateY(0); } }
  .log-time { color: var(--dim); }
  .log-tag { color: var(--orange); font-weight: bold; margin: 0 6px; }

  .matrix-row {
    display: flex;
    justify-content: space-between;
    align-items: center;
    margin-bottom: 5px;
    font-size: 10px;
  }
  .squares { display: flex; gap: 3px; }
  .sq { width: 8px; height: 8px; background: #1e1e1e; transition: background 0.2s; }
  .sq.done { background: #bdbdbd; }
  .sq.active { background: var(--orange); box-shadow: 0 0 6px var(--orange); }

  .big-score {
    font-size: 36px;
    font-weight: bold;
    color: #fff;
    margin: 2px 0;
  }
  .big-score span { color: var(--orange); }
</style>
</head>
<body>

<header>
  <div class="brand-group">
    <div class="pulse-dot"></div>
    <div class="brand">OMNIQUANT AI // TERMINAL</div>
    <span style="color:#444">|</span>
    <select id="asset-select" onchange="changeAsset()">
      <option value="SOL">$SOL / AI-INDEX</option>
      <option value="TAO">$TAO / SUBNET-01</option>
      <option value="BTC">$BTC / MACRO-FLOW</option>
      <option value="ETH">$ETH / L2-ROTATION</option>
    </select>
  </div>

  <div class="controls">
    <button onclick="triggerBurst()" class="active-btn">⚡ TRIGGER SIGNAL</button>
    <button id="btn-speed" onclick="toggleSpeed()">SPEED: 1x</button>
    <button id="btn-pause" onclick="togglePause()">PAUSE</button>
    <button id="btn-audio" onclick="toggleAudio()">AUDIO: OFF</button>
    <div class="timer" id="clock">LOOP 00.00s</div>
  </div>
</header>

<div class="workspace">
  <!-- LEFT: SIGNAL NODES -->
  <div class="left-col" id="left-col"></div>

  <!-- CENTER: ANIMATED FIBER NETWORK -->
  <div class="bus-col">
    <canvas id="networkCanvas"></canvas>
    <div class="bus-label">SYNAPTIC BUS</div>
  </div>

  <!-- RIGHT: CONNECTED RESEARCH PANELS -->
  <div class="right-grid">
    <!-- CARD 0: DISCOVERY -->
    <div class="card" id="card-0" onclick="setStep(0)">
      <div class="card-top"><span>01 // discovery.scanner</span><span>NODE 01</span></div>
      <div class="card-content">
        <div class="card-body">
          <div>pair: <span class="highlight" id="c0-pair">$SOL / AI-INDEX</span></div>
          <div class="pill-row" id="c0-pills">
            <div class="pill on">scan</div>
            <div class="pill on">filter</div>
            <div class="pill">cluster</div>
            <div class="pill">alert</div>
          </div>
          <div>velocity: <span class="highlight" id="c0-vel">+412%</span> (15m)</div>
        </div>
        <div class="mini-box"><canvas id="miniRadar"></canvas></div>
      </div>
      <div class="card-footer"><span>next: confirm price regime</span><span>-> N02</span></div>
    </div>

    <!-- CARD 1: TREND -->
    <div class="card" id="card-1" onclick="setStep(1)">
      <div class="card-top"><span>02 // trend.momentum</span><span>NODE 02</span></div>
      <div class="card-content">
        <div class="card-body">
          <div>regime: <span class="highlight">BREAKOUT</span></div>
          <div>alignment: <span class="highlight">4 / 4 TF</span></div>
          <div>vol surge: <span class="highlight" id="c1-vol">3.8x avg</span></div>
        </div>
        <div class="mini-box"><canvas id="miniTrend"></canvas></div>
      </div>
      <div class="card-footer"><span>next: check orderbook depth</span><span>-> N03</span></div>
    </div>

    <!-- CARD 2: LIQUIDITY -->
    <div class="card" id="card-2" onclick="setStep(2)">
      <div class="card-top"><span>03 // liquidity.depth</span><span>NODE 03</span></div>
      <div class="card-content">
        <div class="card-body">
          <div>imbalance: <span class="highlight" id="c2-imb">68.4% BID</span></div>
          <div>slippage: <span class="highlight">0.14%</span> ($250k)</div>
          <div>absorption: <span class="highlight">+$4.2M</span></div>
        </div>
        <div class="mini-box">
          <div class="depth-bars" id="depth-bars">
            <div class="d-row"><span>BID</span><div class="d-fill" style="width:78%"></div></div>
            <div class="d-row"><span>BID</span><div class="d-fill" style="width:62%"></div></div>
            <div class="d-row"><span>ASK</span><div class="d-fill ask" style="width:34%"></div></div>
            <div class="d-row"><span>ASK</span><div class="d-fill ask" style="width:25%"></div></div>
          </div>
        </div>
      </div>
      <div class="card-footer"><span>next: trace smart wallets</span><span>-> N04</span></div>
    </div>

    <!-- CARD 3: WALLET FLOW -->
    <div class="card" id="card-3" onclick="setStep(3)">
      <div class="card-top"><span>04 // wallet.flow</span><span>NODE 04</span></div>
      <div class="card-content">
        <div class="card-body">
          <div>clusters: <span class="highlight" id="c3-clus">14 wallets</span></div>
          <div>inflow: <span class="highlight">+18,450 u</span></div>
          <div>conviction: <span class="highlight">HIGH (0.91)</span></div>
        </div>
        <div class="mini-box">
          <div class="wallet-grid" id="wallet-grid"></div>
        </div>
      </div>
      <div class="card-footer"><span>next: verify narrative pulse</span><span>-> N05</span></div>
    </div>

    <!-- CARD 4: SOCIAL PULSE -->
    <div class="card" id="card-4" onclick="setStep(4)">
      <div class="card-top"><span>05 // social.pulse</span><span>NODE 05</span></div>
      <div class="card-content">
        <div class="card-body">
          <div>nodes: <span class="highlight">2,411</span> · edges: <span class="highlight">11.4k</span></div>
          <div>organic: <span class="highlight">91.4%</span></div>
          <div>catalyst hops: <span class="highlight">4</span></div>
        </div>
        <div class="mini-box"><canvas id="miniGraph"></canvas></div>
      </div>
      <div class="card-footer"><span>next: route execution</span><span>-> N06</span></div>
    </div>

    <!-- CARD 5: EXECUTION -->
    <div class="card" id="card-5" onclick="setStep(5)">
      <div class="card-top"><span>06 // execution.router</span><span>NODE 06</span></div>
      <div class="card-content">
        <div class="card-body">
          <div>strategy: <span class="highlight">TWAP // SPLIT</span></div>
          <div>checks: <span class="highlight">6 / 6 PASSED</span></div>
          <div>status: <span class="highlight" id="c5-stat">ARMED</span></div>
        </div>
        <div class="mini-box"><canvas id="miniExec"></canvas></div>
      </div>
      <div class="card-footer"><span>loop complete · trail verified</span><span>LOOP OK</span></div>
    </div>
  </div>
</div>

<footer>
  <div class="dock-box">
    <div class="dock-title"><span>LIVE RESEARCH TRAIL LOG</span><span id="log-rate">STREAMING</span></div>
    <div id="log-container"></div>
  </div>

  <div class="dock-box">
    <div class="dock-title"><span>COHERENCE MATRIX</span><span>6 / 6 NODES</span></div>
    <div id="matrix-container"></div>
  </div>

  <div class="dock-box" style="border-right:none;">
    <div class="dock-title"><span>RESEARCH LOOP</span><span>ACTIVE</span></div>
    <div class="big-score"><span id="active-count">1</span> / 6</div>
    <div style="color:var(--dim); line-height:1.35; font-size:10px;">
      one coherent map.<br>
      <span style="color:var(--orange);">signal -> question -> execution</span>
    </div>
  </div>
</footer>

<script>
const ASSETS = {
  SOL: { pair: "$SOL / AI-INDEX", vel: "+412%", vol: "3.8x avg", imb: "68.4% BID", clus: "14 wallets" },
  TAO: { pair: "$TAO / SUBNET-01", vel: "+589%", vol: "4.6x avg", imb: "74.1% BID", clus: "21 wallets" },
  BTC: { pair: "$BTC / MACRO-FLOW", vel: "+194%", vol: "2.4x avg", imb: "61.0% BID", clus: "9 whales" },
  ETH: { pair: "$ETH / L2-ROTATION", vel: "+278%", vol: "3.1x avg", imb: "65.8% BID", clus: "17 wallets" }
};

const MODULES = [
  { id: "N01", name: "discovery", repo: "omni.scanner", metric: "412.8k", log: "attention anomaly spike detected" },
  { id: "N02", name: "trend", repo: "omni.momentum", metric: "268.4k", log: "multi-timeframe breakout aligned" },
  { id: "N03", name: "liquidity", repo: "omni.orderbook", metric: "157.9k", log: "bid wall absorbing sell pressure" },
  { id: "N04", name: "wallet flow", repo: "omni.onchain", metric: "114.2k", log: "smart money cluster accumulating" },
  { id: "N05", name: "social pulse", repo: "omni.graph", metric: "81.7k", log: "narrative graph mapped (2,411 nodes)" },
  { id: "N06", name: "execution", repo: "omni.router", metric: "38.2k", log: "TWAP route verified · 0.14% impact" }
];

let activeStep = 0;
let startTime = Date.now();
let isPaused = false;
let speedMult = 1;
let audioEnabled = false;
let burstEnergy = 0;
let audioCtx = null;

function playTone(freq = 440, duration = 0.05) {
  if (!audioEnabled) return;
  if (!audioCtx) audioCtx = new (window.AudioContext || window.webkitAudioContext)();
  const osc = audioCtx.createOscillator();
  const gain = audioCtx.createGain();
  osc.type = "sine";
  osc.frequency.setValueAtTime(freq, audioCtx.currentTime);
  gain.gain.setValueAtTime(0.03, audioCtx.currentTime);
  gain.gain.exponentialRampToValueAtTime(0.0001, audioCtx.currentTime + duration);
  osc.connect(gain);
  gain.connect(audioCtx.destination);
  osc.start();
  osc.stop(audioCtx.currentTime + duration);
}

function toggleAudio() {
  audioEnabled = !audioEnabled;
  const btn = document.getElementById("btn-audio");
  btn.innerText = audioEnabled ? "AUDIO: ON" : "AUDIO: OFF";
  btn.classList.toggle("active-btn", audioEnabled);
  if (audioEnabled) playTone(660, 0.08);
}

function togglePause() {
  isPaused = !isPaused;
  const btn = document.getElementById("btn-pause");
  btn.innerText = isPaused ? "RESUME" : "PAUSE";
  btn.classList.toggle("active-btn", isPaused);
}

function toggleSpeed() {
  speedMult = speedMult === 1 ? 2.5 : 1;
  document.getElementById("btn-speed").innerText = speedMult === 1 ? "SPEED: 1x" : "SPEED: 2.5x";
}

function triggerBurst() {
  burstEnergy = 1.0;
  playTone(880, 0.12);
  addCustomLog("SYS", "burst", "manual signal pulse injected into research loop");
  setStep(0);
}

function changeAsset() {
  const val = document.getElementById("asset-select").value;
  const data = ASSETS[val];
  document.getElementById("c0-pair").innerText = data.pair;
  document.getElementById("c0-vel").innerText = data.vel;
  document.getElementById("c1-vol").innerText = data.vol;
  document.getElementById("c2-imb").innerText = data.imb;
  document.getElementById("c3-clus").innerText = data.clus;
  triggerBurst();
  addCustomLog("SYS", "switch", `context switched to ${data.pair}`);
}

// Build Left Modules
const leftCol = document.getElementById("left-col");
MODULES.forEach((m, idx) => {
  const div = document.createElement("div");
  div.className = "module-item" + (idx === 0 ? " active" : "");
  div.id = `mod-${idx}`;
  div.onclick = () => setStep(idx);

  let barsHTML = "";
  for (let i = 0; i < 24; i++) {
    const h = Math.floor(Math.random() * 13) + 3;
    barsHTML += `<div class="bar" style="height:${h}px"></div>`;
  }

  div.innerHTML = `
    <div class="module-header"><span>${m.id} ${m.name}</span><span>${m.metric}</span></div>
    <div class="module-sub"><span>${m.repo}</span><span id="mod-pct-${idx}">0%</span></div>
    <div class="bars">${barsHTML}</div>
  `;
  leftCol.appendChild(div);
});

// Build Wallet Grid
const walletGrid = document.getElementById("wallet-grid");
for (let i = 0; i < 18; i++) {
  const cell = document.createElement("div");
  cell.className = "w-cell" + (Math.random() > 0.75 ? " hot" : Math.random() > 0.5 ? " warm" : "");
  walletGrid.appendChild(cell);
}

// Build Matrix
const matrixContainer = document.getElementById("matrix-container");
MODULES.forEach((m, idx) => {
  const row = document.createElement("div");
  row.className = "matrix-row";
  let sqs = "";
  for (let s = 0; s < 10; s++) sqs += `<div class="sq" id="sq-${idx}-${s}"></div>`;
  row.innerHTML = `<span style="width:92px">${m.name}</span><div class="squares">${sqs}</div><span id="st-${idx}" style="color:#666;width:32px;text-align:right">wait</span>`;
  matrixContainer.appendChild(row);
});

const logContainer = document.getElementById("log-container");
function addCustomLog(tag, name, msg) {
  const elapsed = ((Date.now() - startTime) / 1000).toFixed(1).padStart(4, "0");
  const line = document.createElement("div");
  line.className = "log-line";
  line.innerHTML = `<span class="log-time">${elapsed}s</span><span class="log-tag">${tag}</span><span>${name} -> ${msg}</span>`;
  logContainer.prepend(line);
  if (logContainer.children.length > 5) logContainer.removeChild(logContainer.lastChild);
}

function setStep(stepIdx) {
  activeStep = stepIdx;
  document.getElementById("active-count").innerText = stepIdx + 1;
  playTone(320 + stepIdx * 75, 0.05);

  // Animate Discovery Pills
  const pills = document.querySelectorAll("#c0-pills .pill");
  pills.forEach((p, i) => p.classList.toggle("on", i <= (stepIdx % 4)));

  MODULES.forEach((_, i) => {
    document.getElementById(`mod-${i}`).classList.toggle("active", i === stepIdx);
    document.getElementById(`card-${i}`).classList.toggle("active", i === stepIdx);
    document.getElementById(`mod-pct-${i}`).innerText = i < stepIdx ? "100%" : i === stepIdx ? "ACTIVE" : "IDLE";

    const statusEl = document.getElementById(`st-${i}`);
    if (i < stepIdx) { statusEl.innerText = "done"; statusEl.style.color = "#aaa"; }
    else if (i === stepIdx) { statusEl.innerText = "loop"; statusEl.style.color = "#ff6a00"; }
    else { statusEl.innerText = "wait"; statusEl.style.color = "#555"; }

    for (let s = 0; s < 10; s++) {
      const sq = document.getElementById(`sq-${i}-${s}`);
      sq.className = "sq";
      if (i < stepIdx) sq.classList.add("done");
      if (i === stepIdx) sq.classList.add("active");
    }
  });

  const m = MODULES[stepIdx];
  addCustomLog(m.id, m.name, m.log);
}

// Live micro-updates (bars, depth, wallets)
setInterval(() => {
  if (isPaused) return;
  document.querySelectorAll(".bar").forEach(b => {
    b.style.height = (Math.floor(Math.random() * 14) + 2) + "px";
  });
  document.querySelectorAll(".d-fill").forEach(d => {
    const base = d.classList.contains("ask") ? 20 : 55;
    d.style.width = (base + Math.floor(Math.random() * 35)) + "%";
  });
  document.querySelectorAll(".w-cell").forEach(c => {
    if (Math.random() > 0.85) {
      c.className = "w-cell" + (Math.random() > 0.5 ? " hot" : " warm");
    }
  });
}, 320);

// Step progression timer
let stepAccumulator = 0;
setInterval(() => {
  if (isPaused) return;
  stepAccumulator += 100 * speedMult;
  if (stepAccumulator >= 2200) {
    stepAccumulator = 0;
    setStep((activeStep + 1) % MODULES.length);
  }
  const sec = ((Date.now() - startTime) / 1000).toFixed(2);
  document.getElementById("clock").innerText = `LOOP ${sec}s`;
}, 100);

// ================= CANVAS VISUALIZATIONS =================
function setupCanvas(id) {
  const c = document.getElementById(id);
  const ctx = c.getContext("2d");
  const resize = () => {
    c.width = c.parentElement.clientWidth;
    c.height = c.parentElement.clientHeight;
  };
  window.addEventListener("resize", resize);
  resize();
  return { c, ctx };
}

const bus = setupCanvas("networkCanvas");
const radar = setupCanvas("miniRadar");
const trend = setupCanvas("miniTrend");
const graph = setupCanvas("miniGraph");
const exec = setupCanvas("miniExec");

// Bus particles
const particles = Array.from({ length: 65 }, () => ({
  t: Math.random(),
  speed: 0.005 + Math.random() * 0.01,
  offset: (Math.random() - 0.5) * 85,
  fromIdx: Math.floor(Math.random() * 6),
  toIdx: Math.floor(Math.random() * 6)
}));

// Graph nodes
const gNodes = Array.from({ length: 12 }, () => ({
  x: Math.random(), y: Math.random(),
  vx: (Math.random() - 0.5) * 0.008,
  vy: (Math.random() - 0.5) * 0.008
}));

// Trend history
let trendPts = Array.from({ length: 24 }, (_, i) => 0.3 + i * 0.02 + Math.random() * 0.15);
let frame = 0;

function renderAll() {
  frame++;
  if (burstEnergy > 0) burstEnergy = Math.max(0, burstEnergy - 0.02);

  // 1. CENTER NEURAL FIBER BUS
  const { c: bc, ctx: bctx } = bus;
  bctx.fillStyle = "rgba(5, 5, 5, 0.24)";
  bctx.fillRect(0, 0, bc.width, bc.height);
  const stepH = bc.height / 6;

  for (let i = 0; i < 6; i++) {
    const y1 = stepH * i + stepH / 2;
    const isCur = i === activeStep;
    for (let j = 0; j < 6; j++) {
      const y2 = stepH * j + stepH / 2;
      bctx.beginPath();
      bctx.moveTo(0, y1);
      bctx.bezierCurveTo(bc.width * 0.45, y1, bc.width * 0.55, y2, bc.width, y2);
      const isActiveLine = isCur && (j === activeStep || j === (activeStep + 1) % 6);
      bctx.strokeStyle = isActiveLine
        ? `rgba(255, 106, 0, ${0.7 + burstEnergy * 0.3})`
        : "rgba(255, 255, 255, 0.045)";
      bctx.lineWidth = isActiveLine ? 2 + burstEnergy * 2 : 1;
      bctx.stroke();
    }
    bctx.fillStyle = isCur ? "#ff6a00" : "#2a2a2a";
    bctx.fillRect(4, y1 - 4, 7, 7);
    bctx.fillRect(bc.width - 11, y1 - 4, 7, 7);
  }

  particles.forEach(p => {
    if (!isPaused) p.t += p.speed * speedMult * (1 + burstEnergy * 2);
    if (p.t > 1) {
      p.t = 0;
      p.fromIdx = activeStep;
      p.toIdx = (activeStep + 1) % 6;
    }
    const y1 = stepH * p.fromIdx + stepH / 2;
    const y2 = stepH * p.toIdx + stepH / 2;
    const t = p.t;
    const x = t * bc.width;
    const cy1 = y1 + p.offset * Math.sin(t * Math.PI);
    const cy2 = y2 - p.offset * Math.sin(t * Math.PI);
    const y = Math.pow(1 - t, 3) * y1 + 3 * Math.pow(1 - t, 2) * t * cy1 +
              3 * (1 - t) * Math.pow(t, 2) * cy2 + Math.pow(t, 3) * y2;

    bctx.beginPath();
    bctx.arc(x, y, 2 + burstEnergy * 1.5, 0, Math.PI * 2);
    bctx.fillStyle = burstEnergy > 0.2 ? "#ffffff" : "#ff8533";
    bctx.shadowBlur = 10;
    bctx.shadowColor = "#ff6a00";
    bctx.fill();
    bctx.shadowBlur = 0;
  });

  // 2. MINI RADAR (Discovery)
  const { c: rc, ctx: rctx } = radar;
  rctx.clearRect(0, 0, rc.width, rc.height);
  const cx = rc.width / 2, cy = rc.height / 2, rad = Math.min(cx, cy) - 6;
  rctx.strokeStyle = "#222";
  rctx.beginPath(); rctx.arc(cx, cy, rad, 0, Math.PI * 2); rctx.stroke();
  rctx.beginPath(); rctx.arc(cx, cy, rad * 0.5, 0, Math.PI * 2); rctx.stroke();
  const angle = (frame * 0.04) % (Math.PI * 2);
  rctx.strokeStyle = "#ff6a00";
  rctx.beginPath(); rctx.moveTo(cx, cy); rctx.lineTo(cx + Math.cos(angle) * rad, cy + Math.sin(angle) * rad); rctx.stroke();
  rctx.fillStyle = "#ff6a00";
  rctx.fillRect(cx + 10, cy - 8, 4, 4);
  rctx.fillRect(cx - 14, cy + 5, 3, 3);

  // 3. MINI TREND LINE (Trend)
  const { c: tc, ctx: tctx } = trend;
  tctx.clearRect(0, 0, tc.width, tc.height);
  if (frame % 15 === 0 && !isPaused) {
    trendPts.shift();
    trendPts.push(Math.min(0.92, Math.max(0.2, trendPts[trendPts.length - 1] + (Math.random() - 0.45) * 0.14)));
  }
  tctx.strokeStyle = "#ff6a00";
  tctx.lineWidth = 1.5;
  tctx.beginPath();
  trendPts.forEach((v, idx) => {
    const px = (idx / (trendPts.length - 1)) * tc.width;
    const py = tc.height - v * tc.height;
    if (idx === 0) tctx.moveTo(px, py); else tctx.lineTo(px, py);
  });
  tctx.stroke();

  // 4. MINI SOCIAL GRAPH (Social Pulse)
  const { c: gc, ctx: gctx } = graph;
  gctx.clearRect(0, 0, gc.width, gc.height);
  gNodes.forEach(n => {
    if (!isPaused) {
      n.x += n.vx; n.y += n.vy;
      if (n.x < 0.1 || n.x > 0.9) n.vx *= -1;
      if (n.y < 0.1 || n.y > 0.9) n.vy *= -1;
    }
  });
  gctx.strokeStyle = "rgba(255,106,0,0.25)";
  for (let i = 0; i < gNodes.length; i++) {
    for (let j = i + 1; j < gNodes.length; j++) {
      const dx = (gNodes[i].x - gNodes[j].x) * gc.width;
      const dy = (gNodes[i].y - gNodes[j].y) * gc.height;
      if (Math.hypot(dx, dy) < 38) {
        gctx.beginPath();
        gctx.moveTo(gNodes[i].x * gc.width, gNodes[i].y * gc.height);
        gctx.lineTo(gNodes[j].x * gc.width, gNodes[j].y * gc.height);
        gctx.stroke();
      }
    }
  }
  gNodes.forEach((n, idx) => {
    gctx.fillStyle = idx % 3 === 0 ? "#ff6a00" : "#aaa";
    gctx.beginPath();
    gctx.arc(n.x * gc.width, n.y * gc.height, idx % 3 === 0 ? 3 : 2, 0, Math.PI * 2);
    gctx.fill();
  });

  // 5. MINI EXECUTION CHECKPOINTS (Execution)
  const { c: ec, ctx: ectx } = exec;
  ectx.clearRect(0, 0, ec.width, ec.height);
  const midY = ec.height / 2;
  ectx.strokeStyle = "#333";
  ectx.beginPath(); ectx.moveTo(10, midY); ectx.lineTo(ec.width - 10, midY); ectx.stroke();
  const activeFlags = activeStep + 1;
  for (let f = 0; f < 6; f++) {
    const fx = 14 + (f / 5) * (ec.width - 28);
    ectx.fillStyle = f < activeFlags ? "#ff6a00" : "#333";
    ectx.beginPath();
    ectx.moveTo(fx, midY);
    ectx.lineTo(fx, midY - 14);
    ectx.lineTo(fx + 9, midY - 9);
    ectx.lineTo(fx, midY - 4);
    ectx.fill();
  }

  requestAnimationFrame(renderAll);
}

setStep(0);
renderAll();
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

if __name__ == "__main__":
    print(f"Iniciando OmniQuant AI Terminal v2.4 en http://localhost:{PORT} ...")
    threading.Thread(target=open_browser, daemon=True).start()
    with socketserver.TCPServer(("", PORT), Handler) as httpd:
        try:
            httpd.serve_forever()
        except KeyboardInterrupt:
            print("\nTerminal cerrada.")
