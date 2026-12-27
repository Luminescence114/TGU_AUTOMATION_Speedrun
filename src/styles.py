# -*- coding: utf-8 -*-
"""Eye-care 7-theme CSS design system."""

CSS_CONTENT = r"""
:root {
  --font-scale: 1;
  --font-sans: -apple-system, BlinkMacSystemFont, "PingFang SC", "Hiragino Sans GB", "Microsoft YaHei", "Segoe UI", Roboto, sans-serif;
  --font-mono: ui-monospace, SFMono-Regular, Menlo, Monaco, Consolas, monospace;

  /* 1. 绯红纸墨 (Default Light) */
  --bg: #faf7f5;
  --bg-subtle: #f3ede9;
  --surface: rgba(255, 255, 255, 0.87);
  --surface-solid: #ffffff;
  --surface-2: #f8f4f1;
  --border: #e7ddd6;
  --border-strong: #d5c5ba;
  --text: #27211e;
  --text-2: #5c504a;
  --text-3: #8a7b72;
  --accent: #b83b4a;
  --accent-soft: #fae9eb;
  --accent-text: #962836;
  --diff-accent: #5b5fc7;
  --diff-soft: #eef0ff;
  --kw-bg: #fff2cc;
  --kw-text: #7c4d00;
  --kw-border: #edd082;
  --ok: #2f7d57;
  --ok-soft: #e6f5ed;
  --warn: #b45309;
  --warn-soft: #fef6e4;
  --err: #c4323b;
  --err-soft: #fde8e9;
  --shadow: 0 2px 10px rgba(39, 33, 30, 0.05);
  --shadow-lg: 0 10px 28px rgba(39, 33, 30, 0.12);
  --svg-bg: #ffffff;
  --amb-1: rgba(236, 136, 154, 0.56);
  --amb-2: rgba(248, 188, 134, 0.52);
  --amb-3: rgba(188, 162, 238, 0.48);
  --blind-mask: #e9e1dc;
  --search-dim-fg: rgba(92, 80, 74, 0.52);
}

/* 2. Flexoki 暖宣纸 (GitHub kepano/flexoki Light) */
[data-theme="flexoki-light"] {
  --bg: #fffcf0; --bg-subtle: #f2f0e5; --surface: rgba(255, 254, 248, 0.87); --surface-solid: #fffef8; --surface-2: #f6f4ea;
  --border: #e6e4d9; --border-strong: #cecdc3; --text: #100f0f; --text-2: #575653; --text-3: #878580;
  --accent: #205ea6; --accent-soft: #e6eff9; --accent-text: #17467d;
  --diff-accent: #24837b; --diff-soft: #e4f4f2;
  --kw-bg: #faecc6; --kw-text: #7c5600; --kw-border: #d0a215;
  --ok: #66800b; --ok-soft: #eff3df; --warn-soft: #fbf1d8; --svg-bg: #fffef9;
  --amb-1: rgba(116, 182, 236, 0.54); --amb-2: rgba(244, 202, 118, 0.54); --amb-3: rgba(122, 212, 196, 0.50);
}

/* 3. Vitesse 极简青雾 (GitHub antfu/vscode-theme-vitesse Light) */
[data-theme="vitesse-light"] {
  --bg: #f8faf9; --bg-subtle: #eef3f1; --surface: rgba(255, 255, 255, 0.87); --surface-solid: #ffffff; --surface-2: #f3f7f5;
  --border: #dde6e2; --border-strong: #c5d4ce; --text: #27322e; --text-2: #53645e; --text-3: #7d8f88;
  --accent: #1c6b48; --accent-soft: #e3f3eb; --accent-text: #145236;
  --diff-accent: #2e808f; --diff-soft: #e3f2f5;
  --kw-bg: #f9efd0; --kw-text: #795508; --kw-border: #d9b65c;
  --ok: #1e754f; --ok-soft: #e3f4ec; --warn-soft: #faf3dc; --svg-bg: #ffffff;
  --amb-1: rgba(108, 206, 166, 0.54); --amb-2: rgba(132, 196, 228, 0.52); --amb-3: rgba(196, 226, 148, 0.50);
}

/* 4. 极光晴岚 (Soft Nordic Pastel Mesh Light) */
[data-theme="aurora-mist"] {
  --bg: #f5f7fc; --bg-subtle: #ebeef8; --surface: rgba(255, 255, 255, 0.86); --surface-solid: #ffffff; --surface-2: #f2f5fc;
  --border: #dde3f2; --border-strong: #c5cfe8; --text: #252b3b; --text-2: #525c75; --text-3: #7e88a3;
  --accent: #4f6bed; --accent-soft: #e9eeff; --accent-text: #364fc7;
  --diff-accent: #7c5ce6; --diff-soft: #f0ebff;
  --kw-bg: #fef0c7; --kw-text: #854d0e; --kw-border: #eab308;
  --ok: #1b8a6b; --ok-soft: #e3f6f0; --warn-soft: #fef5e0; --svg-bg: #ffffff;
  --amb-1: rgba(118, 156, 254, 0.56); --amb-2: rgba(190, 146, 254, 0.54); --amb-3: rgba(108, 224, 210, 0.50);
}

/* 5. Tokyo Night 东京夜色 (GitHub folke/tokyonight.nvim — Default Dark) */
[data-theme="tokyo-night"] {
  --bg: #161822; --bg-subtle: #11131b; --surface: rgba(31, 35, 53, 0.86); --surface-solid: #1f2335; --surface-2: #262b42;
  --border: #333957; --border-strong: #475078; --text: #d5ddf8; --text-2: #a9b4d9; --text-3: #7c87ad;
  --accent: #7aa2f7; --accent-soft: rgba(122, 162, 247, 0.16); --accent-text: #9ec0ff;
  --diff-accent: #bb9af7; --diff-soft: rgba(187, 154, 247, 0.16);
  --kw-bg: rgba(224, 175, 104, 0.18); --kw-text: #f0c987; --kw-border: rgba(224, 175, 104, 0.45);
  --ok: #9ece6a; --ok-soft: rgba(158, 206, 106, 0.14);
  --warn: #e0af68; --warn-soft: rgba(224, 175, 104, 0.13);
  --err: #f7768e; --err-soft: rgba(247, 118, 142, 0.16);
  --shadow: 0 4px 16px rgba(6, 8, 16, 0.38); --shadow-lg: 0 12px 34px rgba(4, 6, 14, 0.55);
  --svg-bg: #f6f8fc;
  --amb-1: rgba(122, 162, 247, 0.44); --amb-2: rgba(187, 154, 247, 0.40); --amb-3: rgba(115, 218, 202, 0.36);
  --blind-mask: #2c324c; --search-dim-fg: rgba(169, 180, 217, 0.45);
}

/* 6. Kanagawa 浮世夜浪 (GitHub rebelot/kanagawa.nvim) */
[data-theme="kanagawa"] {
  --bg: #1c1c24; --bg-subtle: #16161d; --surface: rgba(38, 38, 50, 0.86); --surface-solid: #262632; --surface-2: #2f2f3f;
  --border: #3d3d52; --border-strong: #54546d; --text: #e2dec8; --text-2: #b9b49c; --text-3: #8c8875;
  --accent: #7e9cd8; --accent-soft: rgba(126, 156, 216, 0.17); --accent-text: #a2bdf0;
  --diff-accent: #957fb8; --diff-soft: rgba(149, 127, 184, 0.17);
  --kw-bg: rgba(230, 195, 132, 0.18); --kw-text: #ecd099; --kw-border: rgba(230, 195, 132, 0.45);
  --ok: #98bb6c; --ok-soft: rgba(152, 187, 108, 0.14);
  --warn: #ffa066; --warn-soft: rgba(255, 160, 102, 0.14);
  --err: #e46876; --err-soft: rgba(228, 104, 118, 0.16);
  --shadow: 0 4px 16px rgba(8, 8, 14, 0.40); --shadow-lg: 0 12px 34px rgba(6, 6, 12, 0.56);
  --svg-bg: #f8f6ee;
  --amb-1: rgba(126, 156, 216, 0.42); --amb-2: rgba(230, 195, 132, 0.34); --amb-3: rgba(149, 127, 184, 0.40);
}

/* 7. Rosé Pine 月夜玫瑰 (GitHub rose-pine/rose-pine-theme Moon) */
[data-theme="rosepine-moon"] {
  --bg: #201e30; --bg-subtle: #191726; --surface: rgba(42, 39, 63, 0.86); --surface-solid: #2a273f; --surface-2: #34304d;
  --border: #444061; --border-strong: #5b557f; --text: #e6e4f7; --text-2: #b5b1cf; --text-3: #8c88a8;
  --accent: #ea9a97; --accent-soft: rgba(234, 154, 151, 0.17); --accent-text: #f3b7b4;
  --diff-accent: #c4a7e7; --diff-soft: rgba(196, 167, 231, 0.17);
  --kw-bg: rgba(246, 193, 119, 0.18); --kw-text: #f8d199; --kw-border: rgba(246, 193, 119, 0.45);
  --ok: #9ccfd8; --ok-soft: rgba(156, 207, 216, 0.14);
  --warn: #f6c177; --warn-soft: rgba(246, 193, 119, 0.13);
  --err: #eb6f92; --err-soft: rgba(235, 111, 146, 0.17);
  --shadow: 0 4px 16px rgba(10, 8, 20, 0.40); --shadow-lg: 0 12px 34px rgba(8, 6, 18, 0.56);
  --svg-bg: #faf7fb;
  --amb-1: rgba(234, 154, 151, 0.42); --amb-2: rgba(196, 167, 231, 0.42); --amb-3: rgba(156, 207, 216, 0.36);
}

/* 8. Flexoki 墨夜暖纸 (GitHub kepano/flexoki Dark) */
[data-theme="flexoki-dark"] {
  --bg: #121110; --bg-subtle: #0c0b0a; --surface: rgba(29, 28, 26, 0.87); --surface-solid: #1d1c1a; --surface-2: #272522;
  --border: #3a3733; --border-strong: #524e48; --text: #dedcd1; --text-2: #b0ada2; --text-3: #858278;
  --accent: #da702c; --accent-soft: rgba(218, 112, 44, 0.17); --accent-text: #f0955a;
  --diff-accent: #3aa99f; --diff-soft: rgba(58, 169, 159, 0.17);
  --kw-bg: rgba(208, 162, 21, 0.18); --kw-text: #e6c252; --kw-border: rgba(208, 162, 21, 0.45);
  --ok: #879a39; --ok-soft: rgba(135, 154, 57, 0.16);
  --warn: #d0a215; --warn-soft: rgba(208, 162, 21, 0.14);
  --err: #d14d41; --err-soft: rgba(209, 77, 65, 0.17);
  --shadow: 0 4px 16px rgba(0, 0, 0, 0.42); --shadow-lg: 0 12px 34px rgba(0, 0, 0, 0.60);
  --svg-bg: #faf8f2;
  --amb-1: rgba(218, 112, 44, 0.40); --amb-2: rgba(208, 162, 21, 0.36); --amb-3: rgba(58, 169, 159, 0.34);
}

/* Soft Minimalist Animated Ambient Gradient Mesh (GitHub auroral / meshDrift inspired) */
.ambient-bg {
  position: fixed; inset: 0; z-index: 0; pointer-events: none; overflow: hidden; contain: strict;
  background: linear-gradient(125deg, var(--bg) 0%, var(--amb-1) 24%, var(--bg) 48%, var(--amb-2) 74%, var(--amb-3) 100%);
  background-size: 320% 320%;
  animation: ambMeshFlow 10s ease-in-out infinite alternate;
}
.ambient-orb {
  position: absolute; border-radius: 50%;
  filter: blur(36px); -webkit-filter: blur(36px);
  opacity: 0.95; will-change: transform; backface-visibility: hidden;
}
.ambient-orb-1 {
  width: 56vmax; height: 56vmax; top: -16vmax; left: -14vmax;
  background: radial-gradient(circle at 38% 38%, var(--amb-1), var(--amb-2) 52%, transparent 72%);
  animation: ambDriftA 8s ease-in-out infinite alternate;
}
.ambient-orb-2 {
  width: 58vmax; height: 58vmax; bottom: -18vmax; right: -14vmax;
  background: radial-gradient(circle at 60% 60%, var(--amb-3), var(--amb-1) 50%, transparent 72%);
  animation: ambDriftB 10s ease-in-out infinite alternate;
}
.ambient-orb-3 {
  width: 44vmax; height: 44vmax; top: 18vh; left: 26vw;
  background: radial-gradient(circle at 50% 50%, var(--amb-2), var(--amb-3) 52%, transparent 72%);
  animation: ambDriftC 12s ease-in-out infinite alternate;
}
@keyframes ambMeshFlow {
  0%   { background-position: 0% 20%; }
  50%  { background-position: 100% 80%; }
  100% { background-position: 20% 100%; }
}
@keyframes ambDriftA {
  0%   { transform: translate3d(-4vw, -2vh, 0) scale(0.96); }
  50%  { transform: translate3d(26vw, 14vh, 0) scale(1.16); }
  100% { transform: translate3d(12vw, 28vh, 0) scale(0.94); }
}
@keyframes ambDriftB {
  0%   { transform: translate3d(4vw, 2vh, 0) scale(1); }
  50%  { transform: translate3d(-26vw, -16vh, 0) scale(1.14); }
  100% { transform: translate3d(-10vw, -28vh, 0) scale(0.95); }
}
@keyframes ambDriftC {
  0%   { transform: translate3d(-22vw, 10vh, 0) scale(0.90); opacity: 0.72; }
  50%  { transform: translate3d(22vw, -14vh, 0) scale(1.18); opacity: 1; }
  100% { transform: translate3d(8vw, 18vh, 0) scale(0.96); opacity: 0.82; }
}
html.ambient-off .ambient-bg { background: var(--bg); animation: none; }
html.ambient-off .ambient-orb { display: none; }
/* Minimalist GitHub-Style Typographic Clock (Zero pill/background) */
.live-clock {
  display: inline-flex; flex-direction: column; align-items: flex-end; justify-content: center;
  line-height: 1.12; white-space: nowrap; user-select: none;
  font-variant-numeric: tabular-nums;
}
.clk-time {
  display: inline-flex; align-items: baseline; gap: 1px;
  font-family: var(--font-mono); font-size: 14.5px; font-weight: 800;
  letter-spacing: 0.4px; color: var(--text);
}
.clk-colon {
  color: var(--accent); margin: 0 1px;
  animation: clkBlink 1.8s ease-in-out infinite;
}
.clk-sec {
  font-size: 10.5px; font-weight: 700; color: var(--text-3); margin-left: 2px;
}
.clk-date {
  font-size: 10.5px; font-weight: 600; color: var(--text-3);
  letter-spacing: 0.3px; margin-top: 1px;
}
@keyframes clkBlink {
  0%, 100% { opacity: 1; }
  50% { opacity: 0.32; }
}

/* Adaptive Selection Highlights in Dark Mode */
html[data-mode="dark"] .u-hl-y { background: rgba(250, 204, 21, 0.28); color: #fef08a; }
html[data-mode="dark"] .u-hl-g { background: rgba(74, 222, 128, 0.24); color: #bbf7d0; }
html[data-mode="dark"] .u-hl-p { background: rgba(244, 114, 182, 0.26); color: #fbcfe8; }

.search-status-bar {
  display: flex; align-items: center; justify-content: space-between; gap: 8px;
  padding: 8px 13px; margin-bottom: 10px; border-radius: 10px;
  background: var(--accent-soft); border: 1px solid var(--border);
  font-size: 13px; font-weight: 700; color: var(--accent-text);
}

* { box-sizing: border-box; }
html { scroll-behavior: smooth; background: var(--bg); }
body {
  margin: 0;
  position: relative;
  font-family: var(--font-sans);
  background: transparent;
  color: var(--text);
  line-height: 1.6;
  -webkit-font-smoothing: antialiased;
  overflow-x: clip;
}

/* ===== Compact Sticky Header (Merged Brand + 3 Tabs + Controls) ===== */
.topbar {
  position: sticky;
  top: 0;
  z-index: 60;
  background: var(--surface);
  backdrop-filter: blur(14px);
  -webkit-backdrop-filter: blur(14px);
  border-bottom: 1px solid var(--border);
  box-shadow: var(--shadow);
}
.topbar-inner {
  max-width: 1120px;
  margin: 0 auto;
  padding: 9px 16px;
  display: flex;
  flex-wrap: wrap;
  align-items: center;
  justify-content: space-between;
  gap: 10px;
}
.brand {
  display: flex;
  align-items: center;
  gap: 9px;
}
.brand-badge {
  width: 30px;
  height: 30px;
  border-radius: 8px;
  background: var(--accent);
  color: #fff;
  display: grid;
  place-items: center;
  font-weight: 800;
  font-size: 13px;
  flex-shrink: 0;
}
.brand-title { font-size: 15.5px; font-weight: 800; line-height: 1.2; }
.nav-pills {
  display: flex;
  align-items: center;
  gap: 4px;
  background: var(--bg-subtle);
  padding: 3px;
  border-radius: 10px;
  border: 1px solid var(--border);
}
.nav-tab {
  border: none;
  background: transparent;
  color: var(--text-2);
  font-family: inherit;
  font-size: 13px;
  font-weight: 700;
  padding: 6px 12px;
  border-radius: 7px;
  cursor: pointer;
  white-space: nowrap;
  transition: all 0.15s;
}
.nav-tab:hover { color: var(--text); }
.nav-tab.active {
  background: var(--surface);
  color: var(--accent-text);
  box-shadow: 0 1px 4px rgba(0,0,0,0.08);
}
.toolbar-right {
  display: flex;
  flex-wrap: wrap;
  align-items: center;
  gap: 5px;
}

/* ===== Buttons & Controls ===== */
.btn {
  appearance: none;
  border: 1px solid var(--border);
  background: var(--surface-2);
  color: var(--text);
  font-family: inherit;
  font-size: 12.5px;
  font-weight: 600;
  padding: 5px 10px;
  border-radius: 8px;
  cursor: pointer;
  display: inline-flex;
  align-items: center;
  gap: 4px;
  transition: background 0.15s, border-color 0.15s, color 0.15s;
  white-space: nowrap;
}
.btn:hover { border-color: var(--accent); color: var(--accent-text); }
.btn.active, .btn-primary { background: var(--accent); color: #fff; border-color: var(--accent); }
.btn.active:hover, .btn-primary:hover { filter: brightness(1.06); color: #fff; }
.btn-ghost { background: transparent; border-color: transparent; }
.btn-ghost:hover { background: var(--surface-2); border-color: var(--border); }
.btn-sm { padding: 4px 8px; font-size: 12px; border-radius: 7px; }
.btn-icon { padding: 5px 7px; }

.select-ctrl {
  border: 1px solid var(--border);
  background: var(--surface-2);
  color: var(--text);
  font-family: inherit;
  font-size: 12px;
  font-weight: 600;
  padding: 5px 7px;
  border-radius: 8px;
  cursor: pointer;
}
.progress-pill {
  font-size: 12px;
  font-weight: 700;
  color: var(--ok);
  background: var(--ok-soft);
  padding: 4px 9px;
  border-radius: 999px;
  white-space: nowrap;
}

/* ===== Main Container ===== */
.container {
  position: relative;
  z-index: 1;
  max-width: 1080px;
  margin: 0 auto;
  padding: 16px 16px 72px;
}
.view-pane { display: none; }
.view-pane.active { display: block; }

/* ===== Single Unified Control Deck (Chapters + Quick Tools + Filters) ===== */
.control-deck {
  background: var(--surface);
  border: 1px solid var(--border);
  border-radius: 14px;
  padding: 12px 14px;
  margin-bottom: 16px;
  box-shadow: var(--shadow);
  display: flex;
  flex-direction: column;
  gap: 10px;
}
.chapter-row {
  display: flex;
  flex-wrap: wrap;
  align-items: center;
  gap: 6px;
}
.ch-pill {
  border: 1px solid var(--border);
  background: var(--surface-2);
  color: var(--text-2);
  border-radius: 9px;
  padding: 6px 11px;
  cursor: pointer;
  font-family: inherit;
  font-size: 13px;
  font-weight: 700;
  transition: all 0.15s;
  display: inline-flex;
  align-items: center;
  gap: 5px;
}
.ch-pill:hover { border-color: var(--accent); color: var(--text); }
.ch-pill.active {
  background: var(--accent);
  color: #fff;
  border-color: var(--accent);
}
.ch-pill .ch-wt { font-size: 11px; opacity: 0.8; font-weight: 600; }

.filter-row {
  display: flex;
  flex-wrap: wrap;
  align-items: center;
  gap: 6px;
}
.chip {
  border: 1px solid var(--border);
  background: var(--surface-2);
  color: var(--text-2);
  font-size: 12px;
  font-weight: 600;
  padding: 4px 9px;
  border-radius: 999px;
  cursor: pointer;
  transition: all 0.15s;
}
.chip:hover { border-color: var(--accent); color: var(--text); }
.chip.active { background: var(--accent); color: #fff; border-color: var(--accent); }
.chip.note-chip.active { background: var(--diff-accent); border-color: var(--diff-accent); }
.search-input {
  flex: 1;
  min-width: 180px;
  border: 1px solid var(--border);
  background: var(--bg);
  color: var(--text);
  font-family: inherit;
  font-size: 13px;
  padding: 6px 11px;
  border-radius: 8px;
  outline: none;
}
.search-input:focus { border-color: var(--accent); }

/* ===== Collapsible Panels (Master Dock & Mind Map — Hidden Unless Opened) ===== */
.drawer-panel {
  display: none;
  background: var(--surface);
  border: 1px solid var(--border);
  border-radius: 14px;
  padding: 14px 16px;
  margin-bottom: 16px;
  box-shadow: var(--shadow);
}
.drawer-panel.open { display: block; }
.drawer-panel-head {
  display: flex;
  flex-wrap: wrap;
  align-items: center;
  justify-content: space-between;
  gap: 8px;
  margin-bottom: 12px;
  padding-bottom: 8px;
  border-bottom: 1px solid var(--border);
}
.dock-tabs { display: flex; flex-wrap: wrap; gap: 6px; margin-bottom: 12px; }
.dock-tab {
  border: 1px solid var(--border); background: var(--surface-2); color: var(--text-2);
  font-size: 12.5px; font-weight: 700; padding: 5px 11px; border-radius: 8px; cursor: pointer;
}
.dock-tab.active { background: var(--accent-soft); color: var(--accent-text); border-color: var(--accent); }
.dock-subpanel { display: none; }
.dock-subpanel.active { display: block; }

.table-wrap { width: 100%; overflow-x: auto; }
.clean-table { width: 100%; border-collapse: collapse; font-size: calc(13.5px * var(--font-scale)); }
.clean-table th, .clean-table td {
  text-align: left; padding: 8px 10px; border-bottom: 1px solid var(--border); vertical-align: top;
}
.clean-table th { background: var(--surface-2); font-weight: 700; color: var(--text-2); font-size: 12.5px; }
.clean-table tr:last-child td { border-bottom: none; }

.mini-grid { display: grid; grid-template-columns: repeat(auto-fill, minmax(240px, 1fr)); gap: 10px; }
.mini-card { background: var(--surface-2); border: 1px solid var(--border); border-radius: 10px; padding: 10px 12px; }
.mini-tag {
  font-size: 11px; font-weight: 700; color: var(--accent-text); background: var(--accent-soft);
  padding: 2px 7px; border-radius: 6px; display: inline-block; margin-bottom: 4px;
}
.mini-card h4 { margin: 0 0 4px; font-size: 14px; font-weight: 800; }
.mini-card p { margin: 0; font-size: 13px; color: var(--text-2); line-height: 1.55; }
.formula-expr { font-family: var(--font-mono); font-size: 13.5px; font-weight: 700; color: var(--accent-text); margin: 4px 0; }

/* 4-Level Mind Map */
.mm-root {
  display: inline-flex; align-items: center; gap: 8px; background: var(--accent); color: #fff;
  font-size: 13px; font-weight: 800; padding: 5px 12px; border-radius: 8px; margin-bottom: 10px;
}
.mm-groups { display: flex; flex-direction: column; gap: 8px; padding-left: 12px; border-left: 2px solid var(--border-strong); }
.mm-group-head { display: flex; align-items: center; gap: 6px; cursor: pointer; font-size: 13px; font-weight: 800; color: var(--accent-text); padding: 3px 0; user-select: none; }
.mm-nodes { display: flex; flex-direction: column; gap: 5px; padding-left: 14px; margin-top: 4px; border-left: 1.5px dashed var(--border-strong); }
.mm-node { background: var(--surface-2); border: 1px solid var(--border); border-radius: 8px; padding: 6px 10px; }
.mm-node-row { display: flex; align-items: center; justify-content: space-between; gap: 8px; flex-wrap: wrap; }
.mm-node-link { border: none; background: none; color: var(--text); font-family: inherit; font-size: 13.5px; font-weight: 700; text-align: left; cursor: pointer; padding: 0; }
.mm-node-link:hover { color: var(--accent-text); text-decoration: underline; }
.mm-chips { display: flex; flex-wrap: wrap; gap: 5px; padding-top: 5px; }
.mm-chip { font-size: 11.5px; font-weight: 600; background: var(--surface); color: var(--text-2); border: 1px solid var(--border); padding: 2px 8px; border-radius: 999px; }

/* ===== Unified Expandable Knowledge Point Cards ===== */
.cards-list { display: flex; flex-direction: column; gap: 14px; }
.study-card {
  background: var(--surface);
  border: 1px solid var(--border);
  border-radius: 14px;
  box-shadow: var(--shadow);
  overflow: hidden;
  contain: layout style;
  transition: border-color 0.2s, box-shadow 0.2s;
}
.study-card.is-note { border-left: 3.5px solid var(--diff-accent); }
.study-card.is-mastered { border-color: var(--ok); }
.study-card.flash-highlight { animation: cardPulse 1.4s ease; }
@keyframes cardPulse {
  0%, 100% { box-shadow: var(--shadow); }
  35% { box-shadow: 0 0 0 4px var(--accent-soft), 0 0 0 2px var(--accent); }
}

/* Clickable Accordion Card Header */
.card-head {
  padding: 15px 18px;
  display: flex;
  align-items: flex-start;
  justify-content: space-between;
  gap: 12px;
  cursor: pointer;
  user-select: none;
  background: var(--surface);
  transition: background 0.15s;
}
.card-head:hover { background: var(--surface-2); }
.card-head-main { flex: 1; min-width: 0; }
.card-badges { display: flex; flex-wrap: wrap; align-items: center; gap: 5px; margin-bottom: 6px; }
.badge {
  font-size: 11.5px; font-weight: 700; padding: 2px 7px; border-radius: 6px;
  background: var(--surface-2); color: var(--text-2); border: 1px solid var(--border);
}
.badge-qtype { background: var(--accent-soft); color: var(--accent-text); border-color: transparent; }
.badge-freq { background: var(--warn-soft); color: var(--warn); border-color: transparent; }
.badge-note { background: var(--diff-soft); color: var(--diff-accent); border-color: transparent; }
.badge-vis { background: var(--ok-soft); color: var(--ok); border-color: transparent; }
.badge-ref { font-weight: 600; color: var(--text-3); background: transparent; border: none; padding-left: 2px; }

/* Prominent 18px Bold Title (MUST remain display:block so inline search <mark> never stacks vertically!) */
.card-title {
  display: block;
  margin: 0;
  font-size: calc(18px * var(--font-scale));
  font-weight: 800;
  line-height: 1.45;
  color: var(--text);
  letter-spacing: -0.01em;
}
.card-head-right {
  display: flex;
  align-items: center;
  gap: 5px;
  flex-shrink: 0;
  margin-top: 2px;
}
.chevron {
  width: 26px;
  height: 26px;
  border-radius: 7px;
  background: var(--surface-2);
  border: 1px solid var(--border);
  display: grid;
  place-items: center;
  font-size: 12px;
  color: var(--text-2);
  transition: transform 0.2s;
}
.study-card.collapsed .chevron { transform: rotate(-90deg); }

/* Unified Card Body (Points + Mnemonic + Inline Diagram/Lab + Detail + Note all together!) */
.card-body {
  padding: 0 18px 18px;
  border-top: 1px solid var(--border);
}
.study-card.collapsed .card-body { display: none; }

.card-tools {
  display: flex;
  flex-wrap: wrap;
  align-items: center;
  gap: 6px;
  padding: 10px 0 12px;
}

/* One-Point-Per-Line Brief Body */
.brief-body {
  display: flex;
  flex-direction: column;
  gap: 8px;
  font-size: calc(14.5px * var(--font-scale));
  line-height: 1.68;
}
.pt-row {
  display: flex;
  align-items: flex-start;
  gap: 10px;
  padding: 9px 12px;
  border-radius: 10px;
  background: var(--surface-2);
  border: 1px solid transparent;
  transition: background 0.15s, border-color 0.15s;
}
.pt-num {
  flex-shrink: 0;
  width: 24px;
  height: 24px;
  border-radius: 999px;
  background: var(--accent-soft);
  color: var(--accent-text);
  font-size: 12.5px;
  font-weight: 800;
  display: grid;
  place-items: center;
  margin-top: 2px;
}
.is-note .pt-num { background: var(--diff-soft); color: var(--diff-accent); }
.pt-text { flex: 1; min-width: 0; word-break: break-word; }
.pt-blank {
  display: none; flex: 1; align-items: center; gap: 10px; cursor: pointer;
  color: var(--text-3); font-size: 13px; padding: 2px 0;
}
.pt-blank-line { flex: 1; border-bottom: 1.5px dashed var(--border-strong); height: 14px; }

/* 1:1 In-Place Blind Recite (Zero layout shift vs original text!) */
.blind-on .pt-row { cursor: pointer; }
.blind-on .pt-row:not(.pt-revealed) .pt-text,
.blind-on .detail-content p:not(.pt-revealed) {
  color: transparent !important;
  background: var(--blind-mask) !important;
  border-radius: 6px;
  outline: 1px dashed var(--border-strong);
  outline-offset: 2px;
  cursor: pointer;
  user-select: none;
  transition: background 0.16s, color 0.16s, outline-color 0.16s;
}
.blind-on .pt-row:not(.pt-revealed) .pt-text *,
.blind-on .detail-content p:not(.pt-revealed) * {
  color: transparent !important;
  background: transparent !important;
  border-color: transparent !important;
  text-decoration: none !important;
}
.blind-on .pt-row:not(.pt-revealed):hover .pt-text,
.blind-on .detail-content p:not(.pt-revealed):hover {
  outline-color: var(--accent);
  filter: brightness(0.97);
}
.blind-on .pt-row.pt-revealed { background: var(--ok-soft); border-color: var(--ok); }
.blind-on .detail-content p { cursor: pointer; }
.blind-on .detail-content p.pt-revealed {
  background: var(--ok-soft);
  border-radius: 6px;
  padding: 2px 5px;
  margin-left: -5px;
  margin-right: -5px;
}

/* Keywords & Cloze */
.kw {
  background: var(--kw-bg); color: var(--kw-text); padding: 1px 5px; border-radius: 5px;
  font-weight: 700; border-bottom: 1.5px solid var(--kw-border); transition: all 0.15s;
}
.diff-kw {
  background: var(--diff-soft); color: var(--diff-accent); padding: 1px 5px; border-radius: 5px;
  font-weight: 700; border-bottom: 1.5px solid var(--diff-accent);
}
.u-cloze {
  background: var(--accent-soft); color: var(--accent-text); padding: 1px 5px; border-radius: 5px;
  font-weight: 700; border-bottom: 1.5px dashed var(--accent); transition: all 0.15s;
}
html:not(.builtin-cloze-off) .cloze-on .kw,
html:not(.builtin-cloze-off) .cloze-on .diff-kw,
.cloze-on .u-cloze {
  background: var(--border-strong); color: transparent !important; border-bottom-color: transparent;
  cursor: pointer; user-select: none;
}
html:not(.builtin-cloze-off) .cloze-on .kw.revealed,
html:not(.builtin-cloze-off) .cloze-on .diff-kw.revealed,
.cloze-on .u-cloze.revealed {
  background: var(--ok-soft); color: var(--ok) !important; border-bottom-color: var(--ok);
}
html:not(.builtin-cloze-off) .cloze-on .kw *,
html:not(.builtin-cloze-off) .cloze-on .diff-kw *,
.cloze-on .u-cloze * {
  color: transparent !important; background: transparent !important; border-color: transparent !important;
}
html:not(.builtin-cloze-off) .cloze-on .kw.revealed *,
html:not(.builtin-cloze-off) .cloze-on .diff-kw.revealed *,
.cloze-on .u-cloze.revealed * {
  color: inherit !important;
}
html.builtin-cloze-off .kw,
html.builtin-cloze-off .diff-kw {
  background: transparent; color: inherit; padding: 0; border-bottom: none; font-weight: inherit;
}
html.builtin-cloze-off .study-card.is-editing .kw,
html.builtin-cloze-off .study-card.is-editing .diff-kw {
  border-bottom: 1.5px dotted var(--text-3); padding: 0 2px; border-radius: 3px;
}

/* Inline Mnemonic Strip (Always right below points) */
.mnemonic-strip {
  margin-top: 10px;
  padding: 9px 13px;
  border-radius: 9px;
  background: var(--warn-soft);
  color: var(--text);
  font-size: calc(13.5px * var(--font-scale));
  line-height: 1.58;
}

/* Inline Detail Section (完整原文) */
.detail-content {
  display: none;
  margin-top: 10px;
  padding: 12px 14px;
  border-radius: 10px;
  background: var(--bg-subtle);
  border-left: 3px solid var(--accent);
  font-size: calc(14.5px * var(--font-scale));
  line-height: 1.68;
}
.detail-content p { margin: 0 0 8px; }
.detail-content p:last-child { margin-bottom: 0; }
.study-card.show-detail .detail-content { display: block; }

/* Inline Visual / Diagram / Animation Block (Cohesive inside the card!) */
.inline-visual {
  margin-top: 12px;
  border: 1px solid var(--border);
  border-radius: 12px;
  background: var(--bg-subtle);
  overflow: hidden;
}
.inline-visual-head {
  padding: 8px 13px;
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 8px;
  cursor: pointer;
  font-size: 13px;
  font-weight: 700;
  color: var(--text-2);
  user-select: none;
}
.inline-visual-head:hover { color: var(--accent-text); }
.inline-visual-body { padding: 0 12px 12px; }
.inline-visual.vis-collapsed .inline-visual-body { display: none; }

.svg-frame {
  background: var(--svg-bg);
  border: 1px solid var(--border);
  border-radius: 10px;
  padding: 10px;
  overflow-x: auto;
  text-align: center;
  margin-bottom: 8px;
}
.svg-frame:last-child { margin-bottom: 0; }
.svg-frame svg { max-width: 100%; height: auto; display: block; margin: 0 auto; }

/* Personal Note & Inline Edit */
.note-drawer { display: none; margin-top: 10px; padding-top: 10px; border-top: 1px dashed var(--border); }
.study-card.show-note .note-drawer { display: block; }
.note-textarea {
  width: 100%; min-height: 64px; border: 1px solid var(--border); border-radius: 9px;
  background: var(--bg); color: var(--text); font-family: inherit; font-size: 13.5px;
  padding: 8px 10px; resize: vertical;
}
.edit-mode-banner {
  background: var(--accent-soft); color: var(--accent-text); font-size: 12.5px; font-weight: 700;
  padding: 8px 12px; border-radius: 8px; margin-bottom: 10px;
  display: flex; flex-wrap: wrap; align-items: center; justify-content: space-between; gap: 8px;
}
.edit-cloze-bar {
  display: flex; flex-wrap: wrap; align-items: center; gap: 5px;
}
.hl-dot.hl-cloze {
  width: auto; padding: 0 7px; background: var(--accent-soft); color: var(--accent-text);
  border: 1.5px dashed var(--accent); font-size: 11.5px;
}
.setting-row {
  display: flex; align-items: center; justify-content: space-between; gap: 14px;
  padding: 12px; border-radius: 10px; background: var(--surface-2); border: 1px solid var(--border);
}
.setting-info { flex: 1; min-width: 0; }
.setting-title { font-size: 14px; font-weight: 800; color: var(--text); margin-bottom: 3px; }
.setting-desc { font-size: 12.5px; color: var(--text-2); line-height: 1.5; }
.toggle-switch { position: relative; display: inline-block; width: 44px; height: 24px; flex-shrink: 0; }
.toggle-switch input { opacity: 0; width: 0; height: 0; }
.toggle-slider {
  position: absolute; cursor: pointer; inset: 0; background: var(--border-strong);
  border-radius: 999px; transition: 0.2s;
}
.toggle-slider::before {
  content: ""; position: absolute; height: 18px; width: 18px; left: 3px; bottom: 3px;
  background: #fff; border-radius: 50%; transition: 0.2s; box-shadow: 0 1px 3px rgba(0,0,0,0.2);
}
.toggle-switch input:checked + .toggle-slider { background: var(--accent); }
.toggle-switch input:checked + .toggle-slider::before { transform: translateX(20px); }
.study-card [contenteditable="true"] { outline: 1.5px dashed var(--accent); border-radius: 6px; padding: 2px 4px; }

/* Selection Highlights */
.u-hl-y { background: #fef08a; color: #1c1917; padding: 0 2px; border-radius: 3px; }
.u-hl-g { background: #bbf7d0; color: #14532d; padding: 0 2px; border-radius: 3px; }
.u-hl-p { background: #fbcfe8; color: #831843; padding: 0 2px; border-radius: 3px; }
.u-hl-u { text-decoration: underline wavy var(--accent); text-underline-offset: 3px; }

.hl-toolbar {
  position: fixed; z-index: 120; display: none; align-items: center; gap: 4px;
  background: var(--surface); border: 1px solid var(--border-strong);
  box-shadow: var(--shadow-lg); padding: 5px 7px; border-radius: 10px;
}
.hl-dot {
  width: 24px; height: 24px; border-radius: 6px; border: 1px solid var(--border);
  cursor: pointer; font-size: 12px; font-weight: 800; display: grid; place-items: center;
}



/* Interactive 3D Car Topology Viewer */
.car3d-stage {
  border: 1px solid var(--border); border-radius: 11px; background: var(--svg-bg);
  padding: 10px; margin-bottom: 10px;
}
.car3d-top {
  display: flex; flex-wrap: wrap; align-items: center; justify-content: space-between;
  gap: 6px; margin-bottom: 8px;
}
.car3d-canvas-wrap {
  position: relative; width: 100%; border-radius: 9px; overflow: hidden;
  border: 1px solid var(--border); background: radial-gradient(circle at 50% 42%, var(--surface), var(--bg-subtle));
}
.car3d-canvas {
  width: 100%; height: 310px; display: block; cursor: grab; touch-action: none;
}
.car3d-canvas:active { cursor: grabbing; }
.car3d-hint {
  position: absolute; left: 10px; bottom: 8px; font-size: 11px; font-weight: 700;
  color: var(--text-3); background: var(--surface); padding: 2px 8px; border-radius: 999px;
  border: 1px solid var(--border); pointer-events: none; opacity: 0.92;
}
.car3d-info {
  margin-top: 8px; padding: 9px 12px; border-radius: 9px;
  background: var(--surface); border: 1px solid var(--border);
  font-size: 12.5px; line-height: 1.55; color: var(--text);
}

/* 2D Car CAN Signal-Flow Planar Map */
.car-sim-wrap { margin-bottom: 10px; }
.car-sim-bar {
  display: flex; flex-wrap: wrap; align-items: center; justify-content: space-between;
  gap: 8px; margin-bottom: 8px;
}
.car-legend {
  display: flex; flex-wrap: wrap; gap: 10px; font-size: 11.5px; font-weight: 700; color: var(--text-2);
}
.car-legend-item { display: inline-flex; align-items: center; gap: 4px; }
.car-legend-dot { width: 10px; height: 4px; border-radius: 2px; display: inline-block; }
.car-step-chip {
  display: inline-flex; align-items: center; gap: 4px; padding: 3px 8px; border-radius: 6px;
  font-size: 12px; font-weight: 700; border: 1px solid var(--border); background: var(--surface);
  color: var(--text-2); cursor: pointer; transition: all 0.15s;
}
.car-step-chip.active {
  background: var(--accent); color: #fff; border-color: var(--accent); transform: translateY(-1px);
}

/* ===== Interactive Lab Controls Inside Cards ===== */
.lab-controls { display: flex; flex-wrap: wrap; align-items: center; gap: 7px; margin-bottom: 10px; }
.lab-input {
  border: 1px solid var(--border); background: var(--surface); color: var(--text);
  font-family: var(--font-mono); font-size: 13px; padding: 5px 9px; border-radius: 7px;
}
.crc-board {
  background: var(--surface); border: 1px solid var(--border); border-radius: 9px;
  padding: 11px 13px; font-family: var(--font-mono); font-size: 12.5px; line-height: 1.55;
  overflow-x: auto; white-space: pre;
}
.osi-stack { display: grid; grid-template-columns: repeat(auto-fit, minmax(230px, 1fr)); gap: 10px; }
.osi-layers { display: flex; flex-direction: column; gap: 5px; }
.osi-btn {
  border: 1px solid var(--border); background: var(--surface); color: var(--text);
  font-family: inherit; font-size: 13px; font-weight: 700; padding: 8px 11px; border-radius: 8px;
  cursor: pointer; display: flex; justify-content: space-between; align-items: center;
}
.osi-btn.active { background: var(--accent); color: #fff; border-color: var(--accent); }
.osi-detail { background: var(--surface); border: 1px solid var(--border); border-radius: 10px; padding: 12px 14px; font-size: calc(13.5px * var(--font-scale)); }

/* ===== Quiz + 3D Flashcards Tab ===== */
.sub-switch {
  display: inline-flex; gap: 4px; background: var(--surface); border: 1px solid var(--border);
  padding: 4px; border-radius: 10px; margin-bottom: 14px;
}
.quiz-card {
  background: var(--surface); border: 1px solid var(--border); border-radius: 14px;
  padding: 16px 18px; margin-bottom: 12px; box-shadow: var(--shadow);
}
.quiz-q-text { font-size: calc(16.5px * var(--font-scale)); font-weight: 800; line-height: 1.5; margin: 0 0 10px; }
.quiz-opts { display: flex; flex-direction: column; gap: 7px; }
.quiz-opt {
  text-align: left; border: 1px solid var(--border); background: var(--surface-2); color: var(--text);
  font-family: inherit; font-size: calc(14.5px * var(--font-scale)); padding: 9px 12px;
  border-radius: 9px; cursor: pointer; transition: all 0.15s;
}
.quiz-opt:hover:not(:disabled) { border-color: var(--accent); }
.quiz-opt.correct { background: var(--ok-soft); border-color: var(--ok); color: var(--ok); font-weight: 700; }
.quiz-opt.wrong { background: var(--err-soft); border-color: var(--err); color: var(--err); font-weight: 700; }
.quiz-exp { margin-top: 9px; padding: 9px 12px; border-radius: 8px; background: var(--bg-subtle); font-size: 13.5px; color: var(--text-2); }

.fc-stage { max-width: 660px; margin: 0 auto; }
.fc-card-wrap { perspective: 1100px; cursor: pointer; margin: 14px 0; }
.fc-inner { position: relative; min-height: 260px; transition: transform 0.52s cubic-bezier(.2,.8,.2,1); transform-style: preserve-3d; }
.fc-card-wrap.flipped .fc-inner { transform: rotateY(180deg); }
.fc-face {
  position: absolute; inset: 0; backface-visibility: hidden;
  background: var(--surface); border: 1px solid var(--border); border-radius: 16px;
  padding: 24px 22px; box-shadow: var(--shadow-lg);
  display: flex; flex-direction: column; justify-content: center; align-items: center; text-align: center;
}
.fc-back { transform: rotateY(180deg); background: var(--surface-2); align-items: flex-start; text-align: left; justify-content: flex-start; overflow-y: auto; }
.fc-q { font-size: calc(18.5px * var(--font-scale)); font-weight: 800; line-height: 1.45; }
.fc-a { font-size: calc(14.5px * var(--font-scale)); line-height: 1.7; white-space: pre-line; }

/* ===== Mock Exam Papers ===== */
.paper-bar {
  background: var(--surface); border: 1px solid var(--border); border-radius: 14px;
  padding: 13px 16px; margin-bottom: 14px; display: flex; flex-wrap: wrap;
  align-items: center; justify-content: space-between; gap: 10px;
}
.paper-q { background: var(--surface); border: 1px solid var(--border); border-radius: 12px; padding: 15px 17px; margin-bottom: 12px; }
.paper-q-head { display: flex; justify-content: space-between; align-items: flex-start; gap: 10px; margin-bottom: 8px; }
.paper-q-title { font-size: calc(16px * var(--font-scale)); font-weight: 800; line-height: 1.45; }
.paper-ans {
  display: none; margin-top: 10px; padding: 12px 14px; border-radius: 9px;
  background: var(--ok-soft); border-left: 3px solid var(--ok);
  font-size: calc(14px * var(--font-scale)); line-height: 1.65; white-space: pre-line;
}
.paper-q.show-ans .paper-ans { display: block; }
.pt-mark {
  display: inline-block; font-size: 11.5px; font-weight: 700;
  color: var(--accent-text); background: var(--accent-soft); padding: 1px 6px; border-radius: 5px; margin: 0 3px;
}

/* ===== Modals & Toast ===== */
.modal-backdrop {
  position: fixed; inset: 0; z-index: 150; background: rgba(15, 23, 42, 0.52);
  display: none; place-items: center; padding: 16px;
}
.modal-backdrop.open { display: grid; }
.modal-box {
  width: 100%; max-width: 520px; background: var(--surface); border: 1px solid var(--border);
  border-radius: 16px; padding: 20px; box-shadow: var(--shadow-lg); max-height: 88vh; overflow-y: auto;
}
.modal-box h3 { margin: 0 0 12px; font-size: 17px; font-weight: 800; }
.form-group { margin-bottom: 10px; }
.form-group label { display: block; font-size: 12.5px; font-weight: 700; color: var(--text-2); margin-bottom: 4px; }
.form-group input, .form-group select, .form-group textarea {
  width: 100%; border: 1px solid var(--border); border-radius: 8px; background: var(--bg);
  color: var(--text); font-family: inherit; font-size: 13.5px; padding: 7px 10px;
}
.toast {
  position: fixed; bottom: 22px; left: 50%; transform: translateX(-50%) translateY(20px);
  z-index: 200; background: var(--text); color: var(--surface); font-size: 13px; font-weight: 700;
  padding: 9px 16px; border-radius: 999px; opacity: 0; pointer-events: none;
  transition: opacity 0.2s, transform 0.2s; box-shadow: var(--shadow-lg);
}
.toast.show { opacity: 1; transform: translateX(-50%) translateY(0); }

@media (max-width: 720px) {
  .topbar-inner { padding: 8px 12px; }
  .card-head, .card-body { padding-left: 14px; padding-right: 14px; }
}
/* ===== Animated CRC Long-Division Whiteboard ===== */
.crc-grid {
  display: grid;
  grid-template-columns: minmax(260px, 1fr) minmax(300px, 1.15fr);
  gap: 12px;
  align-items: start;
}
@media (max-width: 780px) {
  .crc-grid { grid-template-columns: 1fr; }
}
.crc-steps-pane {
  background: var(--surface);
  border: 1px solid var(--border);
  border-radius: 10px;
  padding: 12px 14px;
  display: flex;
  flex-direction: column;
  gap: 9px;
  font-size: calc(13.5px * var(--font-scale));
}
.crc-step-box {
  padding: 8px 10px;
  border-radius: 8px;
  background: var(--surface-2);
  border-left: 3px solid var(--border-strong);
  transition: border-color 0.2s, background 0.2s;
}
.crc-step-box.active-step {
  border-left-color: var(--accent);
  background: var(--accent-soft);
}
.crc-step-box.done-step {
  border-left-color: var(--ok);
}
.crc-poly-tbl {
  display: inline-grid;
  gap: 2px 10px;
  margin-top: 5px;
  padding: 6px 10px;
  border-radius: 7px;
  background: var(--surface);
  border: 1px solid var(--border);
  font-family: var(--font-mono);
  font-size: 12.5px;
  text-align: center;
}
.crc-poly-zero { color: var(--accent-text); font-weight: 800; }
.crc-narrator {
  padding: 8px 10px;
  border-radius: 8px;
  background: var(--warn-soft);
  border: 1px solid var(--kw-border);
  font-size: 12.5px;
  line-height: 1.55;
  color: var(--text);
}
.crc-board-pane {
  background: var(--surface);
  border: 1px solid var(--border);
  border-radius: 10px;
  padding: 13px 15px;
  overflow-x: auto;
}
.crc-ld {
  font-family: var(--font-mono);
  font-size: 14.5px;
  line-height: 1.6;
  white-space: pre;
  display: inline-block;
  min-width: 100%;
}
.crc-ld-row {
  display: flex;
  align-items: center;
  animation: crcFadeIn 0.28s ease;
}
@keyframes crcFadeIn {
  from { opacity: 0; transform: translateY(-4px); }
  to { opacity: 1; transform: translateY(0); }
}
.crc-ld-div {
  color: var(--accent-text);
  font-weight: 800;
  padding-right: 8px;
  border-right: 2px solid var(--text);
  margin-right: 6px;
}
.crc-ld-top {
  border-top: 2px solid var(--accent);
  padding-top: 2px;
  font-weight: 800;
  letter-spacing: 0.14em;
}
.crc-ld-bits {
  letter-spacing: 0.14em;
  display: inline-block;
}
.crc-bit-pad { color: var(--accent); text-decoration: underline; text-underline-offset: 3px; font-weight: 800; }
.crc-bit-drop { color: var(--diff-accent); font-weight: 800; background: var(--diff-soft); border-radius: 3px; }
.crc-bit-skip { color: var(--text-3); opacity: 0.45; }
.crc-ld-xor { color: var(--text-2); }
.crc-ld-bar {
  display: inline-block;
  border-bottom: 1.8px solid var(--text);
  line-height: 1.25;
  margin-bottom: 2px;
}
.crc-ld-active {
  background: var(--accent-soft);
  border-radius: 5px;
  padding: 1px 4px;
  margin: 0 -4px;
}
.crc-ld-rem {
  color: var(--accent-text);
  font-weight: 800;
  border-bottom: 3px double var(--accent);
  padding: 1px 3px;
}


/* ===== Animated CRC Long-Division Whiteboard ===== */
.crc-grid {
  display: grid;
  grid-template-columns: minmax(260px, 1fr) minmax(300px, 1.15fr);
  gap: 12px;
  align-items: start;
}
@media (max-width: 780px) {
  .crc-grid { grid-template-columns: 1fr; }
}
.crc-steps-pane {
  background: var(--surface);
  border: 1px solid var(--border);
  border-radius: 10px;
  padding: 12px 14px;
  display: flex;
  flex-direction: column;
  gap: 9px;
  font-size: calc(13.5px * var(--font-scale));
}
.crc-step-box {
  padding: 8px 10px;
  border-radius: 8px;
  background: var(--surface-2);
  border-left: 3px solid var(--border-strong);
  transition: border-color 0.2s, background 0.2s;
}
.crc-step-box.active-step {
  border-left-color: var(--accent);
  background: var(--accent-soft);
}
.crc-step-box.done-step {
  border-left-color: var(--ok);
}
.crc-poly-tbl {
  display: inline-grid;
  gap: 2px 10px;
  margin-top: 5px;
  padding: 6px 10px;
  border-radius: 7px;
  background: var(--surface);
  border: 1px solid var(--border);
  font-family: var(--font-mono);
  font-size: 12.5px;
  text-align: center;
}
.crc-poly-zero { color: var(--accent-text); font-weight: 800; }
.crc-narrator {
  padding: 8px 10px;
  border-radius: 8px;
  background: var(--warn-soft);
  border: 1px solid var(--kw-border);
  font-size: 12.5px;
  line-height: 1.55;
  color: var(--text);
}
.crc-board-pane {
  background: var(--surface);
  border: 1px solid var(--border);
  border-radius: 10px;
  padding: 13px 15px;
  overflow-x: auto;
}
.crc-ld {
  font-family: var(--font-mono);
  font-size: 14.5px;
  line-height: 1.6;
  white-space: pre;
  display: inline-block;
  min-width: 100%;
}
.crc-ld-row {
  display: flex;
  align-items: center;
  animation: crcFadeIn 0.28s ease;
}
@keyframes crcFadeIn {
  from { opacity: 0; transform: translateY(-4px); }
  to { opacity: 1; transform: translateY(0); }
}
.crc-ld-div {
  color: var(--accent-text);
  font-weight: 800;
  padding-right: 8px;
  border-right: 2px solid var(--text);
  margin-right: 6px;
}
.crc-ld-top {
  border-top: 2px solid var(--accent);
  padding-top: 2px;
  font-weight: 800;
  letter-spacing: 0.14em;
}
.crc-ld-bits {
  letter-spacing: 0.14em;
  display: inline-block;
}
.crc-bit-pad { color: var(--accent); text-decoration: underline; text-underline-offset: 3px; font-weight: 800; }
.crc-bit-drop { color: var(--diff-accent); font-weight: 800; background: var(--diff-soft); border-radius: 3px; }
.crc-bit-skip { color: var(--text-3); opacity: 0.45; }
.crc-ld-xor { color: var(--text-2); }
.crc-ld-bar {
  display: inline-block;
  border-bottom: 1.8px solid var(--text);
  line-height: 1.25;
  margin-bottom: 2px;
}
.crc-ld-active {
  background: var(--accent-soft);
  border-radius: 5px;
  padding: 1px 4px;
  margin: 0 -4px;
}
.crc-ld-rem {
  color: var(--accent-text);
  font-weight: 800;
  border-bottom: 3px double var(--accent);
  padding: 1px 3px;
}

Eye-care 7-theme CSS design system — unified, low-clutter accordion card layout.


/* ===== Enhanced Card Edit Controls (Add/Del/Move Points + Edit Mnemonic) ===== */
.pt-edit-ctrls {
  display: inline-flex;
  align-items: center;
  gap: 3px;
  flex-shrink: 0;
  margin-left: 4px;
}
.pt-edit-btn {
  border: 1px solid var(--border);
  background: var(--surface);
  color: var(--text-2);
  font-size: 11.5px;
  font-weight: 700;
  padding: 2px 6px;
  border-radius: 6px;
  cursor: pointer;
}
.pt-edit-btn:hover { border-color: var(--accent); color: var(--accent-text); }
.pt-edit-btn.del:hover { border-color: var(--err); color: var(--err); }
.add-pt-row {
  margin-top: 8px;
  display: flex;
  align-items: center;
  gap: 8px;
}
.mnemonic-edit-input {
  width: 100%;
  border: 1px dashed var(--accent);
  background: var(--surface);
  color: var(--text);
  font-family: inherit;
  font-size: calc(13.5px * var(--font-scale));
  padding: 6px 9px;
  border-radius: 7px;
  margin-top: 4px;
}



/* ===== Left Course Structure Tree + Main Layout ===== */
.container {
  max-width: 1320px;
}
.study-layout {
  display: grid;
  grid-template-columns: 256px minmax(0, 1fr);
  gap: 18px;
  align-items: start;
}
.study-layout.sidebar-hidden {
  grid-template-columns: minmax(0, 1fr);
}
.study-layout.sidebar-hidden .struct-sidebar {
  display: none;
}
.struct-sidebar {
  position: sticky;
  top: 66px;
  max-height: calc(100vh - 84px);
  overflow-y: auto;
  background: var(--surface);
  border: 1px solid var(--border);
  border-radius: 14px;
  padding: 12px;
  box-shadow: var(--shadow);
  scrollbar-width: thin;
}
.struct-head {
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 6px;
  padding-bottom: 8px;
  margin-bottom: 8px;
  border-bottom: 1px solid var(--border);
  font-size: 13.5px;
  font-weight: 800;
}
.struct-ch {
  margin-bottom: 6px;
}
.struct-ch-btn {
  width: 100%;
  border: none;
  background: transparent;
  color: var(--text);
  font-family: inherit;
  font-size: 12.5px;
  font-weight: 800;
  padding: 6px 8px;
  border-radius: 8px;
  cursor: pointer;
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 6px;
  text-align: left;
  transition: background 0.15s, color 0.15s;
}
.struct-ch-btn:hover { background: var(--surface-2); }
.struct-ch-btn.active { background: var(--accent-soft); color: var(--accent-text); }
.struct-ch-wt { font-size: 10.5px; font-weight: 700; opacity: 0.78; white-space: nowrap; }
.struct-items {
  display: flex;
  flex-direction: column;
  gap: 2px;
  margin: 3px 0 6px 10px;
  padding-left: 8px;
  border-left: 1.5px solid var(--border);
}
.struct-item {
  border: none;
  background: transparent;
  color: var(--text-2);
  font-family: inherit;
  font-size: 12px;
  line-height: 1.42;
  padding: 4px 7px;
  border-radius: 6px;
  cursor: pointer;
  text-align: left;
  display: flex;
  align-items: flex-start;
  gap: 5px;
  transition: background 0.15s, color 0.15s;
}
.struct-item:hover { background: var(--surface-2); color: var(--text); }
.struct-item.active {
  background: var(--accent-soft);
  color: var(--accent-text);
  font-weight: 700;
}
.struct-dot {
  flex-shrink: 0;
  width: 6px;
  height: 6px;
  border-radius: 999px;
  background: var(--border-strong);
  margin-top: 6px;
}
.struct-item.done .struct-dot { background: var(--ok); }
.struct-item.active .struct-dot { background: var(--accent); }
.struct-item-txt {
  overflow: hidden;
  display: -webkit-box;
  -webkit-line-clamp: 2;
  -webkit-box-orient: vertical;
}

@media (max-width: 960px) {
  .study-layout { grid-template-columns: minmax(0, 1fr); }
  .struct-sidebar {
    position: static;
    max-height: 280px;
    margin-bottom: 4px;
  }
}

/* ===== Silky Back-to-Top Floating Button ===== */
.back-top-btn {
  position: fixed;
  right: 24px;
  bottom: 24px;
  z-index: 90;
  width: 46px;
  height: 46px;
  border-radius: 999px;
  border: 1px solid var(--border-strong);
  background: var(--surface);
  color: var(--accent-text);
  box-shadow: var(--shadow-lg);
  cursor: pointer;
  display: grid;
  place-items: center;
  opacity: 0;
  visibility: hidden;
  transform: translateY(14px) scale(0.92);
  transition: opacity 0.28s cubic-bezier(.22,1,.36,1),
              transform 0.28s cubic-bezier(.22,1,.36,1),
              visibility 0.28s,
              background 0.18s,
              color 0.18s,
              border-color 0.18s;
}
.back-top-btn.visible {
  opacity: 1;
  visibility: visible;
  transform: translateY(0) scale(1);
}
.back-top-btn:hover {
  background: var(--accent);
  color: #fff;
  border-color: var(--accent);
  transform: translateY(-3px) scale(1.05);
}
.back-top-btn:active {
  transform: translateY(0) scale(0.96);
}
.back-top-ring {
  position: absolute;
  inset: -1px;
  width: 46px;
  height: 46px;
  transform: rotate(-90deg);
  pointer-events: none;
}
.back-top-ring circle {
  fill: none;
  stroke: var(--accent);
  stroke-width: 2.5;
  stroke-linecap: round;
  transition: stroke-dashoffset 0.12s linear, stroke 0.18s;
}
.back-top-btn:hover .back-top-ring circle { stroke: #fff; }



/* ===== Collapsible Compact Sticky Topbar (Desktop 3-col + Mobile 2-tier Zero-Overlap) ===== */
.topbar-row-top {
  display: grid;
  grid-template-columns: 1fr auto 1fr;
  grid-template-areas: "brand nav right";
  align-items: center;
  gap: 10px;
  width: 100%;
  min-width: 0;
}
.topbar-row-top .brand {
  grid-area: brand;
  justify-self: start;
  min-width: 0;
  overflow: hidden;
}
.topbar-row-top .brand-title {
  white-space: nowrap;
  overflow: hidden;
  text-overflow: ellipsis;
}
.topbar-row-top .nav-pills {
  grid-area: nav;
  justify-self: center;
  min-width: 0;
}
.topbar-row-right {
  grid-area: right;
  justify-self: end;
  display: inline-flex;
  align-items: center;
  gap: 10px;
  min-width: 0;
  flex-shrink: 0;
}
.toolbar-right {
  width: 100%;
  justify-content: center;
  padding-top: 2px;
}
.topbar-toggle-btn {
  width: 30px;
  height: 30px;
  border: 1px solid var(--border);
  background: transparent;
  color: var(--text-2);
  border-radius: 8px;
  cursor: pointer;
  display: grid;
  place-items: center;
  padding: 0;
  flex-shrink: 0;
  transition: border-color 0.15s, color 0.15s, background 0.15s;
}
.topbar-toggle-btn:hover { border-color: var(--accent); color: var(--accent-text); background: var(--accent-soft); }
.topbar-toggle-btn svg { transition: transform 0.22s ease; }
.topbar.is-compact .topbar-toggle-btn svg { transform: rotate(180deg); }
.topbar.is-compact .topbar-inner {
  padding: 6px 14px;
  gap: 0;
}
.topbar.is-compact .toolbar-right {
  display: none;
}
.topbar.is-compact .nav-tab {
  padding: 5px 11px;
  font-size: 12.5px;
}
@media (min-width: 961px) {
  .topbar.is-compact .struct-sidebar,
  .topbar.is-compact ~ .container .struct-sidebar {
    top: 52px;
    max-height: calc(100vh - 66px);
  }
}

/* Tablet & Mobile Responsive Header (<= 900px: clean 2-tier stack, zero overlap) */
@media (max-width: 900px) {
  .topbar {
    background: var(--surface-solid);
    backdrop-filter: none;
    -webkit-backdrop-filter: none;
    transform: translateZ(0);
    isolation: isolate;
  }
  .topbar-inner {
    padding: 8px 12px;
    gap: 8px;
  }
  .topbar.is-compact .topbar-inner {
    padding: 7px 12px;
    gap: 0;
  }
  .topbar-row-top {
    grid-template-columns: minmax(0, 1fr) auto;
    grid-template-areas:
      "brand right"
      "nav nav";
    row-gap: 8px;
    column-gap: 8px;
  }
  .topbar-row-top .brand-title {
    font-size: 14.5px;
  }
  .topbar-row-top .nav-pills {
    justify-self: stretch;
    width: 100%;
    display: grid;
    grid-template-columns: repeat(3, minmax(0, 1fr));
    gap: 3px;
    padding: 3px;
  }
  .topbar-row-top .nav-tab,
  .topbar.is-compact .nav-tab {
    width: 100%;
    justify-content: center;
    text-align: center;
    padding: 6px 4px;
    font-size: 12.5px;
    overflow: hidden;
    text-overflow: ellipsis;
  }
  .topbar-row-right {
    gap: 8px;
  }
  .clk-time { font-size: 13px; }
  .clk-date { font-size: 10px; }
  .toolbar-right {
    justify-content: flex-start;
    flex-wrap: nowrap;
    overflow-x: auto;
    -webkit-overflow-scrolling: touch;
    scrollbar-width: none;
    gap: 6px;
    padding: 2px 0 1px;
  }
  .toolbar-right::-webkit-scrollbar { display: none; }
  .toolbar-right > * { flex-shrink: 0; }
}

@media (max-width: 420px) {
  .topbar-inner { padding: 7px 10px; gap: 7px; }
  .brand-badge { width: 26px; height: 26px; font-size: 11.5px; border-radius: 7px; }
  .topbar-row-top .brand { gap: 7px; }
  .topbar-row-top .brand-title { font-size: 13.5px; }
  .topbar-row-top .nav-tab,
  .topbar.is-compact .nav-tab {
    font-size: 11.8px;
    padding: 6px 2px;
  }
  .clk-time { font-size: 12.5px; }
  .clk-sec { display: none; }
  .clk-date { font-size: 9.5px; }
  .topbar-toggle-btn { width: 28px; height: 28px; }
}


/* ===== SVG Wide-Diagram Mobile Scroll & Lightbox Zoom ===== */
.svg-frame-bar {
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 8px;
  margin-bottom: 6px;
  font-size: 11.5px;
  color: var(--text-3);
}
.svg-scroll-hint {
  display: none;
  align-items: center;
  gap: 4px;
  font-weight: 600;
  color: var(--accent-text);
}
.svg-zoom-btn {
  margin-left: auto;
  border: 1px solid var(--border);
  background: var(--surface-2);
  color: var(--text-2);
  font-family: inherit;
  font-size: 11.5px;
  font-weight: 700;
  padding: 2px 8px;
  border-radius: 999px;
  cursor: pointer;
  transition: border-color 0.15s, color 0.15s;
}
.svg-zoom-btn:hover { border-color: var(--accent); color: var(--accent-text); }
.svg-scroll-inner {
  width: 100%;
  overflow-x: auto;
  -webkit-overflow-scrolling: touch;
  text-align: center;
}
.svg-frame svg { cursor: zoom-in; }
.svg-lb-backdrop { padding: 12px; }
.svg-lightbox-box {
  width: min(96vw, 1140px);
  height: min(92vh, 860px);
  background: var(--surface-solid);
  border: 1px solid var(--border);
  border-radius: 14px;
  padding: 10px 12px;
  box-shadow: var(--shadow-lg);
  display: flex;
  flex-direction: column;
  gap: 8px;
}
.svg-lightbox-head {
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 8px;
  flex-wrap: wrap;
}
.svg-lb-controls {
  display: inline-flex;
  align-items: center;
  gap: 5px;
  flex-wrap: wrap;
}
.svg-lightbox-stage {
  flex: 1;
  min-height: 0;
  overflow: auto;
  -webkit-overflow-scrolling: touch;
  background: var(--svg-bg);
  border: 1px solid var(--border);
  border-radius: 10px;
  padding: 14px;
  display: flex;
  align-items: safe center;
  justify-content: safe center;
}
.svg-lb-canvas {
  display: inline-flex;
  align-items: center;
  justify-content: center;
  flex-shrink: 0;
  transform-origin: center center;
}
.svg-lb-canvas svg,
.svg-lb-canvas img {
  display: block;
  max-width: none !important;
  height: auto;
  user-select: none;
  -webkit-user-drag: none;
}
.svg-lb-tip {
  text-align: center;
  font-size: 11.5px;
  color: var(--text-3);
  line-height: 1.3;
}
@media (max-width: 720px) {
  .svg-lb-backdrop { padding: 0; }
  .svg-lightbox-box {
    width: 100vw;
    height: 100dvh;
    max-height: 100dvh;
    border-radius: 0;
    border: none;
    padding: 10px 10px calc(10px + env(safe-area-inset-bottom, 0px));
  }
  .svg-lightbox-stage { padding: 10px; border-radius: 8px; }
}

/* ===== Comprehensive Mobile Craftsmanship & Readability (<= 720px) ===== */
@media (max-width: 720px) {
  .container {
    padding: 10px 10px 84px;
  }
  .control-deck {
    padding: 10px;
    border-radius: 12px;
    gap: 8px;
    margin-bottom: 12px;
  }
  .filter-row {
    flex-wrap: nowrap;
    overflow-x: auto;
    -webkit-overflow-scrolling: touch;
    scrollbar-width: none;
    padding-bottom: 2px;
  }
  .filter-row::-webkit-scrollbar { display: none; }
  .filter-row > * { flex-shrink: 0; }
  .search-input {
    width: 100%;
    font-size: 16px;
    padding: 8px 12px;
  }
  .struct-sidebar {
    padding: 10px 12px;
    border-radius: 12px;
    max-height: 210px;
  }
  .study-card {
    border-radius: 12px;
    margin-bottom: 11px;
  }
  .card-head {
    padding: 11px 13px;
    flex-wrap: wrap;
    gap: 8px;
  }
  .card-head-main {
    flex: 1 1 100%;
  }
  .card-head-right {
    width: 100%;
    justify-content: flex-end;
    flex-wrap: wrap;
    gap: 5px;
  }
  .card-body {
    padding: 11px 13px 14px;
    font-size: calc(14px * var(--font-scale));
    line-height: 1.68;
  }
  .mini-grid,
  .osi-stack {
    grid-template-columns: 1fr;
    gap: 8px;
  }
  .table-wrap {
    -webkit-overflow-scrolling: touch;
    border-radius: 8px;
  }
  .table-wrap table {
    font-size: 12.5px;
  }
  .table-wrap th,
  .table-wrap td {
    padding: 6px 8px;
  }
  /* Wide multi-panel SVGs stay crisp & swipeable instead of shrinking to illegible text */
  .svg-frame {
    padding: 8px;
    border-radius: 9px;
    text-align: left;
  }
  .svg-frame.is-wide-svg .svg-scroll-hint {
    display: inline-flex;
  }
  .svg-frame.is-wide-svg .svg-scroll-inner svg {
    width: 580px;
    min-width: 580px;
    max-width: none;
    height: auto;
    margin: 0;
  }

  /* 3D Car Viewer & Interactive Labs on Phone */
  .car3d-stage { padding: 8px; }
  .car3d-canvas { height: 250px; }
  .car3d-top { gap: 5px; }
  .car3d-hint { font-size: 10.5px; padding: 2px 7px; }
  .car3d-info { font-size: 12.2px; padding: 8px 10px; }
  .crc-ld { font-size: 12px; line-height: 1.5; }
  .lab-controls { gap: 6px; }
  /* Quiz & Flashcard Touch Ergonomics */
  .quiz-card { padding: 13px; border-radius: 12px; }
  .quiz-opt {
    min-height: 44px;
    padding: 10px 12px;
    font-size: 13.5px;
    line-height: 1.45;
  }
  .fc-face {
    padding: 20px 16px;
    min-height: 225px;
  }
  /* Modals & Floating Back-to-Top */
  .modal-box {
    width: calc(100vw - 24px);
    max-height: 86vh;
    overflow-y: auto;
    padding: 16px;
    border-radius: 14px;
  }
  .back-top-btn {
    right: 14px;
    bottom: 18px;
    width: 42px;
    height: 42px;
  }
  .back-top-ring {
    width: 42px;
    height: 42px;
  }
}

/* =====================================================================
   ICN v2.0 — Upgraded Styles Aligned with SKILL.md v2.3 & Xigai v2.10.2
   ===================================================================== */

:root {
  --sidebar-w: 268px;
}
html[data-mode="dark"] {
  --blind-mask: #2c334a;
  --search-dim-fg: rgba(180, 190, 220, 0.44);
}
html.is-wheel-scrolling { scroll-behavior: auto !important; }
body.is-resizing, body.is-resizing * { cursor: col-resize !important; user-select: none !important; transition: none !important; }
body.is-fullscreen .container { max-width: 1380px; }
body.is-fullscreen .study-main { max-width: 1120px; width: 100%; margin: 0 auto; }

/* 5 Open-Source Font Stacks (Silent offline fallback) */
html[data-font="wenkai"] { --font-sans: "LXGW WenKai", "PingFang SC", "Microsoft YaHei", sans-serif; }
html[data-font="serif"] { --font-sans: "Noto Serif SC", "Songti SC", "STSong", "SimSun", serif; }
html[data-font="fangsong"] { --font-sans: "KingHwaOldSong", "STFangsong", "FangSong", "SimSun", serif; }
html[data-font="mono"] { --font-sans: "Maple Mono NF CN", ui-monospace, "Cascadia Mono", Consolas, monospace; }

/* Topbar v2.0 */
.topbar-inner { max-width: 1420px; }
.topbar.view-non-study .toolbar-right { display: none; }
.topbar-icon-btn {
  width: 30px; height: 30px; border: 1px solid var(--border); background: transparent;
  color: var(--text-2); border-radius: 8px; cursor: pointer; display: grid; place-items: center;
  font-size: 14px; padding: 0; flex-shrink: 0; transition: border-color 0.15s, color 0.15s, background 0.15s;
}
.topbar-icon-btn:hover { border-color: var(--accent); color: var(--accent-text); background: var(--accent-soft); }
.sidebar-toggle-btn { display: grid; font-size: 15px; font-weight: 700; }
.sidebar-toggle-btn.active { border-color: var(--accent); color: var(--accent-text); background: var(--accent-soft); }
.topbar.view-non-study .sidebar-toggle-btn { visibility: hidden; pointer-events: none; }

/* Sliding Tab Ink Pill (Enhanced Motion) */
.nav-pills { position: relative; }
.nav-pill-ink {
  position: absolute; top: 3px; bottom: 3px; left: 0; border-radius: 7px;
  background: var(--surface); box-shadow: 0 1px 6px rgba(0, 0, 0, 0.10);
  pointer-events: none; opacity: 0; z-index: 0;
  transition: transform 0.28s cubic-bezier(0.22, 1, 0.36, 1), width 0.28s cubic-bezier(0.22, 1, 0.36, 1), opacity 0.18s;
}
.nav-pills.has-ink .nav-pill-ink.ready { opacity: 1; }
.nav-pills .nav-tab { position: relative; z-index: 1; }
.nav-pills.has-ink .nav-tab.active { background: transparent; box-shadow: none; }

/* Row 2 Groups & Dividers */
.toolbar-right { gap: 6px; padding-top: 3px; }
.tb-group { display: inline-flex; align-items: center; gap: 4px; flex-shrink: 0; }
.tb-sep { width: 1px; height: 18px; background: var(--border-strong); margin: 0 2px; opacity: 0.7; flex-shrink: 0; }
.tb-wide-group { display: none; align-items: center; gap: 6px; flex-shrink: 0; }
.tb-font-scale { display: inline-flex; align-items: center; gap: 2px; }

/* Wide Desktop (>= 1200px): move font + expandable search capsule to Topbar Row 2 */
@media (min-width: 1200px) {
  .tb-wide-group { display: inline-flex; }
  .control-deck .deck-search-wrap { display: none; }
  .control-deck .search-row { justify-content: flex-end; }
}
.deck-search-wrap { flex: 1; min-width: 180px; display: flex; }
.deck-search-wrap .search-input { width: 100%; }

/* Expandable Topbar Search Capsule (no overflow:hidden so body popover works cleanly) */
.tb-search-box {
  position: relative; display: inline-flex; align-items: center;
  width: 112px; height: 30px; border-radius: 999px;
  border: 1px solid var(--border); background: var(--surface-2);
  padding: 0 6px 0 8px; gap: 4px;
  transition: width 0.28s cubic-bezier(0.22, 1, 0.36, 1), border-color 0.16s, background 0.16s, box-shadow 0.16s;
}
.tb-search-box:hover { border-color: var(--border-strong); }
.tb-search-box.is-open, .tb-search-box:focus-within {
  width: 256px; border-color: var(--accent); background: var(--bg);
  box-shadow: 0 0 0 3px var(--accent-soft);
}
.tb-search-icon {
  border: none; background: transparent; padding: 0; cursor: pointer;
  font-size: 13px; line-height: 1; flex-shrink: 0; color: var(--text-2);
}
.tb-search-input {
  width: 100%; min-width: 0; border: none; background: transparent; outline: none;
  color: var(--text); font-family: inherit; font-size: 12.5px; padding: 2px 0;
}
.tb-search-input::placeholder { color: var(--text-3); }
.tb-search-clear {
  border: none; background: var(--border); color: var(--text); width: 18px; height: 18px;
  border-radius: 999px; font-size: 10px; line-height: 1; cursor: pointer; flex-shrink: 0;
  display: grid; place-items: center;
}
.tb-search-clear[hidden] { display: none; }

/* Merged Read-Mode & Recite-Mode Cycle Buttons + Dots + High-Contrast Hover Fixes */
.mode-cycle-btn, .recite-cycle-btn { gap: 6px; padding: 5px 10px; }
.mode-dots { display: inline-flex; align-items: center; gap: 3px; }
.mode-dots i {
  display: inline-block; width: 5px; height: 5px; border-radius: 999px;
  background: var(--border-strong); transition: background 0.2s, transform 0.2s;
}
.mode-cycle-btn[data-read="brief"] .mode-dots i:nth-child(1),
.mode-cycle-btn[data-read="full"] .mode-dots i:nth-child(2) { background: currentColor; transform: scale(1.22); }
.recite-cycle-btn[data-recite="off"] .mode-dots i:nth-child(1),
.recite-cycle-btn[data-recite="cloze"] .mode-dots i:nth-child(2),
.recite-cycle-btn[data-recite="blind"] .mode-dots i:nth-child(3) { background: currentColor; transform: scale(1.22); }

.btn.mode-cycle-btn.active {
  background: var(--accent-soft); color: var(--accent-text); border-color: var(--accent);
}
.btn.mode-cycle-btn.active:hover {
  background: var(--accent-soft); color: var(--accent-text); border-color: var(--accent); filter: brightness(0.95);
}
.btn.recite-cycle-btn.active[data-recite="cloze"] {
  background: #fef3c7; color: #92400e; border-color: #d97706;
}
.btn.recite-cycle-btn.active[data-recite="cloze"]:hover {
  background: #fde68a; color: #78350f; border-color: #b45309; filter: none;
}
.btn.recite-cycle-btn.active[data-recite="blind"] {
  background: #ede9fe; color: #5b21b6; border-color: #7c3aed;
}
.btn.recite-cycle-btn.active[data-recite="blind"]:hover {
  background: #ddd6fe; color: #4c1d95; border-color: #6d28d9; filter: none;
}
.btn.starred-filter-btn.active {
  background: #fef9c3; color: #854d0e; border-color: #ca8a04;
}
.btn.starred-filter-btn.active:hover {
  background: #fef08a; color: #713f12; border-color: #a16207; filter: none;
}
html[data-mode="dark"] .btn.recite-cycle-btn.active[data-recite="cloze"],
html[data-mode="dark"] .btn.recite-cycle-btn.active[data-recite="cloze"]:hover {
  background: rgba(245, 158, 11, 0.24); color: #fcd34d; border-color: rgba(245, 158, 11, 0.6);
}
html[data-mode="dark"] .btn.recite-cycle-btn.active[data-recite="blind"],
html[data-mode="dark"] .btn.recite-cycle-btn.active[data-recite="blind"]:hover {
  background: rgba(139, 92, 246, 0.26); color: #ddd6fe; border-color: rgba(139, 92, 246, 0.62);
}
html[data-mode="dark"] .btn.starred-filter-btn.active,
html[data-mode="dark"] .btn.starred-filter-btn.active:hover {
  background: rgba(234, 179, 8, 0.22); color: #fde047; border-color: rgba(234, 179, 8, 0.55);
}
.btn:disabled { opacity: 0.45; cursor: not-allowed; }
.btn:disabled:hover { border-color: var(--border); color: var(--text); }

/* Sidebar Resize, Feather Edge, Auto-Hide & Mobile Drawer (z-index 85 > overlay 75) */
.container { max-width: 1420px; }
@media (min-width: 961px) {
  .study-layout {
    grid-template-columns: var(--sidebar-w) minmax(0, 1fr);
    gap: 18px;
  }
  body.sidebar-auto-hidden .study-layout { grid-template-columns: minmax(0, 1fr); }
  body.sidebar-auto-hidden .struct-sidebar { display: none; }
  .struct-sidebar {
    position: sticky;
    top: 104px;
    max-height: calc(100vh - 118px);
    background: linear-gradient(90deg, transparent 0%, var(--surface) 18px, var(--surface) 100%);
    border-left: none;
    border-radius: 0 14px 14px 0;
    padding: 12px 12px 18px 18px;
    box-shadow: 6px 2px 16px rgba(0, 0, 0, 0.04);
    overflow-x: hidden;
  }
  .topbar.is-compact ~ .container .struct-sidebar {
    top: 58px;
    max-height: calc(100vh - 72px);
  }
}
.struct-head { gap: 4px; flex-wrap: nowrap; }
.struct-head-title { font-size: 13px; white-space: nowrap; overflow: hidden; text-overflow: ellipsis; }
.struct-head-actions { display: inline-flex; align-items: center; gap: 2px; flex-shrink: 0; }
.sidebar-loc-pill {
  font-size: 11px; font-weight: 700; color: var(--accent-text);
  background: var(--accent-soft); border-radius: 8px; padding: 4px 8px;
  margin-bottom: 8px; white-space: nowrap; overflow: hidden; text-overflow: ellipsis;
}
.sidebar-resize-handle {
  position: absolute; top: 0; right: -3px; bottom: 0; width: 7px;
  cursor: col-resize; z-index: 4; border-radius: 4px;
  transition: background 0.15s;
}
.sidebar-resize-handle:hover { background: var(--accent-soft); }
.sidebar-overlay {
  display: none; position: fixed; inset: 0; z-index: 75;
  background: rgba(15, 20, 30, 0.42); backdrop-filter: blur(2px);
}
.sidebar-overlay.open { display: block; }
@media (max-width: 960px) {
  .sidebar-resize-handle { display: none; }
  .study-layout { grid-template-columns: minmax(0, 1fr); }
  .struct-sidebar {
    position: fixed; top: 0; left: 0; bottom: 0; z-index: 85;
    width: min(82vw, 310px); max-height: 100dvh; border-radius: 0 14px 14px 0;
    background: var(--surface-solid);
    transform: translateX(-105%);
    transition: transform 0.25s cubic-bezier(0.22, 1, 0.36, 1);
    box-shadow: var(--shadow-lg);
    overflow-y: auto;
  }
  .struct-sidebar.mobile-open { transform: translateX(0); }
  .study-layout.sidebar-hidden .struct-sidebar { display: block; }
}
.nav-tooltip {
  position: fixed; z-index: 160; pointer-events: none; display: none;
  max-width: 300px; padding: 6px 10px; border-radius: 8px;
  background: var(--surface-solid); color: var(--text);
  border: 1px solid var(--border-strong); box-shadow: var(--shadow-lg);
  font-size: 12px; font-weight: 600; line-height: 1.45;
}
.nav-tooltip.show { display: block; }

/* Collapsible Interactive Hero Guide Box */
.hero-guide {
  background: var(--surface); border: 1px solid var(--border); border-radius: 14px;
  padding: 13px 16px; margin-bottom: 14px; box-shadow: var(--shadow);
}
.hero-head { display: flex; align-items: center; justify-content: space-between; gap: 10px; }
.hero-title { margin: 0; font-size: calc(16px * var(--font-scale)); font-weight: 800; color: var(--text); }
.hero-sub { margin: 6px 0 10px; font-size: 12.5px; color: var(--text-2); line-height: 1.55; }
.hero-demo-grid {
  display: grid; grid-template-columns: repeat(auto-fill, minmax(215px, 1fr)); gap: 8px;
}
.hero-guide.is-collapsed .hero-sub,
.hero-guide.is-collapsed .hero-demo-grid { display: none; }
.hero-demo-card {
  background: var(--surface-2); border: 1px solid var(--border); border-radius: 10px;
  padding: 8px 10px; font-size: 12px; line-height: 1.5;
  transition: border-color 0.15s, transform 0.15s;
}
.hero-demo-card:hover { border-color: var(--accent); transform: translateY(-1px); }
.hero-demo-title { font-weight: 800; color: var(--accent-text); margin-bottom: 4px; font-size: 12px; }
.hero-demo-body { color: var(--text-2); font-size: 11.8px; }
.hero-demo-body code { background: var(--surface); border: 1px solid var(--border); border-radius: 4px; padding: 0 4px; font-family: var(--font-mono); font-size: 11px; }
.hero-mini-cloze {
  display: inline-block; padding: 0 5px; border-radius: 4px; cursor: pointer; font-weight: 700;
  background: var(--border-strong); color: transparent; user-select: none;
}
.hero-mini-cloze.is-open { background: var(--ok-soft); color: var(--ok); }
.hero-mini-blind {
  display: inline-block; padding: 1px 6px; border-radius: 5px; cursor: pointer;
  background: var(--blind-mask); color: transparent; outline: 1px dashed var(--border-strong); user-select: none;
}
.hero-mini-blind.is-open { background: var(--ok-soft); color: var(--ok); outline-color: var(--ok); }
.hero-mini-btn {
  border: 1px solid var(--border); background: var(--surface); color: var(--accent-text);
  font-family: inherit; font-size: 11px; font-weight: 700; padding: 1px 6px; border-radius: 6px;
  cursor: pointer; margin: 2px 2px 0 0;
}
.hero-mini-btn:hover { border-color: var(--accent); background: var(--accent-soft); }
.hero-mini-flip { perspective: 500px; cursor: pointer; height: 26px; }
.hero-mini-flip-inner {
  position: relative; width: 100%; height: 100%; transform-style: preserve-3d;
  transition: transform 0.42s cubic-bezier(0.2, 0.8, 0.2, 1);
}
.hero-mini-flip.flipped .hero-mini-flip-inner { transform: rotateY(180deg); }
.hero-mf-face {
  position: absolute; inset: 0; backface-visibility: hidden; border-radius: 6px;
  display: flex; align-items: center; justify-content: center; font-size: 11px; font-weight: 700;
  border: 1px solid var(--border); background: var(--surface); color: var(--text);
}
.hero-mf-back { transform: rotateY(180deg); background: var(--accent-soft); color: var(--accent-text); border-color: var(--accent); }
.hero-mini-quiz { display: flex; align-items: center; gap: 5px; flex-wrap: wrap; }
.hero-mq-btn {
  border: 1px solid var(--border); background: var(--surface); color: var(--text);
  font-size: 11px; font-weight: 700; padding: 1px 7px; border-radius: 6px; cursor: pointer;
}
.hero-mq-btn.is-ok { background: var(--ok-soft); color: var(--ok); border-color: var(--ok); }
.hero-mq-btn.is-bad { background: var(--err-soft); color: var(--err); border-color: var(--err); }
.hero-mq-res { font-weight: 800; color: var(--accent-text); margin-left: auto; }

/* Orthogonal Fluorescent Highlights + Wavy Underline + 8 Semantic Text Colors */
mark.u-hl { color: inherit; padding: 0 2px; border-radius: 3px; font-style: inherit; }
mark.u-hl.hl-y { background: #fef08a; color: #1c1917; }
mark.u-hl.hl-g { background: #bbf7d0; color: #14532d; }
mark.u-hl.hl-p { background: #fbcfe8; color: #831843; }
html[data-mode="dark"] mark.u-hl.hl-y { background: rgba(250, 204, 21, 0.28); color: #fef08a; }
html[data-mode="dark"] mark.u-hl.hl-g { background: rgba(74, 222, 128, 0.24); color: #bbf7d0; }
html[data-mode="dark"] mark.u-hl.hl-p { background: rgba(244, 114, 182, 0.26); color: #fbcfe8; }

span.u-wave.hl-line, mark.hl-line, .u-hl-u {
  text-decoration-line: underline;
  text-decoration-style: wavy;
  text-decoration-color: var(--accent);
  text-underline-offset: 3px;
  text-decoration-thickness: 1.5px;
}

/* 8 Adaptive Semantic Text Colors */
.u-tc { font-weight: 600; }
.u-tc.tc-red { color: #c42838; }
.u-tc.tc-blue { color: #1d4ed8; }
.u-tc.tc-green { color: #15803d; }
.u-tc.tc-amber { color: #a16207; }
.u-tc.tc-purple { color: #6d28d9; }
.u-tc.tc-teal { color: #0f766e; }
.u-tc.tc-orange { color: #c2410c; }
.u-tc.tc-gray { color: #52525b; }
html[data-mode="dark"] .u-tc.tc-red { color: #fca5a5; }
html[data-mode="dark"] .u-tc.tc-blue { color: #93c5fd; }
html[data-mode="dark"] .u-tc.tc-green { color: #86efac; }
html[data-mode="dark"] .u-tc.tc-amber { color: #fde047; }
html[data-mode="dark"] .u-tc.tc-purple { color: #d8b4fe; }
html[data-mode="dark"] .u-tc.tc-teal { color: #5eead4; }
html[data-mode="dark"] .u-tc.tc-orange { color: #fdba74; }
html[data-mode="dark"] .u-tc.tc-gray { color: #cbd5e1; }

.hl-toolbar { flex-wrap: wrap; max-width: min(94vw, 440px); }
.hl-sep { width: 1px; height: 18px; background: var(--border-strong); margin: 0 2px; }
.hl-tc-dot {
  width: 16px; height: 16px; border-radius: 999px; border: 1.5px solid rgba(255,255,255,0.85);
  cursor: pointer; padding: 0; box-shadow: 0 0 0 1px var(--border-strong); transition: transform 0.12s;
}
.hl-tc-dot:hover { transform: scale(1.18); }
.hl-color-picker {
  width: 22px; height: 22px; padding: 0; border: 1px solid var(--border); border-radius: 5px;
  background: transparent; cursor: pointer;
}

/* Click-only Cloze Reveal (No :hover leak!) + Optional Mask User Highlights */
html:not(.builtin-cloze-off) .cloze-on .kw:not(.revealed):hover,
html:not(.builtin-cloze-off) .cloze-on .diff-kw:not(.revealed):hover,
.cloze-on .u-cloze:not(.revealed):hover {
  outline: 1.5px solid var(--accent);
  outline-offset: 1px;
  filter: brightness(0.95);
}
body.mask-user-hl .cloze-on mark.u-hl:not(.revealed),
body.mask-user-hl .cloze-on span.u-wave:not(.revealed) {
  background: var(--border-strong) !important;
  color: transparent !important;
  border-radius: 4px;
  text-decoration: none !important;
  cursor: pointer;
  user-select: none;
}
body.mask-user-hl .cloze-on mark.u-hl:not(.revealed):hover,
body.mask-user-hl .cloze-on span.u-wave:not(.revealed):hover {
  outline: 1.5px solid var(--accent);
  outline-offset: 1px;
}
body.mask-user-hl .cloze-on mark.u-hl.revealed,
body.mask-user-hl .cloze-on span.u-wave.revealed {
  background: var(--ok-soft) !important;
  color: var(--ok) !important;
}

/* Tiered Search Highlight (Distinct Sky-Blue Pill, NEVER vertical flex collapse) */
mark.search-hl {
  display: inline;
  vertical-align: baseline;
  background: #e0f2fe;
  color: #0369a1;
  border: 1px solid #38bdf8;
  border-radius: 4px;
  padding: 0 3px;
  font-weight: 800;
  box-decoration-break: clone;
  -webkit-box-decoration-break: clone;
}
mark.search-hl.is-fuzzy {
  background: #eef2ff;
  color: #4338ca;
  border: 1px dashed #818cf8;
}
html[data-mode="dark"] mark.search-hl {
  background: rgba(56, 189, 248, 0.28);
  color: #bae6fd;
  border-color: rgba(56, 189, 248, 0.7);
}
html[data-mode="dark"] mark.search-hl.is-fuzzy {
  background: rgba(129, 140, 248, 0.24);
  color: #c7d2fe;
  border-color: rgba(129, 140, 248, 0.65);
}
.badge-search-tier {
  background: #e0f2fe; color: #0369a1; border-color: #7dd3fc; cursor: pointer;
}
.badge-search-tier.is-fuzzy {
  background: #eef2ff; color: #4338ca; border-color: #a5b4fc;
}
html[data-mode="dark"] .badge-search-tier {
  background: rgba(56, 189, 248, 0.18); color: #7dd3fc; border-color: rgba(56, 189, 248, 0.45);
}
/* Focused search view: color-only dimming (NEVER opacity on parent of mark.search-hl!) */
.study-card.search-hit-card { cursor: pointer; }
.study-card.search-focused:not(.search-expanded) .pt-row:not(.s-hit-block) .pt-text,
.study-card.search-focused:not(.search-expanded) .detail-content p:not(.s-hit-block),
.study-card.search-focused:not(.search-expanded) .mnemonic-strip:not(.s-hit-block) {
  color: var(--search-dim-fg);
}
.study-card.search-focused:not(.search-expanded) .pt-row.s-hit-block {
  border-color: rgba(56, 189, 248, 0.5);
  background: var(--surface);
}
.study-card.search-focused:not(.search-expanded) .s-nonhit-sec { display: none !important; }
.search-more-bar {
  margin-top: 8px; padding-top: 7px; border-top: 1px dashed var(--border);
  display: flex; justify-content: center;
}
.search-more-btn {
  border: 1px solid var(--border); background: var(--surface-2); color: var(--accent-text);
  font-family: inherit; font-size: 12px; font-weight: 700; padding: 3px 12px; border-radius: 999px;
  cursor: pointer;
}
.search-more-btn:hover { border-color: var(--accent); background: var(--accent-soft); }

/* Recent Searches Popover (Mounted on <body>) */
.search-recent-pop {
  position: fixed; z-index: 170; display: none; min-width: 240px; max-width: 340px;
  background: var(--surface-solid); border: 1px solid var(--border-strong);
  border-radius: 12px; box-shadow: var(--shadow-lg); padding: 8px;
}
.search-recent-pop.open { display: block; }
.srp-head {
  display: flex; align-items: center; justify-content: space-between;
  font-size: 11.5px; font-weight: 700; color: var(--text-3); padding: 2px 6px 6px;
}
.srp-clear-all { border: none; background: transparent; color: var(--accent-text); font-size: 11px; font-weight: 700; cursor: pointer; }
.srp-list { display: flex; flex-direction: column; gap: 2px; }
.srp-item {
  display: flex; align-items: center; justify-content: space-between; gap: 6px;
  padding: 5px 8px; border-radius: 7px; cursor: pointer; font-size: 12.5px; color: var(--text);
}
.srp-item:hover { background: var(--surface-2); color: var(--accent-text); }
.srp-del { border: none; background: transparent; color: var(--text-3); cursor: pointer; font-size: 11px; padding: 0 4px; }
.srp-del:hover { color: var(--err); }

/* Mode Anchor Pulse */
.study-card.mode-anchor-pulse { animation: anchorPulse 0.9s ease; }
@keyframes anchorPulse {
  0%, 100% { box-shadow: var(--shadow); }
  30% { box-shadow: 0 0 0 3px var(--accent-soft), 0 0 0 1.5px var(--accent); }
}

/* Master Dock Editable Confusion Table & Interactive Formula Axis */
.dock-sub-toolbar {
  display: flex; flex-wrap: wrap; align-items: center; gap: 6px; margin-bottom: 10px;
}
.dock-hl-hint { font-size: 11.5px; color: var(--text-3); margin-left: auto; }
.pos-manage-only { display: none; }
#masterDock.pos-manage-on .pos-manage-only { display: inline-flex; }
#masterDock.pos-manage-on th.pos-manage-only,
#masterDock.pos-manage-on td.pos-manage-only { display: table-cell; }
.formula-manage-only { display: none; }
#masterDock.formula-manage-on .formula-manage-only { display: inline-flex; }
.pos-masked, .formula-masked {
  display: inline-block; padding: 0 5px; border-radius: 4px; cursor: pointer;
  background: var(--border-strong); color: transparent; user-select: none;
  transition: background 0.15s, color 0.15s;
}
.pos-masked:not(.is-open):hover, .formula-masked:not(.is-open):hover {
  outline: 1.5px solid var(--accent); outline-offset: 1px;
}
.pos-masked.is-open, .formula-masked.is-open { background: var(--ok-soft); color: var(--ok); }
#confusionTable td.pos-hl-cell { line-height: 1.62; }
#confusionTable.pos-mask-active .u-cloze:not(.revealed) {
  background: var(--border-strong); color: transparent !important; border-bottom-color: transparent;
  cursor: pointer; user-select: none;
}
#confusionTable.pos-mask-active .u-cloze:not(.revealed):hover {
  outline: 1.5px solid var(--accent); outline-offset: 1px;
}
#confusionTable.pos-mask-active .u-cloze.revealed {
  background: var(--ok-soft); color: var(--ok) !important; border-bottom-color: var(--ok);
}
#confusionTable .u-cloze { cursor: pointer; }
.pos-cell-input {
  width: 100%; border: 1px solid var(--border); background: var(--bg); color: var(--text);
  font-family: inherit; font-size: 12.5px; padding: 4px 6px; border-radius: 6px;
}

/* Non-Chronological Formula & Key-Number Reference Card Grid */
.formula-cat-bar { display: inline-flex; flex-wrap: wrap; gap: 4px; }
.formula-grid {
  display: grid;
  grid-template-columns: repeat(auto-fill, minmax(265px, 1fr));
  gap: 12px;
}
.formula-card {
  background: var(--surface-2);
  border: 1px solid var(--border);
  border-top: 3px solid var(--accent);
  border-radius: 12px;
  padding: 12px 13px;
  display: flex;
  flex-direction: column;
  gap: 8px;
  box-shadow: var(--shadow);
  transition: border-color 0.16s, box-shadow 0.16s;
}
.formula-card:hover { border-color: var(--accent); box-shadow: var(--shadow-lg); }
.formula-card-head {
  display: flex; align-items: flex-start; justify-content: space-between; gap: 8px;
}
.formula-card-title { margin: 0; font-size: calc(14.5px * var(--font-scale)); font-weight: 800; line-height: 1.38; color: var(--text); }
.formula-expr-box {
  background: var(--surface-solid);
  border: 1px solid var(--border);
  border-radius: 9px;
  padding: 9px 11px;
  font-family: var(--font-mono);
  font-size: calc(14px * var(--font-scale));
  font-weight: 700;
  color: var(--accent-text);
  line-height: 1.5;
  overflow-x: auto;
}
.formula-expr-box .formula-masked { display: block; width: 100%; padding: 2px 6px; }
.formula-note {
  font-size: calc(12.8px * var(--font-scale));
  color: var(--text-2);
  line-height: 1.58;
}
.formula-note .u-cloze { cursor: pointer; }
.formula-card-edit { display: flex; flex-direction: column; gap: 6px; }

/* Xigai-Style Chapter Sections & Strong Visual Boundaries */
.chapter {
  margin-top: 40px;
  margin-bottom: 30px;
  padding-top: 20px;
  border-top: 2px solid var(--border);
  scroll-margin-top: 112px;
  content-visibility: auto;
  contain-intrinsic-size: auto 1200px;
}
.chapter:first-child {
  margin-top: 6px;
  padding-top: 0;
  border-top: none;
}
@media (min-width: 961px) {
  .topbar.is-compact ~ .container .chapter {
    scroll-margin-top: 66px;
  }
}
.ch-head {
  display: flex;
  justify-content: space-between;
  align-items: center;
  gap: 12px;
  flex-wrap: wrap;
  padding: 14px 18px;
  margin-bottom: 14px;
  background: linear-gradient(135deg, var(--accent-soft) 0%, var(--surface) 74%);
  border: 1px solid var(--border);
  border-left: 5px solid var(--accent);
  border-radius: 12px;
  box-shadow: var(--shadow);
}
.ch-head-left { display: flex; align-items: center; gap: 10px; flex-wrap: wrap; min-width: 0; }
.ch-head-right { display: flex; align-items: center; gap: 8px; flex-shrink: 0; }
.ch-num {
  font-size: 12.5px;
  font-weight: 800;
  color: #fff;
  background: var(--accent);
  padding: 3px 10px;
  border-radius: 7px;
  flex-shrink: 0;
}
.ch-head h2 {
  margin: 0;
  font-size: calc(20px * var(--font-scale));
  font-weight: 800;
  line-height: 1.35;
  color: var(--text);
}
.ch-meta {
  font-size: 12.5px;
  color: var(--text-2);
  width: 100%;
  margin-top: -2px;
}
.ch-quiz-btn {
  display: inline-flex; align-items: center; gap: 5px;
  border: 1px solid var(--accent);
  background: var(--accent-soft); color: var(--accent-text);
  border-radius: 999px; padding: 4px 12px;
  font-family: inherit; font-size: 12px; font-weight: 700;
  cursor: pointer; transition: background 0.15s, color 0.15s;
}
.ch-quiz-btn:hover { background: var(--accent); color: #fff; }
.chapter-cards { display: flex; flex-direction: column; gap: 14px; }

/* Quiz Paper & Quiz Directory */
.sub-switch { flex-wrap: wrap; }
.qp-sheet-wrap { display: flex; flex-direction: column; gap: 8px; width: 100%; }
.qp-sheet-grid { display: flex; flex-wrap: wrap; gap: 5px; }
.qp-sheet-btn {
  min-width: 30px; height: 28px; border-radius: 7px; border: 1px solid var(--border);
  background: var(--surface-2); color: var(--text-2); font-size: 12px; font-weight: 700; cursor: pointer;
}
.qp-sheet-btn.is-answered { background: var(--accent-soft); color: var(--accent-text); border-color: var(--accent); }
.qp-sheet-btn.is-correct { background: var(--ok-soft); color: var(--ok); border-color: var(--ok); }
.qp-sheet-btn.is-wrong { background: var(--err-soft); color: var(--err); border-color: var(--err); }
.qp-submit-bar { display: flex; flex-wrap: wrap; align-items: center; gap: 8px; }
.qp-summary-card {
  background: var(--surface); border: 1px solid var(--accent); border-radius: 12px;
  padding: 12px 15px; margin-bottom: 12px; display: flex; flex-wrap: wrap;
  align-items: center; justify-content: space-between; gap: 10px;
}
.qdir-item {
  background: var(--surface); border: 1px solid var(--border); border-radius: 12px;
  padding: 12px 14px; margin-bottom: 10px; box-shadow: var(--shadow);
}
.qdir-head { display: flex; justify-content: space-between; align-items: flex-start; gap: 8px; flex-wrap: wrap; }
.qdir-q { font-size: calc(14.5px * var(--font-scale)); font-weight: 700; line-height: 1.5; margin: 6px 0; }
.qdir-ans {
  margin-top: 8px; padding: 8px 11px; border-radius: 8px;
  background: var(--bg-subtle); border-left: 3px solid var(--ok); font-size: 13px; color: var(--text-2);
}

/* Upgraded Uniform-Height Dual-Layer 3D Flashcards */
.fc-stage { max-width: 720px; margin: 0 auto; }
.fc-mastery-bar {
  display: flex; flex-wrap: wrap; align-items: center; gap: 10px;
  background: var(--surface); border: 1px solid var(--border); border-radius: 13px;
  padding: 9px 13px; box-shadow: var(--shadow); margin-bottom: 8px;
}
.fc-ring-wrap { position: relative; width: 42px; height: 42px; flex-shrink: 0; display: grid; place-items: center; }
.fc-ring-svg { width: 42px; height: 42px; transform: rotate(-90deg); }
.fc-ring-bg { fill: none; stroke: var(--border); stroke-width: 4; }
.fc-ring-fg { fill: none; stroke: var(--ok); stroke-width: 4; stroke-linecap: round; transition: stroke-dashoffset 0.35s ease; }
.fc-ring-txt { position: absolute; font-size: 10px; font-weight: 800; color: var(--text); }
.fc-mastery-stats { display: inline-flex; flex-wrap: wrap; gap: 5px; align-items: center; }
.badge-ok { background: var(--ok-soft); color: var(--ok); border-color: transparent; }
.badge-warn { background: var(--warn-soft); color: var(--warn); border-color: transparent; }
.fc-heatmap { display: flex; flex-wrap: wrap; gap: 3px; flex: 1; min-width: 120px; align-items: center; }
.fc-hm-dot {
  width: 9px; height: 9px; border-radius: 3px; background: var(--border);
  border: none; padding: 0; cursor: pointer; transition: transform 0.12s, background 0.15s;
}
.fc-hm-dot.done { background: var(--ok); }
.fc-hm-dot.cur { outline: 2px solid var(--accent); outline-offset: 1px; transform: scale(1.2); }
.fc-mastery-actions { display: inline-flex; gap: 5px; margin-left: auto; }

.fc-overview-drawer {
  background: var(--surface); border: 1px solid var(--border); border-radius: 13px;
  padding: 11px 13px; margin-bottom: 10px; box-shadow: var(--shadow);
}
.fc-overview-drawer[hidden] { display: none; }
.fc-ov-toolbar { display: flex; flex-wrap: wrap; gap: 8px; align-items: center; margin-bottom: 9px; }
.fc-ov-grid { display: grid; grid-template-columns: repeat(2, minmax(0, 1fr)); gap: 7px; max-height: 290px; overflow-y: auto; }
@media (max-width: 640px) { .fc-ov-grid { grid-template-columns: 1fr; } }
.fc-ov-item {
  border: 1px solid var(--border); background: var(--surface-2); border-radius: 9px;
  padding: 8px 10px; cursor: pointer; text-align: left; font-size: 12.2px;
  display: flex; flex-direction: column; gap: 4px;
}
.fc-ov-item.cur { border-color: var(--accent); background: var(--accent-soft); }
.fc-ov-item-head { display: flex; justify-content: space-between; align-items: center; gap: 5px; }
.fc-ov-toggle {
  border: 1px solid var(--border); background: var(--surface); color: var(--text-2);
  border-radius: 999px; font-size: 10.5px; font-weight: 700; padding: 1px 7px; cursor: pointer;
}
.fc-ov-toggle.done { background: var(--ok-soft); color: var(--ok); border-color: var(--ok); }

/* Fixed Uniform Deck Stage (zero layout jump between short & long cards) */
.fc-deck-stage {
  position: relative;
  height: clamp(390px, 50vh, 470px);
  margin: 12px 0 14px;
  perspective: 1200px;
}
@media (max-width: 720px) {
  .fc-deck-stage { height: clamp(340px, 56dvh, 460px); }
}
.fc-deck-stage .fc-card-wrap {
  position: relative; z-index: 3; width: 100%; height: 100%; margin: 0;
  touch-action: pan-y; user-select: none; perspective: 1200px;
}
.fc-deck-stage .fc-card-wrap.is-returning { z-index: 5; }
.fc-deck-stage .fc-inner {
  width: 100%; height: 100%; min-height: 0;
  transition: transform 0.5s cubic-bezier(0.2, 0.82, 0.22, 1);
  transform-style: preserve-3d;
}
.fc-deck-stage .fc-inner.is-dragging,
.fc-deck-stage .fc-inner.is-settling { transition: none !important; }
.fc-deck-stage .fc-face {
  border-radius: 18px;
  border: 1px solid var(--border-strong);
  box-shadow: var(--shadow-lg);
  overflow: hidden;
  transition: box-shadow 0.2s;
}
.fc-deck-stage .fc-card-wrap:hover .fc-face {
  box-shadow: 0 16px 38px rgba(0, 0, 0, 0.16);
}
.fc-sheen {
  position: absolute; inset: 0; pointer-events: none;
  background: radial-gradient(circle at var(--fc-sheen-x, 50%) 30%, rgba(255,255,255,var(--fc-sheen, 0)), transparent 60%);
}
.fc-face-kicker {
  font-size: 12px; font-weight: 800; color: var(--accent-text);
  background: var(--accent-soft); padding: 3px 11px; border-radius: 999px; margin-bottom: 14px;
}
.fc-face-hint { font-size: 12px; color: var(--text-3); margin-top: 16px; }
.fc-back-head { font-size: 12px; font-weight: 800; color: var(--accent-text); margin-bottom: 8px; flex-shrink: 0; }
.fc-back-scroll { flex: 1; min-height: 0; width: 100%; overflow-y: auto; padding-right: 4px; }
.fc-deck-stage .fc-face.fc-back { min-height: 0; justify-content: flex-start; align-items: flex-start; }

/* Ghost Peel Layer for Dual-Layer Parallel Card Switching */
.fc-ghost-layer {
  position: absolute; inset: 0; z-index: 6; pointer-events: none;
  opacity: 0; visibility: hidden;
}
.fc-ghost-layer.is-active { visibility: visible; opacity: 1; }
.fc-ghost-layer.is-under { z-index: 1; }
.fc-ghost-card {
  width: 100%; height: 100%; border-radius: 18px;
  border: 1px solid var(--border-strong); background: var(--surface);
  box-shadow: var(--shadow-lg); padding: 24px 22px; overflow: hidden;
  display: flex; flex-direction: column; justify-content: center; align-items: center; text-align: center;
}
.fc-ghost-card.is-back {
  background: var(--surface-2); justify-content: flex-start; align-items: flex-start; text-align: left;
}
.fc-bottom-controls { display: flex; flex-wrap: wrap; justify-content: center; gap: 8px; }
.btn.fc-mastered-btn.active {
  background: var(--ok-soft); color: var(--ok); border-color: var(--ok);
}
.btn.fc-mastered-btn.active:hover {
  background: var(--ok-soft); color: var(--ok); border-color: var(--ok); filter: brightness(0.95);
}
"""
