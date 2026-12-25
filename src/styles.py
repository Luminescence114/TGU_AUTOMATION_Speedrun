# -*- coding: utf-8 -*-
"""ICN-aligned 8-theme CSS design system for Xigai v2.0.0."""

CSS_CONTENT = r"""
:root {
  --font-scale: 1;
  --sidebar-w: 268px;
  --topbar-h: 96px;
  --radius: 12px;

  /* Open-source CJK Font Stacks (with graceful local/system fallback) */
  --ff-default: "LXGW Neo XiHei", "HarmonyOS Sans SC", "MiSans", -apple-system, BlinkMacSystemFont, "PingFang SC", "Hiragino Sans GB", "Microsoft YaHei", "Segoe UI", Roboto, sans-serif;
  --ff-wenkai: "LXGW WenKai", "LXGW WenKai Screen", "Kaiti SC", "STKaiti", "KaiTi", serif;
  --ff-serif: "Noto Serif CJK", "Source Han Serif SC", "Songti SC", "STSong", "SimSun", serif;
  --ff-fangsong: "KingHwaOldSong", "Zhuque Fangsong (technical preview)", "STFangsong", "FangSong", serif;
  --ff-mono: "Maple Mono NF CN", "Sarasa Gothic SC", "JetBrains Mono", ui-monospace, SFMono-Regular, Menlo, Consolas, "Microsoft YaHei", monospace;
  --font-body: var(--ff-default);
  --font-mono: ui-monospace, SFMono-Regular, Menlo, Monaco, Consolas, monospace;

  /* 1. 绯红纸墨 (Default Light — matches ICN) */
  --bg: #faf7f5;
  --bg-subtle: #f3ede9;
  --surface: rgba(255, 255, 255, 0.88);
  --surface-solid: #ffffff;
  --surface-soft: #f8f4f1;
  --surface-2: #f5efeb;
  --border: #e7ddd6;
  --border-strong: #d5c5ba;
  --text: #27211e;
  --text-2: #5c504a;
  --muted: #7f7067;
  --text-3: #8a7b72;
  --accent: #b83b4a;
  --accent-bg: #fae9eb;
  --accent-soft: #fae9eb;
  --accent-text: #962836;
  --diff-accent: #5b5fc7;
  --diff-bg: rgba(91, 95, 199, 0.11);
  --diff-fg: #3e41a3;
  --diff-border: rgba(91, 95, 199, 0.28);
  --choice: #1d4ed8;
  --choice-bg: #eff6ff;
  --short: #0f766e;
  --short-bg: #edf9f6;
  --essay: #6d28d9;
  --essay-bg: #f5f3ff;
  --kw-bg: #fff2cc;
  --kw-fg: #7c4d00;
  --kw-border: #edd082;
  --ucloze-bg: #e9eeff;
  --ucloze-fg: #2b45a8;
  --ucloze-border: #99aef2;
  --tb-hl-bg: rgba(253, 224, 71, 0.48);
  --tb-hl-border: #eab308;
  --note-bg: #fef9ec;
  --note-border: #e09f2d;
  --sum-bg: #f5f7fb;
  --sum-border: #d0d8e4;
  --ok: #2f7d57;
  --ok-soft: #e6f5ed;
  --warn: #b45309;
  --warn-soft: #fef6e4;
  --err: #c4323b;
  --err-soft: #fde8e9;
  --shadow: 0 2px 10px rgba(39, 33, 30, 0.05);
  --shadow-lg: 0 12px 30px rgba(39, 33, 30, 0.14);
  --amb-1: rgba(236, 136, 154, 0.50);
  --amb-2: rgba(248, 188, 134, 0.48);
  --amb-3: rgba(188, 162, 238, 0.42);
  --search-dim-fg: rgba(100, 116, 139, 0.72);
}

/* 2. Flexoki 暖宣纸 */
html[data-theme="flexoki-light"] {
  --bg: #fffcf0; --bg-subtle: #f2f0e5; --surface: rgba(255, 254, 248, 0.88); --surface-solid: #fffef8; --surface-soft: #f6f4ea; --surface-2: #f3f0e4;
  --border: #e6e4d9; --border-strong: #cecdc3; --text: #100f0f; --text-2: #575653; --muted: #6f6e69; --text-3: #878580;
  --accent: #205ea6; --accent-bg: #e6eff9; --accent-soft: #e6eff9; --accent-text: #17467d;
  --diff-accent: #24837b; --diff-bg: rgba(36, 131, 123, 0.11); --diff-fg: #1c6660; --diff-border: rgba(36, 131, 123, 0.3);
  --choice: #205ea6; --choice-bg: #e6eff9; --short: #24837b; --short-bg: #e4f4f2; --essay: #5e409d; --essay-bg: #f0ebf9;
  --kw-bg: #faecc6; --kw-fg: #7c5600; --kw-border: #d0a215;
  --ok: #66800b; --ok-soft: #eff3df; --warn: #ad8301; --warn-soft: #fbf1d8; --err: #af3029; --err-soft: #f9e6e4;
  --note-bg: #fbf3dd; --note-border: #d0a215; --sum-bg: #f2f0e5; --sum-border: #dcdad0;
  --amb-1: rgba(116, 182, 236, 0.48); --amb-2: rgba(244, 202, 118, 0.50); --amb-3: rgba(122, 212, 196, 0.44);
}

/* 3. Vitesse 极简青雾 */
html[data-theme="vitesse-light"] {
  --bg: #f8faf9; --bg-subtle: #eef3f1; --surface: rgba(255, 255, 255, 0.88); --surface-solid: #ffffff; --surface-soft: #f3f7f5; --surface-2: #edf3f0;
  --border: #dde6e2; --border-strong: #c5d4ce; --text: #27322e; --text-2: #53645e; --muted: #6c7e77; --text-3: #7d8f88;
  --accent: #1c6b48; --accent-bg: #e3f3eb; --accent-soft: #e3f3eb; --accent-text: #145236;
  --diff-accent: #2e808f; --diff-bg: rgba(46, 128, 143, 0.11); --diff-fg: #21616e; --diff-border: rgba(46, 128, 143, 0.28);
  --choice: #296aa3; --choice-bg: #e6f0f8; --short: #1c6b48; --short-bg: #e3f3eb; --essay: #7c4d9b; --essay-bg: #f3ebf8;
  --kw-bg: #f9efd0; --kw-fg: #795508; --kw-border: #d9b65c;
  --ok: #1e754f; --ok-soft: #e3f4ec; --warn-soft: #faf3dc; --note-bg: #f8f3e3; --note-border: #cfa446; --sum-bg: #eef4f1; --sum-border: #d4e0da;
  --amb-1: rgba(108, 206, 166, 0.48); --amb-2: rgba(132, 196, 228, 0.46); --amb-3: rgba(196, 226, 148, 0.44);
}

/* 4. 极光晴岚 */
html[data-theme="aurora-mist"] {
  --bg: #f5f7fc; --bg-subtle: #ebeef8; --surface: rgba(255, 255, 255, 0.87); --surface-solid: #ffffff; --surface-soft: #f2f5fc; --surface-2: #edf1fb;
  --border: #dde3f2; --border-strong: #c5cfe8; --text: #252b3b; --text-2: #525c75; --muted: #6c7792; --text-3: #7e88a3;
  --accent: #4f6bed; --accent-bg: #e9eeff; --accent-soft: #e9eeff; --accent-text: #364fc7;
  --diff-accent: #7c5ce6; --diff-bg: rgba(124, 92, 230, 0.11); --diff-fg: #593cc0; --diff-border: rgba(124, 92, 230, 0.28);
  --choice: #3657d6; --choice-bg: #eaf0ff; --short: #1b8a6b; --short-bg: #e3f6f0; --essay: #7c5ce6; --essay-bg: #f0ebff;
  --kw-bg: #fef0c7; --kw-fg: #854d0e; --kw-border: #eab308;
  --ok: #1b8a6b; --ok-soft: #e3f6f0; --warn-soft: #fef5e0; --note-bg: #fef7e4; --note-border: #e5a928; --sum-bg: #eff2fa; --sum-border: #d5dcef;
  --amb-1: rgba(118, 156, 254, 0.50); --amb-2: rgba(190, 146, 254, 0.48); --amb-3: rgba(108, 224, 210, 0.44);
}

/* 5. Tokyo Night 东京夜色 (Default Dark) */
html[data-theme="tokyo-night"] {
  --bg: #161822; --bg-subtle: #11131b; --surface: rgba(31, 35, 53, 0.87); --surface-solid: #1f2335; --surface-soft: #24293e; --surface-2: #282e46;
  --border: #333957; --border-strong: #475078; --text: #d5ddf8; --text-2: #a9b4d9; --muted: #8c98c2; --text-3: #7c87ad;
  --accent: #7aa2f7; --accent-bg: rgba(122, 162, 247, 0.16); --accent-soft: rgba(122, 162, 247, 0.16); --accent-text: #9ec0ff;
  --diff-accent: #bb9af7; --diff-bg: rgba(187, 154, 247, 0.16); --diff-fg: #d2bbff; --diff-border: rgba(187, 154, 247, 0.36);
  --choice: #7aa2f7; --choice-bg: rgba(122, 162, 247, 0.15);
  --short: #73daca; --short-bg: rgba(115, 218, 202, 0.14);
  --essay: #bb9af7; --essay-bg: rgba(187, 154, 247, 0.15);
  --kw-bg: rgba(224, 175, 104, 0.18); --kw-fg: #f0c987; --kw-border: rgba(224, 175, 104, 0.45);
  --ucloze-bg: rgba(122, 162, 247, 0.18); --ucloze-fg: #b4cbff; --ucloze-border: rgba(122, 162, 247, 0.5);
  --tb-hl-bg: rgba(224, 175, 104, 0.25); --tb-hl-border: #e0af68;
  --note-bg: rgba(224, 175, 104, 0.11); --note-border: #e0af68;
  --sum-bg: rgba(38, 43, 66, 0.85); --sum-border: #3d4568;
  --ok: #9ece6a; --ok-soft: rgba(158, 206, 106, 0.14);
  --warn: #e0af68; --warn-soft: rgba(224, 175, 104, 0.13);
  --err: #f7768e; --err-soft: rgba(247, 118, 142, 0.16);
  --shadow: 0 4px 16px rgba(6, 8, 16, 0.38); --shadow-lg: 0 12px 34px rgba(4, 6, 14, 0.55);
  --amb-1: rgba(122, 162, 247, 0.40); --amb-2: rgba(187, 154, 247, 0.36); --amb-3: rgba(115, 218, 202, 0.32);
}

/* 6. Kanagawa 浮世夜浪 */
html[data-theme="kanagawa"] {
  --bg: #1c1c24; --bg-subtle: #16161d; --surface: rgba(38, 38, 50, 0.87); --surface-solid: #262632; --surface-soft: #2b2b39; --surface-2: #313142;
  --border: #3d3d52; --border-strong: #54546d; --text: #e2dec8; --text-2: #b9b49c; --muted: #9c9782; --text-3: #8c8875;
  --accent: #7e9cd8; --accent-bg: rgba(126, 156, 216, 0.17); --accent-soft: rgba(126, 156, 216, 0.17); --accent-text: #a2bdf0;
  --diff-accent: #957fb8; --diff-bg: rgba(149, 127, 184, 0.17); --diff-fg: #c6b4e2; --diff-border: rgba(149, 127, 184, 0.38);
  --choice: #7fb4ca; --choice-bg: rgba(127, 180, 202, 0.16);
  --short: #98bb6c; --short-bg: rgba(152, 187, 108, 0.15);
  --essay: #957fb8; --essay-bg: rgba(149, 127, 184, 0.16);
  --kw-bg: rgba(230, 195, 132, 0.18); --kw-fg: #ecd099; --kw-border: rgba(230, 195, 132, 0.45);
  --ucloze-bg: rgba(126, 156, 216, 0.18); --ucloze-fg: #b9cef2; --ucloze-border: rgba(126, 156, 216, 0.5);
  --tb-hl-bg: rgba(230, 195, 132, 0.25); --tb-hl-border: #e6c384;
  --note-bg: rgba(230, 195, 132, 0.11); --note-border: #e6c384;
  --sum-bg: rgba(46, 46, 61, 0.85); --sum-border: #484860;
  --ok: #98bb6c; --ok-soft: rgba(152, 187, 108, 0.14);
  --warn: #ffa066; --warn-soft: rgba(255, 160, 102, 0.14);
  --err: #e46876; --err-soft: rgba(228, 104, 118, 0.16);
  --shadow: 0 4px 16px rgba(8, 8, 14, 0.40); --shadow-lg: 0 12px 34px rgba(6, 6, 12, 0.56);
  --amb-1: rgba(126, 156, 216, 0.38); --amb-2: rgba(230, 195, 132, 0.30); --amb-3: rgba(149, 127, 184, 0.36);
}

/* 7. Rosé Pine 月夜玫瑰 */
html[data-theme="rosepine-moon"] {
  --bg: #201e30; --bg-subtle: #191726; --surface: rgba(42, 39, 63, 0.87); --surface-solid: #2a273f; --surface-soft: #302d48; --surface-2: #363250;
  --border: #444061; --border-strong: #5b557f; --text: #e6e4f7; --text-2: #b5b1cf; --muted: #9b96b8; --text-3: #8c88a8;
  --accent: #ea9a97; --accent-bg: rgba(234, 154, 151, 0.17); --accent-soft: rgba(234, 154, 151, 0.17); --accent-text: #f3b7b4;
  --diff-accent: #c4a7e7; --diff-bg: rgba(196, 167, 231, 0.17); --diff-fg: #dac4f5; --diff-border: rgba(196, 167, 231, 0.38);
  --choice: #9ccfd8; --choice-bg: rgba(156, 207, 216, 0.15);
  --short: #3e8fb0; --short-bg: rgba(62, 143, 176, 0.18);
  --essay: #c4a7e7; --essay-bg: rgba(196, 167, 231, 0.16);
  --kw-bg: rgba(246, 193, 119, 0.18); --kw-fg: #f8d199; --kw-border: rgba(246, 193, 119, 0.45);
  --ucloze-bg: rgba(196, 167, 231, 0.18); --ucloze-fg: #dec8f7; --ucloze-border: rgba(196, 167, 231, 0.5);
  --tb-hl-bg: rgba(246, 193, 119, 0.25); --tb-hl-border: #f6c177;
  --note-bg: rgba(246, 193, 119, 0.11); --note-border: #f6c177;
  --sum-bg: rgba(50, 46, 74, 0.85); --sum-border: #4d4770;
  --ok: #9ccfd8; --ok-soft: rgba(156, 207, 216, 0.14);
  --warn: #f6c177; --warn-soft: rgba(246, 193, 119, 0.13);
  --err: #eb6f92; --err-soft: rgba(235, 111, 146, 0.17);
  --shadow: 0 4px 16px rgba(10, 8, 20, 0.40); --shadow-lg: 0 12px 34px rgba(8, 6, 18, 0.56);
  --amb-1: rgba(234, 154, 151, 0.38); --amb-2: rgba(196, 167, 231, 0.38); --amb-3: rgba(156, 207, 216, 0.32);
}

/* 8. Flexoki 墨夜暖纸 */
html[data-theme="flexoki-dark"] {
  --bg: #121110; --bg-subtle: #0c0b0a; --surface: rgba(29, 28, 26, 0.88); --surface-solid: #1d1c1a; --surface-soft: #242220; --surface-2: #2a2825;
  --border: #3a3733; --border-strong: #524e48; --text: #dedcd1; --text-2: #b0ada2; --muted: #969288; --text-3: #858278;
  --accent: #da702c; --accent-bg: rgba(218, 112, 44, 0.17); --accent-soft: rgba(218, 112, 44, 0.17); --accent-text: #f0955a;
  --diff-accent: #3aa99f; --diff-bg: rgba(58, 169, 159, 0.17); --diff-fg: #6acdc4; --diff-border: rgba(58, 169, 159, 0.38);
  --choice: #4385be; --choice-bg: rgba(67, 133, 190, 0.16);
  --short: #3aa99f; --short-bg: rgba(58, 169, 159, 0.15);
  --essay: #8b7ec8; --essay-bg: rgba(139, 126, 200, 0.16);
  --kw-bg: rgba(208, 162, 21, 0.18); --kw-fg: #e6c252; --kw-border: rgba(208, 162, 21, 0.45);
  --ucloze-bg: rgba(67, 133, 190, 0.19); --ucloze-fg: #8abce6; --ucloze-border: rgba(67, 133, 190, 0.5);
  --tb-hl-bg: rgba(208, 162, 21, 0.25); --tb-hl-border: #d0a215;
  --note-bg: rgba(208, 162, 21, 0.11); --note-border: #d0a215;
  --sum-bg: rgba(36, 34, 32, 0.85); --sum-border: #43403a;
  --ok: #879a39; --ok-soft: rgba(135, 154, 57, 0.16);
  --warn: #d0a215; --warn-soft: rgba(208, 162, 21, 0.14);
  --err: #d14d41; --err-soft: rgba(209, 77, 65, 0.17);
  --shadow: 0 4px 16px rgba(0, 0, 0, 0.42); --shadow-lg: 0 12px 34px rgba(0, 0, 0, 0.60);
  --amb-1: rgba(218, 112, 44, 0.36); --amb-2: rgba(208, 162, 21, 0.32); --amb-3: rgba(58, 169, 159, 0.30);
}

/* ===== Double-Layer Animated Ambient Gradient Background (No reduced-motion freeze) ===== */
.ambient-bg {
  position: fixed;
  inset: 0;
  z-index: 0;
  pointer-events: none;
  overflow: hidden;
  contain: strict;
  background: linear-gradient(125deg, var(--bg) 0%, var(--amb-1) 24%, var(--bg) 48%, var(--amb-2) 74%, var(--amb-3) 100%);
  background-size: 320% 320%;
  animation: ambMeshFlow 10s ease-in-out infinite alternate;
}
.ambient-orb {
  position: absolute;
  border-radius: 50%;
  filter: blur(36px);
  -webkit-filter: blur(36px);
  opacity: 0.90;
  will-change: transform;
  backface-visibility: hidden;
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

/* ===== Base Reset ===== */
* { box-sizing: border-box; }
html { scroll-behavior: smooth; background: var(--bg); }
html.is-wheel-scrolling { scroll-behavior: auto !important; }
#fullscreen-btn.active {
  background: var(--accent-soft);
  color: var(--accent-text);
  border-color: var(--accent);
}
body.is-fullscreen .content { max-width: 1120px; }
body {
  margin: 0;
  position: relative;
  font-family: var(--font-body);
  background: transparent;
  color: var(--text);
  font-size: 14.5px;
  line-height: 1.72;
  -webkit-font-smoothing: antialiased;
  overflow-x: clip;
}
body.is-resizing, body.is-resizing * {
  cursor: col-resize !important;
  user-select: none !important;
  -webkit-user-select: none !important;
}

/* ===== Sticky Unified Topbar (ICN 3-col Desktop + 2-tier Mobile) ===== */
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
  max-width: 1480px;
  margin: 0 auto;
  padding: 8px 16px;
  display: flex;
  flex-direction: column;
  gap: 7px;
}
.topbar-row-top {
  display: grid;
  grid-template-columns: 1fr auto 1fr;
  grid-template-areas: "brand nav right";
  align-items: center;
  gap: 10px;
  width: 100%;
  min-width: 0;
}
.topbar-brand-wrap {
  grid-area: brand;
  justify-self: start;
  display: flex;
  align-items: center;
  gap: 8px;
  min-width: 0;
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
  font-size: 14px;
  flex-shrink: 0;
}
.brand-title-block { min-width: 0; }
.brand-title {
  font-size: 15px;
  font-weight: 800;
  line-height: 1.2;
  white-space: nowrap;
  overflow: hidden;
  text-overflow: ellipsis;
}
.brand-sub-mini {
  font-size: 11px;
  color: var(--muted);
  white-space: nowrap;
  overflow: hidden;
  text-overflow: ellipsis;
}
.nav-pills {
  position: relative;
  grid-area: nav;
  justify-self: center;
  display: flex;
  align-items: center;
  gap: 4px;
  background: var(--bg-subtle);
  padding: 3px;
  border-radius: 10px;
  border: 1px solid var(--border);
  min-width: 0;
}
.nav-pill-ink {
  position: absolute;
  top: 3px;
  bottom: 3px;
  left: 0;
  border-radius: 7px;
  background: var(--surface-solid);
  box-shadow: 0 2px 8px rgba(0, 0, 0, 0.09);
  pointer-events: none;
  z-index: 0;
  opacity: 0;
  transform: translateX(0);
  width: 0;
  transition: transform 0.34s cubic-bezier(0.22, 1.08, 0.36, 1), width 0.30s cubic-bezier(0.22, 1, 0.36, 1), opacity 0.16s ease;
}
html[data-motion="enhanced"] .nav-pill-ink.ready { opacity: 1; }
html[data-motion="default"] .nav-pill-ink { display: none; }
.nav-tab {
  position: relative;
  z-index: 1;
  border: none;
  background: transparent;
  color: var(--text-2);
  font-family: inherit;
  font-size: 13px;
  font-weight: 700;
  padding: 6px 13px;
  border-radius: 7px;
  cursor: pointer;
  white-space: nowrap;
  transition: background 0.15s, color 0.18s, box-shadow 0.15s;
}
.nav-tab:hover { color: var(--text); }
.nav-tab.active {
  background: var(--surface-solid);
  color: var(--accent-text);
  box-shadow: 0 1px 4px rgba(0, 0, 0, 0.08);
}
html[data-motion="enhanced"] .nav-pills.has-ink .nav-tab.active {
  background: transparent;
  box-shadow: none;
}
.topbar-row-right {
  grid-area: right;
  justify-self: end;
  display: inline-flex;
  align-items: center;
  gap: 7px;
  flex-shrink: 0;
}

/* Minimalist Typographic Clock (Zero pill/background) */
.live-clock {
  display: inline-flex;
  flex-direction: column;
  align-items: flex-end;
  justify-content: center;
  line-height: 1.12;
  white-space: nowrap;
  user-select: none;
  font-variant-numeric: tabular-nums;
  margin-right: 3px;
}
.clk-time {
  display: inline-flex;
  align-items: baseline;
  font-family: var(--font-mono);
  font-size: 14px;
  font-weight: 800;
  letter-spacing: 0.3px;
  color: var(--text);
}
.clk-colon { color: var(--accent); margin: 0 1px; animation: clkBlink 1.8s ease-in-out infinite; }
.clk-sec { font-size: 10px; font-weight: 700; color: var(--text-3); margin-left: 2px; }
.clk-date { font-size: 10px; font-weight: 600; color: var(--text-3); margin-top: 1px; }
@keyframes clkBlink { 0%, 100% { opacity: 1; } 50% { opacity: 0.32; } }

.icon-btn {
  width: 31px;
  height: 31px;
  border: 1px solid var(--border);
  background: transparent;
  color: var(--text-2);
  border-radius: 8px;
  cursor: pointer;
  display: grid;
  place-items: center;
  padding: 0;
  font-size: 14.5px;
  flex-shrink: 0;
  transition: border-color 0.15s, color 0.15s, background 0.15s;
}
.icon-btn:hover { border-color: var(--accent); color: var(--accent-text); background: var(--accent-soft); }
.icon-btn.active { background: var(--accent-soft); color: var(--accent-text); border-color: var(--accent); }
.topbar-toggle-btn svg { transition: transform 0.22s ease; }
.topbar.is-compact .topbar-toggle-btn svg { transform: rotate(180deg); }
.topbar.is-compact .topbar-inner { padding: 6px 14px; gap: 0; }
.topbar.is-compact .toolbar-right { display: none; }
.topbar.view-non-study .toolbar-right,
.topbar.view-non-study .topbar-toggle-btn { display: none !important; }
.topbar.view-non-study .topbar-inner { padding: 6px 14px; gap: 0; }

/* Desktop Topbar Row 2 direct font controls */
.tb-font-select {
  border: 1px solid var(--border);
  background: var(--surface-2);
  color: var(--text);
  font-family: inherit;
  font-size: 12px;
  font-weight: 600;
  padding: 4px 7px;
  border-radius: 8px;
  cursor: pointer;
  max-width: 140px;
}
.tb-font-select:hover, .tb-font-select:focus { border-color: var(--accent); outline: none; }
.tb-font-group { border-radius: 8px; border-color: var(--border); }
.tb-font-group .font-btn, .tb-font-group .font-pct { padding: 4px 7px; font-size: 12px; }
.tb-font-group .font-pct { min-width: 44px; }

/* Wide-Screen Landscape Expandable Search Capsule in Topbar Row 2 (v2.5.0) */
.tb-wide-only { display: none; }
.tb-search-box {
  align-items: center;
  gap: 5px;
  height: 28px;
  width: 112px;
  padding: 0 7px;
  border: 1px solid var(--border);
  border-radius: 99px;
  background: var(--surface-2);
  cursor: pointer;
  overflow: hidden;
  flex-shrink: 0;
  transition: border-color 0.16s, background 0.16s, box-shadow 0.16s;
}
html[data-motion="enhanced"] .tb-search-box {
  transition: width 0.3s cubic-bezier(0.22, 1, 0.36, 1), border-color 0.16s, background 0.16s, box-shadow 0.16s;
}
.tb-search-box:hover { border-color: var(--accent); }
.tb-search-box.is-open,
.tb-search-box.has-query {
  width: 256px;
  background: var(--surface-solid);
  border-color: var(--accent);
  box-shadow: 0 0 0 2.5px var(--accent-soft);
  cursor: text;
}
.tb-search-trigger {
  border: none;
  background: none;
  padding: 0;
  font-size: 12.5px;
  line-height: 1;
  cursor: pointer;
  flex-shrink: 0;
  color: var(--text-2);
}
.tb-search-input {
  flex: 1;
  min-width: 0;
  width: 100%;
  border: none;
  outline: none;
  background: transparent;
  color: var(--text);
  font-family: inherit;
  font-size: 12px;
  padding: 0;
}
.tb-search-input::placeholder { color: var(--muted); }
.tb-search-cnt {
  display: none;
  font-size: 10.5px;
  font-weight: 700;
  color: var(--muted);
  background: var(--bg-subtle);
  padding: 1px 6px;
  border-radius: 99px;
  white-space: nowrap;
  flex-shrink: 0;
  font-variant-numeric: tabular-nums;
}
.tb-search-box.is-open .tb-search-cnt,
.tb-search-box.has-query .tb-search-cnt { display: inline-block; }
.tb-search-clear {
  border: none;
  background: none;
  color: var(--muted);
  font-size: 14px;
  line-height: 1;
  padding: 0 2px;
  cursor: pointer;
  flex-shrink: 0;
}
.tb-search-clear:hover { color: var(--accent-text); }
.tb-search-clear[hidden] { display: none !important; }
@media (min-width: 1200px) {
  .tb-wide-only { display: inline-flex; }
  .control-deck .search-row { display: none; }
}

/* Secondary Action Row */
.toolbar-right {
  width: 100%;
  display: flex;
  flex-wrap: wrap;
  align-items: center;
  justify-content: center;
  gap: 6px;
  padding-top: 2px;
  border-top: 1px solid color-mix(in srgb, var(--border) 65%, transparent);
}
.tb-divider {
  width: 1px;
  height: 18px;
  background: var(--border);
  margin: 0 2px;
  flex-shrink: 0;
}

/* ===== Shared Buttons & Controls ===== */
.btn, .ctrl-btn {
  appearance: none;
  border: 1px solid var(--border);
  background: var(--surface-2);
  color: var(--text);
  font-family: inherit;
  font-size: 12.5px;
  font-weight: 600;
  padding: 4px 10px;
  border-radius: 8px;
  cursor: pointer;
  display: inline-flex;
  align-items: center;
  gap: 4px;
  white-space: nowrap;
  transition: background 0.15s, border-color 0.15s, color 0.15s;
}
.btn:hover, .ctrl-btn:hover { border-color: var(--accent); color: var(--accent-text); }
.btn.active, .ctrl-btn.active, .btn-primary {
  background: var(--accent);
  color: #fff;
  border-color: var(--accent);
}
.btn.active:hover, .ctrl-btn.active:hover, .btn-primary:hover { filter: brightness(1.06); color: #fff; }
.btn:disabled, .ctrl-btn:disabled { opacity: 0.45; cursor: not-allowed; }
.btn-primary { padding: 6px 14px; font-size: 13px; border-radius: 8px; font-weight: 600; cursor: pointer; }
.btn-secondary {
  border: 1px solid var(--border-strong);
  background: var(--surface-soft);
  color: var(--text);
  font-family: inherit;
  font-size: 13px;
  font-weight: 600;
  padding: 6px 13px;
  border-radius: 8px;
  cursor: pointer;
  transition: border-color 0.15s, color 0.15s;
}
.btn-secondary:hover { border-color: var(--accent); color: var(--accent-text); }
.btn-danger {
  background: var(--err-soft);
  color: var(--err);
  border: 1px solid color-mix(in srgb, var(--err) 40%, transparent);
  border-radius: 8px;
  padding: 6px 12px;
  font-size: 12.5px;
  font-weight: 600;
  cursor: pointer;
}
.btn-sm { padding: 3px 8px; font-size: 12px; border-radius: 7px; }

.seg {
  display: inline-flex;
  background: var(--bg-subtle);
  border: 1px solid var(--border);
  border-radius: 9px;
  padding: 2px;
  gap: 2px;
}
.seg-btn {
  border: none;
  background: transparent;
  padding: 3px 10px;
  border-radius: 7px;
  font-family: inherit;
  font-size: 12.5px;
  font-weight: 700;
  color: var(--text-2);
  cursor: pointer;
  white-space: nowrap;
  transition: background 0.15s, color 0.15s;
}
.seg-btn:hover { color: var(--text); }
.seg-btn.active {
  background: var(--accent);
  color: #fff;
  box-shadow: 0 1px 3px rgba(0, 0, 0, 0.1);
}

/* ===== Main Shell & Resizable Transparent-Edge Sidebar (v2.4.0) ===== */
.shell {
  position: relative;
  display: grid;
  grid-template-columns: var(--sidebar-w) minmax(0, 1fr);
  min-height: calc(100vh - var(--topbar-h));
  max-width: 1520px;
  margin: 0 auto;
}
html[data-motion="enhanced"] .shell {
  transition: grid-template-columns 0.34s cubic-bezier(0.22, 1, 0.36, 1);
}
body.is-resizing .shell,
body.is-resizing .sidebar {
  transition: none !important;
}
body.sidebar-collapsed .shell,
body.sidebar-auto-hidden .shell { grid-template-columns: 0px minmax(0, 1fr); }
body.sidebar-collapsed .sidebar,
body.sidebar-auto-hidden .sidebar {
  opacity: 0;
  pointer-events: none;
  transform: translateX(-18px);
  overflow: hidden;
  border-right-color: transparent;
}
html[data-motion="default"] body.sidebar-collapsed .sidebar,
html[data-motion="default"] body.sidebar-auto-hidden .sidebar {
  display: none;
}

.sidebar {
  position: sticky;
  top: var(--topbar-h);
  height: calc(100vh - var(--topbar-h));
  background: linear-gradient(
    90deg,
    transparent 0%,
    color-mix(in srgb, var(--surface) 42%, transparent) 12px,
    color-mix(in srgb, var(--surface) 88%, transparent) 28px,
    var(--surface) calc(100% - 10px),
    color-mix(in srgb, var(--surface) 80%, transparent) 100%
  );
  backdrop-filter: blur(10px);
  -webkit-backdrop-filter: blur(10px);
  border-right: 1px solid color-mix(in srgb, var(--border) 75%, transparent);
  display: flex;
  flex-direction: column;
  z-index: 25;
  min-width: 0;
}
.sidebar::before {
  content: "";
  position: absolute;
  top: 0;
  bottom: 0;
  left: -30px;
  width: 30px;
  background: linear-gradient(90deg, transparent 0%, color-mix(in srgb, var(--surface) 22%, transparent) 100%);
  pointer-events: none;
}
html[data-motion="enhanced"] .sidebar {
  transition: opacity 0.24s ease, transform 0.34s cubic-bezier(0.22, 1, 0.36, 1), border-color 0.24s ease;
}
.sidebar-scroll {
  flex: 1;
  overflow-y: auto;
  padding: 14px 12px 28px 18px;
  display: flex;
  flex-direction: column;
  gap: 11px;
  scrollbar-width: thin;
  -webkit-mask-image: linear-gradient(180deg, transparent 0, #000 14px, #000 calc(100% - 22px), transparent 100%);
  mask-image: linear-gradient(180deg, transparent 0, #000 14px, #000 calc(100% - 22px), transparent 100%);
}
.sidebar-resizer {
  position: absolute;
  top: 0;
  right: -4px;
  bottom: 0;
  width: 8px;
  cursor: col-resize;
  z-index: 35;
  touch-action: none;
}
.sidebar-resizer::after {
  content: "";
  position: absolute;
  top: 12px;
  bottom: 12px;
  left: 3px;
  width: 2px;
  border-radius: 2px;
  background: transparent;
  transition: background 0.15s ease;
}
.sidebar-resizer:hover::after,
.sidebar-resizer:focus-visible::after,
body.is-resizing .sidebar-resizer::after {
  background: var(--accent);
}

.sidebar-head-row {
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 6px;
  padding: 0 2px 8px;
  border-bottom: 1px solid var(--border);
  min-width: 0;
}
.sidebar-head-main { min-width: 0; flex: 1; }
.sidebar-head-title { font-size: 13px; font-weight: 800; color: var(--text); white-space: nowrap; overflow: hidden; text-overflow: ellipsis; }
.sidebar-head-sub { font-size: 10.8px; color: var(--muted); white-space: nowrap; overflow: hidden; text-overflow: ellipsis; }
.sidebar-head-actions { display: inline-flex; align-items: center; gap: 4px; flex-shrink: 0; }
.sidebar-mini-btn {
  border: 1px solid var(--border);
  background: var(--surface-2);
  color: var(--text-2);
  border-radius: 6px;
  padding: 2px 6.5px;
  font-size: 11px;
  cursor: pointer;
  flex-shrink: 0;
  white-space: nowrap;
}
.sidebar-mini-btn:hover { color: var(--accent-text); border-color: var(--accent); }

/* Live current-location pill inside sidebar */
.sidebar-loc-pill {
  width: 100%;
  display: flex;
  align-items: center;
  gap: 5px;
  margin-bottom: 6px;
  padding: 5px 8px;
  border-radius: 8px;
  border: 1px solid color-mix(in srgb, var(--accent) 30%, transparent);
  background: color-mix(in srgb, var(--accent-soft) 72%, var(--surface-solid));
  color: var(--accent-text);
  font-family: inherit;
  font-size: 11.4px;
  font-weight: 700;
  text-align: left;
  cursor: pointer;
  transition: border-color 0.15s, background 0.15s, transform 0.15s;
}
.sidebar-loc-pill[hidden] { display: none !important; }
.sidebar-loc-pill:hover { border-color: var(--accent); background: var(--accent-soft); }
.sidebar-loc-pill .loc-pin { flex-shrink: 0; font-size: 11px; }
.sidebar-loc-pill .loc-txt {
  flex: 1;
  min-width: 0;
  white-space: nowrap;
  overflow: hidden;
  text-overflow: ellipsis;
}

/* Progress Card */
.prog-card {
  background: var(--surface-soft);
  border: 1px solid var(--border);
  border-radius: 10px;
  padding: 9px 11px;
}
.prog-row { display: flex; justify-content: space-between; font-size: 12px; margin-bottom: 6px; color: var(--muted); }
.prog-row strong { color: var(--text); }
.prog-track { height: 6px; background: var(--border); border-radius: 99px; overflow: hidden; }
.prog-bar { height: 100%; width: 0%; background: var(--accent); transition: width 0.22s ease; border-radius: 99px; }
.prog-foot { display: flex; justify-content: space-between; margin-top: 5px; font-size: 11px; color: var(--muted); }
.text-btn { background: none; border: none; padding: 0; color: var(--muted); cursor: pointer; font-size: 11px; text-decoration: underline; }
.text-btn:hover { color: var(--accent-text); }

/* Legend */
.legend-box {
  background: var(--surface-soft);
  border: 1px solid var(--border);
  border-radius: 10px;
  padding: 8px 10px;
  font-size: 11.5px;
  color: var(--muted);
  display: flex;
  flex-direction: column;
  gap: 5px;
}
.legend-row { display: flex; align-items: center; gap: 6px; flex-wrap: wrap; }

/* Sidebar Nav Links + Expandable Chapter Question Tree + Full-Title Hover Tooltip */
.nav-group-title { font-size: 11px; font-weight: 700; color: var(--muted); padding: 2px 6px 4px; letter-spacing: 0.03em; }
.nav-list { list-style: none; margin: 0; padding: 0; display: flex; flex-direction: column; gap: 2px; }
.nav-ch-item { display: flex; flex-direction: column; gap: 2px; }
.nav-ch-row { display: flex; align-items: center; gap: 2px; min-width: 0; }
.nav-exp-btn {
  width: 22px;
  height: 26px;
  border: none;
  background: transparent;
  color: var(--muted);
  font-size: 11px;
  border-radius: 6px;
  cursor: pointer;
  display: inline-flex;
  align-items: center;
  justify-content: center;
  flex-shrink: 0;
  padding: 0;
  transition: transform 0.16s ease, background 0.14s, color 0.14s;
}
.nav-exp-btn:hover { background: var(--surface-2); color: var(--accent-text); }
.nav-exp-btn.open { transform: rotate(90deg); color: var(--accent-text); }
html[data-motion="enhanced"] .nav-exp-btn {
  transition: transform 0.28s cubic-bezier(0.22, 1.18, 0.36, 1), background 0.14s, color 0.14s;
}
.nav-link {
  display: flex;
  align-items: center;
  gap: 6px;
  padding: 5.5px 7px;
  border-radius: 8px;
  text-decoration: none;
  color: var(--text);
  font-size: 12.5px;
  transition: background 0.14s, color 0.14s;
  min-width: 0;
  flex: 1;
}
.nav-link:hover { background: var(--surface-2); }
.nav-link.active { background: var(--accent-soft); color: var(--accent-text); font-weight: 700; }
.nav-num { font-size: 11px; color: var(--muted); flex-shrink: 0; min-width: 38px; font-weight: 600; }
.nav-link.active .nav-num { color: var(--accent-text); }
.nav-title { white-space: nowrap; overflow: hidden; text-overflow: ellipsis; flex: 1; min-width: 0; }
.nav-cnt {
  font-size: 10.5px;
  color: var(--muted);
  background: var(--bg-subtle);
  padding: 1px 6px;
  border-radius: 99px;
  flex-shrink: 0;
  font-variant-numeric: tabular-nums;
}
.nav-link.active .nav-cnt { background: var(--surface-solid); color: var(--accent-text); }
.nav-sub-list {
  list-style: none;
  margin: 0 0 4px 12px;
  padding: 2px 0 2px 8px;
  border-left: 1.5px solid var(--border-strong);
  display: flex;
  flex-direction: column;
  gap: 2px;
}
.nav-sub-list[hidden] { display: none !important; }
.nav-sub-btn {
  width: 100%;
  border: none;
  background: transparent;
  color: var(--text-2);
  font-family: inherit;
  font-size: 11.8px;
  text-align: left;
  padding: 4px 6px;
  border-radius: 6px;
  cursor: pointer;
  display: flex;
  align-items: center;
  gap: 5px;
  min-width: 0;
  transition: background 0.12s, color 0.12s;
}
.nav-sub-btn:hover { background: var(--surface-2); color: var(--text); }
.nav-sub-btn.active { background: var(--accent-soft); color: var(--accent-text); font-weight: 600; }
.nav-sub-dot {
  width: 6px;
  height: 6px;
  border-radius: 99px;
  background: var(--border-strong);
  flex-shrink: 0;
}
.nav-sub-btn.done .nav-sub-dot { background: var(--ok); }
.nav-sub-btn.done .nav-sub-title { color: var(--muted); }
.nav-sub-type {
  font-size: 9.5px;
  font-weight: 700;
  padding: 0 4px;
  border-radius: 4px;
  flex-shrink: 0;
  line-height: 1.45;
}
.nav-sub-type.t-choice { background: var(--choice-bg); color: var(--choice); }
.nav-sub-type.t-short { background: var(--short-bg); color: var(--short); }
.nav-sub-type.t-essay { background: var(--essay-bg); color: var(--essay); }
.nav-sub-type.t-hw { background: var(--diff-bg); color: var(--diff-fg); }
.nav-sub-title {
  flex: 1;
  min-width: 0;
  white-space: nowrap;
  overflow: hidden;
  text-overflow: ellipsis;
}

.nav-tooltip {
  position: fixed;
  z-index: 120;
  pointer-events: none;
  max-width: min(360px, 46vw);
  padding: 7px 11px;
  border-radius: 9px;
  background: var(--surface-solid);
  border: 1px solid var(--border-strong);
  box-shadow: var(--shadow-lg);
  color: var(--text);
  font-size: 12.5px;
  line-height: 1.45;
  display: flex;
  align-items: center;
  gap: 8px;
}
.nav-tooltip[hidden] { display: none !important; }
.search-recent-pop {
  position: fixed;
  z-index: 92;
  min-width: 256px;
  max-width: min(420px, calc(100vw - 20px));
  background: var(--surface-solid);
  border: 1px solid var(--border-strong);
  border-radius: 12px;
  box-shadow: 0 12px 30px rgba(0, 0, 0, 0.14);
  padding: 9px 10px;
}
.search-recent-pop[hidden] { display: none !important; }
.sr-head {
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 8px;
  margin-bottom: 7px;
  font-size: 11.5px;
  font-weight: 700;
  color: var(--muted);
}
.sr-clear-btn {
  border: none;
  background: none;
  color: var(--muted);
  font-family: inherit;
  font-size: 11px;
  font-weight: 600;
  padding: 1px 4px;
  border-radius: 4px;
  cursor: pointer;
}
.sr-clear-btn:hover { color: var(--err); background: var(--err-soft); }
.sr-chips {
  display: flex;
  flex-wrap: wrap;
  gap: 6px;
}
.sr-chip {
  display: inline-flex;
  align-items: center;
  gap: 4px;
  max-width: 100%;
  border: 1px solid var(--border);
  background: var(--surface-soft);
  color: var(--text-2);
  border-radius: 99px;
  padding: 2px 6px 2px 9px;
  font-size: 12px;
  line-height: 1.45;
  cursor: pointer;
  transition: border-color 0.14s, background 0.14s, color 0.14s;
}
.sr-chip:hover {
  border-color: var(--accent);
  background: var(--accent-soft);
  color: var(--accent-text);
}
.sr-chip-txt {
  max-width: 180px;
  overflow: hidden;
  text-overflow: ellipsis;
  white-space: nowrap;
}
.sr-del {
  border: none;
  background: none;
  color: var(--muted);
  font-size: 13px;
  line-height: 1;
  padding: 0 2px;
  border-radius: 99px;
  cursor: pointer;
}
.sr-del:hover { color: var(--err); }
.sr-empty {
  font-size: 11.5px;
  color: var(--muted);
  padding: 2px 2px 1px;
}
.nav-tooltip-cnt {
  flex-shrink: 0;
  font-size: 11px;
  font-weight: 700;
  padding: 1px 6px;
  border-radius: 99px;
  background: var(--accent-soft);
  color: var(--accent-text);
  font-variant-numeric: tabular-nums;
}

/* ===== Main Content & View Panes ===== */
.main { position: relative; z-index: 1; min-width: 0; display: flex; flex-direction: column; }
.content {
  max-width: 1040px;
  width: 100%;
  margin: 0 auto;
  padding: 16px 20px 76px;
}
.view-pane { display: none; }
.view-pane.active { display: block; }

/* ===== Unified Control Deck (Search + Filters) ===== */
.control-deck {
  background: var(--surface);
  border: 1px solid var(--border);
  border-radius: 14px;
  padding: 11px 14px;
  margin-bottom: 14px;
  box-shadow: var(--shadow);
  display: flex;
  flex-direction: column;
  gap: 9px;
}
.search-row {
  display: flex;
  align-items: center;
  gap: 8px;
  flex-wrap: wrap;
}
.search-wrap { position: relative; flex: 1; min-width: 200px; display: flex; align-items: center; }
.search-input {
  width: 100%;
  border: 1px solid var(--border-strong);
  background: var(--surface-solid);
  color: var(--text);
  font-family: inherit;
  font-size: 13.5px;
  padding: 7px 30px 7px 12px;
  border-radius: 9px;
  outline: none;
  transition: border-color 0.15s, box-shadow 0.15s;
}
.search-input:focus { border-color: var(--accent); box-shadow: 0 0 0 3px var(--accent-soft); }
.search-clear {
  position: absolute; right: 8px; border: none; background: none; color: var(--muted);
  cursor: pointer; font-size: 16px; display: none; padding: 0 3px; line-height: 1;
}
.search-clear.show { display: inline; }
.match-count {
  font-size: 12px;
  font-weight: 700;
  color: var(--text-2);
  background: var(--bg-subtle);
  padding: 4px 10px;
  border-radius: 99px;
  white-space: nowrap;
  font-variant-numeric: tabular-nums;
}
.search-status-bar {
  display: none;
  align-items: center;
  justify-content: space-between;
  gap: 8px;
  padding: 6px 11px;
  border-radius: 8px;
  background: var(--accent-soft);
  border: 1px solid var(--border);
  font-size: 12.5px;
  font-weight: 600;
  color: var(--accent-text);
}
.search-status-bar.show { display: flex; }
.search-status-actions {
  display: inline-flex;
  align-items: center;
  gap: 6px;
  flex-shrink: 0;
}
.search-results-list {
  display: flex;
  flex-direction: column;
  gap: 12px;
}
.search-results-list[hidden] { display: none !important; }
#search-results-list .card {
  cursor: pointer;
  transition: border-color 0.16s ease, box-shadow 0.16s ease;
}
#search-results-list .card:hover {
  border-color: color-mix(in srgb, var(--accent) 45%, var(--border-strong));
  box-shadow: 0 5px 16px rgba(0, 0, 0, 0.08);
}
#search-results-list .card .user-memo-editor,
#search-results-list .card [contenteditable="true"] {
  cursor: text;
}
#search-results-list .card button,
#search-results-list .card .act-btn,
#search-results-list .card .chk,
#search-results-list .card .star-btn,
#search-results-list .card .search-more-bar {
  cursor: pointer;
}
#search-results-list .card-top {
  cursor: pointer;
  border-radius: 8px;
  padding: 2px 4px;
  margin: -2px -4px 6px;
  transition: background-color 0.16s ease;
}
#search-results-list .card-top:hover {
  background: color-mix(in srgb, var(--accent-soft) 45%, transparent);
}
/* Search Focus & Collapsed Mode (v2.10.0) */
.card.is-search-card.is-search-collapsed:not(.search-full-reveal) .card-title::before {
  transform: rotate(-90deg);
}
.card.is-search-card.is-search-collapsed:not(.search-full-reveal):not(.is-blind) .brief-body {
  display: none;
}
.card.is-search-card.is-search-collapsed:not(.search-full-reveal):not(.search-reveal-detail) .detail-body {
  display: none;
}
.card.is-search-card.is-search-collapsed:not(.search-full-reveal):not(.search-reveal-viz) .logic-viz {
  display: none;
}
.card.is-search-card.is-search-collapsed:not(.search-full-reveal):not(.search-reveal-summary) .summary-drawer {
  display: none;
}
.card.is-search-card.is-search-collapsed:not(.search-full-reveal):not(.search-reveal-memo) .user-memo-box {
  display: none;
}
.card.is-search-card.is-search-collapsed:not(.search-full-reveal):not(.is-blind):not(.search-reveal-detail):not(.search-reveal-viz):not(.search-reveal-summary):not(.search-reveal-memo) .card-top {
  margin-bottom: 0;
}
.card.is-search-card.is-search-focused:not(.search-full-reveal):not(.s-has-brief-hit):not(.is-blind) .brief-body {
  display: none;
}
.card.is-search-card.is-search-focused:not(.search-full-reveal):not(.s-has-detail-hit):not(.search-reveal-detail) .detail-body {
  display: none;
}
.card.is-search-card.is-search-focused:not(.search-full-reveal):not(.s-has-viz-hit):not(.search-reveal-viz) .logic-viz {
  display: none;
}
.card.is-search-card.is-search-focused:not(.search-full-reveal):not(.s-has-summary-hit):not(.search-reveal-summary) .summary-drawer {
  display: none;
}
.card.is-search-card.is-search-focused:not(.search-full-reveal):not(.s-has-memo-hit):not(.search-reveal-memo) .user-memo-box {
  display: none;
}
.card.is-search-card.is-search-focused.s-has-detail-hit:not(.force-close) .detail-body,
.card.is-search-card.search-reveal-detail .detail-body,
.card.is-search-card.search-full-reveal .detail-body {
  display: block;
}
.card.is-search-card.force-close:not(.search-reveal-detail):not(.search-full-reveal) .detail-body {
  display: none !important;
}
.card.is-search-card.is-search-focused.s-has-viz-hit .logic-viz,
.card.is-search-card.search-reveal-viz .logic-viz {
  display: block;
}
.card.is-search-card.is-search-focused.s-has-summary-hit .summary-drawer,
.card.is-search-card.search-reveal-summary .summary-drawer {
  display: flex;
  align-items: baseline;
  gap: 8px;
  flex-wrap: wrap;
}
.card.is-search-card.is-search-focused.s-has-memo-hit .user-memo-box,
.card.is-search-card.search-reveal-memo .user-memo-box {
  display: block;
}
.card.is-search-card.is-search-focused:not(.search-full-reveal):not(.is-blind) .s-nonhit-hide {
  display: none !important;
}
/* Dim surrounding non-match text via color only (NEVER parent opacity!) so mark.search-hl stays vivid */
.card.is-search-card:not(.search-full-reveal) .s-hit-block {
  color: var(--search-dim-fg);
  border-left: 2.5px solid rgba(2, 132, 199, 0.72);
  padding: 4px 8px;
  border-radius: 5px;
  background: rgba(14, 165, 233, 0.05);
}
.card.is-search-card:not(.search-full-reveal) .s-hit-block .kw,
.card.is-search-card:not(.search-full-reveal) .s-hit-block .tb-hl,
.card.is-search-card:not(.search-full-reveal) .s-hit-block .diff-hl,
.card.is-search-card:not(.search-full-reveal) .s-hit-block .u-cloze {
  color: var(--search-dim-fg);
  background: color-mix(in srgb, var(--bg-subtle) 58%, transparent);
  border-bottom-color: var(--border);
  font-weight: 500;
}
.card.is-search-card.s-has-title-hit:not(.search-full-reveal) .card-title {
  color: var(--text-2);
}
.search-more-bar {
  display: inline-flex;
  align-items: center;
  justify-content: center;
  gap: 5px;
  margin-top: 8px;
  width: 100%;
  padding: 5px 10px;
  border-radius: 8px;
  border: 1px dashed var(--border-strong);
  background: color-mix(in srgb, var(--surface-soft) 72%, transparent);
  color: var(--muted);
  font-family: inherit;
  font-size: 11.5px;
  font-weight: 600;
  transition: background-color 0.16s ease, border-color 0.16s ease, color 0.16s ease;
}
.search-more-bar:hover {
  border-color: var(--accent);
  color: var(--accent-text);
  background: color-mix(in srgb, var(--accent-soft) 55%, transparent);
}
.search-rank-badge {
  display: inline-flex;
  align-items: center;
  gap: 4px;
  font-size: 11px;
  font-weight: 700;
  padding: 2px 7px;
  border-radius: 99px;
  white-space: nowrap;
  border: 1px solid var(--border);
  background: var(--surface-soft);
  color: var(--text-2);
  cursor: pointer;
}
.search-rank-badge.is-direct {
  background: var(--ok-soft);
  border-color: color-mix(in srgb, var(--ok) 38%, transparent);
  color: var(--ok);
}
.search-rank-badge.is-meta {
  background: rgba(14, 165, 233, 0.10);
  border-color: rgba(2, 132, 199, 0.34);
  color: #0369a1;
}
html[data-mode="dark"] .search-rank-badge.is-meta {
  background: rgba(56, 189, 248, 0.15);
  border-color: rgba(56, 189, 248, 0.42);
  color: #bae6fd;
}
.search-rank-badge.is-fuzzy {
  background: var(--surface-soft);
  border-color: var(--border-strong);
  color: var(--muted);
}
.search-rank-badge mark.search-hl {
  padding: 0 2px;
  border-width: 1px;
}
mark.search-hl {
  display: inline;
  vertical-align: baseline;
  font-weight: 700;
  box-decoration-break: clone;
  -webkit-box-decoration-break: clone;
  opacity: 1;
  background: rgba(14, 165, 233, 0.22);
  color: #0369a1;
  padding: 0 3px;
  border-radius: 4px;
  border: 1.5px solid rgba(2, 132, 199, 0.72);
  box-shadow: 0 1px 4px rgba(2, 132, 199, 0.16);
}
mark.search-hl.is-fuzzy {
  background: rgba(99, 102, 241, 0.13);
  color: #4338ca;
  border: 1px dashed rgba(99, 102, 241, 0.65);
  box-shadow: none;
}
html[data-mode="dark"] {
  --search-dim-fg: rgba(148, 163, 184, 0.68);
}
html[data-mode="dark"] mark.search-hl {
  background: rgba(56, 189, 248, 0.24);
  color: #e0f2fe;
  border: 1.5px solid rgba(56, 189, 248, 0.80);
  box-shadow: 0 1px 5px rgba(56, 189, 248, 0.20);
}
html[data-mode="dark"] mark.search-hl.is-fuzzy {
  background: rgba(129, 140, 248, 0.20);
  color: #e0e7ff;
  border: 1px dashed rgba(165, 180, 252, 0.72);
  box-shadow: none;
}
html[data-mode="dark"] .card.is-search-card:not(.search-full-reveal) .s-hit-block {
  border-left-color: rgba(56, 189, 248, 0.75);
  background: rgba(56, 189, 248, 0.08);
}
.card.mode-anchor-pulse {
  box-shadow: 0 0 0 2.5px color-mix(in srgb, var(--accent) 40%, transparent), var(--shadow);
  transition: box-shadow 0.35s ease;
}

.filter-row {
  display: flex;
  flex-wrap: wrap;
  align-items: center;
  gap: 6px;
}
.filter-label { font-size: 11.5px; color: var(--muted); font-weight: 700; margin-left: 2px; }
.pill-group { display: inline-flex; align-items: center; gap: 5px; flex-wrap: nowrap; }
.pill-cnt {
  display: inline-block;
  margin-left: 3px;
  padding: 0 5px;
  border-radius: 99px;
  font-size: 10.5px;
  font-weight: 700;
  background: var(--surface-soft);
  color: var(--muted);
  font-variant-numeric: tabular-nums;
}
.ctrl-btn.tb-star-btn.active {
  background: var(--warn-soft);
  border-color: var(--warn);
  color: var(--warn);
}
.ctrl-btn.tb-star-btn.active:hover {
  background: color-mix(in srgb, var(--warn) 22%, var(--surface-solid));
  border-color: var(--warn);
  color: var(--warn);
  filter: none;
}
.ctrl-btn.tb-star-btn.active .pill-cnt {
  background: color-mix(in srgb, var(--warn) 22%, transparent);
  color: var(--warn);
}
/* 2-State Read Mode Toggle Button (⚡ 速背 ↔ 📖 原文) (v2.9.2) */
.read-mode-btn {
  display: inline-flex;
  align-items: center;
  gap: 5px;
  min-width: 82px;
  justify-content: center;
}
html[data-motion="enhanced"] .read-mode-btn {
  transition: background-color 0.22s ease, border-color 0.22s ease, color 0.2s ease, box-shadow 0.22s ease;
}
.rm-icon { display: inline-block; line-height: 1; }
.rm-label { display: inline-block; font-weight: 700; white-space: nowrap; }
.ctrl-btn.read-mode-btn[data-read="brief"] {
  background: var(--accent-soft);
  border-color: var(--accent);
  color: var(--accent-text);
  box-shadow: 0 0 0 2px color-mix(in srgb, var(--accent) 12%, transparent);
}
.ctrl-btn.read-mode-btn[data-read="brief"]:hover {
  background: color-mix(in srgb, var(--accent) 22%, var(--surface-solid));
  border-color: var(--accent);
  color: var(--accent-text);
  filter: none;
}
.ctrl-btn.read-mode-btn[data-read="brief"] .rc-dot.active { background: var(--accent); }
.ctrl-btn.read-mode-btn[data-read="full"] {
  background: var(--choice-bg);
  border-color: var(--choice);
  color: var(--choice);
  box-shadow: 0 0 0 2px color-mix(in srgb, var(--choice) 14%, transparent);
}
.ctrl-btn.read-mode-btn[data-read="full"]:hover {
  background: color-mix(in srgb, var(--choice) 20%, var(--surface-solid));
  border-color: var(--choice);
  color: var(--choice);
  filter: none;
}
.ctrl-btn.read-mode-btn[data-read="full"] .rc-dot.active { background: var(--choice); }

/* 3-State Recite Cycle Button (关闭 → 挖空 → 盲背) (v2.9.0) */
.recite-cycle-btn {
  display: inline-flex;
  align-items: center;
  gap: 5px;
  min-width: 108px;
  justify-content: center;
}
html[data-motion="enhanced"] .recite-cycle-btn {
  transition: background-color 0.22s ease, border-color 0.22s ease, color 0.2s ease, box-shadow 0.22s ease;
}
.recite-cycle-btn[data-recite="off"]:hover {
  background: var(--surface-soft);
  border-color: var(--accent);
  color: var(--accent-text);
  filter: none;
}
.ctrl-btn.recite-cycle-btn[data-recite="mask"],
.ctrl-btn.recite-cycle-btn.active[data-recite="mask"] {
  background: var(--accent-soft);
  border-color: var(--accent);
  color: var(--accent-text);
  box-shadow: 0 0 0 2px color-mix(in srgb, var(--accent) 14%, transparent);
}
.ctrl-btn.recite-cycle-btn[data-recite="mask"]:hover,
.ctrl-btn.recite-cycle-btn.active[data-recite="mask"]:hover {
  background: color-mix(in srgb, var(--accent) 22%, var(--surface-solid));
  border-color: var(--accent);
  color: var(--accent-text);
  filter: none;
}
.ctrl-btn.recite-cycle-btn[data-recite="blind"],
.ctrl-btn.recite-cycle-btn.active[data-recite="blind"] {
  background: var(--warn-soft);
  border-color: var(--warn);
  color: var(--warn);
  box-shadow: 0 0 0 2px color-mix(in srgb, var(--warn) 16%, transparent);
}
.ctrl-btn.recite-cycle-btn[data-recite="blind"]:hover,
.ctrl-btn.recite-cycle-btn.active[data-recite="blind"]:hover {
  background: color-mix(in srgb, var(--warn) 22%, var(--surface-solid));
  border-color: var(--warn);
  color: var(--warn);
  filter: none;
}
.rc-icon {
  display: inline-block;
  line-height: 1;
}
.rc-label {
  display: inline-block;
  font-weight: 700;
  white-space: nowrap;
}
.rc-dots {
  display: inline-flex;
  align-items: center;
  gap: 3px;
  margin-left: 1px;
}
.rc-dot {
  display: inline-block;
  width: 5px;
  height: 5px;
  border-radius: 99px;
  background: var(--border-strong);
  opacity: 0.65;
}
html[data-motion="enhanced"] .rc-dot {
  transition: width 0.24s cubic-bezier(0.22, 1.15, 0.36, 1), background-color 0.2s ease, opacity 0.2s ease;
}
.rc-dot.active {
  width: 11px;
  opacity: 1;
  background: var(--muted);
}
.recite-cycle-btn[data-recite="mask"] .rc-dot.active { background: var(--accent); }
.recite-cycle-btn[data-recite="blind"] .rc-dot.active { background: var(--warn); }
html[data-motion="enhanced"] .kw,
html[data-motion="enhanced"] .u-cloze,
html[data-motion="enhanced"] .blind-unit {
  transition: background-color 0.2s ease, color 0.18s ease, border-color 0.2s ease;
}
.pill {
  display: inline-flex;
  align-items: center;
  gap: 4px;
  border: 1px solid var(--border);
  background: var(--surface-2);
  color: var(--text-2);
  border-radius: 99px;
  padding: 3px 10px;
  font-family: inherit;
  font-size: 12px;
  font-weight: 600;
  cursor: pointer;
  white-space: nowrap;
  transition: all 0.14s;
  user-select: none;
}
.pill:hover { border-color: var(--accent); color: var(--text); }
.pill .pill-check { font-size: 10px; opacity: 0.4; }
.pill.active .pill-check { opacity: 1; }
.pill[data-type="all"].active,
.pill[data-source-filter="all"].active { background: var(--accent); border-color: var(--accent); color: #fff; }
.pill[data-type="choice"].active { background: var(--choice-bg); border-color: var(--choice); color: var(--choice); }
.pill[data-type="short"].active { background: var(--short-bg); border-color: var(--short); color: var(--short); }
.pill[data-type="essay"].active { background: var(--essay-bg); border-color: var(--essay); color: var(--essay); }
.pill[data-source-filter="textbook"].active { background: var(--choice-bg); border-color: var(--choice); color: var(--choice); }
.pill[data-source-filter="handwritten"].active { background: var(--diff-bg); border-color: var(--diff-accent); color: var(--diff-fg); }
.pill[data-attr="note"].active { background: var(--warn-soft); border-color: var(--warn); color: var(--warn); }
.pill[data-attr="mine"].active { background: var(--accent-soft); border-color: var(--accent); color: var(--accent-text); }
.filter-spacer { flex: 1; min-width: 4px; }

/* ===== Collapsible Hero Banner + Interactive Micro-Demos (v2.3.0) ===== */
.hero {
  background: var(--surface);
  border: 1px solid var(--border);
  border-radius: 14px;
  padding: 14px 18px;
  margin-bottom: 16px;
  box-shadow: var(--shadow);
}
.hero-head {
  display: flex;
  align-items: flex-start;
  justify-content: space-between;
  gap: 12px;
  flex-wrap: wrap;
}
.hero-head-main { flex: 1; min-width: 220px; }
.hero h2 { margin: 0 0 4px; font-size: 17px; font-weight: 800; }
.hero p { margin: 0; font-size: 13px; color: var(--text-2); }
.hero-toggle-btn {
  border: 1px solid var(--border-strong);
  background: var(--surface-solid);
  color: var(--accent-text);
  font-family: inherit;
  font-size: 12px;
  font-weight: 700;
  padding: 5px 11px;
  border-radius: 99px;
  cursor: pointer;
  white-space: nowrap;
  flex-shrink: 0;
  transition: border-color 0.15s, background 0.15s;
}
.hero-toggle-btn:hover { border-color: var(--accent); background: var(--accent-soft); }
.hero.is-collapsed { padding: 10px 16px; }
.hero.is-collapsed .hero-head { align-items: center; }
.hero.is-collapsed h2 { margin: 0; font-size: 15.5px; }
.hero.is-collapsed .hero-sub,
.hero.is-collapsed .hero-body { display: none; }
.hero-badges { display: flex; gap: 6px; flex-wrap: wrap; margin-top: 9px; }
.h-badge {
  font-size: 11.5px;
  background: var(--surface-2);
  border: 1px solid var(--border);
  color: var(--text-2);
  padding: 2px 8px;
  border-radius: 99px;
}
.guide-grid {
  display: grid;
  grid-template-columns: repeat(2, minmax(0, 1fr));
  gap: 10px;
  margin-top: 12px;
}
.guide-card {
  background: var(--surface-soft);
  border: 1px solid var(--border);
  border-radius: 11px;
  padding: 10px 12px;
  display: flex;
  flex-direction: column;
  gap: 6px;
}
.guide-card-head {
  display: flex;
  align-items: center;
  gap: 6px;
  font-size: 13px;
  color: var(--text);
}
.guide-step {
  width: 20px;
  height: 20px;
  border-radius: 6px;
  background: var(--accent);
  color: #fff;
  font-size: 11.5px;
  font-weight: 800;
  display: inline-flex;
  align-items: center;
  justify-content: center;
  flex-shrink: 0;
}
.guide-mini-btn {
  margin-left: auto;
  border: 1px solid var(--border-strong);
  background: var(--surface-solid);
  color: var(--text-2);
  border-radius: 99px;
  font-family: inherit;
  font-size: 11px;
  font-weight: 600;
  padding: 2px 8px;
  cursor: pointer;
}
.guide-mini-btn:hover { border-color: var(--accent); color: var(--accent-text); }
.guide-demo-count {
  margin-left: auto;
  font-size: 11px;
  font-weight: 700;
  color: var(--accent-text);
  background: var(--accent-soft);
  padding: 1px 7px;
  border-radius: 99px;
  font-variant-numeric: tabular-nums;
}
.guide-desc { margin: 0; font-size: 11.8px; color: var(--muted); line-height: 1.5; }
.guide-desc code {
  background: var(--bg-subtle);
  padding: 0 4px;
  border-radius: 4px;
  font-size: 11px;
  color: var(--accent-text);
}
.guide-demo {
  background: var(--surface-solid);
  border: 1px dashed var(--border-strong);
  border-radius: 8px;
  padding: 8px 10px;
  font-size: 12.2px;
  color: var(--text);
}
.guide-demo-cloze { line-height: 1.75; }
.demo-cloze-chip {
  border: none;
  border-bottom: 1.5px dashed var(--ucloze-border);
  background: var(--ucloze-bg);
  color: var(--ucloze-fg);
  font-family: inherit;
  font-size: 12px;
  font-weight: 700;
  padding: 1px 6px;
  border-radius: 4px;
  cursor: pointer;
  transition: background 0.16s, color 0.16s;
}
.demo-cloze-chip.masked {
  background: var(--border-strong);
  color: transparent;
  border-bottom-color: var(--muted);
}
.demo-hl-sweep {
  position: relative;
  display: inline-block;
  padding: 0 3px;
  border-radius: 3px;
  font-weight: 600;
  background: linear-gradient(90deg, rgba(254, 240, 138, 0.85) 50%, transparent 50%);
  background-size: 200% 100%;
  background-position: 100% 0;
  animation: hlSweepDemo 3.4s ease-in-out infinite;
}
html[data-mode="dark"] .demo-hl-sweep {
  background: linear-gradient(90deg, rgba(250, 204, 21, 0.34) 50%, transparent 50%);
  background-size: 200% 100%;
}
@keyframes hlSweepDemo {
  0%, 15% { background-position: 100% 0; }
  45%, 80% { background-position: 0% 0; }
  100% { background-position: 100% 0; }
}
.guide-demo-blind { display: flex; flex-direction: column; gap: 5px; }
.demo-blind-line {
  width: 100%;
  text-align: left;
  font-family: inherit;
  font-size: 12px;
  line-height: 1.5;
  padding: 4px 8px;
  border-radius: 6px;
  border: 1px solid color-mix(in srgb, var(--border-strong) 80%, transparent);
  background: var(--bg-subtle);
  color: transparent;
  cursor: pointer;
  transition: color 0.16s, background 0.16s, border-color 0.16s;
}
.demo-blind-line.revealed {
  color: var(--text);
  background: color-mix(in srgb, var(--ok-soft) 55%, transparent);
  border-color: color-mix(in srgb, var(--ok) 45%, transparent);
}
.demo-blind-line:not(.revealed):hover { border-color: var(--accent); }
.guide-demo-sb {
  display: flex;
  gap: 8px;
  align-items: stretch;
  min-height: 62px;
  overflow: hidden;
}
.demo-sb-panel {
  position: relative;
  width: 112px;
  flex-shrink: 0;
  background: var(--surface-soft);
  border: 1px solid var(--border-strong);
  border-radius: 6px;
  padding: 5px 6px;
  display: flex;
  flex-direction: column;
  gap: 3px;
  animation: sbResizeDemo 4.2s ease-in-out infinite;
}
@keyframes sbResizeDemo {
  0%, 100% { width: 108px; }
  50% { width: 146px; }
}
.demo-sb-ch {
  display: flex;
  align-items: center;
  gap: 3px;
  font-size: 10.5px;
  font-weight: 700;
  color: var(--accent-text);
  white-space: nowrap;
  overflow: hidden;
}
.demo-sb-caret {
  display: inline-block;
  animation: sbCaretDemo 4.2s ease-in-out infinite;
}
@keyframes sbCaretDemo {
  0%, 20% { transform: rotate(0deg); }
  35%, 80% { transform: rotate(90deg); }
  95%, 100% { transform: rotate(0deg); }
}
.demo-sb-subs {
  padding-left: 8px;
  border-left: 1.5px solid var(--border-strong);
  display: flex;
  flex-direction: column;
  gap: 2px;
  overflow: hidden;
  animation: sbSubsDemo 4.2s ease-in-out infinite;
}
@keyframes sbSubsDemo {
  0%, 22% { opacity: 0.2; max-height: 0; }
  38%, 78% { opacity: 1; max-height: 44px; }
  94%, 100% { opacity: 0.2; max-height: 0; }
}
.demo-sb-item { display: flex; align-items: center; gap: 4px; font-size: 10px; color: var(--text-2); white-space: nowrap; }
.demo-dot { width: 5px; height: 5px; border-radius: 99px; background: var(--border-strong); flex-shrink: 0; }
.demo-dot.done { background: var(--ok); }
.demo-sb-handle {
  position: absolute;
  top: 6px;
  bottom: 6px;
  right: -2px;
  width: 3px;
  border-radius: 2px;
  background: var(--accent);
  opacity: 0.7;
}
.demo-sb-canvas {
  flex: 1;
  display: flex;
  flex-direction: column;
  justify-content: center;
  gap: 7px;
  padding: 4px 6px;
}
.demo-bar { display: block; height: 7px; border-radius: 99px; background: var(--border); }
.demo-bar.w-80 { width: 84%; }
.demo-bar.w-60 { width: 62%; }
.demo-bar.w-72 { width: 74%; }
.guide-demo-fc-row {
  display: flex;
  align-items: center;
  gap: 10px;
  flex-wrap: wrap;
}
.demo-mini-fc {
  width: 126px;
  height: 54px;
  border: none;
  background: transparent;
  padding: 0;
  perspective: 600px;
  cursor: pointer;
  flex-shrink: 0;
}
.demo-fc-inner {
  position: relative;
  display: block;
  width: 100%;
  height: 100%;
  transform-style: preserve-3d;
  transition: transform 0.5s cubic-bezier(0.22, 1, 0.36, 1);
}
.demo-mini-fc.flipped .demo-fc-inner { transform: rotateY(180deg); }
.demo-fc-face {
  position: absolute;
  inset: 0;
  backface-visibility: hidden;
  -webkit-backface-visibility: hidden;
  border-radius: 8px;
  display: flex;
  align-items: center;
  justify-content: center;
  font-size: 11.5px;
  font-weight: 700;
  border: 1.5px solid var(--border-strong);
  box-shadow: 0 4px 10px rgba(0, 0, 0, 0.07);
}
.demo-fc-front { background: var(--surface-solid); color: var(--accent-text); border-top: 3px solid var(--accent); }
.demo-fc-back { background: var(--ok-soft); color: var(--ok); border-color: color-mix(in srgb, var(--ok) 45%, transparent); transform: rotateY(180deg); }
.guide-kbd-list { display: flex; flex-wrap: wrap; gap: 5px 8px; font-size: 11.2px; color: var(--text-2); flex: 1; }
.guide-kbd-list kbd {
  display: inline-block;
  padding: 1px 5px;
  border-radius: 4px;
  background: var(--bg-subtle);
  border: 1px solid var(--border-strong);
  font-family: var(--font-mono);
  font-size: 10.5px;
  font-weight: 700;
  color: var(--text);
}
/* Hero micro-demos 5 & 6 (v2.4.0) */
.guide-demo-quiz {
  display: flex;
  align-items: center;
  gap: 6px;
  flex-wrap: wrap;
}
.demo-pill-btn {
  border: 1px solid var(--border-strong);
  background: var(--surface-soft);
  color: var(--text-2);
  font-family: inherit;
  font-size: 11.5px;
  font-weight: 700;
  padding: 3px 9px;
  border-radius: 99px;
  cursor: pointer;
  transition: transform 0.14s ease, border-color 0.15s, background 0.15s, color 0.15s;
}
.demo-pill-btn:hover { transform: translateY(-1px); border-color: var(--accent); }
.demo-pill-btn.is-fav {
  background: var(--warn-soft);
  border-color: var(--warn);
  color: var(--warn);
}
.demo-pill-btn.is-wrong {
  background: var(--err-soft);
  border-color: var(--err);
  color: var(--err);
}
.demo-quiz-tip { font-size: 11px; color: var(--muted); }
.guide-demo-tl { display: flex; flex-direction: column; gap: 6px; }
.demo-tl-rail {
  position: relative;
  display: flex;
  align-items: center;
  justify-content: space-between;
  padding: 2px 6px;
}
.demo-tl-line {
  position: absolute;
  left: 16px;
  right: 16px;
  top: 50%;
  height: 2.5px;
  transform: translateY(-50%);
  border-radius: 99px;
  background: linear-gradient(90deg, var(--choice), var(--accent), var(--short));
  opacity: 0.58;
  pointer-events: none;
}
.demo-tl-dot {
  position: relative;
  z-index: 1;
  border: 1.5px solid var(--border-strong);
  background: var(--surface-solid);
  color: var(--text-2);
  border-radius: 99px;
  padding: 2px 8px;
  font-family: inherit;
  font-size: 11px;
  font-weight: 700;
  cursor: pointer;
  transition: transform 0.18s cubic-bezier(0.22, 1.15, 0.36, 1), background 0.15s, color 0.15s, border-color 0.15s;
}
.demo-tl-dot.active {
  background: var(--accent);
  border-color: var(--accent);
  color: #fff;
  transform: scale(1.08);
}
.demo-tl-caption {
  font-size: 11.4px;
  color: var(--text-2);
  line-height: 1.4;
}
/* Hero micro-demos 7 & 8 (v2.7.2) */
.demo-wave-sample {
  text-decoration: underline wavy #2563eb;
  text-decoration-thickness: 1.4px;
  text-underline-offset: 2px;
  text-decoration-skip-ink: none;
}
html[data-mode="dark"] .demo-wave-sample { text-decoration-color: #7aa2f7; }
.guide-demo-search {
  display: flex;
  flex-direction: column;
  gap: 6px;
}
.demo-search-chips {
  display: flex;
  align-items: center;
  gap: 5px;
  flex-wrap: wrap;
}
.demo-q-chip {
  border: 1px solid var(--border-strong);
  background: var(--surface-solid);
  color: var(--text-2);
  border-radius: 99px;
  font-family: inherit;
  font-size: 11px;
  font-weight: 600;
  padding: 2px 8px;
  cursor: pointer;
  transition: border-color 0.14s, background 0.14s, color 0.14s;
}
.demo-q-chip:hover { border-color: var(--accent); color: var(--accent-text); }
.demo-q-chip.active {
  background: var(--accent-soft);
  border-color: var(--accent);
  color: var(--accent-text);
}
.demo-search-preview {
  display: flex;
  flex-direction: column;
  gap: 4px;
}
.demo-s-row {
  display: flex;
  align-items: center;
  gap: 6px;
  font-size: 11.3px;
  color: var(--text-2);
  background: var(--surface-solid);
  border: 1px solid var(--border);
  border-radius: 7px;
  padding: 3px 7px;
  white-space: nowrap;
  overflow: hidden;
  text-overflow: ellipsis;
}
.demo-s-tag {
  font-size: 10px;
  font-weight: 700;
  padding: 1px 6px;
  border-radius: 99px;
  flex-shrink: 0;
}
.demo-s-tag.is-direct {
  background: var(--ok-soft);
  color: var(--ok);
}
.demo-s-tag.is-fuzzy {
  background: var(--surface-soft);
  color: var(--muted);
  border: 1px solid var(--border-strong);
}
.guide-demo-paper {
  display: flex;
  flex-direction: column;
  gap: 7px;
}
.demo-sheet-row {
  display: flex;
  align-items: center;
  gap: 6px;
  flex-wrap: wrap;
}
.demo-sheet-cell {
  width: 28px;
  height: 26px;
  border-radius: 7px;
  border: 1px solid var(--border-strong);
  background: var(--surface-solid);
  color: var(--muted);
  font-family: inherit;
  font-size: 12px;
  font-weight: 700;
  font-variant-numeric: tabular-nums;
  cursor: pointer;
  transition: transform 0.14s ease, background 0.14s, border-color 0.14s, color 0.14s;
}
.demo-sheet-cell:hover { transform: translateY(-1px); border-color: var(--accent); }
.demo-sheet-cell.is-ans {
  background: var(--accent-soft);
  border-color: var(--accent);
  color: var(--accent-text);
}
.demo-sheet-cell.is-ok {
  background: var(--ok-soft);
  border-color: var(--ok);
  color: var(--ok);
}
.demo-sheet-cell.is-bad {
  background: var(--err-soft);
  border-color: var(--err);
  color: var(--err);
}
.demo-paper-status {
  font-size: 11.3px;
  color: var(--text-2);
  line-height: 1.4;
}

/* Memory Hub */
.hub {
  background: var(--surface);
  border: 1px solid var(--border);
  border-radius: 14px;
  margin-bottom: 18px;
  overflow: hidden;
  box-shadow: var(--shadow);
}
.hub-tabs {
  display: flex; align-items: center; gap: 4px; padding: 8px 12px;
  background: var(--surface-soft); border-bottom: 1px solid var(--border); flex-wrap: wrap;
}
.hub.collapsed .hub-tabs { border-bottom: none; }
.hub-tab {
  border: 1px solid transparent; background: transparent; padding: 5px 10px;
  border-radius: 8px; font-family: inherit; font-size: 12.5px; color: var(--text-2);
  cursor: pointer; font-weight: 600;
}
.hub-tab:hover { color: var(--text); background: var(--surface-2); }
.hub-tab.active { background: var(--surface-solid); border-color: var(--border-strong); color: var(--accent-text); font-weight: 700; }
.hub-collapse {
  margin-left: auto; border: 1px solid var(--border); background: var(--surface-solid);
  color: var(--accent-text); font-family: inherit; font-size: 12px; font-weight: 700;
  cursor: pointer; padding: 4px 10px; border-radius: 99px;
}
.hub-collapse:hover { border-color: var(--accent); background: var(--accent-soft); }
.hub-body { padding: 14px 16px; }
.hub.collapsed .hub-body { display: none; }
.hub-pane { display: none; }
.hub-pane.active { display: block; }
.hub-hint { margin: 0 0 10px; font-size: 12.5px; color: var(--muted); }
.tbl-wrap { overflow-x: auto; -webkit-overflow-scrolling: touch; }
.hub table { width: 100%; border-collapse: collapse; font-size: calc(13px * var(--font-scale)); }
.hub th, .hub td { text-align: left; padding: 7px 10px; border-bottom: 1px solid var(--border); vertical-align: top; }
.hub th { background: var(--surface-soft); font-weight: 700; color: var(--muted); font-size: 12px; }
.col-ch { white-space: nowrap; color: var(--accent-text); font-weight: 700; width: 72px; }
.col-pg { white-space: nowrap; color: var(--muted); font-size: 12px; width: 64px; }
.col-term { font-weight: 600; min-width: 150px; }
.jump-card-link { color: var(--text); text-decoration: none; border-bottom: 1px dashed var(--border-strong); }
.jump-card-link:hover { color: var(--accent-text); border-color: var(--accent); }
.mini-tag { font-size: 10.5px; padding: 1px 5px; border-radius: 4px; margin-left: 4px; font-weight: 600; }
.mini-choice { background: var(--choice-bg); color: var(--choice); }
.mini-short { background: var(--short-bg); color: var(--short); }
.mini-essay { background: var(--essay-bg); color: var(--essay); }

.mnem-grid { display: grid; grid-template-columns: repeat(auto-fill, minmax(260px, 1fr)); gap: 8px; }
.mnem-card {
  background: var(--surface-soft); border: 1px solid var(--border); border-radius: 10px;
  padding: 9px 11px; font-size: calc(12.5px * var(--font-scale)); cursor: pointer; transition: border-color 0.15s;
}
.mnem-card:hover { border-color: var(--accent); }
.mnem-meta { display: flex; justify-content: space-between; font-size: 11px; color: var(--muted); margin-bottom: 4px; }
.mnem-code { font-weight: 700; color: var(--accent-text); font-size: calc(13.5px * var(--font-scale)); letter-spacing: 0.04em; }
.mnem-ans { display: none; margin-top: 6px; padding-top: 6px; border-top: 1px dashed var(--border-strong); color: var(--text); font-size: calc(12.3px * var(--font-scale)); line-height: 1.6; }
.mnem-card.open .mnem-ans { display: block; }
html[data-motion="enhanced"] .mnem-card.open .mnem-ans {
  animation: mnemReveal 0.24s cubic-bezier(0.22, 1, 0.36, 1);
}
@keyframes mnemReveal {
  from { opacity: 0; transform: translateY(-4px); }
  to { opacity: 1; transform: translateY(0); }
}
/* ===== Hub Positioning Table Controls & Mask Mode (v2.3.0) ===== */
.hub-tool-bar {
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 8px;
  flex-wrap: wrap;
  margin-bottom: 10px;
}
.hub-tool-group { display: inline-flex; align-items: center; gap: 6px; flex-wrap: wrap; }
.hub-inline-form {
  background: var(--surface-soft);
  border: 1px solid var(--border-strong);
  border-radius: 10px;
  padding: 10px 12px;
  margin-bottom: 10px;
  display: flex;
  flex-direction: column;
  gap: 8px;
}
.hub-inline-form[hidden] { display: none !important; }
.hub-form-grid {
  display: grid;
  grid-template-columns: 110px 170px minmax(0, 1fr);
  gap: 8px;
}
.hub-form-grid input, .hub-form-grid select, .hub-form-grid textarea {
  width: 100%;
  border: 1px solid var(--border-strong);
  border-radius: 7px;
  padding: 5px 8px;
  font-family: inherit;
  font-size: 12.5px;
  color: var(--text);
  background: var(--surface-solid);
}
.hub-form-actions { display: flex; align-items: center; gap: 6px; flex-wrap: wrap; }
.hub-pos-acts { white-space: nowrap; width: 66px; }
#pane-pos:not(.pos-manage-on) .hub-pos-acts,
#pane-pos:not(.pos-manage-on) .pos-manage-only { display: none; }
.hub-row-btn {
  border: 1px solid var(--border);
  background: var(--surface-2);
  color: var(--text-2);
  border-radius: 5px;
  padding: 2px 5px;
  font-size: 11px;
  cursor: pointer;
  margin-right: 3px;
}
.hub-row-btn:hover { border-color: var(--accent); color: var(--accent-text); }
.hub-row-btn.del:hover { border-color: var(--err); color: var(--err); }
#pane-pos.pos-mask-on .kw,
#pane-pos.pos-mask-on .u-cloze {
  background: var(--border-strong) !important;
  color: transparent !important;
  border-bottom-color: var(--muted) !important;
  cursor: pointer;
  user-select: none;
  border-radius: 4px;
}
#pane-pos.pos-mask-on .kw.revealed,
#pane-pos.pos-mask-on .u-cloze.revealed {
  background: var(--kw-bg) !important;
  color: var(--kw-fg) !important;
  border-bottom-color: var(--kw-border) !important;
}
#pane-pos.pos-mask-on .u-cloze.revealed {
  background: var(--ucloze-bg) !important;
  color: var(--ucloze-fg) !important;
  border-bottom-color: var(--ucloze-border) !important;
}

/* ===== Hub Interactive Horizontal / Vertical Timeline Axis (v2.3.0) ===== */
.tl-list { display: none; }
.tl-shell { display: flex; flex-direction: column; gap: 10px; }
.tl-era-pills { display: inline-flex; gap: 4px; flex-wrap: wrap; }
.tl-era-pill {
  border: 1px solid var(--border);
  background: var(--surface-2);
  color: var(--text-2);
  border-radius: 99px;
  padding: 3px 9px;
  font-family: inherit;
  font-size: 11.5px;
  font-weight: 600;
  cursor: pointer;
}
.tl-era-pill.active { background: var(--accent); border-color: var(--accent); color: #fff; }
.tl-axis-wrap {
  position: relative;
  background: var(--surface-soft);
  border: 1px solid var(--border);
  border-radius: 12px;
  padding: 10px 8px;
}
.tl-scroll-btn {
  position: absolute;
  top: 50%;
  transform: translateY(-50%);
  width: 30px;
  height: 30px;
  border-radius: 50%;
  border: 1px solid var(--border-strong);
  background: var(--surface-solid);
  color: var(--text);
  font-size: 17px;
  font-weight: 800;
  cursor: pointer;
  z-index: 4;
  display: inline-flex;
  align-items: center;
  justify-content: center;
  box-shadow: var(--shadow);
}
.tl-scroll-btn:hover { border-color: var(--accent); color: var(--accent-text); }
.tl-scroll-prev { left: 6px; }
.tl-scroll-next { right: 6px; }
.tl-axis-wrap.is-vertical .tl-scroll-btn { display: none; }

.tl-axis-viewport {
  overflow-x: auto;
  overflow-y: hidden;
  padding: 10px 36px;
  scrollbar-width: thin;
  cursor: grab;
}
.tl-axis-viewport.dragging { cursor: grabbing; user-select: none; }
.tl-axis-track {
  position: relative;
  display: flex;
  align-items: stretch;
  gap: 14px;
  min-width: max-content;
  padding: 18px 8px;
}
.tl-spine-line {
  position: absolute;
  left: 0;
  right: 0;
  top: 50%;
  height: 3px;
  border-radius: 3px;
  background: linear-gradient(90deg, var(--choice), var(--accent), var(--short));
  opacity: 0.72;
  transform: translateY(-50%);
  pointer-events: none;
}
.tl-node {
  position: relative;
  width: 162px;
  min-height: 158px;
  display: flex;
  flex-direction: column;
  justify-content: space-between;
  flex-shrink: 0;
  cursor: pointer;
}
.tl-node-dot {
  position: absolute;
  left: 50%;
  top: 50%;
  width: 14px;
  height: 14px;
  border-radius: 50%;
  transform: translate(-50%, -50%);
  background: var(--surface-solid);
  border: 3px solid var(--accent);
  z-index: 2;
  transition: transform 0.16s, box-shadow 0.16s, background 0.16s;
}
.tl-node[data-era="foundation"] .tl-node-dot { border-color: var(--choice); }
.tl-node[data-era="newera"] .tl-node-dot { border-color: var(--accent); }
.tl-node[data-era="future"] .tl-node-dot { border-color: var(--short); }
.tl-node.active .tl-node-dot {
  transform: translate(-50%, -50%) scale(1.28);
  background: var(--accent);
  box-shadow: 0 0 0 5px var(--accent-soft);
}
.tl-node-card {
  position: relative;
  background: var(--surface-solid);
  border: 1px solid var(--border-strong);
  border-radius: 9px;
  padding: 6px 8px;
  font-size: 11.8px;
  line-height: 1.42;
  box-shadow: 0 2px 6px rgba(0, 0, 0, 0.04);
  transition: border-color 0.15s, box-shadow 0.15s, transform 0.15s;
}
.tl-node:hover .tl-node-card { border-color: var(--accent); transform: translateY(-1px); }
.tl-node.active .tl-node-card {
  border-color: var(--accent);
  background: var(--accent-soft);
  box-shadow: 0 4px 12px color-mix(in srgb, var(--accent) 18%, transparent);
}
.tl-node.is-top .tl-node-card { margin-bottom: auto; max-height: 68px; overflow: hidden; }
.tl-node.is-bot .tl-node-card { margin-top: auto; max-height: 68px; overflow: hidden; }
.tl-node-stem {
  position: absolute;
  left: 50%;
  width: 2px;
  background: var(--border-strong);
  transform: translateX(-50%);
}
.tl-node.is-top .tl-node-stem { top: 64px; bottom: 50%; }
.tl-node.is-bot .tl-node-stem { top: 50%; bottom: 64px; }
.tl-node-yr { font-weight: 800; color: var(--accent-text); font-size: 12px; margin-bottom: 1px; }
.tl-node[data-era="foundation"] .tl-node-yr { color: var(--choice); }
.tl-node[data-era="future"] .tl-node-yr { color: var(--short); }
.tl-node-brief {
  color: var(--text-2);
  display: -webkit-box;
  -webkit-line-clamp: 2;
  -webkit-box-orient: vertical;
  overflow: hidden;
}
.tl-axis-wrap.is-masked .tl-node-brief,
.tl-spotlight.is-masked .tl-spot-desc:not(.revealed) {
  color: transparent !important;
  background: color-mix(in srgb, var(--border-strong) 55%, transparent);
  border-radius: 5px;
  user-select: none;
  cursor: pointer;
}
.tl-axis-wrap.is-masked .tl-node-brief * { color: transparent !important; background: transparent !important; }
.tl-spotlight.is-masked .tl-spot-desc:not(.revealed) * { color: transparent !important; background: transparent !important; }

/* Vertical Axis Mode */
.tl-axis-wrap.is-vertical .tl-axis-viewport {
  overflow-x: hidden;
  overflow-y: auto;
  max-height: 410px;
  padding: 6px 10px 6px 6px;
  cursor: default;
}
.tl-axis-wrap.is-vertical .tl-axis-track {
  flex-direction: column;
  min-width: 0;
  width: 100%;
  padding: 4px 0 4px 26px;
  gap: 10px;
}
.tl-axis-wrap.is-vertical .tl-spine-line {
  left: 11px;
  right: auto;
  top: 0;
  bottom: 0;
  width: 3px;
  height: auto;
  transform: none;
  background: linear-gradient(180deg, var(--choice), var(--accent), var(--short));
}
.tl-axis-wrap.is-vertical .tl-node {
  width: 100%;
  min-height: 0;
}
.tl-axis-wrap.is-vertical .tl-node-dot {
  left: -15px;
  top: 14px;
  transform: translate(-50%, 0);
}
.tl-axis-wrap.is-vertical .tl-node.active .tl-node-dot { transform: translate(-50%, 0) scale(1.22); }
.tl-axis-wrap.is-vertical .tl-node-stem { display: none; }
.tl-axis-wrap.is-vertical .tl-node-card {
  margin: 0 !important;
  max-height: none !important;
}
.tl-axis-wrap.is-vertical .tl-node-brief { -webkit-line-clamp: 3; }

/* Timeline Spotlight Detail Card */
.tl-spotlight {
  background: var(--surface-solid);
  border: 1px solid var(--border-strong);
  border-left: 4px solid var(--accent);
  border-radius: 12px;
  padding: 12px 15px;
  display: flex;
  flex-direction: column;
  gap: 7px;
  box-shadow: var(--shadow);
}
.tl-spot-head {
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 8px;
  flex-wrap: wrap;
}
.tl-spot-title { display: inline-flex; align-items: center; gap: 8px; flex-wrap: wrap; }
.tl-spot-yr { font-size: 16px; font-weight: 800; color: var(--accent-text); }
.tl-era-tag {
  font-size: 11px;
  font-weight: 700;
  padding: 1.5px 8px;
  border-radius: 99px;
}
.tl-era-tag.era-foundation { background: var(--choice-bg); color: var(--choice); }
.tl-era-tag.era-newera { background: var(--accent-soft); color: var(--accent-text); }
.tl-era-tag.era-future { background: var(--short-bg); color: var(--short); }
.tl-spot-desc {
  font-size: calc(13.8px * var(--font-scale));
  line-height: 1.72;
  color: var(--text);
}
.tl-spot-foot {
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 8px;
  flex-wrap: wrap;
  padding-top: 6px;
  border-top: 1px dashed var(--border);
}

/* Chapter Section (stronger boundaries & larger headings + content-visibility) */
.chapter {
  margin-top: 44px;
  margin-bottom: 36px;
  padding-top: 22px;
  border-top: 2px solid var(--border);
  scroll-margin-top: calc(var(--topbar-h) + 14px);
  content-visibility: auto;
  contain-intrinsic-size: auto 1100px;
}
.chapter:first-child {
  margin-top: 10px;
  padding-top: 0;
  border-top: none;
}
.ch-head {
  display: flex;
  justify-content: space-between;
  align-items: center;
  gap: 12px;
  flex-wrap: wrap;
  padding: 14px 18px;
  margin-bottom: 16px;
  background: linear-gradient(135deg, var(--accent-soft) 0%, var(--surface) 72%);
  border: 1px solid var(--border);
  border-left: 5px solid var(--accent);
  border-radius: 12px;
  box-shadow: var(--shadow);
}
.ch-head-left { display: flex; align-items: center; gap: 10px; flex-wrap: wrap; }
.ch-head-right { display: flex; align-items: center; gap: 10px; flex-wrap: wrap; }
.ch-num {
  font-size: 12.5px;
  font-weight: 800;
  color: #fff;
  background: var(--accent);
  padding: 3px 10px;
  border-radius: 7px;
  flex-shrink: 0;
}
.ch-head h2 { margin: 0; font-size: calc(21px * var(--font-scale)); font-weight: 800; line-height: 1.35; }
.ch-meta { font-size: 12px; color: var(--muted); }
.ch-quiz-btn {
  display: inline-flex; align-items: center; gap: 5px; border: 1px solid var(--accent);
  background: var(--accent-soft); color: var(--accent-text); border-radius: 99px;
  padding: 3px 11px; font-family: inherit; font-size: 12px; font-weight: 700; cursor: pointer; transition: all 0.15s;
}
.ch-quiz-btn:hover { background: var(--accent); color: #fff; }
.ch-quiz-score:empty { display: none; }
.ch-quiz-score { background: var(--ok); color: #fff; font-size: 10.5px; padding: 0 6px; border-radius: 99px; margin-left: 2px; }

/* Interactive Mindmap */
.mindmap-box {
  background: var(--surface); border: 1px solid var(--border); border-radius: 12px;
  margin-bottom: 14px; overflow: hidden; box-shadow: var(--shadow);
}
.mindmap-box.collapsed .mm-body,
.mindmap-box.collapsed .mm-expand-all-btn { display: none; }
.mm-head {
  display: flex; justify-content: space-between; align-items: center; gap: 8px; flex-wrap: wrap;
  padding: 7px 13px; background: var(--surface-soft); border-bottom: 1px solid var(--border); font-size: 12px;
}
.mindmap-box.collapsed .mm-head { border-bottom: none; }
.mm-head-title { font-weight: 700; color: var(--text-2); }
.mm-head-actions { display: inline-flex; align-items: center; gap: 10px; }
.mm-expand-all-btn, .mm-toggle-btn {
  border: none; background: none; color: var(--muted); font-family: inherit; font-size: 11.5px; cursor: pointer; padding: 2px 4px; font-weight: 600;
}
.mm-expand-all-btn:hover, .mm-toggle-btn:hover { color: var(--accent-text); }
.mm-body { padding: 14px 16px; overflow-x: auto; }
.mm-tree { display: flex; align-items: center; gap: 18px; min-width: 580px; }
.mm-root {
  flex: 0 0 148px; background: var(--accent); color: #fff; border-radius: 10px;
  padding: 11px 12px; text-align: center; box-shadow: var(--shadow); position: relative;
}
.mm-root::after { content: ""; position: absolute; right: -18px; top: 50%; width: 18px; height: 2px; background: var(--border-strong); }
.mm-root-num { font-size: 11px; opacity: 0.9; font-weight: 600; margin-bottom: 2px; }
.mm-root-title { font-size: 13px; font-weight: 700; line-height: 1.38; }
.mm-branches { flex: 1; display: flex; flex-direction: column; gap: 10px; border-left: 2px solid var(--border-strong); padding-left: 14px; }
.mm-branch { display: flex; align-items: flex-start; gap: 10px; position: relative; }
.mm-branch::before { content: ""; position: absolute; left: -14px; top: 14px; width: 14px; height: 2px; background: var(--border-strong); }
.mm-cat { flex: 0 0 46px; font-size: 11px; font-weight: 700; text-align: center; padding: 4px 5px; border-radius: 6px; margin-top: 2px; }
.mm-cat-choice { background: var(--choice-bg); color: var(--choice); }
.mm-cat-short { background: var(--short-bg); color: var(--short); }
.mm-cat-essay { background: var(--essay-bg); color: var(--essay); }
.mm-cat-hw { background: var(--diff-bg); color: var(--diff-fg); border: 1px solid var(--diff-border); }
.mm-items { flex: 1; display: flex; flex-direction: column; gap: 6px; border-left: 1.5px solid var(--border); padding-left: 10px; }
.mm-item { display: flex; flex-direction: column; position: relative; }
.mm-item::before { content: ""; position: absolute; left: -10px; top: 14px; width: 10px; height: 1.5px; background: var(--border); }
.mm-item-row { display: inline-flex; align-items: center; gap: 4px; max-width: 100%; }
.mm-node {
  display: inline-flex; align-items: center; gap: 5px; border: 1px solid var(--border-strong);
  background: var(--surface-soft); color: var(--text); border-radius: 7px; padding: 4px 9px;
  font-family: inherit; font-size: calc(12.2px * var(--font-scale)); cursor: pointer; text-align: left; line-height: 1.35;
}
.mm-node:hover { background: var(--surface-solid); border-color: var(--accent); color: var(--accent-text); }
.mm-caret { font-size: 10px; color: var(--muted); transition: transform 0.15s; display: inline-block; }
.mm-item.expanded .mm-caret { transform: rotate(90deg); color: var(--accent-text); }
.mm-done-dot { width: 6px; height: 6px; border-radius: 99px; background: var(--border-strong); flex-shrink: 0; }
.mm-node.mm-done .mm-done-dot { background: var(--ok); }
.mm-node.mm-done .mm-node-txt { color: var(--muted); }
.mm-node-txt { font-weight: 600; }
.mm-pg { font-size: 10px; color: var(--muted); background: var(--surface-solid); padding: 0 4px; border-radius: 4px; border: 1px solid var(--border); }
.mm-kw-cnt { font-size: 10px; color: var(--accent-text); background: var(--accent-soft); padding: 0 5px; border-radius: 99px; font-weight: 600; }
.mm-note { color: var(--warn); font-size: 11px; }
.mm-viz { font-size: 11px; }
.mm-go-btn {
  border: 1px solid var(--border); background: var(--surface-solid); color: var(--muted); border-radius: 6px;
  width: 24px; height: 24px; font-size: 12px; cursor: pointer; display: inline-flex; align-items: center; justify-content: center; flex-shrink: 0;
}
.mm-go-btn:hover { border-color: var(--accent); color: var(--accent-text); background: var(--accent-soft); }
.mm-sub-branch { display: none; flex-wrap: wrap; gap: 5px; margin: 6px 0 3px 16px; padding-left: 10px; border-left: 2px dashed var(--accent); }
.mm-item.expanded .mm-sub-branch { display: flex; }
.mm-chip {
  border: 1px solid var(--kw-border); background: var(--kw-bg); color: var(--kw-fg);
  border-radius: 99px; padding: 2px 9px; font-family: inherit; font-size: calc(11.5px * var(--font-scale)); font-weight: 600; cursor: pointer;
}
.mm-hw { border-left: 3px solid var(--diff-accent) !important; }

/* Logic Visualization Diagrams */
.logic-viz {
  display: none;
  margin-top: 10px;
  background: var(--surface-soft);
  border: 1px solid var(--border-strong);
  border-radius: 10px;
  padding: 10px 12px;
}
body.mode-full .logic-viz,
.card.force-open .logic-viz,
.card.show-viz .logic-viz { display: block; }
.card.force-close:not(.show-viz) .logic-viz { display: none; }

.lv-head { font-size: 12px; font-weight: 700; color: var(--accent-text); margin-bottom: 8px; }
.lv-grid { display: grid; gap: 8px; }
.lv-cols-3 { grid-template-columns: repeat(3, minmax(0, 1fr)); }
.lv-cols-4 { grid-template-columns: repeat(4, minmax(0, 1fr)); }
.lv-cols-5 { grid-template-columns: repeat(5, minmax(0, 1fr)); }
.lv-flow { display: flex; align-items: stretch; gap: 6px; flex-wrap: wrap; }
.lv-flow .lv-box { flex: 1; min-width: 130px; }
.lv-arrow { display: flex; align-items: center; justify-content: center; font-weight: 700; color: var(--muted); font-size: 15px; padding: 0 2px; }
.lv-box {
  border-radius: 8px; padding: 8px 9px; border: 1px solid var(--border); background: var(--surface-solid);
  text-align: center; display: flex; flex-direction: column; justify-content: center; gap: 2px; color: var(--text);
}
.lv-accent { background: var(--accent-soft); border-color: color-mix(in srgb, var(--accent) 35%, transparent); }
.lv-blue { background: var(--choice-bg); border-color: color-mix(in srgb, var(--choice) 35%, transparent); }
.lv-teal { background: var(--short-bg); border-color: color-mix(in srgb, var(--short) 35%, transparent); }
.lv-purple { background: var(--essay-bg); border-color: color-mix(in srgb, var(--essay) 35%, transparent); }
.lv-amber { background: var(--warn-soft); border-color: color-mix(in srgb, var(--warn) 35%, transparent); }
.lv-muted { background: var(--bg-subtle); border-color: var(--border-strong); }
.lv-tag { font-size: 10.5px; font-weight: 700; color: var(--muted); }
.lv-main { font-size: calc(13px * var(--font-scale)); font-weight: 700; color: var(--text); line-height: 1.35; }
.lv-sub { font-size: calc(11.5px * var(--font-scale)); color: var(--text-2); line-height: 1.45; }
.lv-base-bar {
  margin-top: 8px; background: var(--surface-solid); border: 1px dashed var(--border-strong); border-radius: 6px;
  padding: 6px 10px; font-size: calc(12px * var(--font-scale)); color: var(--text-2); text-align: center; font-weight: 500;
}
.lv-caption { margin-top: 7px; font-size: 11.5px; color: var(--muted); text-align: center; }
.lv-timeline { display: grid; grid-template-columns: repeat(3, minmax(0, 1fr)); gap: 8px; }
.lv-tl-step { background: var(--surface-solid); border: 1px solid var(--border-strong); border-top: 3px solid var(--muted); border-radius: 8px; padding: 8px 10px; }
.lv-tl-hi { border-top-color: var(--choice); background: var(--choice-bg); }
.lv-tl-accent { border-top-color: var(--accent); background: var(--accent-soft); }
.lv-tl-yr { font-size: 11.5px; font-weight: 800; color: var(--accent-text); }
.lv-tl-t { font-size: calc(13px * var(--font-scale)); font-weight: 700; margin: 2px 0; color: var(--text); }
.lv-tl-d { font-size: calc(11.5px * var(--font-scale)); color: var(--text-2); line-height: 1.45; }

/* ===== Cards ===== */
.card-list { display: flex; flex-direction: column; gap: 11px; }
.card {
  background: var(--surface);
  border: 1px solid var(--border);
  border-left: 3.5px solid var(--border-strong);
  border-radius: var(--radius);
  padding: 13px 16px;
  box-shadow: var(--shadow);
  transition: border-color 0.15s, box-shadow 0.15s;
  scroll-margin-top: calc(var(--topbar-h) + 18px);
  contain: layout style;
}
.card:hover { box-shadow: 0 4px 14px rgba(0, 0, 0, 0.06); }
.card-choice { border-left-color: var(--choice); }
.card-short { border-left-color: var(--short); }
.card-essay { border-left-color: var(--essay); }
.card-hw { border-left: 3.5px solid var(--diff-accent) !important; }
.card.is-done { opacity: 0.78; }
.card.is-done .card-title { text-decoration: line-through; color: var(--muted); }
.card.flash-focus { box-shadow: 0 0 0 3px color-mix(in srgb, var(--accent) 36%, transparent); }

/* Legacy unused inline edit-toolbar & blind-box kept hidden */
.edit-toolbar, .blind-box { display: none !important; }

.card-top { display: flex; align-items: center; gap: 7px; flex-wrap: wrap; margin-bottom: 8px; }
.chk { position: relative; display: inline-flex; align-items: center; cursor: pointer; flex-shrink: 0; }
.chk input { position: absolute; opacity: 0; width: 0; height: 0; }
.chk-box {
  width: 16px; height: 16px; border: 1.5px solid var(--border-strong); border-radius: 4px;
  background: var(--surface-solid); display: inline-flex; align-items: center; justify-content: center;
}
.chk input:checked + .chk-box { background: var(--accent); border-color: var(--accent); }
.chk input:checked + .chk-box::after { content: "✓"; color: #fff; font-size: 11px; font-weight: 700; }

.star-btn { border: none; background: none; cursor: pointer; font-size: 15px; color: var(--text-3); padding: 0 2px; line-height: 1; }
.star-btn:hover, .star-btn.starred { color: #d97706; }

.card-title {
  margin: 0; font-size: calc(17px * var(--font-scale)); line-height: 1.45; font-weight: 700;
  color: var(--text); flex: 1; min-width: 170px; cursor: pointer;
  display: block; position: relative; padding-left: 16px;
}
.card-title::before {
  content: "▾"; font-size: 0.72em; color: var(--muted);
  position: absolute; left: 0; top: 0.22em; line-height: 1;
  transition: transform 0.16s ease;
}
.card.is-collapsed .card-title::before { transform: rotate(-90deg); }
.card.is-collapsed .card-actions,
.card.is-collapsed .blind-bar,
.card.is-collapsed .brief-body,
.card.is-collapsed .logic-viz,
.card.is-collapsed .detail-body,
.card.is-collapsed .user-memo-box,
.card.is-collapsed .summary-drawer { display: none !important; }
.card.is-collapsed .card-top { margin-bottom: 0; }

.card-tags { display: inline-flex; align-items: center; gap: 5px; flex-wrap: wrap; }
.tag { font-size: 11px; font-weight: 600; padding: 1px 7px; border-radius: 99px; white-space: nowrap; }
.tag-choice { background: var(--choice-bg); color: var(--choice); }
.tag-short { background: var(--short-bg); color: var(--short); }
.tag-essay { background: var(--essay-bg); color: var(--essay); }
.tag-note { background: var(--warn-soft); color: var(--warn); }
.tag-page { background: var(--surface-2); color: var(--muted); border: 1px solid var(--border); font-weight: 500; }
.tag-custom { background: var(--accent-soft); color: var(--accent-text); }
.tag-hw { background: var(--diff-bg); color: var(--diff-fg); border: 1px solid var(--diff-border); }

.card-actions { display: inline-flex; align-items: center; gap: 4px; flex-wrap: wrap; }
.act-btn {
  border: 1px solid var(--border); background: var(--surface-2); color: var(--text-2);
  border-radius: 6px; padding: 2px 7px; font-family: inherit; font-size: 11.5px; font-weight: 600; cursor: pointer;
}
.act-btn:hover { border-color: var(--accent); color: var(--accent-text); background: var(--surface-solid); }
.act-btn.active { background: var(--accent-soft); border-color: var(--accent); color: var(--accent-text); font-weight: 700; }
.del-btn:hover { border-color: var(--err); color: var(--err); }

/* ===== Two-Way Quick / Full Detail Visibility (Issue #4) ===== */
.brief-body {
  color: var(--text);
  font-size: calc(14.5px * var(--font-scale));
  line-height: 1.78;
}
.detail-body {
  display: none;
  margin-top: 11px;
  padding-top: 10px;
  border-top: 1px dashed var(--border-strong);
  font-size: calc(14px * var(--font-scale));
  line-height: 1.8;
  color: var(--text);
}
body.mode-full .detail-body { display: block; }
.card.force-open .detail-body { display: block; }
.card.force-close .detail-body { display: none !important; }
.detail-label { font-size: 11.5px; font-weight: 700; color: var(--muted); margin-bottom: 6px; letter-spacing: 0.03em; }
.detail-content p { margin: 0 0 7px; }
.detail-content p:last-child { margin-bottom: 0; }
.detail-content ol, .detail-content ul { margin: 4px 0 7px; padding-left: 20px; }
.detail-content li { margin-bottom: 4px; }

/* Point Lists */
.pt-lead { font-weight: 600; color: var(--text); margin-bottom: 6px; line-height: 1.62; }
.pt-list, .diff-list { display: flex; flex-direction: column; gap: 6px; margin: 2px 0; }
.pt-row, .diff-pt {
  display: flex; align-items: flex-start; gap: 8px; line-height: 1.7; padding: 4px 9px;
  border-radius: 7px; background: color-mix(in srgb, var(--bg-subtle) 55%, transparent);
}
.pt-num, .pt-dot { color: var(--accent); font-weight: 700; flex: 0 0 auto; min-width: 1.25em; user-select: none; }
.diff-num { color: var(--diff-accent); font-weight: 700; flex: 0 0 auto; min-width: 1.25em; user-select: none; }
.pt-txt, .diff-txt { flex: 1; min-width: 0; }
.detail-pt-block { margin: 8px 0 10px; }

/* Handwritten section divider */
.hw-section { margin-top: 22px; padding-top: 16px; border-top: 1px solid var(--border); }
.hw-section-head {
  display: flex; align-items: baseline; justify-content: space-between; flex-wrap: wrap;
  gap: 6px 12px; margin-bottom: 12px; padding-left: 10px; border-left: 3px solid var(--diff-accent);
}
.hw-section-title { font-size: 13.5px; font-weight: 700; color: var(--diff-fg); }
.hw-section-sub { font-size: 12px; color: var(--muted); }

/* ===== Highlights, Custom Cloze, Fonts & Adaptive Colors ===== */
.kw {
  background: var(--kw-bg);
  color: var(--kw-fg);
  border-bottom: 1.5px solid var(--kw-border);
  padding: 0 3px;
  border-radius: 3px;
  font-weight: 600;
  transition: background 0.15s, color 0.15s;
}
html.builtin-cloze-off .kw {
  background: transparent;
  color: inherit;
  border-bottom: none;
  padding: 0;
  font-weight: inherit;
}
.u-cloze {
  background: var(--ucloze-bg);
  color: var(--ucloze-fg);
  border-bottom: 1.5px dashed var(--ucloze-border);
  padding: 0 3px;
  border-radius: 3px;
  font-weight: 600;
  transition: background 0.15s, color 0.15s;
}
.diff-hl {
  background: var(--diff-bg);
  color: var(--diff-fg);
  padding: 1px 5px;
  border-radius: 4px;
  border-bottom: 1.5px solid var(--diff-accent);
  font-weight: 500;
}
.tb-hl { background: linear-gradient(transparent 56%, var(--tb-hl-bg) 56%); padding: 0 1px; border-radius: 2px; }
mark.u-hl { color: inherit; padding: 0 2px; border-radius: 3px; cursor: pointer; }
mark.hl-yellow { background: #fef08a; color: #3f3100; }
mark.hl-green { background: #bbf7d0; color: #14432a; }
mark.hl-red { background: #fecdd3; color: #881337; }
span.u-wave,
mark.hl-line {
  background: transparent;
  border-bottom: none;
  text-decoration: underline wavy #2563eb;
  text-decoration-thickness: 1.6px;
  text-underline-offset: 3px;
  text-decoration-skip-ink: none;
  cursor: pointer;
}
mark.u-hl span.u-wave,
span.u-wave mark.u-hl,
mark.hl-line mark.u-hl {
  text-decoration: underline wavy #2563eb;
  text-decoration-thickness: 1.6px;
  text-underline-offset: 3px;
  text-decoration-skip-ink: none;
}
html[data-mode="dark"] mark.hl-yellow { background: rgba(250, 204, 21, 0.28); color: #fef08a; }
html[data-mode="dark"] mark.hl-green { background: rgba(74, 222, 128, 0.24); color: #bbf7d0; }
html[data-mode="dark"] mark.hl-red { background: rgba(244, 114, 182, 0.26); color: #fbcfe8; }
html[data-mode="dark"] span.u-wave,
html[data-mode="dark"] mark.hl-line,
html[data-mode="dark"] mark.u-hl span.u-wave,
html[data-mode="dark"] span.u-wave mark.u-hl,
html[data-mode="dark"] mark.hl-line mark.u-hl { text-decoration-color: #7aa2f7; }

/* Inline Fonts (Editor) */
.u-ff-wenkai { font-family: var(--ff-wenkai); }
.u-ff-serif { font-family: var(--ff-serif); }
.u-ff-fangsong { font-family: var(--ff-fangsong); }
.u-ff-mono { font-family: var(--ff-mono); font-size: 0.94em; }

/* Adaptive Semantic Text Colors (Light + Dark) */
.u-tc-red    { color: #c4283b; }
.u-tc-blue   { color: #1d4ed8; }
.u-tc-green  { color: #157a4f; }
.u-tc-amber  { color: #b45309; }
.u-tc-purple { color: #6d28d9; }
.u-tc-teal   { color: #0f766e; }
.u-tc-orange { color: #c2410c; }
.u-tc-gray   { color: #64748b; }

html[data-mode="dark"] .u-tc-red    { color: #ff7b8b; }
html[data-mode="dark"] .u-tc-blue   { color: #7aa2f7; }
html[data-mode="dark"] .u-tc-green  { color: #8cd49e; }
html[data-mode="dark"] .u-tc-amber  { color: #f2b968; }
html[data-mode="dark"] .u-tc-purple { color: #c4a7f7; }
html[data-mode="dark"] .u-tc-teal   { color: #73daca; }
html[data-mode="dark"] .u-tc-orange { color: #fb923c; }
html[data-mode="dark"] .u-tc-gray   { color: #94a3b8; }

/* Cloze Mask Mode (built-in .kw respects html.builtin-cloze-off; .u-cloze ALWAYS masks) */
body.mode-mask:not(.builtin-cloze-off) .kw,
body.mode-mask .u-cloze,
body.mode-mask.mask-user-hl mark.u-hl,
body.mode-mask.mask-user-hl span.u-wave {
  background: var(--border-strong) !important;
  color: transparent !important;
  border-bottom-color: var(--muted) !important;
  text-decoration-color: transparent !important;
  cursor: pointer;
  user-select: none;
  border-radius: 4px;
}
html.builtin-cloze-off body.mode-mask .kw {
  background: transparent !important;
  color: inherit !important;
  border-bottom-color: transparent !important;
  cursor: auto;
  user-select: text;
}
body.mode-mask:not(.builtin-cloze-off) .kw:not(.revealed):hover,
body.mode-mask .u-cloze:not(.revealed):hover,
body.mode-mask.mask-user-hl mark.u-hl:not(.revealed):hover,
body.mode-mask.mask-user-hl span.u-wave:not(.revealed):hover {
  border-bottom-color: var(--accent) !important;
  filter: brightness(0.94);
}
body.mode-mask:not(.builtin-cloze-off) .kw.revealed {
  background: var(--kw-bg) !important;
  color: var(--kw-fg) !important;
  border-bottom-color: var(--kw-border) !important;
}
body.mode-mask .u-cloze.revealed {
  background: var(--ucloze-bg) !important;
  color: var(--ucloze-fg) !important;
  border-bottom-color: var(--ucloze-border) !important;
}
body.mode-mask.mask-user-hl mark.u-hl.revealed,
body.mode-mask.mask-user-hl span.u-wave.revealed {
  background: var(--kw-bg) !important;
  color: var(--text) !important;
  text-decoration-color: #2563eb !important;
}
html[data-mode="dark"] body.mode-mask.mask-user-hl span.u-wave.revealed {
  text-decoration-color: #7aa2f7 !important;
}

/* ===== In-Place Zero-Shift Blind Recall Mode (Issue #5) ===== */
.blind-bar {
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 8px;
  flex-wrap: wrap;
  padding: 6px 10px;
  margin-bottom: 8px;
  border-radius: 8px;
  background: var(--accent-soft);
  border: 1px solid color-mix(in srgb, var(--accent) 28%, transparent);
  font-size: 12px;
  font-weight: 600;
  color: var(--accent-text);
}
.blind-bar-btns { display: inline-flex; gap: 6px; }
.mini-btn {
  border: 1px solid var(--border-strong); background: var(--surface-solid); color: var(--text);
  border-radius: 6px; padding: 2px 8px; font-family: inherit; font-size: 11.5px; font-weight: 600; cursor: pointer;
}
.mini-btn:hover { border-color: var(--accent); color: var(--accent-text); }

.card.is-blind .blind-unit {
  cursor: pointer;
  border-radius: 6px;
  position: relative;
  transition: color 0.16s ease, background-color 0.16s ease, box-shadow 0.16s ease;
}
.card.is-blind .blind-unit:not(.blind-revealed) {
  color: transparent !important;
  -webkit-text-fill-color: transparent !important;
  text-shadow: none !important;
  user-select: none;
  -webkit-user-select: none;
  background:
    repeating-linear-gradient(
      180deg,
      color-mix(in srgb, var(--border-strong) 56%, transparent) 0,
      color-mix(in srgb, var(--border-strong) 56%, transparent) 1.12em,
      transparent 1.12em,
      transparent 1.72em
    ),
    color-mix(in srgb, var(--bg-subtle) 65%, transparent);
  box-shadow: inset 0 0 0 1px color-mix(in srgb, var(--border-strong) 70%, transparent);
}
.card.is-blind .blind-unit:not(.blind-revealed) * {
  color: transparent !important;
  -webkit-text-fill-color: transparent !important;
  background: transparent !important;
  border-color: transparent !important;
  text-decoration: none !important;
  box-shadow: none !important;
}
.card.is-blind .blind-unit:not(.blind-revealed):hover {
  box-shadow: inset 0 0 0 1.5px var(--accent);
}
.card.is-blind .blind-unit.blind-revealed {
  box-shadow: inset 0 0 0 1px color-mix(in srgb, var(--ok) 35%, transparent);
  background: color-mix(in srgb, var(--ok-soft) 36%, transparent);
}
.card.is-blind .tb-note-box { opacity: 0.25; transition: opacity 0.15s; }
.card.is-blind .tb-note-box:hover { opacity: 1; }

/* Note, Memo & Summary Boxes */
.tb-note-box {
  margin-top: 9px; background: var(--note-bg); border-left: 3px solid var(--note-border);
  border-radius: 0 8px 8px 0; padding: 7px 11px; font-size: calc(12.8px * var(--font-scale));
}
.tb-note-label { display: inline-block; font-weight: 700; color: var(--warn); font-size: 12px; margin-bottom: 2px; }
.tb-note-text { color: var(--text-2); }
.user-memo-box {
  margin-top: 9px; background: var(--accent-soft); border: 1px solid color-mix(in srgb, var(--accent) 26%, transparent);
  border-radius: 8px; padding: 7px 10px;
}
.user-memo-box[hidden] { display: none; }
.user-memo-head { display: flex; justify-content: space-between; align-items: center; font-size: 11.5px; font-weight: 700; color: var(--accent-text); margin-bottom: 4px; }
.memo-clear-btn { border: none; background: none; color: var(--accent-text); font-size: 11px; cursor: pointer; text-decoration: underline; }
.user-memo-editor { font-size: calc(13px * var(--font-scale)); color: var(--text); outline: none; min-height: 22px; white-space: pre-wrap; }
.user-memo-editor:empty::before { content: attr(data-placeholder); color: var(--text-3); }

.summary-drawer {
  display: none; margin-top: 9px; background: var(--sum-bg); border: 1px solid var(--sum-border);
  border-radius: 8px; padding: 7px 11px; font-size: calc(12.8px * var(--font-scale)); color: var(--text-2);
}
body.show-summaries .summary-drawer,
.card.show-summary .summary-drawer { display: flex; align-items: baseline; gap: 8px; flex-wrap: wrap; }
.summary-badge { font-size: 11px; font-weight: 700; color: var(--short); background: var(--short-bg); padding: 1px 6px; border-radius: 5px; flex-shrink: 0; }
.summary-text { flex: 1; min-width: 180px; color: var(--text); }

/* ===== Inline Quiz & 3D Flashcards Panes ===== */
.panel-card {
  background: var(--surface);
  border: 1px solid var(--border);
  border-radius: 14px;
  padding: 18px 20px;
  box-shadow: var(--shadow);
}
.panel-head {
  display: flex; align-items: center; justify-content: space-between; gap: 10px; flex-wrap: wrap;
  margin-bottom: 12px; padding-bottom: 10px; border-bottom: 1px solid var(--border);
}
.panel-head h2 { margin: 0; font-size: 18px; font-weight: 800; }
.quiz-controls, .fc-controls-top {
  display: flex; gap: 8px; flex-wrap: wrap; align-items: center; margin-bottom: 12px;
}
.quiz-select {
  flex: 1; min-width: 200px; border: 1px solid var(--border-strong); border-radius: 8px;
  padding: 6px 10px; font-family: inherit; font-size: 13px; background: var(--surface-solid); color: var(--text);
}
.quiz-status {
  display: flex; justify-content: space-between; align-items: center; flex-wrap: wrap; gap: 6px;
  font-size: 12.5px; color: var(--muted); margin-bottom: 10px; font-variant-numeric: tabular-nums;
}
.quiz-q-card {
  background: var(--surface-soft); border: 1px solid var(--border); border-radius: 12px; padding: 16px;
}
.quiz-q-head { display: flex; align-items: flex-start; justify-content: space-between; gap: 10px; margin-bottom: 12px; }
.quiz-q-text { font-size: calc(16px * var(--font-scale)); font-weight: 700; margin: 0; line-height: 1.6; flex: 1; }
.quiz-opts { display: flex; flex-direction: column; gap: 8px; }
.quiz-opt {
  display: flex; align-items: flex-start; gap: 8px; border: 1.5px solid var(--border-strong);
  background: var(--surface-solid); border-radius: 9px; padding: 10px 13px; font-family: inherit;
  font-size: calc(13.8px * var(--font-scale)); cursor: pointer; text-align: left; width: 100%;
  min-height: 44px; color: var(--text); transition: border-color 0.14s, background 0.14s;
}
.quiz-opt:hover { border-color: var(--accent); }
.quiz-opt.selected { border-color: var(--accent); background: var(--accent-soft); font-weight: 600; }
.quiz-opt.correct { border-color: var(--ok); background: var(--ok-soft); color: var(--ok); font-weight: 600; }
.quiz-opt.wrong { border-color: var(--err); background: var(--err-soft); color: var(--err); }
.quiz-opt-key { font-weight: 700; color: var(--muted); flex-shrink: 0; }
.quiz-feedback { margin-top: 12px; padding: 10px 12px; border-radius: 9px; font-size: calc(13.2px * var(--font-scale)); line-height: 1.6; }
.quiz-feedback.ok { background: var(--ok-soft); border: 1px solid color-mix(in srgb, var(--ok) 45%, transparent); color: var(--ok); }
.quiz-feedback.err { background: var(--err-soft); border: 1px solid color-mix(in srgb, var(--err) 45%, transparent); color: var(--err); }
.quiz-foot { display: flex; justify-content: flex-end; gap: 8px; flex-wrap: wrap; margin-top: 14px; }
.quiz-summary { text-align: center; padding: 26px 12px; }
.quiz-score-big { font-size: 36px; font-weight: 800; color: var(--accent); margin: 4px 0 8px; }

/* Quiz Filter Bar, Badges & Mock Short-Answer Self-Check */
.quiz-filter-bar {
  display: flex;
  flex-wrap: wrap;
  align-items: center;
  gap: 8px 14px;
  margin-bottom: 12px;
  padding: 8px 11px;
  border-radius: 10px;
  background: var(--surface-soft);
  border: 1px solid var(--border);
}
.quiz-filter-group {
  display: inline-flex;
  align-items: center;
  gap: 5px;
  flex-wrap: wrap;
}
.q-badge-row {
  display: flex;
  align-items: center;
  gap: 6px;
  flex-wrap: wrap;
  margin-bottom: 8px;
}
.q-kind-badge, .q-src-badge {
  font-size: 11px;
  font-weight: 700;
  padding: 1.5px 7px;
  border-radius: 99px;
}
.q-kind-single { background: var(--choice-bg); color: var(--choice); }
.q-kind-multi { background: var(--essay-bg); color: var(--essay); }
.q-kind-tf { background: var(--short-bg); color: var(--short); }
.q-src-badge { background: var(--bg-subtle); color: var(--text-2); border: 1px solid var(--border); font-weight: 600; }

.mock-short-box {
  margin-top: 18px;
  padding-top: 14px;
  border-top: 1.5px dashed var(--border-strong);
}
.mock-short-box[hidden] { display: none !important; }
.mock-short-head {
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 8px;
  margin-bottom: 10px;
  font-size: 14px;
  font-weight: 800;
  color: var(--accent-text);
}
.mock-sa-item {
  background: var(--surface-soft);
  border: 1px solid var(--border);
  border-radius: 10px;
  padding: 12px 14px;
  margin-bottom: 9px;
}
.mock-sa-q {
  font-size: calc(14.5px * var(--font-scale));
  font-weight: 700;
  color: var(--text);
  margin-bottom: 8px;
  line-height: 1.6;
}
.mock-sa-ans {
  display: none;
  margin-top: 9px;
  padding: 9px 11px;
  border-radius: 8px;
  background: var(--surface-solid);
  border-left: 3px solid var(--accent);
  font-size: calc(13.5px * var(--font-scale));
  line-height: 1.75;
  color: var(--text-2);
  white-space: pre-wrap;
}
.mock-sa-item.open .mock-sa-ans { display: block; }

/* ===== Quiz Subtabs, Full Directory & Manual Wrong-Book Manager (v2.3.0) ===== */
.quiz-subtabs {
  display: inline-flex;
  gap: 4px;
  background: var(--bg-subtle);
  border: 1px solid var(--border);
  border-radius: 10px;
  padding: 3px;
  margin-bottom: 12px;
}
.quiz-subtab {
  border: none;
  background: transparent;
  color: var(--text-2);
  font-family: inherit;
  font-size: 13px;
  font-weight: 700;
  padding: 6px 13px;
  border-radius: 7px;
  cursor: pointer;
  display: inline-flex;
  align-items: center;
  gap: 6px;
}
.quiz-subtab:hover { color: var(--text); }
.quiz-subtab.active {
  background: var(--surface-solid);
  color: var(--accent-text);
  box-shadow: 0 1px 4px rgba(0, 0, 0, 0.08);
}
.qdir-wrong-badge {
  background: var(--err);
  color: #fff;
  font-size: 10.5px;
  font-weight: 800;
  padding: 0 6px;
  border-radius: 99px;
  min-width: 18px;
  text-align: center;
  font-variant-numeric: tabular-nums;
}
#quiz-dir-pane[hidden] { display: none !important; }
.qdir-toolbar {
  display: flex;
  flex-direction: column;
  gap: 8px;
  padding: 10px 12px;
  border-radius: 11px;
  background: var(--surface-soft);
  border: 1px solid var(--border);
  margin-bottom: 12px;
}
.qdir-row {
  display: flex;
  align-items: center;
  gap: 8px;
  flex-wrap: wrap;
}
.qdir-sel { min-width: 190px; flex: 1; }
.qdir-sel-sm { min-width: 110px; flex: 0 0 auto; }
.qdir-search { flex: 1; min-width: 180px; }
.qdir-list {
  display: flex;
  flex-direction: column;
  gap: 8px;
  max-height: 68vh;
  overflow-y: auto;
  padding-right: 4px;
}
.qdir-item {
  background: var(--surface-soft);
  border: 1px solid var(--border);
  border-left: 3.5px solid var(--border-strong);
  border-radius: 10px;
  padding: 10px 12px;
  content-visibility: auto;
  contain-intrinsic-size: auto 78px;
}
.qdir-item.is-wrong {
  border-left-color: var(--err);
  background: color-mix(in srgb, var(--err-soft) 32%, var(--surface-soft));
}
.qdir-item.is-fav:not(.is-wrong) {
  border-left-color: var(--warn);
  background: color-mix(in srgb, var(--warn-soft) 32%, var(--surface-soft));
}
.qdir-pill-cnt {
  display: inline-block;
  font-size: 10.5px;
  font-weight: 800;
  padding: 0 5px;
  border-radius: 99px;
  margin-left: 2px;
  font-variant-numeric: tabular-nums;
}
.qdir-pill-cnt.is-fav { background: var(--warn-soft); color: var(--warn); }
.qdir-pill-cnt.is-wrong { background: var(--err-soft); color: var(--err); }
.pill.active .qdir-pill-cnt { background: rgba(255, 255, 255, 0.24); color: inherit; }
.qdir-fav-btn {
  border: 1px solid var(--border-strong);
  background: var(--surface-solid);
  color: var(--text-2);
  border-radius: 99px;
  padding: 2px 9px;
  font-family: inherit;
  font-size: 11.5px;
  font-weight: 700;
  cursor: pointer;
  white-space: nowrap;
}
.qdir-fav-btn:hover { border-color: var(--warn); color: var(--warn); }
.qdir-fav-btn.is-fav {
  background: var(--warn-soft);
  border-color: var(--warn);
  color: var(--warn);
}
.qdir-item-head {
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 8px;
  flex-wrap: wrap;
  margin-bottom: 5px;
}
.qdir-badges { display: inline-flex; align-items: center; gap: 5px; flex-wrap: wrap; }
.qdir-idx { font-size: 11px; font-weight: 700; color: var(--muted); font-variant-numeric: tabular-nums; }
.qdir-item-acts { display: inline-flex; align-items: center; gap: 5px; flex-wrap: wrap; }
.qdir-wrong-btn {
  border: 1px solid var(--border-strong);
  background: var(--surface-solid);
  color: var(--text-2);
  border-radius: 99px;
  padding: 2px 9px;
  font-family: inherit;
  font-size: 11.5px;
  font-weight: 700;
  cursor: pointer;
  white-space: nowrap;
}
.qdir-wrong-btn:hover { border-color: var(--err); color: var(--err); }
.qdir-wrong-btn.in-wrong {
  background: var(--err-soft);
  border-color: var(--err);
  color: var(--err);
}
.qdir-stem { font-size: calc(13.6px * var(--font-scale)); font-weight: 600; color: var(--text); line-height: 1.55; }
.qdir-ans-box {
  margin-top: 8px;
  padding: 8px 10px;
  border-radius: 8px;
  background: var(--surface-solid);
  border: 1px solid var(--border);
  font-size: calc(12.8px * var(--font-scale));
  line-height: 1.6;
}
.qdir-ans-box[hidden] { display: none !important; }
.qdir-opt-row { padding: 2px 6px; border-radius: 5px; color: var(--text-2); }
.qdir-opt-row.is-correct { background: var(--ok-soft); color: var(--ok); font-weight: 700; }
.qdir-exp { margin-top: 6px; padding-top: 6px; border-top: 1px dashed var(--border); color: var(--text-2); }
.qdir-empty { text-align: center; padding: 30px 14px; color: var(--muted); font-size: 13px; }

/* ===== Quiz Exam Paper Mode (10-Question Batch + One-Time Grading, v2.5.0) ===== */
#quiz-paper-pane[hidden],
#paper-result-box[hidden],
#paper-foot[hidden],
#paper-submit-warn[hidden] { display: none !important; }
.paper-config-bar {
  display: flex;
  align-items: center;
  gap: 8px;
  flex-wrap: wrap;
  padding: 10px 12px;
  border-radius: 11px;
  background: var(--surface-soft);
  border: 1px solid var(--border);
  margin-bottom: 12px;
}
.paper-sel { min-width: 190px; flex: 1; }
.paper-sel-sm { min-width: 92px; flex: 0 0 auto; }
.paper-result-card {
  background: linear-gradient(135deg, var(--accent-soft) 0%, var(--surface-solid) 78%);
  border: 1.5px solid color-mix(in srgb, var(--accent) 40%, transparent);
  border-radius: 12px;
  padding: 14px 18px;
  margin-bottom: 12px;
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 12px;
  flex-wrap: wrap;
}
.paper-result-score { font-size: 28px; font-weight: 800; color: var(--accent); line-height: 1.15; }
.paper-result-meta { font-size: 12.5px; color: var(--text-2); margin-top: 3px; }
.paper-result-acts { display: inline-flex; gap: 7px; flex-wrap: wrap; }
.paper-sheet-nav {
  display: flex;
  align-items: center;
  gap: 5px;
  flex-wrap: wrap;
  margin-bottom: 12px;
}
.paper-sheet-dot {
  min-width: 28px;
  height: 26px;
  padding: 0 6px;
  border-radius: 7px;
  border: 1px solid var(--border-strong);
  background: var(--surface-solid);
  color: var(--text-2);
  font-family: inherit;
  font-size: 11.5px;
  font-weight: 700;
  cursor: pointer;
  font-variant-numeric: tabular-nums;
  transition: border-color 0.14s, background 0.14s, color 0.14s;
}
.paper-sheet-dot:hover { border-color: var(--accent); color: var(--accent-text); }
.paper-sheet-dot.answered { background: var(--accent-soft); border-color: var(--accent); color: var(--accent-text); }
.paper-sheet-dot.ok { background: var(--ok-soft); border-color: var(--ok); color: var(--ok); }
.paper-sheet-dot.err { background: var(--err-soft); border-color: var(--err); color: var(--err); }
.paper-questions {
  display: flex;
  flex-direction: column;
  gap: 11px;
}
.paper-q-card {
  background: var(--surface-soft);
  border: 1px solid var(--border);
  border-left: 3.5px solid var(--border-strong);
  border-radius: 12px;
  padding: 13px 15px;
  scroll-margin-top: calc(var(--topbar-h) + 16px);
}
.paper-q-card.graded-ok {
  border-left-color: var(--ok);
  background: color-mix(in srgb, var(--ok-soft) 22%, var(--surface-soft));
}
.paper-q-card.graded-err {
  border-left-color: var(--err);
  background: color-mix(in srgb, var(--err-soft) 24%, var(--surface-soft));
}
.paper-q-num {
  display: inline-flex;
  align-items: center;
  justify-content: center;
  min-width: 24px;
  height: 20px;
  padding: 0 6px;
  border-radius: 6px;
  background: var(--accent);
  color: #fff;
  font-size: 11px;
  font-weight: 800;
  font-variant-numeric: tabular-nums;
}
.paper-foot {
  position: sticky;
  bottom: 12px;
  z-index: 20;
  margin-top: 14px;
  padding: 10px 14px;
  border-radius: 12px;
  background: var(--surface-solid);
  border: 1px solid var(--border-strong);
  box-shadow: var(--shadow-lg);
  display: flex;
  align-items: center;
  justify-content: flex-end;
  gap: 10px;
  flex-wrap: wrap;
}
.paper-submit-warn {
  margin-right: auto;
  font-size: 12.5px;
  font-weight: 700;
  color: var(--warn);
}

/* Realistic Auto-Sizing Physical 3D Index Flashcards */
.fc-scene {
  perspective: 1400px;
  max-width: 780px;
  margin: 14px auto 22px;
  position: relative;
  padding-bottom: 12px;
}
.fc-scene::before,
.fc-scene::after {
  content: "";
  position: absolute;
  left: 14px;
  right: 14px;
  bottom: 4px;
  height: 28px;
  border-radius: 15px;
  background: var(--surface-soft);
  border: 1px solid var(--border-strong);
  pointer-events: none;
  z-index: 0;
}
.fc-scene::before {
  left: 24px;
  right: 24px;
  bottom: 0;
  opacity: 0.65;
  transform: rotate(-0.5deg);
}
.fc-scene::after {
  opacity: 0.85;
  transform: rotate(0.4deg);
}
.fc-card {
  position: relative;
  z-index: 2;
  display: grid;
  width: 100%;
  height: clamp(390px, 50vh, 470px);
  transform-style: preserve-3d;
  transition: transform 0.56s cubic-bezier(0.22, 1, 0.36, 1);
  cursor: pointer;
  border-radius: 16px;
  touch-action: pan-y;
  user-select: none;
  -webkit-user-select: none;
}
.fc-card.is-returning { z-index: 5; }
.fc-ghost-layer {
  position: absolute;
  top: 0;
  left: 0;
  right: 0;
  height: clamp(390px, 50vh, 470px);
  pointer-events: none;
  z-index: 6;
}
.fc-ghost-layer.is-under { z-index: 1; }
.fc-ghost-card {
  position: relative;
  width: 100%;
  height: 100%;
  border-radius: 16px;
  border: 1.5px solid var(--border-strong);
  background: linear-gradient(160deg, var(--surface-solid) 0%, var(--surface-soft) 100%);
  box-shadow: 0 22px 46px rgba(0, 0, 0, 0.16), inset 0 1px 0 rgba(255, 255, 255, 0.45);
  padding: 30px 32px 24px;
  display: flex;
  flex-direction: column;
  overflow: hidden;
  will-change: transform, opacity;
}
.fc-ghost-card::before {
  content: "";
  position: absolute;
  top: 0;
  left: 22px;
  right: 22px;
  height: 3.5px;
  border-radius: 0 0 4px 4px;
  background: var(--accent);
  opacity: 0.78;
}
.fc-ghost-card.is-front-face {
  align-items: center;
  justify-content: center;
  text-align: center;
  gap: 10px;
}
.fc-ghost-card.is-back-face {
  padding: 34px 30px 16px;
  justify-content: flex-start;
  text-align: left;
  gap: 8px;
}
.fc-ghost-card.is-back-face::before { background: var(--ok); }
html[data-motion="enhanced"] .fc-card { cursor: grab; }
.fc-card.is-dragging {
  transition: none !important;
  cursor: grabbing;
}
.fc-card.is-settling {
  transition: none !important;
}
.fc-card:hover .fc-face {
  box-shadow: 0 18px 38px rgba(0, 0, 0, 0.13), inset 0 1px 0 rgba(255, 255, 255, 0.45);
}
.fc-card.is-flipped { transform: rotateY(180deg); }
.fc-face {
  grid-area: 1 / 1;
  position: relative;
  width: 100%;
  height: 100%;
  backface-visibility: hidden;
  -webkit-backface-visibility: hidden;
  background: linear-gradient(160deg, var(--surface-solid) 0%, var(--surface-soft) 100%);
  border: 1.5px solid var(--border-strong);
  border-radius: 16px;
  padding: 30px 32px 24px;
  display: flex;
  flex-direction: column;
  justify-content: center;
  box-shadow: 0 14px 34px rgba(0, 0, 0, 0.10), inset 0 1px 0 rgba(255, 255, 255, 0.40);
  overflow: hidden;
}
.fc-face::after {
  content: "";
  position: absolute;
  inset: 0;
  pointer-events: none;
  background: linear-gradient(
    115deg,
    transparent 20%,
    rgba(255, 255, 255, calc(var(--fc-sheen, 0) * 0.28)) 50%,
    transparent 80%
  );
  opacity: var(--fc-sheen, 0);
  transition: opacity 0.12s ease;
}
.fc-face::before {
  content: "";
  position: absolute;
  top: 0;
  left: 22px;
  right: 22px;
  height: 3.5px;
  border-radius: 0 0 4px 4px;
  background: var(--accent);
  opacity: 0.78;
}
.fc-face-front {
  align-items: center;
  text-align: center;
  gap: 10px;
  overflow-y: auto;
  scrollbar-width: thin;
}
.fc-face-back {
  transform: rotateY(180deg);
  justify-content: flex-start;
  text-align: left;
  padding: 34px 30px 16px;
  gap: 8px;
}
.fc-face-back::before { background: var(--ok); }
.fc-back-scroll {
  flex: 1;
  min-height: 0;
  overflow-y: auto;
  padding-right: 4px;
  touch-action: pan-y;
  scrollbar-width: thin;
}
.fc-corner {
  position: absolute;
  top: 12px;
  left: 20px;
  font-size: 11px;
  font-weight: 700;
  letter-spacing: 0.04em;
  color: var(--muted);
}
.fc-meta { font-size: 12.5px; color: var(--muted); display: flex; gap: 8px; align-items: center; justify-content: center; flex-wrap: wrap; margin-top: 8px; }
.fc-q-title { font-size: calc(21px * var(--font-scale)); font-weight: 800; color: var(--text); line-height: 1.52; margin: 4px 0 8px; max-width: 640px; }
.fc-hint { font-size: 12px; color: var(--text-3); margin-top: 6px; }
.fc-back-body { font-size: calc(14.5px * var(--font-scale)); line-height: 1.75; color: var(--text); }
.fc-back-sum { margin-top: 6px; padding: 9px 12px; border-radius: 9px; background: var(--accent-soft); font-size: calc(13px * var(--font-scale)); color: var(--text); }
.fc-back-foot { margin-top: auto; padding-top: 8px; font-size: 11.5px; color: var(--text-3); text-align: right; }
.fc-nav-row { display: flex; align-items: center; justify-content: center; flex-wrap: wrap; gap: 10px; max-width: 780px; margin: 0 auto; }

/* Flashcard Deck Shift Micro-Lift & Mastery Overview Panel (v2.6.0) */
.fc-scene::after {
  transition: transform 0.28s cubic-bezier(0.22, 1.08, 0.36, 1), opacity 0.24s ease;
}
.fc-scene.is-deck-shift::after {
  transform: translateY(-4px) scale(1.01) rotate(0deg);
  opacity: 1;
}
.fc-mastery-bar {
  display: flex;
  align-items: center;
  gap: 14px;
  flex-wrap: wrap;
  padding: 12px 14px;
  margin-bottom: 12px;
  border-radius: 13px;
  background: linear-gradient(135deg, var(--surface-soft) 0%, color-mix(in srgb, var(--accent-soft) 45%, var(--surface-solid)) 100%);
  border: 1px solid var(--border);
  box-shadow: var(--shadow);
}
.fc-ring-wrap {
  position: relative;
  width: 56px;
  height: 56px;
  flex-shrink: 0;
  display: grid;
  place-items: center;
}
.fc-ring-svg { width: 56px; height: 56px; transform: rotate(-90deg); }
.fc-ring-bg { fill: none; stroke: var(--border); stroke-width: 5; }
.fc-ring-fg {
  fill: none;
  stroke: var(--ok);
  stroke-width: 5.2;
  stroke-linecap: round;
  transition: stroke-dashoffset 0.38s cubic-bezier(0.22, 1, 0.36, 1);
}
.fc-ring-pct {
  position: absolute;
  font-size: 12px;
  font-weight: 800;
  color: var(--text);
  font-variant-numeric: tabular-nums;
}
.fc-stats-col {
  flex: 1;
  min-width: 200px;
  display: flex;
  flex-direction: column;
  gap: 7px;
}
.fc-stat-pills {
  display: flex;
  align-items: center;
  gap: 6px;
  flex-wrap: wrap;
}
.fc-stat-pill {
  font-size: 11.5px;
  font-weight: 700;
  padding: 2px 9px;
  border-radius: 99px;
  background: var(--surface-solid);
  border: 1px solid var(--border);
  color: var(--text-2);
  font-variant-numeric: tabular-nums;
}
.fc-stat-pill.is-done {
  background: var(--ok-soft);
  border-color: color-mix(in srgb, var(--ok) 40%, transparent);
  color: var(--ok);
}
.fc-stat-pill.is-left {
  background: var(--warn-soft);
  border-color: color-mix(in srgb, var(--warn) 38%, transparent);
  color: var(--warn);
}
.fc-heatmap {
  display: flex;
  flex-wrap: wrap;
  gap: 3px;
  max-height: 44px;
  overflow-y: auto;
  padding: 1px 0;
}
.fc-heat-cell {
  width: 9px;
  height: 9px;
  border-radius: 3px;
  border: none;
  padding: 0;
  background: var(--border-strong);
  opacity: 0.62;
  cursor: pointer;
  transition: transform 0.14s ease, opacity 0.14s ease, background 0.16s ease;
}
.fc-heat-cell:hover { transform: scale(1.45); opacity: 1; }
.fc-heat-cell.done { background: var(--ok); opacity: 0.92; }
.fc-heat-cell.current {
  background: var(--accent);
  opacity: 1;
  transform: scale(1.38);
  box-shadow: 0 0 0 2px var(--accent-soft);
}
.fc-mastery-acts {
  display: inline-flex;
  align-items: center;
  gap: 6px;
  flex-wrap: wrap;
  flex-shrink: 0;
}
.fc-overview-drawer {
  margin-top: 14px;
  padding: 12px 14px;
  border-radius: 12px;
  background: var(--surface-soft);
  border: 1px solid var(--border);
}
.fc-overview-drawer[hidden] { display: none !important; }
.fc-ov-head {
  display: flex;
  align-items: center;
  gap: 8px;
  flex-wrap: wrap;
  margin-bottom: 10px;
}
.fc-ov-search { flex: 1; min-width: 170px; padding: 5px 10px; font-size: 12.5px; }
.fc-ov-list {
  display: grid;
  grid-template-columns: repeat(2, minmax(0, 1fr));
  gap: 7px;
  max-height: 360px;
  overflow-y: auto;
  padding-right: 3px;
}
.fc-ov-item {
  display: flex;
  align-items: center;
  gap: 7px;
  padding: 7px 9px;
  border-radius: 9px;
  border: 1px solid var(--border);
  border-left: 3px solid var(--border-strong);
  background: var(--surface-solid);
  min-width: 0;
  transition: border-color 0.14s, background 0.14s;
}
.fc-ov-item.done {
  border-left-color: var(--ok);
  background: color-mix(in srgb, var(--ok-soft) 28%, var(--surface-solid));
}
.fc-ov-item.current {
  border-color: var(--accent);
  border-left-color: var(--accent);
  box-shadow: 0 0 0 2px var(--accent-soft);
}
.fc-ov-jump {
  flex: 1;
  min-width: 0;
  border: none;
  background: none;
  padding: 0;
  text-align: left;
  font-family: inherit;
  cursor: pointer;
  display: flex;
  flex-direction: column;
  gap: 2px;
}
.fc-ov-meta {
  display: flex;
  align-items: center;
  gap: 5px;
  font-size: 10.5px;
  color: var(--muted);
  font-variant-numeric: tabular-nums;
}
.fc-ov-tier {
  font-size: 10px;
  font-weight: 700;
  padding: 0 5px;
  border-radius: 99px;
  line-height: 1.5;
  flex-shrink: 0;
}
.fc-ov-tier.is-direct {
  background: var(--ok-soft);
  color: var(--ok);
}
.fc-ov-tier.is-fuzzy {
  background: var(--surface-soft);
  color: var(--muted);
  border: 1px solid var(--border);
}
.fc-ov-title {
  font-size: 12.3px;
  font-weight: 600;
  color: var(--text);
  white-space: nowrap;
  overflow: hidden;
  text-overflow: ellipsis;
}
.fc-ov-item.done .fc-ov-title { color: var(--text-2); }
.fc-ov-toggle {
  border: 1px solid var(--border-strong);
  background: var(--surface-soft);
  color: var(--text-2);
  border-radius: 99px;
  padding: 2px 8px;
  font-family: inherit;
  font-size: 11px;
  font-weight: 700;
  cursor: pointer;
  flex-shrink: 0;
  white-space: nowrap;
}
.fc-ov-toggle:hover { border-color: var(--ok); color: var(--ok); }
.fc-ov-toggle.is-done {
  background: var(--ok-soft);
  border-color: var(--ok);
  color: var(--ok);
}
@media (max-width: 900px) {
  .fc-ov-list { grid-template-columns: 1fr; }
  .fc-mastery-acts { width: 100%; justify-content: flex-end; }
}

/* ===== Selection Popover ===== */
.sel-popover {
  position: fixed; z-index: 95; background: #1e2028; color: #f4f6fb;
  border-radius: 10px; padding: 5px 7px; display: none; align-items: center; gap: 3px;
  box-shadow: 0 10px 28px rgba(0, 0, 0, 0.28); flex-wrap: wrap; max-width: calc(100vw - 16px);
}
.sel-popover.show { display: flex; }
.sel-pop-btn {
  border: none; background: transparent; color: #f4f6fb; font-family: inherit;
  font-size: 12px; font-weight: 600; padding: 4px 7px; border-radius: 6px; cursor: pointer; white-space: nowrap;
}
.sel-pop-btn:hover { background: rgba(255, 255, 255, 0.16); }

/* ===== Modals (Settings, Edit, Add, Backup) ===== */
.modal-backdrop {
  position: fixed; inset: 0; background: rgba(15, 16, 22, 0.50); z-index: 100;
  display: none; align-items: center; justify-content: center; padding: 14px;
}
.modal-backdrop.open { display: flex; }
.modal {
  background: var(--surface-solid); color: var(--text); border: 1px solid var(--border);
  border-radius: 14px; max-width: 600px; width: 100%; max-height: 88vh; overflow-y: auto;
  padding: 18px 20px; box-shadow: var(--shadow-lg);
}
#edit-card-modal .modal { max-width: 780px; }
.modal-head { display: flex; justify-content: space-between; align-items: center; margin-bottom: 12px; gap: 8px; }
.modal-head h3 { margin: 0; font-size: 16.5px; font-weight: 800; }
.modal-close { border: none; background: none; font-size: 22px; color: var(--muted); cursor: pointer; line-height: 1; }
.modal-close:hover { color: var(--accent-text); }
.form-row { margin-bottom: 11px; }
.form-row label { display: block; font-size: 12.5px; font-weight: 700; margin-bottom: 4px; color: var(--text); }
.form-row input[type="text"], .form-row select, .form-row textarea {
  width: 100%; border: 1px solid var(--border-strong); border-radius: 8px; padding: 7px 10px;
  font-size: 13.5px; font-family: inherit; color: var(--text); background: var(--surface-soft);
}
.form-row textarea { min-height: 74px; resize: vertical; }
.form-grid-2 { display: grid; grid-template-columns: 1fr 1fr; gap: 10px; }
.modal-foot { display: flex; justify-content: flex-end; gap: 8px; margin-top: 14px; flex-wrap: wrap; }

/* Settings Modal */
.settings-group {
  background: var(--surface-soft); border: 1px solid var(--border); border-radius: 11px;
  padding: 12px 14px; margin-bottom: 10px; display: flex; flex-direction: column; gap: 10px;
}
.settings-group-title { font-size: 12px; font-weight: 800; color: var(--accent-text); letter-spacing: 0.03em; }
.setting-row { display: flex; align-items: center; justify-content: space-between; gap: 12px; flex-wrap: wrap; }
.setting-info { flex: 1; min-width: 180px; }
.setting-label { font-size: 13.5px; font-weight: 700; color: var(--text); }
.setting-desc { font-size: 11.8px; color: var(--muted); line-height: 1.45; }
.setting-select {
  border: 1px solid var(--border-strong); background: var(--surface-solid); color: var(--text);
  font-family: inherit; font-size: 12.5px; font-weight: 600; padding: 5px 9px; border-radius: 8px; min-width: 185px;
}
.switch { position: relative; display: inline-flex; align-items: center; width: 42px; height: 24px; flex-shrink: 0; }
.switch input { opacity: 0; width: 0; height: 0; }
.switch-slider {
  position: absolute; inset: 0; border-radius: 99px; background: var(--border-strong); cursor: pointer; transition: background 0.18s;
}
.switch-slider::before {
  content: ""; position: absolute; width: 18px; height: 18px; left: 3px; top: 3px;
  border-radius: 50%; background: #fff; transition: transform 0.18s; box-shadow: 0 1px 3px rgba(0,0,0,0.2);
}
.switch input:checked + .switch-slider { background: var(--accent); }
.switch input:checked + .switch-slider::before { transform: translateX(18px); }
.font-group { display: inline-flex; align-items: center; border: 1px solid var(--border-strong); border-radius: 8px; overflow: hidden; background: var(--surface-solid); }
.font-btn, .font-pct {
  border: none; background: transparent; color: var(--text); font-family: inherit; font-size: 12.5px;
  font-weight: 700; padding: 5px 10px; cursor: pointer;
}
.font-pct { border-left: 1px solid var(--border); border-right: 1px solid var(--border); min-width: 52px; font-variant-numeric: tabular-nums; }
.font-btn:hover, .font-pct:hover { background: var(--accent-soft); color: var(--accent-text); }
.font-credits { font-size: 11px; color: var(--muted); line-height: 1.5; }
.font-credits a { color: var(--accent-text); text-decoration: none; }
.font-credits a:hover { text-decoration: underline; }

/* Rich Card Edit Modal Toolbar */
.ec-fmt-bar {
  position: sticky; top: -18px; z-index: 6;
  background: var(--surface-soft); border: 1px solid var(--border-strong); border-radius: 10px;
  padding: 8px 10px; margin-bottom: 12px; display: flex; flex-direction: column; gap: 7px;
  box-shadow: 0 2px 10px rgba(0, 0, 0, 0.06);
}
.ec-fmt-row { display: flex; align-items: center; gap: 5px; flex-wrap: wrap; }
.ec-fmt-btn {
  border: 1px solid var(--border-strong); background: var(--surface-solid); color: var(--text);
  border-radius: 6px; padding: 3.5px 8px; font-family: inherit; font-size: 12px; font-weight: 600;
  cursor: pointer; white-space: nowrap; transition: border-color 0.14s, background 0.14s;
}
.ec-fmt-btn:hover { border-color: var(--accent); background: var(--accent-soft); color: var(--accent-text); }
.ec-fmt-btn.fmt-kw { border-color: var(--kw-border); background: var(--kw-bg); color: var(--kw-fg); }
.ec-fmt-btn.fmt-cloze { border-color: var(--ucloze-border); background: var(--ucloze-bg); color: var(--ucloze-fg); }
.ec-fmt-btn.fmt-clear { color: var(--err); border-color: color-mix(in srgb, var(--err) 40%, transparent); }
.ec-font-select {
  border: 1px solid var(--border-strong); background: var(--surface-solid); color: var(--text);
  font-family: inherit; font-size: 12px; font-weight: 600; padding: 3.5px 7px; border-radius: 6px; cursor: pointer;
}
.ec-color-dots { display: inline-flex; align-items: center; gap: 4px; flex-wrap: wrap; }
.ec-color-dot {
  width: 20px; height: 20px; border-radius: 50%; border: 2px solid var(--surface-solid);
  box-shadow: 0 0 0 1px var(--border-strong); cursor: pointer; padding: 0; transition: transform 0.12s;
}
.ec-color-dot:hover { transform: scale(1.16); box-shadow: 0 0 0 1.5px var(--accent); }
.ec-color-picker {
  width: 26px; height: 22px; padding: 0; border: 1px solid var(--border-strong); border-radius: 5px; background: transparent; cursor: pointer;
}
.ec-fmt-tip { font-size: 11px; color: var(--muted); }

.ec-pt-list { display: flex; flex-direction: column; gap: 7px; margin-bottom: 8px; }
.ec-pt-row { display: flex; align-items: flex-start; gap: 6px; }
.ec-pt-num { min-width: 22px; font-weight: 700; color: var(--accent); padding-top: 7px; text-align: center; flex-shrink: 0; }
.ec-rich-input {
  flex: 1; width: 100%; border: 1px solid var(--border-strong); border-radius: 8px; padding: 7px 10px;
  font-size: 13.5px; line-height: 1.65; background: var(--surface-solid); color: var(--text);
  min-height: 36px; outline: none; white-space: pre-wrap; word-break: break-word;
}
.ec-rich-input:focus { border-color: var(--accent); box-shadow: 0 0 0 2px var(--accent-soft); }
.ec-rich-input:empty::before { content: attr(data-placeholder); color: var(--text-3); }
.ec-rich-multi { min-height: 54px; }
.ec-rich-tall { min-height: 116px; max-height: 290px; overflow-y: auto; }
.ec-pt-btn {
  border: 1px solid var(--border); background: var(--surface-soft); color: var(--text);
  border-radius: 6px; padding: 4px 7px; font-size: 12px; cursor: pointer; flex-shrink: 0;
}
.ec-pt-btn:hover { border-color: var(--accent); color: var(--accent-text); }
.ec-pt-btn.del:hover { border-color: var(--err); color: var(--err); }

.backup-box { background: var(--surface-soft); border: 1px solid var(--border); border-radius: 10px; padding: 12px; margin-bottom: 10px; }
.backup-box h4 { margin: 0 0 5px; font-size: 13.5px; }
.backup-box p { margin: 0 0 8px; font-size: 12px; color: var(--muted); }
.backup-actions { display: flex; gap: 8px; flex-wrap: wrap; align-items: center; }

/* Empty state & Toast & Back-to-top */
.empty-state { display: none; text-align: center; padding: 40px 20px; background: var(--surface); border: 1px dashed var(--border-strong); border-radius: 12px; color: var(--muted); }
.empty-state.show { display: block; }
.toast {
  position: fixed; bottom: 22px; left: 50%; transform: translateX(-50%); z-index: 130;
  background: #1e2028; color: #f4f6fb; padding: 9px 15px; border-radius: 10px; font-size: 13px;
  display: none; align-items: center; gap: 10px; box-shadow: 0 10px 26px rgba(0, 0, 0, 0.28); max-width: calc(100vw - 24px);
}
.toast.show { display: flex; }
.toast-undo { background: rgba(255,255,255,0.18); border: none; color: #fde047; border-radius: 5px; padding: 2px 8px; font-size: 12px; cursor: pointer; font-weight: 600; }

.back-to-top {
  position: fixed; right: 22px; bottom: 24px; width: 46px; height: 46px; border-radius: 50%;
  border: 1px solid var(--border-strong); background: var(--surface-solid); color: var(--accent-text);
  box-shadow: var(--shadow-lg); cursor: pointer; display: flex; align-items: center; justify-content: center;
  z-index: 45; opacity: 0; pointer-events: none; transform: translateY(10px) scale(0.92);
  transition: opacity 0.2s ease, transform 0.2s ease; padding: 0;
}
.back-to-top.show { opacity: 1; pointer-events: auto; transform: translateY(0) scale(1); }
.back-to-top:hover { background: var(--accent); color: #fff; border-color: var(--accent); }
.btt-ring { position: absolute; inset: -1px; width: 46px; height: 46px; transform: rotate(-90deg); pointer-events: none; }
.btt-ring-bg { fill: none; stroke: var(--border); stroke-width: 2.5; }
.btt-ring-fg { fill: none; stroke: var(--accent); stroke-width: 2.8; stroke-linecap: round; transition: stroke-dashoffset 0.08s linear; }
.back-to-top:hover .btt-ring-fg { stroke: #fff; }
.btt-arrow { position: relative; z-index: 1; font-size: 17px; font-weight: 800; line-height: 1; }

.sidebar-overlay { display: none; position: fixed; inset: 0; background: rgba(0, 0, 0, 0.38); z-index: 75; }

/* ===== Mobile & Tablet Responsive (<= 900px, Zero-Overlap 2-Tier Header, No GPU Ghost Bar) ===== */
@media (max-width: 900px) {
  .topbar {
    background: var(--surface-solid);
    backdrop-filter: none;
    -webkit-backdrop-filter: none;
    transform: translateZ(0);
    isolation: isolate;
  }
  .topbar-inner { padding: 8px 12px; gap: 7px; }
  .topbar.is-compact .topbar-inner { padding: 7px 12px; gap: 0; }
  .topbar-row-top {
    grid-template-columns: minmax(0, 1fr) auto;
    grid-template-areas:
      "brand right"
      "nav nav";
    row-gap: 7px;
    column-gap: 8px;
  }
  .brand-sub-mini { display: none; }
  .brand-title { font-size: 14px; }
  .nav-pills {
    justify-self: stretch;
    width: 100%;
    display: grid;
    grid-template-columns: repeat(3, minmax(0, 1fr));
    gap: 3px;
    padding: 3px;
  }
  .nav-tab { width: 100%; justify-content: center; text-align: center; padding: 6px 4px; font-size: 12.2px; }
  .clk-time { font-size: 12.5px; }
  .clk-date { font-size: 9.5px; }
  .toolbar-right {
    justify-content: flex-start;
    flex-wrap: nowrap;
    overflow-x: auto;
    -webkit-overflow-scrolling: touch;
    scrollbar-width: none;
    padding: 4px 0 1px;
    gap: 5px;
  }
  .toolbar-right::-webkit-scrollbar { display: none; }
  .toolbar-right > * { flex-shrink: 0; }
  .tb-desktop-only { display: none !important; }

  .shell { grid-template-columns: minmax(0, 1fr) !important; }
  .sidebar {
    position: fixed;
    top: 0;
    left: 0;
    height: 100dvh;
    width: min(84vw, 310px);
    transform: translateX(-104%) !important;
    transition: transform 0.24s cubic-bezier(0.22, 1, 0.36, 1) !important;
    z-index: 85;
    background: var(--surface-solid);
    backdrop-filter: none;
    opacity: 1 !important;
    pointer-events: auto !important;
    overflow: visible !important;
    border-right: 1px solid var(--border) !important;
  }
  .sidebar::before { display: none; }
  .sidebar-scroll {
    padding: 14px 12px 26px;
    -webkit-mask-image: none;
    mask-image: none;
  }
  body.sidebar-collapsed .sidebar,
  body.sidebar-auto-hidden .sidebar { display: flex; }
  .sidebar.open { transform: translateX(0) !important; }
  .sidebar-overlay.open { display: block; }
  .sidebar-resizer, .nav-tooltip { display: none !important; }
  .fc-card, .fc-ghost-layer { height: clamp(340px, 56dvh, 460px); }
  .fc-face, .fc-ghost-card { padding: 28px 18px 16px; max-height: none; }
  .fc-face-back, .fc-ghost-card.is-back-face { padding: 30px 18px 14px; }

  .content { padding: 12px 10px 84px; }
  .filter-row {
    flex-wrap: nowrap;
    overflow-x: auto;
    -webkit-overflow-scrolling: touch;
    scrollbar-width: none;
    padding-bottom: 2px;
  }
  .filter-row::-webkit-scrollbar { display: none; }
  .filter-row > * { flex-shrink: 0; }
  .search-input { font-size: 16px; padding: 8px 30px 8px 12px; }
  .guide-grid { grid-template-columns: 1fr; }
  .hub-form-grid { grid-template-columns: 1fr; }
  .chapter { margin-top: 32px; margin-bottom: 26px; padding-top: 16px; }
  .ch-head { padding: 11px 13px; }
  .ch-head h2 { font-size: calc(18px * var(--font-scale)); }
  .qdir-sel, .qdir-sel-sm { min-width: 140px; }
  .lv-cols-4, .lv-cols-5 { grid-template-columns: repeat(2, minmax(0, 1fr)); }
  .lv-cols-3, .lv-timeline { grid-template-columns: 1fr; }
  .form-grid-2 { grid-template-columns: 1fr; }
  .modal { max-height: 86vh; padding: 15px; }
  .back-to-top { right: 14px; bottom: 18px; width: 42px; height: 42px; }
  .btt-ring { width: 42px; height: 42px; }
}

@media (max-width: 420px) {
  .brand-badge { width: 26px; height: 26px; font-size: 12px; }
  .clk-sec { display: none; }
  .icon-btn { width: 28px; height: 28px; font-size: 13.5px; }
}

@media print {
  .ambient-bg, .topbar, .sidebar, .control-deck, .card-actions, .blind-bar,
  .sel-popover, .modal-backdrop, .toast, .back-to-top, .ch-quiz-btn, .nav-tooltip { display: none !important; }
  .shell { display: block; }
  .content { max-width: 100%; padding: 0; }
  .card { break-inside: avoid; box-shadow: none; }
  .detail-body, .logic-viz { display: block !important; }
}
"""
