# -*- coding: utf-8 -*-
"""Interactive application engine for Xigai Review Guide v2.6.0."""

JS_CONTENT = r"""
(function () {
  "use strict";

  const STORAGE_KEY = "xigai_orig_notes_v2_state";
  const CIRCLED_NUMS = ["①","②","③","④","⑤","⑥","⑦","⑧","⑨","⑩","⑪","⑫","⑬","⑭","⑮","⑯","⑰","⑱","⑲","⑳"];

  const LIGHT_THEMES = ["crimson", "flexoki-light", "vitesse-light", "aurora-mist"];
  const DARK_THEMES = ["tokyo-night", "kanagawa", "rosepine-moon", "flexoki-dark"];
  const THEME_LABELS = {
    "crimson": "绯红纸墨（默认）",
    "flexoki-light": "Flexoki 暖宣纸",
    "vitesse-light": "Vitesse 极简青雾",
    "aurora-mist": "极光晴岚",
    "tokyo-night": "Tokyo Night 东京夜色",
    "kanagawa": "Kanagawa 浮世夜浪",
    "rosepine-moon": "Rosé Pine 月夜玫瑰",
    "flexoki-dark": "Flexoki 墨夜暖纸"
  };
  const LEGACY_THEME_MAP = {
    "rose-pine-dawn": "crimson",
    "everforest-light": "vitesse-light",
    "catppuccin-latte": "aurora-mist",
    "nord-light": "aurora-mist",
    "catppuccin-mocha": "tokyo-night",
    "everforest-dark": "kanagawa"
  };

  const ONLINE_FONT_URLS = {
    wenkai: "https://fontsapi.zeoseven.com/292/main/result.css",
    serif: "https://fontsapi.zeoseven.com/285/main/result.css",
    fangsong: "https://fontsapi.zeoseven.com/309/main/result.css",
    mono: "https://fontsapi.zeoseven.com/442/main/result.css"
  };
  const FONT_STACK_KEYS = ["default", "wenkai", "serif", "fangsong", "mono"];
  const TEXT_COLOR_KEYS = ["red", "blue", "green", "amber", "purple", "teal", "orange", "gray"];

  const DEFAULT_STATE = {
    done: {},
    starred: {},
    edits: {},
    memos: {},
    hidden: [],
    customCards: [],
    fontScale: 1,
    theme: "crimson",
    lastLightTheme: "crimson",
    lastDarkTheme: "tokyo-night",
    fontFamily: "default",
    onlineFonts: true,
    ambientOff: false,
    builtinClozeOff: false,
    maskUserHl: false,
    sidebarWidth: 268,
    expandedNavChapters: [],
    compactTopbar: false,
    heroCollapsed: false,
    motionMode: "enhanced",
    hubPosRows: null,
    timelineItems: null,
    timelineLayout: "auto",
    quizScores: {},
    wrongQs: [],
    favQs: [],
    recentSearches: [],
    briefReciteMode: "off",
    fullPrefs: { summary: false, mindmap: false, openMindmapChs: [] }
  };

  let state = Object.assign({}, DEFAULT_STATE);

  function loadInitialState() {
    let parsed = null;
    try {
      const emb = document.getElementById("embedded-user-state");
      if (emb && emb.textContent && emb.textContent.trim() && emb.textContent.trim() !== "null") {
        parsed = JSON.parse(emb.textContent.trim());
      }
    } catch (e) {}
    try {
      const raw = window.localStorage.getItem(STORAGE_KEY);
      if (raw) {
        const ls = JSON.parse(raw);
        parsed = parsed ? Object.assign({}, parsed, ls) : ls;
      }
    } catch (e) {}
    if (parsed && typeof parsed === "object") {
      state = Object.assign({}, DEFAULT_STATE, parsed);
      state.done = state.done || {};
      state.starred = state.starred || {};
      state.edits = state.edits || {};
      state.memos = state.memos || {};
      state.hidden = Array.isArray(state.hidden) ? state.hidden : [];
      state.customCards = Array.isArray(state.customCards) ? state.customCards : [];
      state.quizScores = state.quizScores || {};
      state.wrongQs = Array.isArray(state.wrongQs) ? state.wrongQs : [];
      state.favQs = Array.isArray(state.favQs) ? state.favQs : [];
      state.recentSearches = Array.isArray(state.recentSearches) ? state.recentSearches.filter((x) => typeof x === "string" && x.trim()).slice(0, 8) : [];
      if (!["off", "mask", "blind"].includes(state.briefReciteMode)) state.briefReciteMode = "off";
      if (!state.fullPrefs || typeof state.fullPrefs !== "object") {
        state.fullPrefs = { summary: false, mindmap: false, openMindmapChs: [] };
      } else {
        state.fullPrefs = {
          summary: !!state.fullPrefs.summary,
          mindmap: !!state.fullPrefs.mindmap,
          openMindmapChs: Array.isArray(state.fullPrefs.openMindmapChs) ? state.fullPrefs.openMindmapChs.filter((x) => typeof x === "string") : []
        };
      }
      state.expandedNavChapters = Array.isArray(state.expandedNavChapters) ? state.expandedNavChapters : [];
      if (!Array.isArray(state.hubPosRows)) state.hubPosRows = null;
      if (!Array.isArray(state.timelineItems)) state.timelineItems = null;
      if (!["auto", "horizontal", "vertical"].includes(state.timelineLayout)) state.timelineLayout = "auto";
      if (!["enhanced", "default"].includes(state.motionMode)) state.motionMode = "enhanced";
      state.heroCollapsed = !!state.heroCollapsed;
      if (typeof state.onlineFonts !== "boolean") state.onlineFonts = true;
    }
  }

  let saveDebounceTimer = null;
  function safeSaveState() {
    clearTimeout(saveDebounceTimer);
    try {
      window.localStorage.setItem(STORAGE_KEY, JSON.stringify(state));
    } catch (e) {}
  }
  function scheduleSaveState(delay) {
    clearTimeout(saveDebounceTimer);
    saveDebounceTimer = setTimeout(safeSaveState, delay || 250);
  }

  function escapeHtml(s) {
    return String(s || "").replace(/[&<>"']/g, (ch) => (
      ch === "&" ? "&amp;" :
      ch === "<" ? "&lt;" :
      ch === ">" ? "&gt;" :
      ch === '"' ? "&quot;" : "&#39;"
    ));
  }

  function normalizeTheme(name) {
    if (LIGHT_THEMES.includes(name) || DARK_THEMES.includes(name)) return name;
    if (LEGACY_THEME_MAP[name]) return LEGACY_THEME_MAP[name];
    return "crimson";
  }

  function isDarkTheme(name) {
    return DARK_THEMES.includes(name);
  }

  function applyTheme(themeName) {
    const t = normalizeTheme(themeName);
    const dark = isDarkTheme(t);
    state.theme = t;
    if (dark) state.lastDarkTheme = t;
    else state.lastLightTheme = t;
    document.documentElement.setAttribute("data-theme", t);
    document.documentElement.setAttribute("data-mode", dark ? "dark" : "light");
    const sel = document.getElementById("theme-select");
    if (sel) sel.value = t;
    const modeBtn = document.getElementById("theme-mode-btn");
    if (modeBtn) {
      modeBtn.textContent = dark ? "☀️" : "🌙";
      modeBtn.title = dark ? "切换到浅色主题" : "切换到深色主题";
    }
  }

  let fontScaleRaf = 0;
  function applyFontScale(scale) {
    const clamped = Math.max(0.8, Math.min(1.5, Math.round(Number(scale || 1) * 10) / 10));
    state.fontScale = clamped;
    const label = Math.round(clamped * 100) + "%";
    const pct = document.getElementById("font-reset-btn");
    const tbPct = document.getElementById("tb-font-reset");
    if (pct) pct.textContent = label;
    if (tbPct) tbPct.textContent = label;
    if (!fontScaleRaf) {
      fontScaleRaf = requestAnimationFrame(() => {
        fontScaleRaf = 0;
        document.documentElement.style.setProperty("--font-scale", String(state.fontScale));
      });
    }
  }

  let fontFamilyRaf = 0;
  function applyGlobalFont(fontKey) {
    const key = FONT_STACK_KEYS.includes(fontKey) ? fontKey : "default";
    state.fontFamily = key;
    const sel = document.getElementById("global-font-select");
    const tbSel = document.getElementById("tb-font-select");
    if (sel) sel.value = key;
    if (tbSel) tbSel.value = key;
    if (!fontFamilyRaf) {
      fontFamilyRaf = requestAnimationFrame(() => {
        fontFamilyRaf = 0;
        document.documentElement.style.setProperty("--font-body", "var(--ff-" + state.fontFamily + ")");
      });
    }
  }

  /* ===== Sidebar Expandable Chapter Question Trees (v2.3.0) ===== */
  const SUB_TYPE_LABELS = { choice: "选", short: "简", essay: "论" };
  let activeSubCardId = "";

  function syncSidebarExpandState() {
    const expSet = new Set(Array.isArray(state.expandedNavChapters) ? state.expandedNavChapters : []);
    const allItems = Array.from(document.querySelectorAll(".nav-ch-item[data-nav-ch]"));
    allItems.forEach((li) => {
      const cid = li.dataset.navCh;
      const open = expSet.has(cid);
      const btn = li.querySelector(".nav-exp-btn");
      const sub = li.querySelector(".nav-sub-list");
      if (btn) {
        btn.classList.toggle("open", open);
        btn.setAttribute("aria-expanded", String(open));
        btn.title = open ? "收起本章题目列表" : "展开本章具体题目";
      }
      if (sub) sub.hidden = !open;
    });
    const expAllBtn = document.getElementById("sidebar-expand-cards-btn");
    if (expAllBtn) {
      const allOpen = allItems.length > 0 && allItems.every((li) => expSet.has(li.dataset.navCh));
      expAllBtn.textContent = allOpen ? "收起题目" : "展开题目";
      expAllBtn.title = allOpen ? "一键收起各章具体题目目录" : "一键展开各章具体题目目录";
    }
  }

  function renderSidebarCardTrees() {
    document.querySelectorAll(".nav-sub-list[data-nav-sub]").forEach((ul) => {
      const cid = ul.dataset.navSub;
      const cards = Array.from(document.querySelectorAll('#study-cards-stage .card[data-ch="' + cid + '"]'))
        .filter((c) => c.dataset.userHidden !== "1")
        .sort((a, b) => Number(a.dataset.origIdx || 0) - Number(b.dataset.origIdx || 0));
      if (!cards.length) {
        ul.innerHTML = '<li style="font-size:11px;color:var(--muted);padding:3px 6px;">暂无显示题目</li>';
        return;
      }
      ul.innerHTML = cards.map((c) => {
        const id = c.dataset.id;
        const isHw = c.dataset.source === "handwritten";
        const typeKey = isHw ? "hw" : (c.dataset.type || "short");
        const typeTxt = isHw ? "手" : (SUB_TYPE_LABELS[c.dataset.type] || "题");
        const title = (c.querySelector('[data-field="title"]')?.textContent || "").trim();
        const isDone = !!(state.done && state.done[id]);
        const isAct = activeSubCardId === id;
        const cls = "nav-sub-btn" + (isDone ? " done" : "") + (isAct ? " active" : "");
        return '<li><button type="button" class="' + cls + '" data-nav-card="' + escapeHtml(id) + '" data-full-title="' + escapeHtml(title) + '" title="' + escapeHtml(title) + '">' +
          '<span class="nav-sub-dot" aria-hidden="true"></span>' +
          '<span class="nav-sub-type t-' + typeKey + '">' + typeTxt + '</span>' +
          '<span class="nav-sub-title">' + escapeHtml(title) + '</span>' +
        '</button></li>';
      }).join("");
    });
    syncSidebarExpandState();
  }

  function applyHeroCollapsed(collapsed) {
    state.heroCollapsed = !!collapsed;
    const hero = document.getElementById("hero-guide");
    const btn = document.getElementById("hero-toggle-btn");
    if (hero) hero.classList.toggle("is-collapsed", state.heroCollapsed);
    if (btn) {
      btn.textContent = state.heroCollapsed ? "展开指南 ▼" : "收起指南 ▲";
      btn.setAttribute("aria-expanded", String(!state.heroCollapsed));
    }
  }

  function syncOnlineFonts(enabled) {
    state.onlineFonts = !!enabled;
    const chk = document.getElementById("online-font-toggle");
    if (chk) chk.checked = state.onlineFonts;
    const status = document.getElementById("online-font-status");
    if (state.onlineFonts) {
      Object.keys(ONLINE_FONT_URLS).forEach((k) => {
        if (document.querySelector('link[data-online-font="' + k + '"]')) return;
        const link = document.createElement("link");
        link.rel = "stylesheet";
        link.href = ONLINE_FONT_URLS[k];
        link.setAttribute("data-online-font", k);
        link.onerror = function () {
          // Graceful silent fallback when offline
          if (status) status.textContent = "当前离线或字体节点不可达，已自动回退到系统/本地字体。";
        };
        document.head.appendChild(link);
      });
      if (status) status.textContent = "已开启联网分片加载（霞鹜文楷 / 思源宋体 / 京华老宋 / Maple Mono），离线自动回退。";
    } else {
      document.querySelectorAll("link[data-online-font]").forEach((el) => el.remove());
      if (status) status.textContent = "已关闭联网字体，仅使用系统与本机已安装字体（零外部请求）。";
    }
  }

  function applyAmbient(enabled) {
    state.ambientOff = !enabled;
    document.documentElement.classList.toggle("ambient-off", !enabled);
    const chk = document.getElementById("ambient-toggle");
    if (chk) chk.checked = enabled;
  }

  function applyBuiltinCloze(enabled) {
    state.builtinClozeOff = !enabled;
    document.documentElement.classList.toggle("builtin-cloze-off", !enabled);
    document.body.classList.toggle("builtin-cloze-off", !enabled);
    const chk = document.getElementById("builtin-cloze-toggle");
    if (chk) chk.checked = enabled;
  }

  function applyMaskUserHl(enabled) {
    state.maskUserHl = !!enabled;
    document.body.classList.toggle("mask-user-hl", state.maskUserHl);
    const chk = document.getElementById("mask-hl-toggle");
    if (chk) chk.checked = state.maskUserHl;
  }

  function applySidebarWidth(w) {
    const clamped = Math.max(190, Math.min(460, Math.round(Number(w) || 268)));
    state.sidebarWidth = clamped;
    document.documentElement.style.setProperty("--sidebar-w", clamped + "px");
    return clamped;
  }

  function updateTopbarHeightVar() {
    const tb = document.getElementById("topbar");
    if (!tb) return;
    document.documentElement.style.setProperty("--topbar-h", tb.offsetHeight + "px");
  }

  /* ===== Toast ===== */
  let toastTimer = null;
  let lastUndoFn = null;
  function showToast(msg, undoFn) {
    const el = document.getElementById("toast");
    const msgEl = document.getElementById("toast-msg");
    const undoBtn = document.getElementById("toast-undo");
    if (!el || !msgEl) return;
    msgEl.textContent = msg;
    lastUndoFn = typeof undoFn === "function" ? undoFn : null;
    if (undoBtn) undoBtn.style.display = lastUndoFn ? "inline-block" : "none";
    el.classList.add("show");
    clearTimeout(toastTimer);
    toastTimer = setTimeout(() => el.classList.remove("show"), lastUndoFn ? 4200 : 2400);
  }

  /* ===== Live Minimalist Clock ===== */
  const WEEKDAYS = ["周日", "周一", "周二", "周三", "周四", "周五", "周六"];
  function tickClock() {
    const d = new Date();
    const pad = (n) => (n < 10 ? "0" + n : String(n));
    const hEl = document.getElementById("clk-hm");
    const sEl = document.getElementById("clk-sec");
    const dEl = document.getElementById("clk-date");
    if (hEl) hEl.innerHTML = pad(d.getHours()) + '<span class="clk-colon">:</span>' + pad(d.getMinutes());
    if (sEl) sEl.textContent = pad(d.getSeconds());
    if (dEl) dEl.textContent = (d.getMonth() + 1) + "月" + d.getDate() + "日 · " + WEEKDAYS[d.getDay()];
  }

  /* ===== Open-Source Inspired Motion Engine (Auto-Animate / Spring-Easing WAAPI) ===== */
  const activeFlipAnims = new WeakMap();
  const activeViewAnims = new WeakMap();
  const VIEW_ORDER = ["study", "quiz", "flashcard"];

  function isEnhancedMotion() {
    return state.motionMode !== "default";
  }

  function applyMotionMode(mode) {
    const m = mode === "default" ? "default" : "enhanced";
    state.motionMode = m;
    document.documentElement.setAttribute("data-motion", m);
    const sel = document.getElementById("motion-mode-select");
    if (sel) sel.value = m;
    updateNavPillInk();
    const fcHint = document.querySelector("#fc-front .fc-hint");
    const fcBackFoot = document.querySelector("#fc-back .fc-back-foot");
    if (fcHint) fcHint.textContent = m === "enhanced" ? "点击或按住左右滑动翻面 · 按 Space 翻转" : "点击卡片任意位置或按 Space 翻面";
    if (fcBackFoot) fcBackFoot.textContent = m === "enhanced" ? "再次点击或按住左右滑动翻回正面" : "再次点击卡片翻回正面";
    if (m === "default") {
      cancelFcDragAnim();
      if (typeof stopSmoothWheel === "function") stopSmoothWheel();
    }
  }

  function cancelActiveFlip(el) {
    const rec = activeFlipAnims.get(el);
    if (!rec) return;
    activeFlipAnims.delete(el);
    try { rec.anim.cancel(); } catch (e) {}
    rec.cleanup();
  }

  function animateContainerToggle(container, mutateFn) {
    if (!container) return;
    if (!isEnhancedMotion() || typeof container.animate !== "function") {
      mutateFn();
      return;
    }
    cancelActiveFlip(container);
    const startH = container.getBoundingClientRect().height;
    mutateFn();
    const endH = container.getBoundingClientRect().height;
    if (Math.abs(endH - startH) < 2) return;
    const prevOverflow = container.style.overflow;
    const prevHeight = container.style.height;
    const cleanup = () => {
      container.style.overflow = prevOverflow;
      container.style.height = prevHeight;
    };
    container.style.overflow = "hidden";
    container.style.height = startH + "px";
    const expanding = endH > startH;
    const anim = container.animate(
      [{ height: startH + "px" }, { height: endH + "px" }],
      {
        duration: expanding ? 340 : 250,
        easing: expanding
          ? "cubic-bezier(0.18, 0.96, 0.32, 1.03)"
          : "cubic-bezier(0.4, 0, 0.2, 1)"
      }
    );
    const rec = { anim, cleanup };
    activeFlipAnims.set(container, rec);
    const done = () => {
      if (activeFlipAnims.get(container) === rec) {
        activeFlipAnims.delete(container);
        cleanup();
      }
    };
    anim.onfinish = done;
    anim.oncancel = done;
  }

  function animateHiddenToggle(el, willShow) {
    if (!el) return;
    if (!isEnhancedMotion() || typeof el.animate !== "function") {
      el.hidden = !willShow;
      return;
    }
    cancelActiveFlip(el);
    const cleanup = () => {
      el.style.overflow = "";
      el.style.height = "";
      el.style.opacity = "";
      el.style.transform = "";
    };
    if (willShow) {
      el.hidden = false;
      const endH = el.scrollHeight;
      if (!endH) return;
      el.style.overflow = "hidden";
      const anim = el.animate(
        [
          { height: "0px", opacity: 0, transform: "translateY(-4px)" },
          { height: endH + "px", opacity: 1, transform: "translateY(0px)" }
        ],
        { duration: 260, easing: "cubic-bezier(0.18, 0.96, 0.32, 1.03)" }
      );
      const rec = { anim, cleanup };
      activeFlipAnims.set(el, rec);
      const done = () => {
        if (activeFlipAnims.get(el) === rec) {
          activeFlipAnims.delete(el);
          cleanup();
        }
      };
      anim.onfinish = done;
      anim.oncancel = done;
    } else {
      if (el.hidden) return;
      const startH = el.getBoundingClientRect().height;
      el.style.overflow = "hidden";
      const anim = el.animate(
        [
          { height: startH + "px", opacity: 1, transform: "translateY(0px)" },
          { height: "0px", opacity: 0, transform: "translateY(-4px)" }
        ],
        { duration: 200, easing: "cubic-bezier(0.4, 0, 0.2, 1)" }
      );
      const rec = { anim, cleanup };
      activeFlipAnims.set(el, rec);
      anim.onfinish = () => {
        if (activeFlipAnims.get(el) === rec) {
          activeFlipAnims.delete(el);
          el.hidden = true;
          cleanup();
        }
      };
      anim.oncancel = () => {
        if (activeFlipAnims.get(el) === rec) {
          activeFlipAnims.delete(el);
          cleanup();
        }
      };
    }
  }

  function updateNavPillInk() {
    const wrap = document.getElementById("nav-pills");
    const ink = document.getElementById("nav-pill-ink");
    if (!wrap || !ink) return;
    if (!isEnhancedMotion()) {
      wrap.classList.remove("has-ink");
      ink.classList.remove("ready");
      return;
    }
    const activeTab = wrap.querySelector(".nav-tab.active");
    if (!activeTab) return;
    const w = activeTab.offsetWidth;
    if (!w) return;
    wrap.classList.add("has-ink");
    ink.style.width = w + "px";
    ink.style.transform = "translateX(" + activeTab.offsetLeft + "px)";
    ink.classList.add("ready");
  }

  function computeDragFlipOutcome(dx, vx, width, isFlipped) {
    const baseDeg = isFlipped ? 180 : 0;
    const span = Math.max(180, (width || 400) * 0.65);
    const rawDelta = (dx / span) * 180;
    const deltaDeg = Math.max(-195, Math.min(195, rawDelta));
    const shouldFlip = Math.abs(deltaDeg) >= 58 || (Math.abs(vx) > 0.35 && Math.abs(dx) > 24);
    const dir = dx >= 0 ? 1 : -1;
    const curDeg = baseDeg + deltaDeg;
    const targetDeg = shouldFlip ? baseDeg + dir * 180 : baseDeg;
    return { baseDeg, deltaDeg, curDeg, targetDeg, shouldFlip };
  }

  function computeSidebarAutoHidden(view) {
    return view !== "study";
  }

  /* ===== View Tab Switcher (Study / Quiz / Flashcards) ===== */
  let activeView = "study";
  function switchView(view) {
    const prevIdx = VIEW_ORDER.indexOf(activeView);
    const nextIdx = VIEW_ORDER.indexOf(view);
    const changed = view !== activeView;
    activeView = view;

    document.querySelectorAll(".nav-tab[data-view]").forEach((btn) => {
      btn.classList.toggle("active", btn.dataset.view === view);
    });
    updateNavPillInk();

    const targetPane = document.getElementById("view-" + view);
    document.querySelectorAll(".view-pane").forEach((pane) => {
      pane.classList.toggle("active", pane === targetPane);
    });
    if (changed && targetPane && isEnhancedMotion() && typeof targetPane.animate === "function") {
      const oldAnim = activeViewAnims.get(targetPane);
      if (oldAnim) { try { oldAnim.cancel(); } catch (e) {} }
      const slideX = nextIdx >= prevIdx ? 18 : -18;
      const anim = targetPane.animate(
        [
          { opacity: 0, transform: "translateX(" + slideX + "px) translateY(4px)" },
          { opacity: 1, transform: "translateX(0px) translateY(0px)" }
        ],
        { duration: 280, easing: "cubic-bezier(0.22, 1, 0.36, 1)" }
      );
      activeViewAnims.set(targetPane, anim);
    }

    // Auto-hide sidebar on Quiz / Flashcard views, restore exact prior state on Study
    const autoHide = computeSidebarAutoHidden(view);
    document.body.classList.toggle("sidebar-auto-hidden", autoHide);
    if (autoHide) {
      document.getElementById("sidebar")?.classList.remove("open");
      document.getElementById("sidebar-overlay")?.classList.remove("open");
    }

    const tb = document.getElementById("topbar");
    if (tb) {
      tb.classList.toggle("view-non-study", view !== "study");
      updateTopbarHeightVar();
      requestAnimationFrame(updateTopbarHeightVar);
    }
    hideSelPopover();
    hideNavTooltip();
    if (view === "quiz" && !quizList.length) startQuiz("random10");
    if (view === "flashcard" && !fcList.length) buildFlashcards("all");
    window.scrollTo({ top: 0, behavior: "auto" });
  }

  /* ===== Two-Way Quick/Full Detail Logic (Issue #4) ===== */
  function isCardDetailVisible(card) {
    if (card.classList.contains("is-search-card")) {
      if (card.classList.contains("force-close")) return false;
      if (card.classList.contains("search-reveal-detail") || card.classList.contains("search-full-reveal")) return true;
      return card.classList.contains("s-has-detail-hit");
    }
    if (card.classList.contains("force-open")) return true;
    if (card.classList.contains("force-close")) return false;
    return document.body.classList.contains("mode-full");
  }

  function syncCardPeekBtn(card) {
    const btn = card.querySelector(".peek-btn");
    if (!btn) return;
    const vis = isCardDetailVisible(card);
    btn.textContent = vis ? "收起原文" : "展开原文";
    btn.classList.toggle("active", vis);
  }

  function syncAllPeekBtns() {
    document.querySelectorAll(".card").forEach(syncCardPeekBtn);
  }

  let currentReadingMode = "brief";
  let currentReciteMode = "off";
  let reciteBtnAnim = null;
  let reciteTextAnim = null;
  let readBtnAnim = null;
  let readTextAnim = null;
  let syncGlobalMindmapBtn = () => {};

  function nextReciteMode(mode) {
    if (mode === "off") return "mask";
    if (mode === "mask") return "blind";
    return "off";
  }

  function resolveReadingModeTransition(fromMode, toMode, snap) {
    const s = snap || {};
    const curFull = s.fullPrefs || { summary: false, mindmap: false, openMindmapChs: [] };
    const curBriefRecite = ["off", "mask", "blind"].includes(s.briefReciteMode) ? s.briefReciteMode : "off";
    if (fromMode === toMode) {
      return {
        nextSummary: !!s.curSummary,
        nextMindmapAll: !!s.curMindmapAll,
        nextOpenMindmapChs: Array.isArray(s.curOpenMindmapChs) ? s.curOpenMindmapChs.slice() : [],
        nextReciteMode: s.curReciteMode || "off",
        updatedFullPrefs: { summary: !!curFull.summary, mindmap: !!curFull.mindmap, openMindmapChs: Array.isArray(curFull.openMindmapChs) ? curFull.openMindmapChs.slice() : [] },
        updatedBriefReciteMode: curBriefRecite
      };
    }
    if (toMode === "full") {
      // brief -> full: save brief recite choice, clear overlay, restore fullPrefs
      const savedBrief = ["off", "mask", "blind"].includes(s.curReciteMode) ? s.curReciteMode : curBriefRecite;
      return {
        nextSummary: !!curFull.summary,
        nextMindmapAll: !!curFull.mindmap,
        nextOpenMindmapChs: Array.isArray(curFull.openMindmapChs) ? curFull.openMindmapChs.slice() : [],
        nextReciteMode: "off",
        updatedFullPrefs: { summary: !!curFull.summary, mindmap: !!curFull.mindmap, openMindmapChs: Array.isArray(curFull.openMindmapChs) ? curFull.openMindmapChs.slice() : [] },
        updatedBriefReciteMode: savedBrief
      };
    }
    // full -> brief: snapshot full summary/mindmap, collapse them in brief, restore briefReciteMode
    const nextFull = {
      summary: !!s.curSummary,
      mindmap: !!s.curMindmapAll,
      openMindmapChs: Array.isArray(s.curOpenMindmapChs) ? s.curOpenMindmapChs.slice() : []
    };
    return {
      nextSummary: false,
      nextMindmapAll: false,
      nextOpenMindmapChs: [],
      nextReciteMode: curBriefRecite,
      updatedFullPrefs: nextFull,
      updatedBriefReciteMode: curBriefRecite
    };
  }

  function applyGlobalSummary(on) {
    const show = !!on;
    document.body.classList.toggle("show-summaries", show);
    const btn = document.getElementById("summary-toggle-btn");
    if (btn) btn.classList.toggle("active", show);
  }

  function applyGlobalMindmaps(allOpen, openChIds) {
    const openSet = new Set(Array.isArray(openChIds) ? openChIds : []);
    let changed = false;
    document.querySelectorAll(".mindmap-box").forEach((box) => {
      const chId = box.closest(".chapter")?.id || "";
      const shouldOpen = !!allOpen || (chId && openSet.has(chId));
      const nextCollapsed = !shouldOpen;
      if (box.classList.contains("collapsed") === nextCollapsed) return;
      box.classList.toggle("collapsed", nextCollapsed);
      const tb = box.querySelector(".mm-toggle-btn");
      if (tb) tb.textContent = shouldOpen ? "收起导图 ▲" : "展开导图 ▼";
      changed = true;
    });
    if (changed) syncGlobalMindmapBtn();
  }

  function getOpenMindmapSnapshot() {
    const boxes = Array.from(document.querySelectorAll(".mindmap-box"));
    const openChs = [];
    boxes.forEach((box) => {
      if (!box.classList.contains("collapsed")) {
        const chId = box.closest(".chapter")?.id || "";
        if (chId) openChs.push(chId);
      }
    });
    const allOpen = boxes.length > 0 && openChs.length === boxes.length;
    return { allOpen, openChs };
  }

  function captureFullPrefsFromDOM() {
    const mm = getOpenMindmapSnapshot();
    state.fullPrefs = {
      summary: document.body.classList.contains("show-summaries"),
      mindmap: mm.allOpen,
      openMindmapChs: mm.openChs
    };
  }

  function applyReciteMode(mode, opts) {
    const m = ["off", "mask", "blind"].includes(mode) ? mode : "off";
    const changed = m !== currentReciteMode;
    if (!changed && !(opts && opts.force)) return;
    currentReciteMode = m;
    const isMask = m === "mask";
    const isBlind = m === "blind";

    document.body.classList.toggle("mode-mask", isMask);
    if (!isMask) document.querySelectorAll(".revealed").forEach((el) => el.classList.remove("revealed"));
    if (isBlind !== globalBlind) {
      globalBlind = isBlind;
      document.querySelectorAll(".card").forEach((card) => applyInPlaceBlind(card, isBlind));
    }

    const btn = document.getElementById("recite-mode-btn");
    const iconEl = document.getElementById("rc-icon");
    const labelEl = document.getElementById("rc-label");
    const meta = m === "mask"
      ? { icon: "🙈", label: "挖空", aria: "背诵遮罩：挖空（点击切至盲背）", toast: "已切换至 🙈 挖空模式（点击遮块逐个揭晓）" }
      : (m === "blind"
        ? { icon: "👁", label: "盲背", aria: "背诵遮罩：盲背（点击关闭）", toast: "已切换至 👁 盲背模式（原位遮盖，点击条目逐条核对）" }
        : { icon: "👀", label: "背诵：关", aria: "背诵遮罩：关闭（点击切换挖空/盲背）", toast: "已关闭背诵遮罩" });

    if (btn) {
      btn.dataset.recite = m;
      btn.classList.toggle("active", m !== "off");
      btn.setAttribute("aria-label", meta.aria);
      btn.querySelectorAll(".rc-dot").forEach((d) => d.classList.toggle("active", d.dataset.dot === m));
    }
    if (iconEl) iconEl.textContent = meta.icon;
    if (labelEl) labelEl.textContent = meta.label;

    if (opts && opts.animate && changed && isEnhancedMotion() && btn && typeof btn.animate === "function") {
      if (reciteBtnAnim) { try { reciteBtnAnim.cancel(); } catch (e) {} }
      reciteBtnAnim = btn.animate(
        [
          { transform: "scale(0.92)" },
          { transform: "scale(1.06)" },
          { transform: "scale(1)" }
        ],
        { duration: 280, easing: "cubic-bezier(0.22, 1.15, 0.36, 1)" }
      );
      if (labelEl && typeof labelEl.animate === "function") {
        if (reciteTextAnim) { try { reciteTextAnim.cancel(); } catch (e) {} }
        reciteTextAnim = labelEl.animate(
          [
            { opacity: 0, transform: "translateY(5px)" },
            { opacity: 1, transform: "translateY(0)" }
          ],
          { duration: 220, easing: "cubic-bezier(0.22, 1, 0.36, 1)" }
        );
      }
    }

    if (opts && opts.persist && currentReadingMode === "brief") {
      state.briefReciteMode = m;
      safeSaveState();
    }
    if (opts && opts.toast && changed) {
      showToast(meta.toast);
    }
  }

  let modeIdleSyncTimer = 0;

  function getVisibleViewportCards(topMargin, bottomMargin, maxCount) {
    const vh = window.innerHeight || 900;
    const minBottom = typeof topMargin === "number" ? topMargin : -40;
    const maxTop = vh + (typeof bottomMargin === "number" ? bottomMargin : 60);
    const limit = typeof maxCount === "number" ? maxCount : 12;
    const out = [];
    if (rankedCards.length > 0) {
      const sCards = document.querySelectorAll("#search-results-list .card");
      for (let i = 0; i < sCards.length; i++) {
        const c = sCards[i];
        if (c.dataset.userHidden === "1" || c.style.display === "none") continue;
        const rect = c.getBoundingClientRect();
        if (rect.top > maxTop) break;
        if (rect.bottom > minBottom) {
          out.push({ card: c, rect });
          if (out.length >= limit) break;
        }
      }
      return out;
    }
    const chapters = document.querySelectorAll("#chapters-root .chapter");
    for (let i = 0; i < chapters.length; i++) {
      const ch = chapters[i];
      if (ch.style.display === "none") continue;
      const chRect = ch.getBoundingClientRect();
      if (chRect.bottom < minBottom) continue;
      if (chRect.top > maxTop) break;
      const cards = ch.querySelectorAll(".card");
      for (let j = 0; j < cards.length; j++) {
        const c = cards[j];
        if (c.dataset.userHidden === "1" || c.style.display === "none") continue;
        const rect = c.getBoundingClientRect();
        if (rect.top > maxTop) break;
        if (rect.bottom > minBottom) {
          out.push({ card: c, rect });
          if (out.length >= limit) return out;
        }
      }
    }
    return out;
  }

  function captureViewportAnchor() {
    const scrollY = window.scrollY || document.documentElement.scrollTop || 0;
    const topLine = (document.getElementById("topbar")?.offsetHeight || 96) + 14;
    if (scrollY < 40) return { atTop: true, scrollY, topLine, el: null, id: "", rectTop: 0, rectBottom: 0 };
    const vis = getVisibleViewportCards(topLine + 20, 60, 12);
    if (vis.length) {
      const first = vis[0];
      return {
        atTop: false,
        scrollY,
        topLine,
        el: first.card,
        id: first.card.id || "",
        rectTop: first.rect.top,
        rectBottom: first.rect.bottom
      };
    }
    const hub = document.getElementById("memory-hub");
    if (hub) {
      const r = hub.getBoundingClientRect();
      if (r.bottom > topLine + 20) {
        return {
          atTop: false,
          scrollY,
          topLine,
          el: hub,
          id: "memory-hub",
          rectTop: r.top,
          rectBottom: r.bottom
        };
      }
    }
    return { atTop: true, scrollY, topLine, el: null, id: "", rectTop: 0, rectBottom: 0 };
  }

  function computeModeAnchorTarget(anchor, toMode, topLine) {
    if (!anchor || anchor.atTop) return { atTop: true, targetTop: 0 };
    const line = typeof topLine === "number" ? topLine : (anchor.topLine || 110);
    if (anchor.rectTop >= line) return { atTop: false, targetTop: anchor.rectTop };
    if (toMode === "full") return { atTop: false, targetTop: anchor.rectTop };
    return { atTop: false, targetTop: Math.max(line, anchor.rectTop) };
  }

  function lockViewportAnchor(anchorEl, targetTop, opts) {
    const htmlEl = document.documentElement;
    const prevBehavior = htmlEl.style.scrollBehavior;
    stopSmoothWheel();
    htmlEl.style.scrollBehavior = "auto";
    const applyDelta = () => {
      if (!anchorEl) {
        window.scrollTo(0, 0);
        return;
      }
      const delta = anchorEl.getBoundingClientRect().top - targetTop;
      if (Math.abs(delta) > 2) window.scrollBy(0, delta);
    };
    applyDelta();
    requestAnimationFrame(() => {
      applyDelta();
      if (opts && typeof opts.onFirstFrame === "function") opts.onFirstFrame();
      requestAnimationFrame(() => {
        applyDelta();
        htmlEl.style.scrollBehavior = prevBehavior;
        if (typeof window.__refreshSpyNow === "function") window.__refreshSpyNow();
        if (opts && typeof opts.onDone === "function") opts.onDone();
      });
    });
  }

  function setGlobalReadingMode(mode) {
    const nextMode = mode === "full" ? "full" : "brief";
    if (nextMode === currentReadingMode) return;
    if (modeIdleSyncTimer) {
      clearTimeout(modeIdleSyncTimer);
      modeIdleSyncTimer = 0;
    }
    const anchor = captureViewportAnchor();
    const targetInfo = computeModeAnchorTarget(anchor, nextMode, anchor.topLine);
    const mm = getOpenMindmapSnapshot();
    const trans = resolveReadingModeTransition(currentReadingMode, nextMode, {
      curSummary: document.body.classList.contains("show-summaries"),
      curMindmapAll: mm.allOpen,
      curOpenMindmapChs: mm.openChs,
      curReciteMode: currentReciteMode,
      fullPrefs: state.fullPrefs,
      briefReciteMode: state.briefReciteMode
    });
    state.fullPrefs = trans.updatedFullPrefs;
    state.briefReciteMode = trans.updatedBriefReciteMode;
    currentReadingMode = nextMode;

    const isFull = nextMode === "full";
    document.body.classList.toggle("mode-full", isFull);
    document.body.classList.toggle("mode-brief", !isFull);
    const readBtn = document.getElementById("read-mode-btn");
    const rmIcon = document.getElementById("rm-icon");
    const rmLabel = document.getElementById("rm-label");
    if (readBtn) {
      readBtn.dataset.read = nextMode;
      readBtn.setAttribute("aria-label", isFull ? "当前：原文模式（点击切换速背模式）" : "当前：速背模式（点击切换原文模式）");
      readBtn.querySelectorAll(".rc-dot[data-rdot]").forEach((d) => d.classList.toggle("active", d.dataset.rdot === nextMode));
    }
    if (rmIcon) rmIcon.textContent = isFull ? "📖" : "⚡";
    if (rmLabel) rmLabel.textContent = isFull ? "原文" : "速背";
    if (isEnhancedMotion() && readBtn && typeof readBtn.animate === "function") {
      if (readBtnAnim) { try { readBtnAnim.cancel(); } catch (e) {} }
      readBtnAnim = readBtn.animate(
        [
          { transform: "scale(0.92)" },
          { transform: "scale(1.06)" },
          { transform: "scale(1)" }
        ],
        { duration: 280, easing: "cubic-bezier(0.22, 1.15, 0.36, 1)" }
      );
      if (rmLabel && typeof rmLabel.animate === "function") {
        if (readTextAnim) { try { readTextAnim.cancel(); } catch (e) {} }
        readTextAnim = rmLabel.animate(
          [
            { opacity: 0, transform: "translateY(5px)" },
            { opacity: 1, transform: "translateY(0)" }
          ],
          { duration: 220, easing: "cubic-bezier(0.22, 1, 0.36, 1)" }
        );
      }
    }

    // Only clear cards that actually carry override classes (avoids touching all 119 cards)
    document.querySelectorAll(".card.force-open, .card.force-close").forEach((card) => {
      card.classList.remove("force-open", "force-close");
    });

    applyGlobalSummary(trans.nextSummary);
    applyGlobalMindmaps(trans.nextMindmapAll, trans.nextOpenMindmapChs);
    applyReciteMode(trans.nextReciteMode, { animate: true, persist: false, toast: false });
    if (globalBlind) {
      document.querySelectorAll(".card").forEach((card) => applyInPlaceBlind(card, true));
    }

    const pulseTarget = (!targetInfo.atTop && anchor.el && anchor.el.classList && anchor.el.classList.contains("card")) ? anchor.el : null;
    if (pulseTarget) pulseTarget.classList.remove("mode-anchor-pulse");

    // Lock scroll before paint; run chapter-pruned visible-card animations on rAF #1 (zero forced reflow)
    lockViewportAnchor(targetInfo.atTop ? null : anchor.el, targetInfo.targetTop, {
      onFirstFrame: () => {
        const vis = getVisibleViewportCards(-40, 60, 6);
        vis.forEach((item) => syncCardPeekBtn(item.card));
        if (isEnhancedMotion()) {
          if (isFull) {
            vis.forEach((item) => {
              const c = item.card;
              if (c.classList.contains("is-collapsed")) return;
              const secs = c.querySelectorAll(".detail-body, .logic-viz");
              secs.forEach((sec) => {
                if (typeof sec.animate === "function") {
                  sec.animate(
                    [
                      { opacity: 0, transform: "translateY(-8px)" },
                      { opacity: 1, transform: "translateY(0)" }
                    ],
                    { duration: 240, easing: "cubic-bezier(0.22, 1, 0.36, 1)" }
                  );
                }
              });
              if (trans.nextSummary || c.classList.contains("show-summary")) {
                const sd = c.querySelector(".summary-drawer");
                if (sd && typeof sd.animate === "function") {
                  sd.animate(
                    [
                      { opacity: 0, transform: "translateY(-6px)" },
                      { opacity: 1, transform: "translateY(0)" }
                    ],
                    { duration: 220, easing: "cubic-bezier(0.22, 1, 0.36, 1)" }
                  );
                }
              }
            });
          } else {
            vis.forEach((item) => {
              if (typeof item.card.animate === "function") {
                item.card.animate([{ opacity: 0.72 }, { opacity: 1 }], { duration: 180, easing: "ease-out" });
              }
            });
          }
        }
        if (pulseTarget) {
          pulseTarget.classList.add("mode-anchor-pulse");
          setTimeout(() => pulseTarget.classList.remove("mode-anchor-pulse"), 700);
        }
      }
    });

    showToast(isFull ? "已切换至 📖 原文模式（已保持当前位置）" : "已切换至 ⚡ 速背模式（已保持当前位置）");
    modeIdleSyncTimer = setTimeout(() => {
      modeIdleSyncTimer = 0;
      syncAllPeekBtns();
      safeSaveState();
    }, 90);
  }

  /* ===== In-Place Zero-Shift Blind Recall Engine (Issue #5) ===== */
  let globalBlind = false;

  function collectBlindUnits(card) {
    const units = [];
    const brief = card.querySelector(".brief-body");
    if (brief) {
      const rows = brief.querySelectorAll(".pt-row .pt-txt, .diff-pt .diff-txt");
      if (rows.length > 0) {
        rows.forEach((el) => units.push(el));
      } else {
        const sub = brief.querySelectorAll("li, p");
        if (sub.length > 0) sub.forEach((el) => units.push(el));
        else if (brief.textContent.trim()) units.push(brief);
      }
    }
    if (isCardDetailVisible(card)) {
      const dc = card.querySelector(".detail-content");
      if (dc) {
        const blocks = dc.querySelectorAll("p, li");
        if (blocks.length > 0) blocks.forEach((el) => units.push(el));
        else if (dc.textContent.trim()) units.push(dc);
      }
    }
    return units;
  }

  function updateBlindBarStatus(card) {
    const bar = card.querySelector(".blind-bar");
    if (!bar) return;
    const units = Array.from(card.querySelectorAll(".blind-unit"));
    const revealed = units.filter((u) => u.classList.contains("blind-revealed")).length;
    const status = bar.querySelector(".blind-status");
    if (status) status.textContent = "🧠 盲背自测 · 已核对 " + revealed + " / " + units.length + " 条（点击原位逐条核对）";
    const toggleAllBtn = bar.querySelector('[data-blind-cmd="toggle-all"]');
    if (toggleAllBtn) {
      toggleAllBtn.textContent = (units.length > 0 && revealed === units.length) ? "🙈 全部遮盖" : "👁 全部核对";
    }
  }

  function applyInPlaceBlind(card, enable) {
    // Clear existing markers first cleanly
    card.querySelectorAll(".blind-unit").forEach((el) => {
      el.classList.remove("blind-unit", "blind-revealed");
      el.removeAttribute("data-blind-bound");
    });
    const oldBar = card.querySelector(".blind-bar");
    const btn = card.querySelector(".blind-card-btn");

    if (!enable) {
      card.classList.remove("is-blind");
      if (oldBar) oldBar.remove();
      if (btn) {
        btn.classList.remove("active");
        btn.textContent = "🙈 盲背";
      }
      return;
    }

    card.classList.add("is-blind");
    const units = collectBlindUnits(card);
    units.forEach((el) => {
      el.classList.add("blind-unit");
      el.setAttribute("title", "点击核对 / 重新遮盖");
    });

    if (!oldBar) {
      const bar = document.createElement("div");
      bar.className = "blind-bar";
      bar.innerHTML =
        '<span class="blind-status"></span>' +
        '<div class="blind-bar-btns">' +
          '<button type="button" class="mini-btn" data-blind-cmd="toggle-all">👁 全部核对</button>' +
          '<button type="button" class="mini-btn" data-blind-cmd="exit">退出盲背</button>' +
        '</div>';
      const top = card.querySelector(".card-top");
      if (top && top.nextSibling) card.insertBefore(bar, top.nextSibling);
      else card.appendChild(bar);
    }

    if (btn) {
      btn.classList.add("active");
      btn.textContent = "👁 退出";
    }
    updateBlindBarStatus(card);
  }

  /* ===== Original Snapshots & Undo Stack ===== */
  const ORIGINAL_CARD_MAP = {};
  const undoStack = [];
  let activeMarkTarget = null;

  function captureOriginalCards() {
    document.querySelectorAll(".card").forEach((card) => {
      const id = card.dataset.id;
      if (!id || card.dataset.custom === "1" || ORIGINAL_CARD_MAP[id]) return;
      const t = card.querySelector('[data-field="title"]');
      const b = card.querySelector('[data-field="brief"]');
      const d = card.querySelector(".detail-content");
      const s = card.querySelector(".summary-text");
      ORIGINAL_CARD_MAP[id] = {
        title: t ? t.textContent : "",
        brief: b ? b.innerHTML : "",
        detail: d ? d.innerHTML : "",
        summary: s ? s.innerHTML : ""
      };
    });
  }

  function updateUndoBtn() {
    const btn = document.getElementById("undo-btn");
    if (!btn) return;
    btn.disabled = undoStack.length === 0;
    btn.title = undoStack.length > 0
      ? "撤回上一步标注或修改 (Ctrl+Z，可撤回 " + undoStack.length + " 步)"
      : "暂无可撤回的标注或修改 (Ctrl+Z)";
  }

  function pushUndoSnapshot(card) {
    if (!card) return;
    const t = card.querySelector('[data-field="title"]');
    const b = card.querySelector('[data-field="brief"]');
    const d = card.querySelector(".detail-content");
    const s = card.querySelector(".summary-text");
    const snapClean = (el) => {
      if (!el) return "";
      const c = el.cloneNode(true);
      stripSearchHighlights(c);
      return c.innerHTML;
    };
    undoStack.push({
      cardId: card.dataset.id,
      title: t ? t.textContent : "",
      brief: snapClean(b),
      detail: snapClean(d),
      summary: snapClean(s)
    });
    if (undoStack.length > 40) undoStack.shift();
    updateUndoBtn();
  }

  function setCardSummaryHtml(card, html) {
    let drawer = card.querySelector(".summary-drawer");
    const trimmed = (html || "").trim();
    if (!trimmed) {
      if (drawer) drawer.remove();
      return;
    }
    if (!drawer) {
      drawer = document.createElement("div");
      drawer.className = "summary-drawer";
      drawer.dataset.summaryFor = card.dataset.id;
      drawer.innerHTML = '<span class="summary-badge">💡 助记与总结</span><div class="summary-text"></div>';
      card.appendChild(drawer);
      const actions = card.querySelector(".card-actions");
      if (actions && !actions.querySelector(".sum-btn")) {
        const btn = document.createElement("button");
        btn.className = "act-btn sum-btn";
        btn.type = "button";
        btn.dataset.action = "summary";
        btn.textContent = "助记";
        const editBtn = actions.querySelector(".edit-btn");
        if (editBtn) actions.insertBefore(btn, editBtn);
        else actions.appendChild(btn);
      }
    }
    const txt = drawer.querySelector(".summary-text");
    if (txt) txt.innerHTML = trimmed;
  }

  function saveCardEdits(card) {
    const id = card.dataset.id;
    const t = card.querySelector('[data-field="title"]');
    const b = card.querySelector('[data-field="brief"]');
    const d = card.querySelector(".detail-content");
    const s = card.querySelector(".summary-text");
    // Strip transient blind classes before serializing
    const stripBlind = (el) => {
      if (!el) return "";
      const c = el.cloneNode(true);
      stripSearchHighlights(c);
      c.querySelectorAll(".blind-unit, .blind-revealed").forEach((x) => {
        x.classList.remove("blind-unit", "blind-revealed");
        if (x.getAttribute("title") === "点击核对 / 重新遮盖") x.removeAttribute("title");
      });
      return c.innerHTML.replace(/\u200B/g, "");
    };
    const briefHtml = stripBlind(b);
    const detailHtml = stripBlind(d);
    const sumHtml = stripBlind(s);
    if (card.dataset.custom === "1") {
      const idx = (state.customCards || []).findIndex((x) => x.id === id);
      if (idx >= 0) {
        state.customCards[idx].title = t ? t.textContent.trim() : "";
        state.customCards[idx].briefHtml = briefHtml;
        state.customCards[idx].detailHtml = detailHtml;
        state.customCards[idx].summary = sumHtml;
      }
    } else {
      state.edits[id] = {
        title: t ? t.textContent.trim() : "",
        brief: briefHtml,
        detail: detailHtml,
        summary: sumHtml
      };
    }
    safeSaveState();
  }

  function performUndo() {
    if (undoStack.length === 0) {
      showToast("没有可撤回的操作");
      return;
    }
    const snap = undoStack.pop();
    updateUndoBtn();
    const card = document.getElementById("card-" + snap.cardId);
    if (!card) return;
    const t = card.querySelector('[data-field="title"]');
    const b = card.querySelector('[data-field="brief"]');
    const d = card.querySelector(".detail-content");
    if (t) t.textContent = snap.title;
    if (b) b.innerHTML = snap.brief;
    if (d) d.innerHTML = snap.detail;
    setCardSummaryHtml(card, snap.summary);
    saveCardEdits(card);
    if (card.classList.contains("is-blind")) applyInPlaceBlind(card, true);
    showToast("已撤回上一步标注/修改");
  }

  /* ===== Multi-Line Safe TreeWalker Formatting Engine (Issues #2 & #7) ===== */
  const INLINE_FMT_SELECTOR = "span.kw, span.u-cloze, span.tb-hl, mark.u-hl, mark, span.u-wave, strong, b, span.u-ff, span.u-tc";
  const BLOCK_TAGS = new Set(["P", "DIV", "LI", "UL", "OL", "BLOCKQUOTE", "H1", "H2", "H3", "H4", "H5", "H6", "SECTION", "ARTICLE", "TABLE", "TR", "TD", "TH"]);
  const SKIP_PARENT_SELECTOR = ".pt-num, .diff-num, .pt-dot, .detail-label, .tb-note-label, button, .blind-bar";

  function isBlockEl(el) {
    return !!(el && el.nodeType === 1 && BLOCK_TAGS.has(el.tagName));
  }

  function isSameInlineWrapper(a, b) {
    if (!a || !b || a.nodeType !== 1 || b.nodeType !== 1) return false;
    if (a.tagName !== b.tagName) return false;
    if (a.className !== b.className) return false;
    if ((a.getAttribute("style") || "") !== (b.getAttribute("style") || "")) return false;
    return a.matches(INLINE_FMT_SELECTOR);
  }

  function splitTextOutOfAncestors(textNode, rootEl, matchSelector) {
    const preserved = [];
    let guard = 0;
    while (textNode.parentElement && textNode.parentElement !== rootEl && guard++ < 24) {
      const parent = textNode.parentElement;
      if (isBlockEl(parent)) break;
      const isMatch = parent.matches(matchSelector);
      if (!isMatch) {
        // Check if an outer inline ancestor matches (stopping at block boundary)
        let hasOuter = false;
        let cur = parent.parentElement;
        while (cur && cur !== rootEl && !isBlockEl(cur)) {
          if (cur.matches(matchSelector)) { hasOuter = true; break; }
          cur = cur.parentElement;
        }
        if (!hasOuter) break;
        preserved.push(parent.cloneNode(false));
      }
      const grand = parent.parentNode;
      if (!grand) break;
      const before = document.createRange();
      before.setStart(parent, 0);
      before.setEndBefore(textNode);
      const beforeFrag = before.extractContents();
      const after = document.createRange();
      after.setStartAfter(textNode);
      after.setEnd(parent, parent.childNodes.length);
      const afterFrag = after.extractContents();

      if (beforeFrag.childNodes.length && (beforeFrag.textContent.replace(/\u200B/g, "").length > 0)) {
        const bWrap = parent.cloneNode(false);
        bWrap.appendChild(beforeFrag);
        grand.insertBefore(bWrap, parent);
      }
      grand.insertBefore(textNode, parent);
      if (afterFrag.childNodes.length && (afterFrag.textContent.replace(/\u200B/g, "").length > 0)) {
        const aWrap = parent.cloneNode(false);
        aWrap.appendChild(afterFrag);
        grand.insertBefore(aWrap, parent.nextSibling);
      }
      grand.removeChild(parent);
    }
    // Re-wrap non-matching intermediate inline wrappers (e.g. wavy underline inside highlight)
    for (let i = preserved.length - 1; i >= 0; i--) {
      if (!textNode.parentNode) break;
      const w = preserved[i];
      textNode.parentNode.insertBefore(w, textNode);
      w.appendChild(textNode);
    }
  }

  function cleanupInlineFormats(rootEl) {
    if (!rootEl) return;
    // Remove empty format wrappers
    rootEl.querySelectorAll(INLINE_FMT_SELECTOR).forEach((el) => {
      if (!el.textContent.replace(/\u200B/g, "") && !el.querySelector("img, svg, br")) {
        el.remove();
      }
    });
    // Merge adjacent identical inline wrappers
    let changed = true;
    let passes = 0;
    while (changed && passes++ < 4) {
      changed = false;
      const all = Array.from(rootEl.querySelectorAll(INLINE_FMT_SELECTOR));
      for (const el of all) {
        if (!el.parentNode) continue;
        const next = el.nextSibling;
        if (next && isSameInlineWrapper(el, next)) {
          while (next.firstChild) el.appendChild(next.firstChild);
          next.remove();
          el.normalize();
          changed = true;
        }
      }
    }
  }

  function collectTextSlices(range, rootEl) {
    const slices = [];
    const walker = document.createTreeWalker(rootEl, NodeFilter.SHOW_TEXT, {
      acceptNode(node) {
        if (!node.nodeValue) return NodeFilter.FILTER_REJECT;
        const parent = node.parentElement;
        if (!parent || !rootEl.contains(parent)) return NodeFilter.FILTER_REJECT;
        if (parent.closest(SKIP_PARENT_SELECTOR)) return NodeFilter.FILTER_REJECT;
        if (!range.intersectsNode(node)) return NodeFilter.FILTER_REJECT;
        return NodeFilter.FILTER_ACCEPT;
      }
    });
    let n;
    while ((n = walker.nextNode())) {
      const start = n === range.startContainer ? range.startOffset : 0;
      const end = n === range.endContainer ? range.endOffset : n.nodeValue.length;
      if (end <= start) continue;
      const sliceTxt = n.nodeValue.slice(start, end).replace(/\u200B/g, "");
      if (!sliceTxt) continue;
      // Skip pure inter-block whitespace
      if (!sliceTxt.trim() && (isBlockEl(n.previousSibling) || isBlockEl(n.nextSibling) || n.parentElement === rootEl)) {
        continue;
      }
      slices.push({ node: n, start, end });
    }
    return slices;
  }

  function isolateTextSlice(slice) {
    let target = slice.node;
    if (slice.end < target.nodeValue.length) target.splitText(slice.end);
    if (slice.start > 0) target = target.splitText(slice.start);
    return target;
  }

  function makeFormatSpec(action) {
    if (action === "kw") return { tag: "span", cls: "kw", group: "span.kw" };
    if (action === "u-cloze") return { tag: "span", cls: "u-cloze", group: "span.u-cloze" };
    if (action === "tbhl") return { tag: "span", cls: "tb-hl", group: "span.tb-hl" };
    if (action === "bold") return { tag: "strong", cls: "", group: "strong, b" };
    if (action === "hl-line") return { tag: "span", cls: "u-wave hl-line", group: "span.u-wave, mark.hl-line" };
    if (action === "clear-wave") return { clear: "span.u-wave, mark.hl-line" };
    if (action.startsWith("hl-")) return { tag: "mark", cls: "u-hl " + action, group: "mark.u-hl:not(.hl-line), mark:not(.hl-line):not(.search-hl)" };
    if (action.startsWith("font:")) {
      const fk = action.slice(5);
      if (fk === "default" || !FONT_STACK_KEYS.includes(fk)) return { clear: "span.u-ff" };
      return { tag: "span", cls: "u-ff u-ff-" + fk, group: "span.u-ff" };
    }
    if (action.startsWith("color:")) {
      const ck = action.slice(6);
      if (ck === "clear" || ck === "default") return { clear: "span.u-tc" };
      if (TEXT_COLOR_KEYS.includes(ck)) return { tag: "span", cls: "u-tc u-tc-" + ck, group: "span.u-tc" };
      if (/^#[0-9a-fA-F]{6}$/.test(ck)) return { tag: "span", cls: "u-tc u-tc-custom", styleColor: ck, group: "span.u-tc" };
    }
    if (action === "clear" || action === "eraser") return { clear: INLINE_FMT_SELECTOR };
    return null;
  }

  function formatRangeByTextNodes(range, rootEl, action) {
    const spec = makeFormatSpec(action);
    if (!spec || !range || !rootEl) return 0;
    const slices = collectTextSlices(range, rootEl);
    if (slices.length === 0) return 0;

    // Isolate all text nodes first (in reverse order so offsets inside same node stay valid)
    const nodes = [];
    for (let i = slices.length - 1; i >= 0; i--) {
      nodes.unshift(isolateTextSlice(slices[i]));
    }

    for (const tn of nodes) {
      if (!tn.parentNode) continue;
      if (spec.clear) {
        splitTextOutOfAncestors(tn, rootEl, spec.clear);
      } else {
        // Strip same-group wrapper first to prevent duplicate nesting
        if (spec.group) splitTextOutOfAncestors(tn, rootEl, spec.group);
        const wrap = document.createElement(spec.tag);
        if (spec.cls) wrap.className = spec.cls;
        if (spec.styleColor) wrap.style.color = spec.styleColor;
        tn.parentNode.insertBefore(wrap, tn);
        wrap.appendChild(tn);
      }
    }

    cleanupInlineFormats(rootEl);

    // Restore clean selection covering modified text nodes
    const sel = window.getSelection();
    if (sel && nodes.length > 0) {
      try {
        const first = nodes[0];
        const last = nodes[nodes.length - 1];
        const nr = document.createRange();
        nr.setStart(first, 0);
        nr.setEnd(last, last.nodeValue.length);
        sel.removeAllRanges();
        sel.addRange(nr);
      } catch (e) {}
    }
    return nodes.length;
  }

  function cleanRichHtml(el) {
    if (!el) return "";
    const txt = el.textContent.replace(/\u200B/g, "").trim();
    if (!txt) return "";
    const clone = el.cloneNode(true);
    stripSearchHighlights(clone);
    cleanupInlineFormats(clone);
    return clone.innerHTML
      .replace(/\u200B/g, "")
      .replace(/(?:<br\s*\/?>\s*)+$/i, "")
      .trim();
  }

  function ensureTrailingPlainCaret(editor) {
    if (!editor || !editor.lastChild) return;
    const last = editor.lastChild;
    if (last.nodeType === 1 && last.matches && last.matches(INLINE_FMT_SELECTOR)) {
      editor.appendChild(document.createTextNode("\u200B"));
    }
  }

  /* ===== Smart Tiered Search & Tight-Window Subsequence (v2.10.0) ===== */
  function isSubsequence(needle, hay) {
    let i = 0;
    for (let j = 0; j < hay.length && i < needle.length; j++) {
      if (hay[j] === needle[i]) i++;
    }
    return i === needle.length;
  }

  function findTightSubsequence(sub, str) {
    const s = String(sub || "");
    const h = String(str || "");
    if (!s || !h || s.length > h.length) return null;
    const maxSpan = Math.max(s.length * 3 + 2, 8);
    const breakRe = /[。！？；\n\r]/;
    const firstCh = s[0];
    let best = null;
    let bestSpan = Infinity;
    for (let start = 0; start <= h.length - s.length; start++) {
      if (h[start] !== firstCh) continue;
      const limit = Math.min(h.length, start + maxSpan);
      const idxs = [start];
      let j = 1;
      let broken = false;
      for (let i = start + 1; i < limit && j < s.length; i++) {
        if (breakRe.test(h[i])) { broken = true; break; }
        if (h[i] === s[j]) {
          idxs.push(i);
          j++;
        }
      }
      if (!broken && j === s.length) {
        const end = idxs[idxs.length - 1] + 1;
        const span = end - start;
        if (span < bestSpan) {
          bestSpan = span;
          best = { start, end, indices: idxs };
          if (span === s.length) break;
        }
      }
    }
    return best;
  }

  function isMetaLikeQuery(qRaw) {
    return /^(第[一二三四五六七八九十\d]+章|导论|ch\d+|p\d+|\d{1,3})$/i.test(String(qRaw || "").trim());
  }

  function levenshtein(a, b) {
    if (Math.abs(a.length - b.length) > 2) return 99;
    const m = a.length, n = b.length;
    const dp = Array.from({ length: m + 1 }, () => new Array(n + 1).fill(0));
    for (let i = 0; i <= m; i++) dp[i][0] = i;
    for (let j = 0; j <= n; j++) dp[0][j] = j;
    for (let i = 1; i <= m; i++) {
      for (let j = 1; j <= n; j++) {
        dp[i][j] = a[i - 1] === b[j - 1]
          ? dp[i - 1][j - 1]
          : 1 + Math.min(dp[i - 1][j], dp[i][j - 1], dp[i - 1][j - 1]);
      }
    }
    return dp[m][n];
  }

  function countLiteralOccurrences(hay, needle) {
    if (!hay || !needle) return 0;
    let count = 0;
    let pos = 0;
    while (count < 6) {
      const idx = hay.indexOf(needle, pos);
      if (idx === -1) break;
      count++;
      pos = idx + Math.max(1, needle.length);
    }
    return count;
  }

  function scoreTextMatch(query, fields) {
    const qRaw = String(query || "").trim().toLowerCase();
    if (!qRaw) return { score: 1, tier: "all" };
    const tokens = qRaw.split(/\s+/).filter(Boolean);
    if (!tokens.length) return { score: 1, tier: "all" };
    const f = fields || {};
    const title = String(f.title || "").toLowerCase();
    const brief = String(f.brief || "").toLowerCase();
    const hasSemanticExtra = (f.detail !== undefined || f.summary !== undefined || f.viz !== undefined || f.memo !== undefined);
    const detail = String(f.detail || "").toLowerCase();
    const summary = String(f.summary || "").toLowerCase();
    const viz = String(f.viz || "").toLowerCase();
    const memo = String(f.memo || "").toLowerCase();
    const meta = String(f.meta || "").toLowerCase();
    const contentBody = hasSemanticExtra
      ? [brief, detail, summary, viz, memo].filter(Boolean).join(" ")
      : String(f.full || brief).toLowerCase();
    const fullAll = [title, contentBody, meta].filter(Boolean).join(" ");
    const metaLike = isMetaLikeQuery(qRaw);
    let bodyWords = null;

    let tokenScore = 0;
    let directContentCount = 0;
    let directMetaOnlyCount = 0;

    for (const tk of tokens) {
      let tkScore = 0;
      let hitKind = "none";
      const tIdx = title.indexOf(tk);
      const bIdx = brief.indexOf(tk);
      if (title === tk) { tkScore = 6000; hitKind = "content"; }
      else if (title.startsWith(tk)) { tkScore = 4500; hitKind = "content"; }
      else if (tIdx !== -1) { tkScore = 3500 + Math.max(0, 80 - tIdx); hitKind = "content"; }
      else if (bIdx !== -1) { tkScore = 2200 + Math.max(0, 40 - Math.floor(bIdx / 12)); hitKind = "content"; }
      else if (hasSemanticExtra && detail.includes(tk)) { tkScore = 1500; hitKind = "content"; }
      else if (hasSemanticExtra && (summary.includes(tk) || viz.includes(tk) || memo.includes(tk))) { tkScore = 1100; hitKind = "content"; }
      else if (!hasSemanticExtra && contentBody.includes(tk)) { tkScore = 1300; hitKind = "content"; }
      else if (meta.includes(tk)) { tkScore = metaLike ? 2600 : 450; hitKind = metaLike ? "content" : "meta"; }
      else if (!metaLike && tk.length >= 2 && /[\u4e00-\u9fa5]/.test(tk) && findTightSubsequence(tk, title)) { tkScore = 300; hitKind = "fuzzy"; }
      else if (!metaLike && tk.length >= 2 && /[\u4e00-\u9fa5]/.test(tk) && findTightSubsequence(tk, brief)) { tkScore = 180; hitKind = "fuzzy"; }
      else if (!metaLike && tk.length >= 2 && /[\u4e00-\u9fa5]/.test(tk) && findTightSubsequence(tk, contentBody)) { tkScore = 90; hitKind = "fuzzy"; }
      else if (!metaLike && tk.length >= 3 && /^[a-z0-9]+$/.test(tk)) {
        if (!bodyWords) bodyWords = fullAll.match(/[a-z0-9]+/g) || [];
        for (const w of bodyWords) {
          if (levenshtein(tk, w) <= 1) { tkScore = 80; hitKind = "fuzzy"; break; }
        }
      }
      if (tkScore === 0) return { score: 0, tier: "none" };
      if (hitKind === "content") {
        directContentCount++;
        const occ = countLiteralOccurrences(title + " " + contentBody, tk);
        if (occ > 1) tkScore += Math.min(120, (occ - 1) * 20);
      } else if (hitKind === "meta") {
        directMetaOnlyCount++;
      }
      tokenScore += tkScore;
    }

    let phraseBonus = 0;
    let phraseHit = "none";
    const pTitleIdx = title.indexOf(qRaw);
    const pBriefIdx = brief.indexOf(qRaw);
    if (title === qRaw) { phraseBonus = 200000; phraseHit = "content"; }
    else if (title.startsWith(qRaw)) { phraseBonus = 140000; phraseHit = "content"; }
    else if (pTitleIdx !== -1) { phraseBonus = 110000 + Math.max(0, 120 - pTitleIdx); phraseHit = "content"; }
    else if (pBriefIdx !== -1) {
      const bOcc = countLiteralOccurrences(brief, qRaw);
      phraseBonus = 80000 + Math.max(0, 80 - Math.floor(pBriefIdx / 10)) + Math.min(200, Math.max(0, bOcc - 1) * 40);
      phraseHit = "content";
    } else if (hasSemanticExtra && detail.includes(qRaw)) {
      const dOcc = countLiteralOccurrences(detail, qRaw);
      phraseBonus = 58000 + Math.min(200, Math.max(0, dOcc - 1) * 40);
      phraseHit = "content";
    } else if (hasSemanticExtra && summary.includes(qRaw)) {
      phraseBonus = 42000; phraseHit = "content";
    } else if (hasSemanticExtra && viz.includes(qRaw)) {
      phraseBonus = 36000; phraseHit = "content";
    } else if (hasSemanticExtra && memo.includes(qRaw)) {
      phraseBonus = 32000; phraseHit = "content";
    } else if (!hasSemanticExtra && contentBody.includes(qRaw)) {
      phraseBonus = 52000; phraseHit = "content";
    } else if (meta.includes(qRaw)) {
      phraseBonus = metaLike ? 95000 : 16000;
      phraseHit = metaLike ? "content" : "meta";
    }

    const allContentDirect = directContentCount === tokens.length;
    const onlyMetaDirect = directContentCount === 0 && directMetaOnlyCount === tokens.length && !metaLike;
    const directBonus = allContentDirect ? 12000 : 0;
    let tier = "fuzzy";
    if (phraseHit === "content") tier = "exact";
    else if (allContentDirect) tier = "direct";
    else if (phraseHit === "meta" || onlyMetaDirect) tier = "meta";
    else if (directContentCount > 0) tier = "direct";
    return { score: phraseBonus + directBonus + tokenScore, tier };
  }

  function scoreCardMatchDetail(card, query) {
    const title = card.querySelector('[data-field="title"]')?.textContent || "";
    const brief = card.querySelector('[data-field="brief"]')?.textContent || "";
    const detailContent = card.querySelector(".detail-content")?.textContent || "";
    const tbNote = card.querySelector(".tb-note-text")?.textContent || "";
    const detail = (detailContent + " " + tbNote).trim();
    const summary = card.querySelector(".summary-text")?.textContent || "";
    const viz = card.querySelector(".logic-viz")?.textContent || "";
    const memo = card.querySelector(".user-memo-editor")?.textContent || "";
    const chLabel = (typeof CH_NAMES === "object" && CH_NAMES && CH_NAMES[card.dataset.ch]) ? CH_NAMES[card.dataset.ch] : (card.dataset.ch || "");
    const meta = (chLabel + " " + (card.dataset.pages || "")).trim();
    return scoreTextMatch(query, { title, brief, detail, summary, viz, memo, meta });
  }

  function scoreCardMatch(card, query) {
    return scoreCardMatchDetail(card, query).score;
  }

  /* ===== Filters, Progress & DOM Sync ===== */
  const selectedTypes = new Set();
  let selectedSource = "all";
  let filterStarred = false;
  let filterNote = false;
  let filterMine = false;

  function cardHasMyMarks(card) {
    const id = card.dataset.id;
    if (state.starred && state.starred[id]) return true;
    if (state.memos && state.memos[id]) return true;
    if (card.querySelector("mark.u-hl, span.u-wave, span.u-cloze, span.u-ff, span.u-tc")) return true;
    return false;
  }

  function updateProgress() {
    const cards = Array.from(document.querySelectorAll(".card")).filter((c) => c.dataset.userHidden !== "1");
    const total = cards.length;
    const done = cards.filter((c) => state.done && state.done[c.dataset.id]).length;
    const pct = total ? Math.round((done / total) * 100) : 0;
    const tEl = document.getElementById("prog-text");
    const bEl = document.getElementById("prog-bar");
    const pEl = document.getElementById("prog-pct");
    if (tEl) tEl.textContent = done + " / " + total;
    if (bEl) bEl.style.width = pct + "%";
    if (pEl) pEl.textContent = pct + "%";
    const starredCnt = cards.filter((c) => state.starred && state.starred[c.dataset.id]).length;
    const sfCntEl = document.getElementById("starred-filter-cnt");
    if (sfCntEl) sfCntEl.textContent = String(starredCnt);

    document.querySelectorAll("[data-ch-cnt]").forEach((cntEl) => {
      const chId = cntEl.dataset.chCnt;
      const chCards = cards.filter((c) => c.dataset.ch === chId);
      const chDone = chCards.filter((c) => state.done && state.done[c.dataset.id]).length;
      cntEl.textContent = chDone + "/" + chCards.length;
      const navLink = cntEl.closest(".nav-link");
      if (navLink && navLink.dataset.fullTitle) {
        navLink.title = navLink.dataset.fullTitle + "（已掌握 " + chDone + "/" + chCards.length + "）";
      }
    });

    // Mindmap done dots
    document.querySelectorAll(".mm-node[data-mm-id]").forEach((n) => {
      n.classList.toggle("mm-done", !!(state.done && state.done[n.dataset.mmId]));
    });

    // Sidebar nested card done dots
    document.querySelectorAll(".nav-sub-btn[data-nav-card]").forEach((b) => {
      b.classList.toggle("done", !!(state.done && state.done[b.dataset.navCard]));
    });
  }

  function syncQuizBadges() {
    document.querySelectorAll(".ch-quiz-btn[data-open-quiz]").forEach((btn) => {
      const chId = btn.dataset.openQuiz;
      const badge = btn.querySelector(".ch-quiz-score");
      if (!badge) return;
      const rec = state.quizScores && state.quizScores[chId];
      badge.textContent = rec ? (rec.best + "/" + rec.total) : "";
    });
  }

  function syncTypePills() {
    const allBtn = document.querySelector('#type-pills [data-type="all"]');
    if (allBtn) allBtn.classList.toggle("active", selectedTypes.size === 0);
    ["choice", "short", "essay"].forEach((t) => {
      const btn = document.querySelector('#type-pills [data-type="' + t + '"]');
      if (btn) btn.classList.toggle("active", selectedTypes.has(t));
    });
  }

  const cardHomeAnchors = new WeakMap();
  const cardSearchSnapshots = new WeakMap();
  let rankedCards = [];
  let searchExpandAll = false;
  let lastSearchQuery = "";
  let wasSearchActive = false;
  let preSearchScrollY = null;
  let preSearchAnchorId = "";
  let preSearchAnchorTop = 0;

  const SEARCH_CARD_CLASSES = [
    "is-search-card", "is-search-collapsed", "is-search-focused", "search-full-reveal",
    "s-has-title-hit", "s-has-brief-hit", "s-has-detail-hit", "s-has-viz-hit",
    "s-has-summary-hit", "s-has-memo-hit",
    "search-reveal-detail", "search-reveal-viz", "search-reveal-summary", "search-reveal-memo"
  ];
  const SEARCH_BLOCK_CLASSES = ["s-hit-block", "s-nonhit-hide", "s-dim-block", "s-sec-hit"];

  function syncSearchExpandAllBtn() {
    const btn = document.getElementById("search-expand-all-btn");
    if (!btn) return;
    btn.textContent = searchExpandAll ? "仅看命中段" : "展开全部结果";
    btn.classList.toggle("active", searchExpandAll);
    const hasResults = rankedCards.length > 0;
    btn.hidden = !hasResults;
  }

  function updateSearchMoreBarLabel(card) {
    if (!card) return;
    const bar = card.querySelector(".search-more-bar");
    if (!bar) return;
    const fullOpen = card.classList.contains("search-full-reveal");
    const cnt = Number(bar.dataset.hiddenCnt || 0);
    bar.textContent = fullOpen
      ? "▲ 收起为仅看命中段"
      : (cnt > 0 ? "··· 展开完整卡片（已收起 " + cnt + " 处未命中内容）" : "··· 展开完整卡片");
  }

  function pushRecentSearch(list, query, limit) {
    const q = String(query || "").trim();
    if (!q) return Array.isArray(list) ? list.slice(0, limit || 8) : [];
    const max = limit || 8;
    const qLower = q.toLowerCase();
    const next = [q];
    (Array.isArray(list) ? list : []).forEach((item) => {
      const s = String(item || "").trim();
      if (s && s.toLowerCase() !== qLower && next.length < max) next.push(s);
    });
    return next.slice(0, max);
  }

  function capturePreSearchAnchor() {
    preSearchScrollY = window.scrollY || document.documentElement.scrollTop || 0;
    preSearchAnchorId = "";
    preSearchAnchorTop = 0;
    const tbH = (document.getElementById("topbar")?.offsetHeight || 96) + 12;
    const vis = getVisibleViewportCards(tbH, 60, 12);
    if (vis.length) {
      preSearchAnchorId = vis[0].card.id || "";
      preSearchAnchorTop = vis[0].rect.top;
    }
    if (!preSearchAnchorId) {
      const hub = document.getElementById("memory-hub");
      if (hub) {
        const r = hub.getBoundingClientRect();
        if (r.bottom > tbH) {
          preSearchAnchorId = "memory-hub";
          preSearchAnchorTop = r.top;
        }
      }
    }
  }

  function restorePreSearchPosition() {
    if (preSearchScrollY === null) return;
    const savedY = preSearchScrollY;
    const savedId = preSearchAnchorId;
    const savedTop = preSearchAnchorTop;
    preSearchScrollY = null;
    preSearchAnchorId = "";
    preSearchAnchorTop = 0;
    stopSmoothWheel();
    const htmlEl = document.documentElement;
    const prevBehavior = htmlEl.style.scrollBehavior;
    htmlEl.style.scrollBehavior = "auto";
    window.scrollTo(0, savedY);
    requestAnimationFrame(() => {
      if (savedId) {
        const anchorEl = document.getElementById(savedId);
        if (anchorEl) {
          const delta = anchorEl.getBoundingClientRect().top - savedTop;
          if (Math.abs(delta) > 4) window.scrollBy(0, delta);
        }
      }
      htmlEl.style.scrollBehavior = prevBehavior;
      if (typeof window.__refreshSpyNow === "function") window.__refreshSpyNow();
    });
  }

  function findSearchHighlightRanges(text, query) {
    const src = String(text || "");
    const qRaw = String(query || "").trim().toLowerCase();
    if (!src || !qRaw) return { ranges: [], hasDirect: false };
    const lower = src.toLowerCase();
    const tokens = qRaw.split(/\s+/).filter(Boolean);
    const needles = Array.from(new Set([qRaw].concat(tokens))).sort((a, b) => b.length - a.length);

    const rawDirect = [];
    for (const nd of needles) {
      if (!nd) continue;
      let pos = 0;
      while (pos <= lower.length - nd.length) {
        const idx = lower.indexOf(nd, pos);
        if (idx === -1) break;
        rawDirect.push({ start: idx, end: idx + nd.length, fuzzy: false });
        pos = idx + nd.length;
      }
    }

    const mergeIntervals = (arr) => {
      if (!arr.length) return [];
      const sorted = arr.slice().sort((a, b) => (a.start - b.start) || (b.end - a.end));
      const out = [Object.assign({}, sorted[0])];
      for (let i = 1; i < sorted.length; i++) {
        const prev = out[out.length - 1];
        const cur = sorted[i];
        if (cur.start <= prev.end && cur.fuzzy === prev.fuzzy) {
          if (cur.end > prev.end) prev.end = cur.end;
        } else if (cur.start < prev.end) {
          if (cur.end > prev.end) out.push({ start: prev.end, end: cur.end, fuzzy: cur.fuzzy });
        } else {
          out.push(Object.assign({}, cur));
        }
      }
      return out;
    };

    if (rawDirect.length) {
      return { ranges: mergeIntervals(rawDirect), hasDirect: true };
    }

    const rawFuzzy = [];
    for (const tk of tokens) {
      if (tk.length >= 2 && /[\u4e00-\u9fa5]/.test(tk)) {
        const tight = findTightSubsequence(tk, lower);
        if (tight && tight.indices) {
          for (const k of tight.indices) rawFuzzy.push({ start: k, end: k + 1, fuzzy: true });
        }
      }
    }
    return { ranges: mergeIntervals(rawFuzzy), hasDirect: false };
  }

  function highlightMatchHtml(text, query) {
    const src = String(text || "");
    const res = findSearchHighlightRanges(src, query);
    if (!res.ranges.length) return escapeHtml(src);
    let out = "";
    let cursor = 0;
    for (const r of res.ranges) {
      if (r.start > cursor) out += escapeHtml(src.slice(cursor, r.start));
      out += '<mark class="search-hl' + (r.fuzzy ? ' is-fuzzy' : '') + '">' + escapeHtml(src.slice(r.start, r.end)) + '</mark>';
      cursor = r.end;
    }
    if (cursor < src.length) out += escapeHtml(src.slice(cursor));
    return out;
  }

  function stripSearchHighlights(root) {
    if (!root || !root.querySelectorAll) return;
    const marks = Array.from(root.querySelectorAll("mark.search-hl"));
    for (const m of marks) {
      const p = m.parentNode;
      if (!p) continue;
      while (m.firstChild) p.insertBefore(m.firstChild, m);
      p.removeChild(m);
      if (typeof p.normalize === "function") p.normalize();
    }
    if (root.classList) {
      SEARCH_BLOCK_CLASSES.forEach((c) => root.classList.remove(c));
    }
    root.querySelectorAll(".s-hit-block, .s-nonhit-hide, .s-dim-block, .s-sec-hit").forEach((el) => {
      SEARCH_BLOCK_CLASSES.forEach((c) => el.classList.remove(c));
    });
    root.querySelectorAll(".search-more-bar, .search-rank-badge").forEach((b) => b.remove());
  }

  const SEARCH_HL_SKIP_SEL = ".pt-num, .diff-num, .pt-dot, .detail-label, .tb-note-label, .summary-badge, .user-memo-head, .search-rank-badge, .search-more-bar, button, svg, script, style, mark.search-hl";

  function highlightElementCrossNodes(el, query) {
    if (!el || !query) return false;
    const doc = el.ownerDocument || document;
    const walker = doc.createTreeWalker(el, NodeFilter.SHOW_TEXT, {
      acceptNode(node) {
        if (!node.nodeValue) return NodeFilter.FILTER_REJECT;
        const p = node.parentElement;
        if (!p || p.closest(SEARCH_HL_SKIP_SEL)) return NodeFilter.FILTER_REJECT;
        return NodeFilter.FILTER_ACCEPT;
      }
    });
    const entries = [];
    let combined = "";
    let n;
    while ((n = walker.nextNode())) {
      const val = n.nodeValue;
      entries.push({ node: n, start: combined.length, end: combined.length + val.length, val });
      combined += val;
    }
    if (!entries.length || !combined.trim()) return false;
    const res = findSearchHighlightRanges(combined, query);
    if (!res.ranges.length) return false;

    for (let ei = entries.length - 1; ei >= 0; ei--) {
      const ent = entries[ei];
      if (!ent.node.parentNode) continue;
      const localRanges = [];
      for (const r of res.ranges) {
        if (r.end <= ent.start || r.start >= ent.end) continue;
        localRanges.push({
          start: Math.max(0, r.start - ent.start),
          end: Math.min(ent.val.length, r.end - ent.start),
          fuzzy: !!r.fuzzy
        });
      }
      if (!localRanges.length) continue;
      const frag = doc.createDocumentFragment();
      let cursor = 0;
      for (const lr of localRanges) {
        if (lr.start > cursor) frag.appendChild(doc.createTextNode(ent.val.slice(cursor, lr.start)));
        const mk = doc.createElement("mark");
        mk.className = "search-hl" + (lr.fuzzy ? " is-fuzzy" : "");
        mk.textContent = ent.val.slice(lr.start, lr.end);
        frag.appendChild(mk);
        cursor = lr.end;
      }
      if (cursor < ent.val.length) frag.appendChild(doc.createTextNode(ent.val.slice(cursor)));
      ent.node.parentNode.replaceChild(frag, ent.node);
    }
    return true;
  }

  function applyBlockFocus(container, blockSelector, query) {
    if (!container) return { hit: false, hiddenCnt: 0 };
    const blocks = Array.from(container.querySelectorAll(blockSelector))
      .filter((el) => !el.closest(".search-more-bar") && !el.parentElement?.closest(blockSelector));
    if (!blocks.length) {
      const hit = highlightElementCrossNodes(container, query);
      if (hit) container.classList.add("s-hit-block");
      return { hit, hiddenCnt: 0 };
    }
    let hitAny = false;
    let hitCnt = 0;
    const hitArr = [];
    for (const blk of blocks) {
      const hit = highlightElementCrossNodes(blk, query);
      hitArr.push({ blk, hit });
      if (hit) { hitAny = true; hitCnt++; }
    }
    if (!hitAny) {
      // Fallback for phrase spanning across sibling blocks
      const wholeHit = highlightElementCrossNodes(container, query);
      if (wholeHit) {
        container.classList.add("s-hit-block");
        return { hit: true, hiddenCnt: 0 };
      }
      return { hit: false, hiddenCnt: 0 };
    }
    let hiddenCnt = 0;
    for (const item of hitArr) {
      if (item.hit) item.blk.classList.add("s-hit-block");
      else {
        item.blk.classList.add("s-nonhit-hide");
        hiddenCnt++;
      }
    }
    return { hit: true, hiddenCnt };
  }

  function applySearchHighlightsAndFocus(card, query, matchInfo) {
    if (!card || !query) return;
    const titleEl = card.querySelector('[data-field="title"]');
    const titleHit = titleEl ? highlightElementCrossNodes(titleEl, query) : false;

    const briefEl = card.querySelector('[data-field="brief"]');
    const briefRes = applyBlockFocus(briefEl, ".pt-lead, .pt-row, .diff-pt, p, li", query);

    const detailEl = card.querySelector(".detail-body");
    const detailContent = detailEl ? detailEl.querySelector(".detail-content") : null;
    const tbNoteBox = detailEl ? detailEl.querySelector(".tb-note-box") : null;
    const detailContentRes = applyBlockFocus(detailContent, ".detail-pt-block, p, li", query);
    let tbNoteHit = false;
    if (tbNoteBox) {
      const tbTxt = tbNoteBox.querySelector(".tb-note-text") || tbNoteBox;
      tbNoteHit = highlightElementCrossNodes(tbTxt, query);
      if (tbNoteHit) tbNoteBox.classList.add("s-hit-block");
    }
    const detailHit = detailContentRes.hit || tbNoteHit;
    if (detailHit) {
      if (!detailContentRes.hit && detailContent) detailContent.classList.add("s-nonhit-hide");
      if (!tbNoteHit && tbNoteBox) tbNoteBox.classList.add("s-nonhit-hide");
    }

    const summaryEl = card.querySelector(".summary-text");
    const summaryHit = summaryEl ? highlightElementCrossNodes(summaryEl, query) : false;
    if (summaryHit && summaryEl) summaryEl.classList.add("s-hit-block");

    const vizEl = card.querySelector(".logic-viz");
    const vizRes = applyBlockFocus(vizEl, ".lv-head, .lv-box, .lv-base-bar", query);
    const vizHit = vizRes.hit;

    const memoEl = card.querySelector(".user-memo-editor");
    const memoHit = memoEl ? highlightElementCrossNodes(memoEl, query) : false;
    if (memoHit && memoEl) memoEl.classList.add("s-hit-block");

    const hitSections = [];
    if (titleHit) hitSections.push("title");
    if (briefRes.hit) hitSections.push("brief");
    if (detailHit) hitSections.push("detail");
    if (vizHit) hitSections.push("viz");
    if (summaryHit) hitSections.push("summary");
    if (memoHit) hitSections.push("memo");

    card.classList.add("is-search-card");
    card.classList.toggle("s-has-title-hit", titleHit);
    card.classList.toggle("s-has-brief-hit", briefRes.hit);
    card.classList.toggle("s-has-detail-hit", detailHit);
    card.classList.toggle("s-has-viz-hit", vizHit);
    card.classList.toggle("s-has-summary-hit", summaryHit);
    card.classList.toggle("s-has-memo-hit", memoHit);
    card.dataset.searchHitSections = hitSections.join(",");

    const anyBodyHit = briefRes.hit || detailHit || vizHit || summaryHit || memoHit;
    let hiddenCount = 0;
    if (anyBodyHit) {
      card.classList.add("is-search-focused");
      card.classList.remove("is-collapsed");
      hiddenCount += briefRes.hiddenCnt + detailContentRes.hiddenCnt;
      if (briefEl && !briefRes.hit) hiddenCount++;
      if (detailEl && !detailHit) hiddenCount++;
      if (vizEl && !vizHit) hiddenCount++;
      if (summaryEl && !summaryHit) hiddenCount++;
      if (memoEl && memoEl.textContent.trim() && !memoHit) hiddenCount++;
      if (hiddenCount > 0) {
        const moreBar = document.createElement("button");
        moreBar.type = "button";
        moreBar.className = "search-more-bar";
        moreBar.dataset.searchToggle = "expand";
        moreBar.dataset.hiddenCnt = String(hiddenCount);
        card.appendChild(moreBar);
        updateSearchMoreBarLabel(card);
      }
    } else {
      card.classList.add("is-search-collapsed");
    }

    if (searchExpandAll) {
      card.classList.add("search-full-reveal");
      updateSearchMoreBarLabel(card);
    }

    const tagsWrap = card.querySelector(".card-tags");
    if (tagsWrap) {
      const chFull = (typeof CH_NAMES === "object" && CH_NAMES && CH_NAMES[card.dataset.ch]) ? CH_NAMES[card.dataset.ch] : (card.dataset.ch || "");
      const chShort = chFull.split(" ")[0];
      const badge = document.createElement("span");
      const tier = (matchInfo && matchInfo.tier) || "fuzzy";
      const isMetaOnly = tier === "meta" && !titleHit && !anyBodyHit;
      const isDirect = tier === "exact" || tier === "direct";
      badge.className = "search-rank-badge " + (isDirect ? "is-direct" : (isMetaOnly ? "is-meta" : "is-fuzzy"));
      const labelMap = { title: "标题", brief: "速背", detail: "原文", viz: "图解", summary: "助记", memo: "批注" };
      const locTxt = hitSections.map((k) => labelMap[k]).filter(Boolean).join("+");
      if (isMetaOnly) {
        badge.innerHTML = highlightMatchHtml(chFull || chShort, query) + " · 章节相关 · 点击定位 ↵";
      } else if (isDirect) {
        badge.textContent = (chShort ? chShort + " · " : "") + (locTxt ? locTxt + "命中" : "直接匹配") + " · 点击定位 ↵";
      } else {
        badge.textContent = (chShort ? chShort + " · " : "") + (locTxt ? locTxt + "模糊" : "模糊相关") + " · 点击定位 ↵";
      }
      tagsWrap.insertBefore(badge, tagsWrap.firstChild);
    }
    syncCardPeekBtn(card);
  }

  function restoreSearchOrder(opts) {
    const preserveId = opts && opts.preserveCardId ? String(opts.preserveCardId) : "";
    if (rankedCards.length) {
      for (const card of rankedCards) {
        stripSearchHighlights(card);
        SEARCH_CARD_CLASSES.forEach((c) => card.classList.remove(c));
        delete card.dataset.searchTier;
        delete card.dataset.searchHitSections;
        const snap = cardSearchSnapshots.get(card);
        if (snap && card.dataset.id !== preserveId) {
          card.classList.toggle("is-collapsed", !!snap.collapsed);
          card.classList.toggle("force-open", !!snap.forceOpen);
          card.classList.toggle("force-close", !!snap.forceClose);
          card.classList.toggle("show-viz", !!snap.showViz);
          card.classList.toggle("show-summary", !!snap.showSummary);
          const memoBox = card.querySelector(".user-memo-box");
          if (memoBox) memoBox.hidden = !!snap.memoHidden;
          card.querySelector(".viz-btn")?.classList.toggle("active", !!snap.showViz);
          card.querySelector(".sum-btn")?.classList.toggle("active", !!snap.showSummary);
          card.querySelector(".memo-btn")?.classList.toggle("active", !snap.memoHidden);
        }
        cardSearchSnapshots.delete(card);
        syncCardPeekBtn(card);
        const anchor = cardHomeAnchors.get(card);
        if (anchor && anchor.parentNode) {
          anchor.parentNode.insertBefore(card, anchor);
          anchor.remove();
        }
        cardHomeAnchors.delete(card);
      }
      rankedCards = [];
    }
    const resList = document.getElementById("search-results-list");
    const chRoot = document.getElementById("chapters-root");
    if (resList) {
      resList.hidden = true;
      resList.innerHTML = "";
    }
    if (chRoot) chRoot.hidden = false;
    syncSearchExpandAllBtn();
  }

  function applyFilters(opts) {
    const q = (document.getElementById("search-input")?.value || "").trim();
    const enteringSearch = !wasSearchActive && !!q;
    let shouldRestoreScroll = false;
    if (q !== lastSearchQuery) {
      searchExpandAll = false;
      lastSearchQuery = q;
    }
    if (enteringSearch) {
      capturePreSearchAnchor();
      wasSearchActive = true;
    } else if (wasSearchActive && !q) {
      wasSearchActive = false;
      if (!opts || opts.restoreScroll !== false) shouldRestoreScroll = true;
      else {
        preSearchScrollY = null;
        preSearchAnchorId = "";
        preSearchAnchorTop = 0;
      }
    }
    restoreSearchOrder(opts);
    const clearBtn = document.getElementById("search-clear");
    if (clearBtn) clearBtn.classList.toggle("show", q.length > 0);
    const statusBar = document.getElementById("search-status-bar");
    const statusTxt = document.getElementById("search-status-text");
    const resList = document.getElementById("search-results-list");
    const chRoot = document.getElementById("chapters-root");

    let totalActive = 0;
    let shown = 0;
    let directCnt = 0;
    let metaCnt = 0;
    let fuzzyCnt = 0;

    if (q && resList && chRoot) {
      const matches = [];
      document.querySelectorAll(".chapter .card").forEach((card) => {
        if (card.dataset.userHidden === "1") {
          card.style.display = "none";
          return;
        }
        totalActive++;
        let ok = true;
        if (selectedTypes.size > 0 && !selectedTypes.has(card.dataset.type)) ok = false;
        const src = card.dataset.source || "textbook";
        if (ok && selectedSource !== "all" && src !== selectedSource) ok = false;
        if (ok && filterStarred && !(state.starred && state.starred[card.dataset.id])) ok = false;
        if (ok && filterNote && card.dataset.note !== "1") ok = false;
        if (ok && filterMine && !cardHasMyMarks(card)) ok = false;
        if (!ok) {
          card.style.display = "none";
          return;
        }
        const m = scoreCardMatchDetail(card, q);
        if (m.score > 0) {
          matches.push({ card, score: m.score, tier: m.tier, origIdx: Number(card.dataset.origIdx || 0) });
        } else {
          card.style.display = "none";
        }
      });
      matches.sort((a, b) => (b.score - a.score) || (a.origIdx - b.origIdx));
      chRoot.hidden = true;
      resList.hidden = false;
      for (const m of matches) {
        const card = m.card;
        const memoBox = card.querySelector(".user-memo-box");
        cardSearchSnapshots.set(card, {
          collapsed: card.classList.contains("is-collapsed"),
          forceOpen: card.classList.contains("force-open"),
          forceClose: card.classList.contains("force-close"),
          showViz: card.classList.contains("show-viz"),
          showSummary: card.classList.contains("show-summary"),
          memoHidden: memoBox ? memoBox.hidden : true
        });
        const anchor = document.createComment("card-home");
        if (card.parentNode) card.parentNode.insertBefore(anchor, card);
        cardHomeAnchors.set(card, anchor);
        card.style.display = "";
        card.dataset.searchTier = m.tier;
        if (m.tier === "exact" || m.tier === "direct") directCnt++;
        else if (m.tier === "meta") metaCnt++;
        else fuzzyCnt++;
        applySearchHighlightsAndFocus(card, q, m);
        resList.appendChild(card);
        rankedCards.push(card);
      }
      shown = matches.length;
    } else {
      document.querySelectorAll(".chapter").forEach((sec) => {
        let secShown = 0;
        sec.querySelectorAll(".card").forEach((card) => {
          if (card.dataset.userHidden === "1") {
            card.style.display = "none";
            return;
          }
          totalActive++;
          let ok = true;
          if (selectedTypes.size > 0 && !selectedTypes.has(card.dataset.type)) ok = false;
          const src = card.dataset.source || "textbook";
          if (ok && selectedSource !== "all" && src !== selectedSource) ok = false;
          if (ok && filterStarred && !(state.starred && state.starred[card.dataset.id])) ok = false;
          if (ok && filterNote && card.dataset.note !== "1") ok = false;
          if (ok && filterMine && !cardHasMyMarks(card)) ok = false;
          card.style.display = ok ? "" : "none";
          if (ok) { shown++; secShown++; }
        });
        const hwWrap = sec.querySelector(".hw-section");
        if (hwWrap) {
          const hwVis = Array.from(hwWrap.querySelectorAll(".card")).some((c) => c.style.display !== "none");
          hwWrap.style.display = hwVis ? "" : "none";
        }
        sec.style.display = secShown > 0 ? "" : "none";
      });
    }

    syncSearchExpandAllBtn();
    const mc = document.getElementById("match-count");
    if (mc) mc.textContent = "显示 " + shown + " / " + totalActive + " 条";
    const tbMc = document.getElementById("tb-match-count");
    if (tbMc) tbMc.textContent = shown + "/" + totalActive;
    const tbBox = document.getElementById("tb-search-box");
    const tbClear = document.getElementById("tb-search-clear");
    if (tbBox) tbBox.classList.toggle("has-query", q.length > 0);
    if (tbClear) tbClear.hidden = q.length === 0;
    if (statusBar && statusTxt) {
      if (q) {
        statusBar.classList.add("show");
        const parts = ["直接匹配 " + directCnt + " 条"];
        if (metaCnt > 0) parts.push("章节相关 " + metaCnt + " 条");
        if (fuzzyCnt > 0) parts.push("模糊相关 " + fuzzyCnt + " 条");
        statusTxt.textContent = "搜索「" + q + "」：命中 " + shown + " 条（" + parts.join("，") + " · 点击任意卡片即可定位退出）";
      } else {
        statusBar.classList.remove("show");
      }
    }
    const emptyEl = document.getElementById("empty-state");
    const emptyMsg = document.getElementById("empty-state-msg");
    if (emptyMsg) {
      emptyMsg.textContent = (shown === 0 && filterStarred && !q && selectedTypes.size === 0 && selectedSource === "all" && !filterNote && !filterMine)
        ? "收藏夹暂无考点卡片，点击任意卡片左上角的 ☆ 即可收入收藏夹。"
        : "没有找到符合当前筛选或搜索条件的考点卡片。";
    }
    if (emptyEl) emptyEl.classList.toggle("show", shown === 0);
    if (enteringSearch && preSearchScrollY !== null && preSearchScrollY > 180) {
      stopSmoothWheel();
      const htmlEl = document.documentElement;
      const prevBehavior = htmlEl.style.scrollBehavior;
      htmlEl.style.scrollBehavior = "auto";
      window.scrollTo(0, 0);
      htmlEl.style.scrollBehavior = prevBehavior;
    } else if (shouldRestoreScroll) {
      restorePreSearchPosition();
    }
  }

  function clearAllFilters(opts) {
    selectedTypes.clear();
    selectedSource = "all";
    filterStarred = false;
    filterNote = false;
    filterMine = false;
    const si = document.getElementById("search-input");
    if (si) si.value = "";
    const tbSi = document.getElementById("tb-search-input");
    if (tbSi) tbSi.value = "";
    document.getElementById("tb-search-box")?.classList.remove("has-query", "is-open");
    const starBtn = document.getElementById("starred-filter-btn");
    if (starBtn) {
      starBtn.classList.remove("active");
      starBtn.setAttribute("aria-pressed", "false");
    }
    syncTypePills();
    document.querySelectorAll("#source-pills .pill").forEach((p) => p.classList.toggle("active", p.dataset.sourceFilter === "all"));
    document.querySelectorAll("#attr-pills .pill").forEach((p) => p.classList.remove("active"));
    applyFilters(opts);
  }

  let stopSmoothWheel = () => {};
  function jumpToCard(cid) {
    stopSmoothWheel();
    if (activeView !== "study") switchView("study");
    const card = document.getElementById("card-" + cid);
    if (!card) return;
    activeSubCardId = cid;
    document.querySelectorAll(".nav-sub-btn[data-nav-card]").forEach((b) => {
      b.classList.toggle("active", b.dataset.navCard === cid);
    });
    if (card.dataset.userHidden === "1") {
      state.hidden = (state.hidden || []).filter((x) => x !== cid);
      delete card.dataset.userHidden;
      safeSaveState();
      renderSidebarCardTrees();
    }
    if (card.style.display === "none") clearAllFilters({ restoreScroll: false });
    card.classList.remove("is-collapsed", "force-close");
    if (!document.body.classList.contains("mode-full")) card.classList.add("force-open");
    syncCardPeekBtn(card);
    if (card.classList.contains("is-blind")) applyInPlaceBlind(card, true);
    card.classList.add("flash-focus");
    setTimeout(() => card.scrollIntoView({ behavior: "smooth", block: "center" }), 30);
    setTimeout(() => card.classList.remove("flash-focus"), 1600);
  }

  function formatInlineShorthand(raw) {
    return escapeHtml(raw).replace(/\{\{([^}]+)\}\}/g, '<span class="u-cloze">$1</span>');
  }

  function buildCustomCardElement(c) {
    const typeLabel = c.type === "choice" ? "选择" : c.type === "short" ? "简答" : "论述";
    const briefHtml = c.briefHtml || formatInlineShorthand(c.brief || "").replace(/\n/g, "<br>");
    const detailHtml = c.detailHtml || (c.detail ? "<p>" + formatInlineShorthand(c.detail).replace(/\n+/g, "</p><p>") + "</p>" : "<p>" + briefHtml + "</p>");
    const sumHtml = c.summary ? '<div class="summary-drawer" data-summary-for="' + c.id + '"><span class="summary-badge">💡 助记与总结</span><div class="summary-text">' + c.summary + '</div></div>' : "";
    const art = document.createElement("article");
    art.className = "card card-" + c.type;
    art.id = "card-" + c.id;
    art.dataset.id = c.id;
    art.dataset.ch = c.ch;
    art.dataset.type = c.type;
    art.dataset.source = "textbook";
    art.dataset.pages = c.pages || "";
    art.dataset.custom = "1";
    art.innerHTML =
      '<div class="card-top">' +
        '<label class="chk" title="标记已掌握"><input class="prog-chk" data-key="' + c.id + '" type="checkbox"><span class="chk-box"></span></label>' +
        '<button class="star-btn" type="button" data-action="star" title="收藏/标星本条">☆</button>' +
        '<h3 class="card-title" data-field="title">' + escapeHtml(c.title) + '</h3>' +
        '<div class="card-tags">' +
          (c.pages ? '<span class="tag tag-page">' + escapeHtml(c.pages) + '</span>' : '') +
          '<span class="tag tag-' + c.type + '">' + typeLabel + '</span>' +
          '<span class="tag tag-custom">自定义</span>' +
        '</div>' +
        '<div class="card-actions">' +
          '<button class="act-btn blind-card-btn" type="button" data-action="blind" title="原位遮罩盲背">🙈 盲背</button>' +
          '<button class="act-btn peek-btn" type="button" data-action="peek" title="展开/收起原文">展开原文</button>' +
          (c.summary ? '<button class="act-btn sum-btn" type="button" data-action="summary">助记</button>' : '') +
          '<button class="act-btn edit-btn" type="button" data-action="edit">编辑</button>' +
          '<button class="act-btn memo-btn" type="button" data-action="memo">批注</button>' +
          '<button class="act-btn del-btn" type="button" data-action="delete" title="删除自定义卡片">×</button>' +
        '</div>' +
      '</div>' +
      '<div class="brief-body" data-field="brief">' + briefHtml + '</div>' +
      '<div class="detail-body" data-field="detail"><div class="detail-label">📖 详细原文与补充</div><div class="detail-content">' + detailHtml + '</div></div>' +
      '<div class="user-memo-box" hidden><div class="user-memo-head"><span>📝 我的个人批注</span><button type="button" class="memo-clear-btn" data-action="clear-memo">清空</button></div><div class="user-memo-editor" contenteditable="true" data-placeholder="在此记录你的理解、补充笔记或考前提醒（自动保存）..."></div></div>' +
      sumHtml;
    return art;
  }

  function applyStateToDOM() {
    applyTheme(state.theme || "crimson");
    applyFontScale(state.fontScale || 1);
    applyGlobalFont(state.fontFamily || "default");
    syncOnlineFonts(state.onlineFonts !== false);
    applyAmbient(!state.ambientOff);
    applyBuiltinCloze(!state.builtinClozeOff);
    applyMaskUserHl(!!state.maskUserHl);
    applySidebarWidth(state.sidebarWidth || 268);
    applyHeroCollapsed(!!state.heroCollapsed);
    applyMotionMode(state.motionMode || "enhanced");

    // Restore any reparented search cards before mutating custom cards
    restoreSearchOrder();

    // Mount custom cards
    document.querySelectorAll('.card[data-custom="1"]').forEach((c) => c.remove());
    (state.customCards || []).forEach((c) => {
      const ch = document.getElementById(c.ch);
      const list = ch ? ch.querySelector(".card-list") : null;
      if (list) list.appendChild(buildCustomCardElement(c));
    });
    document.querySelectorAll(".card").forEach((card, idx) => {
      card.dataset.origIdx = String(idx);
    });

    // Apply edits, done, star, memo, hidden
    const hiddenSet = new Set(state.hidden || []);
    document.querySelectorAll(".card").forEach((card) => {
      const id = card.dataset.id;
      if (hiddenSet.has(id)) card.dataset.userHidden = "1";
      else delete card.dataset.userHidden;

      if (card.dataset.custom !== "1" && state.edits && state.edits[id]) {
        const ed = state.edits[id];
        const t = card.querySelector('[data-field="title"]');
        const b = card.querySelector('[data-field="brief"]');
        const d = card.querySelector(".detail-content");
        if (t && ed.title !== undefined) t.textContent = ed.title;
        if (b && ed.brief !== undefined) b.innerHTML = ed.brief;
        if (d && ed.detail !== undefined) d.innerHTML = ed.detail;
        if (ed.summary !== undefined) setCardSummaryHtml(card, ed.summary);
      }

      const chk = card.querySelector(".prog-chk");
      const isDone = !!(state.done && state.done[id]);
      if (chk) chk.checked = isDone;
      card.classList.toggle("is-done", isDone);

      const starBtn = card.querySelector(".star-btn");
      const isStar = !!(state.starred && state.starred[id]);
      if (starBtn) {
        starBtn.textContent = isStar ? "★" : "☆";
        starBtn.classList.toggle("starred", isStar);
      }

      const memoText = state.memos && state.memos[id];
      const memoEd = card.querySelector(".user-memo-editor");
      const memoBox = card.querySelector(".user-memo-box");
      const memoBtn = card.querySelector(".memo-btn");
      if (memoEd) memoEd.textContent = memoText || "";
      if (memoBox) memoBox.hidden = !memoText;
      if (memoBtn) memoBtn.classList.toggle("active", !!memoText);

      // Update card blind button label concisely
      const blindBtn = card.querySelector(".blind-card-btn");
      if (blindBtn && !card.classList.contains("is-blind")) blindBtn.textContent = "🙈 盲背";

      syncCardPeekBtn(card);
    });

    renderSidebarCardTrees();
    updateProgress();
    updateWrongBadge();
    updateFavBadge();
    syncQuizBadges();
    applyFilters();
    renderHubPosTable();
    renderHubTimeline();
    if (quizSubView === "directory") renderQuizDirectory();
    if (fcList.length) renderFlashcardOverview();
  }

  /* ===== Selection Popover (Card Reading Mode + Hub Positioning Table / Timeline Spotlight) ===== */
  function getHighlightContainer(node) {
    const el = node && node.nodeType === 3 ? node.parentElement : node;
    return el ? el.closest(".brief-body, .detail-content, .summary-text, .tb-note-text, #pane-pos td.pos-editable, #pane-time .tl-spot-desc") : null;
  }

  function hideSelPopover() {
    const pop = document.getElementById("sel-popover");
    if (pop) pop.classList.remove("show");
  }

  function positionSelPopover(rect) {
    const pop = document.getElementById("sel-popover");
    if (!pop) return;
    if (rect && typeof rect.getBoundingClientRect === "function") rect = rect.getBoundingClientRect();
    if (!rect || (rect.width === 0 && rect.height === 0)) { hideSelPopover(); return; }
    pop.classList.add("show");
    const popRect = pop.getBoundingClientRect();
    let top = rect.top - popRect.height - 10;
    if (top < 10) top = rect.bottom + 10;
    let left = rect.left + rect.width / 2 - popRect.width / 2;
    left = Math.max(8, Math.min(window.innerWidth - popRect.width - 8, left));
    pop.style.top = top + "px";
    pop.style.left = left + "px";
  }

  function persistHubInlineEdit(container) {
    if (!container) return false;
    const posTd = container.closest && container.closest("#pane-pos td.pos-editable");
    if (posTd) {
      const tr = posTd.closest("tr[data-pos-idx]");
      const idx = tr ? Number(tr.dataset.posIdx) : -1;
      const rows = getCurrentPosRows();
      if (idx >= 0 && rows[idx]) {
        const field = posTd.dataset.posField;
        rows[idx][field] = field === "descHtml" ? cleanRichHtml(posTd) : posTd.textContent.trim();
        state.hubPosRows = rows;
        safeSaveState();
        return true;
      }
    }
    const spotDesc = container.closest && container.closest("#pane-time .tl-spot-desc");
    if (spotDesc) {
      const id = spotDesc.dataset.tlId;
      const items = getCurrentTimelineItems();
      const target = items.find((x) => x.id === id);
      if (target) {
        target.descHtml = cleanRichHtml(spotDesc);
        state.timelineItems = items;
        safeSaveState();
        renderHubTimeline();
        return true;
      }
    }
    return false;
  }

  function applyHighlightAction(action) {
    if (activeMarkTarget && document.body.contains(activeMarkTarget)) {
      const targetEl = activeMarkTarget;
      const rootBox = getHighlightContainer(targetEl);
      activeMarkTarget = null;
      if (!rootBox) return false;
      const hasWave = targetEl.matches("span.u-wave, mark.hl-line")
        || !!targetEl.closest("span.u-wave, mark.hl-line")
        || !!targetEl.querySelector("span.u-wave, mark.hl-line");
      const effectiveAction = (action === "hl-line" && hasWave) ? "clear-wave" : action;
      const range = document.createRange();
      range.selectNodeContents(targetEl);

      const hubBox = targetEl.closest("#pane-pos td.pos-editable, #pane-time .tl-spot-desc");
      if (hubBox) {
        const changed = formatRangeByTextNodes(range, rootBox, effectiveAction);
        if (!changed) return false;
        window.getSelection()?.removeAllRanges();
        persistHubInlineEdit(hubBox);
        showToast(effectiveAction === "clear-wave" ? "已取消波浪线（保留荧光标注）" : "已更新总舱标注");
        return true;
      }
      const card = targetEl.closest(".card");
      if (!card) return false;
      pushUndoSnapshot(card);
      const changed = formatRangeByTextNodes(range, rootBox, effectiveAction);
      if (!changed) {
        undoStack.pop();
        updateUndoBtn();
        return false;
      }
      window.getSelection()?.removeAllRanges();
      saveCardEdits(card);
      const msg = (effectiveAction === "eraser" || effectiveAction === "clear")
        ? "已清除标注（Ctrl+Z 可撤回）"
        : (effectiveAction === "clear-wave" ? "已取消波浪线，保留荧光标注（Ctrl+Z 可撤回）" : "已叠加/切换标注样式（Ctrl+Z 可撤回）");
      showToast(msg);
      return true;
    }

    const sel = window.getSelection();
    if (!sel || sel.isCollapsed || sel.rangeCount === 0) return false;
    const range = sel.getRangeAt(0);
    const startBox = getHighlightContainer(range.startContainer);
    const endBox = getHighlightContainer(range.endContainer);
    if (!startBox || !endBox || startBox !== endBox) {
      showToast("请在同一个正文、定位表单元格或时间节点详情内划选文字");
      return false;
    }
    const card = startBox.closest(".card");
    if (!card) {
      const changed = formatRangeByTextNodes(range, startBox, action);
      if (!changed) { showToast("未选中可处理的文字"); return false; }
      sel.removeAllRanges();
      persistHubInlineEdit(startBox);
      showToast(action === "eraser" ? "已清除总舱标注" : "已保存总舱自定义标注/挖空");
      return true;
    }

    pushUndoSnapshot(card);
    const changed = formatRangeByTextNodes(range, startBox, action);
    if (!changed) {
      undoStack.pop();
      updateUndoBtn();
      showToast("未选中可处理的文字");
      return false;
    }
    sel.removeAllRanges();
    saveCardEdits(card);
    showToast(action === "eraser" ? "已清除选中格式（Ctrl+Z 可撤回）" : "已添加标注（Ctrl+Z 可撤回）");
    return true;
  }

  /* ===== Sidebar Hover Full-Title Tooltip (Issue #6) ===== */
  let tooltipTimer = null;
  function hideNavTooltip() {
    clearTimeout(tooltipTimer);
    const tip = document.getElementById("nav-tooltip");
    if (tip) tip.hidden = true;
  }
  function showNavTooltip(link) {
    if (window.innerWidth <= 900) return;
    const sb = document.getElementById("sidebar");
    if (!sb) return;
    const tip = document.getElementById("nav-tooltip");
    if (!tip || !link) return;
    const fullTitle = link.dataset.fullTitle || link.getAttribute("title") || "";
    if (!fullTitle) return;
    const cnt = link.querySelector(".nav-cnt")?.textContent || "";
    tip.innerHTML = '<span>' + escapeHtml(fullTitle) + '</span>' + (cnt ? '<span class="nav-tooltip-cnt">' + escapeHtml(cnt) + '</span>' : '');
    tip.hidden = false;
    const lr = link.getBoundingClientRect();
    const sr = sb.getBoundingClientRect();
    const tr = tip.getBoundingClientRect();
    const left = Math.min(window.innerWidth - tr.width - 10, sr.right + 10);
    const top = Math.max(10, Math.min(window.innerHeight - tr.height - 10, lr.top + lr.height / 2 - tr.height / 2));
    tip.style.left = left + "px";
    tip.style.top = top + "px";
  }

  /* ===== Memory Hub: Editable Positioning Table & Interactive Timeline Axis (v2.3.0) ===== */
  let DEFAULT_POS_ROWS = [];
  let DEFAULT_TIMELINE_ITEMS = [];
  let posMaskOn = false;
  let posManageMode = false;
  let posEditingIdx = null;
  let tlEraFilter = "all";
  let tlMaskOn = false;
  let tlActiveId = "";
  let tlEditingId = null;

  function classifyTimelineEra(yearText) {
    const s = String(yearText || "");
    if (s.includes("中叶") || s.includes("未来")) return "future";
    const m = s.match(/\d{4}/);
    if (!m) return "newera";
    const y = Number(m[0]);
    if (y <= 2008) return "foundation";
    if (y >= 2025) return "future";
    return "newera";
  }

  function eraLabel(era) {
    if (era === "foundation") return "奠基阶段 (1984–2008)";
    if (era === "future") return "远景目标 (2025–2060)";
    return "新时代 (2012–2023)";
  }

  function captureHubDefaults() {
    const posTbody = document.querySelector("#pane-pos tbody");
    if (posTbody && !DEFAULT_POS_ROWS.length) {
      DEFAULT_POS_ROWS = Array.from(posTbody.querySelectorAll("tr")).map((tr) => {
        const tds = tr.querySelectorAll("td");
        return {
          ch: tds[0] ? tds[0].textContent.trim() : "",
          term: tds[1] ? tds[1].textContent.trim() : "",
          descHtml: tds[2] ? tds[2].innerHTML.trim() : ""
        };
      });
    }
    const tlList = document.querySelector("#pane-time .tl-list");
    if (tlList && !DEFAULT_TIMELINE_ITEMS.length) {
      DEFAULT_TIMELINE_ITEMS = Array.from(tlList.querySelectorAll(".tl-item")).map((it, idx) => {
        const yr = it.querySelector(".tl-year")?.textContent.trim() || "";
        const descHtml = it.querySelector(".tl-desc")?.innerHTML.trim() || "";
        return { id: "tl-def-" + idx, year: yr, era: classifyTimelineEra(yr), descHtml };
      });
    }
  }

  function getCurrentPosRows() {
    if (Array.isArray(state.hubPosRows)) return state.hubPosRows.map((r) => Object.assign({}, r));
    return DEFAULT_POS_ROWS.map((r) => Object.assign({}, r));
  }

  function getCurrentTimelineItems() {
    if (Array.isArray(state.timelineItems)) return state.timelineItems.map((it) => Object.assign({}, it));
    return DEFAULT_TIMELINE_ITEMS.map((it) => Object.assign({}, it));
  }

  function ensureHubPosChrome() {
    const pane = document.getElementById("pane-pos");
    if (!pane || pane.querySelector(".hub-tool-bar")) return;
    const tblWrap = pane.querySelector(".tbl-wrap");
    if (!tblWrap) return;
    const headTr = tblWrap.querySelector("thead tr");
    if (headTr && headTr.children.length === 3) {
      const th = document.createElement("th");
      th.className = "hub-pos-acts";
      th.textContent = "操作";
      headTr.appendChild(th);
    }
    const bar = document.createElement("div");
    bar.className = "hub-tool-bar";
    bar.innerHTML =
      '<div class="hub-tool-group">' +
        '<button type="button" class="ctrl-btn btn-sm" id="pos-mask-btn">🙈 挖空自测</button>' +
        '<button type="button" class="ctrl-btn btn-sm" id="pos-manage-btn">⚙️ 编辑条目</button>' +
        '<button type="button" class="ctrl-btn btn-sm pos-manage-only" id="pos-add-btn">＋ 新增定位词</button>' +
        '<button type="button" class="ctrl-btn btn-sm pos-manage-only" id="pos-reset-btn">↺ 恢复默认表</button>' +
      '</div>' +
      '<span class="pos-manage-only" style="font-size:11.5px;color:var(--muted);">💡 划选单元格文字可加高亮/挖空，编辑框支持 {{挖空}}</span>';
    const form = document.createElement("form");
    form.className = "hub-inline-form";
    form.id = "pos-edit-form";
    form.hidden = true;
    form.innerHTML =
      '<div class="hub-form-grid">' +
        '<input type="text" id="pos-in-ch" placeholder="章节（如 第一章）" required>' +
        '<input type="text" id="pos-in-term" placeholder="高频考点" required>' +
        '<input type="text" id="pos-in-desc" placeholder="精准定位（可用 {{关键词}} 生成挖空）" required>' +
      '</div>' +
      '<div class="hub-form-actions">' +
        '<button type="button" class="mini-btn" id="pos-wrap-cloze-btn">🕳️ 选中加 {{挖空}}</button>' +
        '<span style="flex:1;"></span>' +
        '<button type="button" class="btn-secondary btn-sm" id="pos-cancel-btn">取消</button>' +
        '<button type="submit" class="btn-primary btn-sm">保存条目</button>' +
      '</div>';
    pane.insertBefore(bar, tblWrap);
    pane.insertBefore(form, tblWrap);
  }

  function renderHubPosTable() {
    ensureHubPosChrome();
    const pane = document.getElementById("pane-pos");
    const tbody = pane?.querySelector("tbody");
    if (!tbody) return;
    pane.classList.toggle("pos-mask-on", posMaskOn);
    pane.classList.toggle("pos-manage-on", posManageMode);
    const maskBtn = document.getElementById("pos-mask-btn");
    if (maskBtn) {
      maskBtn.classList.toggle("active", posMaskOn);
      maskBtn.textContent = posMaskOn ? "👁 显示全部" : "🙈 挖空自测";
    }
    const manageBtn = document.getElementById("pos-manage-btn");
    if (manageBtn) {
      manageBtn.classList.toggle("active", posManageMode);
      manageBtn.textContent = posManageMode ? "✓ 完成编辑" : "⚙️ 编辑条目";
    }
    if (!posManageMode) {
      posEditingIdx = null;
      const form = document.getElementById("pos-edit-form");
      if (form) form.hidden = true;
    }
    const rows = getCurrentPosRows();
    const tabBtn = document.querySelector('.hub-tab[data-pane="pos"]');
    if (tabBtn) tabBtn.textContent = "⚖️ 全书定位词防混表 (" + rows.length + ")";
    tbody.innerHTML = rows.map((r, idx) =>
      '<tr data-pos-idx="' + idx + '">' +
        '<td class="col-ch">' + escapeHtml(r.ch) + '</td>' +
        '<td class="col-term pos-editable" data-pos-field="term">' + escapeHtml(r.term) + '</td>' +
        '<td class="pos-editable" data-pos-field="descHtml">' + (r.descHtml || "") + '</td>' +
        '<td class="hub-pos-acts">' +
          '<button type="button" class="hub-row-btn" data-pos-edit="' + idx + '" title="编辑本行">✏️</button>' +
          '<button type="button" class="hub-row-btn del" data-pos-del="' + idx + '" title="删除本行">×</button>' +
        '</td>' +
      '</tr>'
    ).join("");
  }

  function ensureHubTimelineChrome() {
    const pane = document.getElementById("pane-time");
    if (!pane || pane.querySelector(".tl-shell")) return;
    const shell = document.createElement("div");
    shell.className = "tl-shell";
    shell.innerHTML =
      '<div class="hub-tool-bar">' +
        '<div class="tl-era-pills" id="tl-era-pills">' +
          '<button type="button" class="tl-era-pill active" data-era="all">全部</button>' +
          '<button type="button" class="tl-era-pill" data-era="foundation">奠基 1984–2008</button>' +
          '<button type="button" class="tl-era-pill" data-era="newera">新时代 2012–2023</button>' +
          '<button type="button" class="tl-era-pill" data-era="future">远景 2025–2060</button>' +
        '</div>' +
        '<div class="hub-tool-group">' +
          '<button type="button" class="ctrl-btn btn-sm" id="tl-layout-btn">↔ 自动横/竖轴</button>' +
          '<button type="button" class="ctrl-btn btn-sm" id="tl-mask-btn">🙈 遮盖事件</button>' +
          '<button type="button" class="ctrl-btn btn-sm" id="tl-add-btn">＋ 新增节点</button>' +
          '<button type="button" class="ctrl-btn btn-sm" id="tl-reset-btn">↺ 恢复默认</button>' +
        '</div>' +
      '</div>' +
      '<form class="hub-inline-form" id="tl-edit-form" hidden>' +
        '<div class="hub-form-grid">' +
          '<input type="text" id="tl-in-year" placeholder="年份/阶段（如 2024.7）" required>' +
          '<select id="tl-in-era">' +
            '<option value="foundation">奠基阶段</option>' +
            '<option value="newera" selected>新时代</option>' +
            '<option value="future">远景目标</option>' +
          '</select>' +
          '<input type="text" id="tl-in-desc" placeholder="关键事件与考点（支持 {{挖空}}）" required>' +
        '</div>' +
        '<div class="hub-form-actions">' +
          '<button type="button" class="mini-btn" id="tl-wrap-cloze-btn">🕳️ 选中加 {{挖空}}</button>' +
          '<span style="flex:1;"></span>' +
          '<button type="button" class="btn-secondary btn-sm" id="tl-cancel-btn">取消</button>' +
          '<button type="submit" class="btn-primary btn-sm">保存节点</button>' +
        '</div>' +
      '</form>' +
      '<div class="tl-axis-wrap" id="tl-axis-wrap">' +
        '<button type="button" class="tl-scroll-btn tl-scroll-prev" id="tl-scroll-prev" aria-label="向左滚动">‹</button>' +
        '<button type="button" class="tl-scroll-btn tl-scroll-next" id="tl-scroll-next" aria-label="向右滚动">›</button>' +
        '<div class="tl-axis-viewport" id="tl-axis-viewport">' +
          '<div class="tl-axis-track" id="tl-axis-track"></div>' +
        '</div>' +
      '</div>' +
      '<div class="tl-spotlight" id="tl-spotlight"></div>';
    pane.appendChild(shell);
  }

  function isTimelineVertical() {
    if (state.timelineLayout === "vertical") return true;
    if (state.timelineLayout === "horizontal") return false;
    return window.innerWidth <= 900;
  }

  function renderHubTimeline() {
    ensureHubTimelineChrome();
    const allItems = getCurrentTimelineItems();
    const tabBtn = document.querySelector('.hub-tab[data-pane="time"]');
    if (tabBtn) tabBtn.textContent = "📅 时间与数字轴 (" + allItems.length + ")";

    const filtered = tlEraFilter === "all" ? allItems : allItems.filter((it) => it.era === tlEraFilter);
    const wrap = document.getElementById("tl-axis-wrap");
    const track = document.getElementById("tl-axis-track");
    const spot = document.getElementById("tl-spotlight");
    const layoutBtn = document.getElementById("tl-layout-btn");
    const maskBtn = document.getElementById("tl-mask-btn");
    if (!wrap || !track || !spot) return;

    const vert = isTimelineVertical();
    wrap.classList.toggle("is-vertical", vert);
    wrap.classList.toggle("is-masked", tlMaskOn);
    spot.classList.toggle("is-masked", tlMaskOn);
    if (layoutBtn) {
      layoutBtn.textContent = state.timelineLayout === "horizontal" ? "↔ 强制横轴" : state.timelineLayout === "vertical" ? "↕ 强制竖轴" : "↔ 自动横/竖轴";
    }
    if (maskBtn) {
      maskBtn.classList.toggle("active", tlMaskOn);
      maskBtn.textContent = tlMaskOn ? "👁 显示事件" : "🙈 遮盖事件";
    }
    document.querySelectorAll("#tl-era-pills .tl-era-pill").forEach((p) => {
      p.classList.toggle("active", p.dataset.era === tlEraFilter);
    });

    if (!filtered.length) {
      track.innerHTML = '<div style="padding:18px;color:var(--muted);font-size:13px;">当前筛选下暂无时间节点。</div>';
      spot.innerHTML = '<div style="color:var(--muted);font-size:13px;">请切换时代分组或点击「＋ 新增节点」。</div>';
      return;
    }

    let activeIdx = filtered.findIndex((it) => it.id === tlActiveId);
    if (activeIdx < 0) { activeIdx = 0; tlActiveId = filtered[0].id; }
    const active = filtered[activeIdx];

    track.innerHTML = '<div class="tl-spine-line" aria-hidden="true"></div>' +
      filtered.map((it, idx) => {
        const posCls = idx % 2 === 0 ? "is-top" : "is-bot";
        const actCls = it.id === active.id ? " active" : "";
        return '<div class="tl-node ' + posCls + actCls + '" data-tl-pick="' + escapeHtml(it.id) + '" data-era="' + escapeHtml(it.era) + '" role="button" tabindex="0">' +
          '<div class="tl-node-card">' +
            '<div class="tl-node-yr">' + escapeHtml(it.year) + '</div>' +
            '<div class="tl-node-brief">' + (it.descHtml || "") + '</div>' +
          '</div>' +
          '<div class="tl-node-stem" aria-hidden="true"></div>' +
          '<div class="tl-node-dot" aria-hidden="true"></div>' +
        '</div>';
      }).join("");

    spot.innerHTML =
      '<div class="tl-spot-head">' +
        '<div class="tl-spot-title">' +
          '<span class="tl-spot-yr">' + escapeHtml(active.year) + '</span>' +
          '<span class="tl-era-tag era-' + escapeHtml(active.era) + '">' + eraLabel(active.era) + '</span>' +
        '</div>' +
        '<div class="hub-tool-group">' +
          '<button type="button" class="hub-row-btn" data-tl-edit="' + escapeHtml(active.id) + '">✏️ 编辑</button>' +
          '<button type="button" class="hub-row-btn del" data-tl-del="' + escapeHtml(active.id) + '">× 删除</button>' +
        '</div>' +
      '</div>' +
      '<div class="tl-spot-desc" data-tl-id="' + escapeHtml(active.id) + '" title="' + (tlMaskOn ? '点击揭晓事件' : '划选文字可加高亮或挖空') + '">' + (active.descHtml || "") + '</div>' +
      '<div class="tl-spot-foot">' +
        '<span style="font-size:11.5px;color:var(--muted);">节点 ' + (activeIdx + 1) + ' / ' + filtered.length + (tlMaskOn ? ' · 点击上方内容揭晓' : ' · 支持滚轮/拖拽滚动时间轴') + '</span>' +
        '<div class="hub-tool-group">' +
          '<button type="button" class="mini-btn" id="tl-prev-node"' + (activeIdx === 0 ? ' disabled' : '') + '>← 上一节点</button>' +
          '<button type="button" class="mini-btn" id="tl-next-node"' + (activeIdx >= filtered.length - 1 ? ' disabled' : '') + '>下一节点 →</button>' +
        '</div>' +
      '</div>';
  }

  /* ===== Inline Quiz Engine (Merged Bank + 4 Mock Exams + Directory & Manual Wrong-Book) ===== */
  let quizSubView = "practice";
  let qdirMode = "all";
  let qdirScope = "all";
  let qdirType = "all";
  let qdirQuery = "";
  let quizMode = "random10";
  let quizTypeFilter = "all";
  let quizSrcFilter = "all";
  let quizList = [];
  let quizIdx = 0;
  let quizCorrectCount = 0;
  let quizSelected = new Set();
  let quizAnswered = false;
  let quizSessionAnswers = {};

  function normQuizStemKey(s) {
    return String(s || "")
      .toLowerCase()
      .replace(/【多选】|\[多选\]/g, "")
      .replace(/[（）()\[\]【】\s.,，。、；;：:？?！!"'“”‘’_—\-·…]+/g, "");
  }

  function getQuestionKind(q) {
    if (q.kind) return q.kind;
    return q.multi ? "multi" : "single";
  }

  function getAllQuestionsFlat() {
    const all = [];
    const seen = new Set();
    Object.keys(CHAPTER_QUIZZES).forEach((chId) => {
      (CHAPTER_QUIZZES[chId] || []).forEach((q) => {
        const k = normQuizStemKey(q.q);
        if (!seen.has(k)) {
          seen.add(k);
          all.push(Object.assign({ chId }, q));
        }
      });
    });
    if (typeof MOCK_EXAMS === "object" && MOCK_EXAMS) {
      Object.keys(MOCK_EXAMS).forEach((mid) => {
        const ex = MOCK_EXAMS[mid];
        (ex.questions || []).forEach((q) => {
          const k = normQuizStemKey(q.q);
          if (!seen.has(k)) {
            seen.add(k);
            all.push(Object.assign({ mockId: mid }, q));
          }
        });
      });
    }
    return all;
  }

  function applyQuizFiltersToPool(pool, ignoreSrc) {
    return pool.filter((q) => {
      if (quizTypeFilter !== "all" && getQuestionKind(q) !== quizTypeFilter) return false;
      if (!ignoreSrc && quizSrcFilter !== "all" && (q.src || "教材精编") !== quizSrcFilter) return false;
      return true;
    });
  }

  function renderMockShortAnswers(mode) {
    const box = document.getElementById("mock-short-box");
    if (!box) return;
    const isMock = typeof MOCK_EXAMS === "object" && MOCK_EXAMS && MOCK_EXAMS[mode];
    if (!isMock) {
      box.hidden = true;
      box.innerHTML = "";
      return;
    }
    const items = MOCK_EXAMS[mode].shortAnswers || [];
    if (!items.length) {
      box.hidden = true;
      box.innerHTML = "";
      return;
    }
    box.hidden = false;
    box.innerHTML =
      '<div class="mock-short-head"><span>📋 本卷简答题自测（' + items.length + ' 题）</span><button type="button" class="mini-btn" id="mock-sa-toggle-all">👁 全部展开/收起</button></div>' +
      items.map((it, idx) =>
        '<div class="mock-sa-item">' +
          '<div class="mock-sa-q">' + (idx + 1) + '. ' + escapeHtml(it.q) + '</div>' +
          '<button type="button" class="mini-btn" data-sa-toggle="' + idx + '">👁 查看参考答案</button>' +
          '<div class="mock-sa-ans">' + escapeHtml(it.a) + '</div>' +
        '</div>'
      ).join("");
  }

  function buildOptionOrder(q) {
    const n = q.opts.length;
    const order = Array.from({ length: n }, (_, i) => i);
    if (getQuestionKind(q) === "tf" || n <= 2) return order;
    const fixedTail = [];
    const movable = [];
    order.forEach((idx) => {
      if (/以上|上述|全选|都不对/.test(q.opts[idx] || "")) fixedTail.push(idx);
      else movable.push(idx);
    });
    for (let i = movable.length - 1; i > 0; i--) {
      const j = Math.floor(Math.random() * (i + 1));
      const tmp = movable[i]; movable[i] = movable[j]; movable[j] = tmp;
    }
    return movable.concat(fixedTail);
  }

  function updateWrongBadge() {
    const n = (state.wrongQs || []).length;
    const badge = document.getElementById("qdir-wrong-badge");
    if (badge) badge.textContent = String(n);
    const pillBadge = document.getElementById("qdir-wrong-pill-badge");
    if (pillBadge) pillBadge.textContent = String(n);
    const startBtn = document.getElementById("qdir-start-wrong-btn");
    if (startBtn) startBtn.disabled = n === 0;
  }

  function updateFavBadge() {
    const n = (state.favQs || []).length;
    const pillBadge = document.getElementById("qdir-fav-badge");
    if (pillBadge) pillBadge.textContent = String(n);
    const startBtn = document.getElementById("qdir-start-fav-btn");
    if (startBtn) startBtn.disabled = n === 0;
  }

  function toggleFavQuestion(qid, silent) {
    if (!qid) return false;
    state.favQs = Array.isArray(state.favQs) ? state.favQs : [];
    const idx = state.favQs.indexOf(qid);
    let added = false;
    if (idx >= 0) state.favQs.splice(idx, 1);
    else { state.favQs.push(qid); added = true; }
    safeSaveState();
    updateFavBadge();
    if (!silent) showToast(added ? "⭐ 已收藏本题" : "已取消收藏");
    return added;
  }

  function toggleWrongQuestion(qid, silent) {
    if (!qid) return false;
    state.wrongQs = Array.isArray(state.wrongQs) ? state.wrongQs : [];
    const idx = state.wrongQs.indexOf(qid);
    let added = false;
    if (idx >= 0) state.wrongQs.splice(idx, 1);
    else { state.wrongQs.push(qid); added = true; }
    safeSaveState();
    updateWrongBadge();
    if (!silent) showToast(added ? "已加入错题本" : "已从错题本移除");
    return added;
  }

  /* ===== Quiz Exam Paper Mode (10-Question Batch + One-Time Grading, v2.5.0) ===== */
  let paperQuestions = [];
  let paperPicks = {};
  let paperSubmitted = false;
  let paperStartTime = 0;
  let paperOnlyWrong = false;
  let paperLastGrade = null;

  function gradeQuizPaper(questions, picksMap) {
    let correct = 0;
    let wrong = 0;
    let unanswered = 0;
    const results = (questions || []).map((q, idx) => {
      const order = q._optOrder || (q.opts || []).map((_, i) => i);
      const mappedAns = (q.ans || []).map((origIdx) => order.indexOf(origIdx)).sort((a, b) => a - b);
      const rawPick = picksMap && picksMap[idx];
      const pickedArr = rawPick ? Array.from(rawPick).sort((a, b) => a - b) : [];
      const answered = pickedArr.length > 0;
      const ok = answered && pickedArr.length === mappedAns.length && pickedArr.every((v, i) => v === mappedAns[i]);
      if (!answered) unanswered++;
      else if (ok) correct++;
      else wrong++;
      return { ok, answered, mappedAns, pickedArr };
    });
    const total = results.length;
    const pct = total ? Math.round((correct / total) * 100) : 0;
    return { total, correct, wrong, unanswered, pct, results };
  }

  function updatePaperStatus() {
    const st = document.getElementById("paper-status-text");
    const total = paperQuestions.length;
    const answered = Object.keys(paperPicks).filter((k) => paperPicks[k] && paperPicks[k].size > 0).length;
    if (st) {
      st.textContent = paperSubmitted && paperLastGrade
        ? ("得分 " + paperLastGrade.correct + " / " + total + "（" + paperLastGrade.pct + "%）")
        : ("已答 " + answered + " / " + total + " 题");
    }
    const nav = document.getElementById("paper-sheet-nav");
    if (nav) {
      nav.querySelectorAll(".paper-sheet-dot").forEach((dot) => {
        const idx = Number(dot.dataset.paperJump);
        const picked = paperPicks[idx] && paperPicks[idx].size > 0;
        dot.classList.toggle("answered", !paperSubmitted && picked);
        if (paperSubmitted && paperLastGrade && paperLastGrade.results[idx]) {
          dot.classList.toggle("ok", paperLastGrade.results[idx].ok);
          dot.classList.toggle("err", !paperLastGrade.results[idx].ok);
        } else {
          dot.classList.remove("ok", "err");
        }
      });
    }
  }

  function generateQuizPaper() {
    const scope = document.getElementById("paper-scope-select")?.value || "all";
    const countVal = document.getElementById("paper-count-select")?.value || "10";
    const typeVal = document.getElementById("paper-type-select")?.value || "all";
    const isMock = typeof MOCK_EXAMS === "object" && MOCK_EXAMS && MOCK_EXAMS[scope];

    let pool = [];
    if (scope === "all") pool = getAllQuestionsFlat();
    else if (scope === "fav") {
      const favSet = new Set(state.favQs || []);
      pool = getAllQuestionsFlat().filter((q) => favSet.has(q.id));
    } else if (scope === "wrong") {
      const wrongSet = new Set(state.wrongQs || []);
      pool = getAllQuestionsFlat().filter((q) => wrongSet.has(q.id));
    } else if (isMock) {
      pool = (MOCK_EXAMS[scope].questions || []).map((q) => Object.assign({ mockId: scope }, q));
    } else {
      pool = (CHAPTER_QUIZZES[scope] || []).map((q) => Object.assign({ chId: scope }, q));
    }
    if (typeVal !== "all") pool = pool.filter((q) => getQuestionKind(q) === typeVal);

    if (!isMock) {
      pool = pool.slice();
      for (let i = pool.length - 1; i > 0; i--) {
        const j = Math.floor(Math.random() * (i + 1));
        const tmp = pool[i]; pool[i] = pool[j]; pool[j] = tmp;
      }
    }
    const limit = countVal === "all" ? pool.length : Math.max(1, Number(countVal) || 10);
    paperQuestions = pool.slice(0, limit).map((q) => Object.assign({}, q, { _optOrder: buildOptionOrder(q) }));
    paperPicks = {};
    paperSubmitted = false;
    paperOnlyWrong = false;
    paperLastGrade = null;
    paperStartTime = Date.now();
    const resBox = document.getElementById("paper-result-box");
    if (resBox) { resBox.hidden = true; resBox.innerHTML = ""; }
    const warn = document.getElementById("paper-submit-warn");
    if (warn) { warn.hidden = true; warn.textContent = ""; }
    const subBtn = document.getElementById("paper-submit-btn");
    if (subBtn) { subBtn.dataset.confirm = ""; subBtn.textContent = "✅ 提交整卷判分"; }
    renderQuizPaper();
  }

  function renderQuizPaper() {
    const navEl = document.getElementById("paper-sheet-nav");
    const qWrap = document.getElementById("paper-questions");
    const footEl = document.getElementById("paper-foot");
    if (!qWrap || !navEl) return;

    if (!paperQuestions.length) {
      navEl.innerHTML = "";
      if (footEl) footEl.hidden = true;
      qWrap.innerHTML = '<div class="qdir-empty">当前筛选条件下没有可组卷的题目，请调整范围或题型后重新点击「生成新卷」。</div>';
      updatePaperStatus();
      return;
    }

    const wrongSet = new Set(state.wrongQs || []);
    const favSet = new Set(state.favQs || []);
    navEl.innerHTML = paperQuestions.map((_, idx) =>
      '<button type="button" class="paper-sheet-dot" data-paper-jump="' + idx + '">' + (idx + 1) + '</button>'
    ).join("");

    qWrap.innerHTML = paperQuestions.map((q, idx) => {
      const res = paperSubmitted && paperLastGrade ? paperLastGrade.results[idx] : null;
      if (paperSubmitted && paperOnlyWrong && res && res.ok) return "";
      const kind = getQuestionKind(q);
      const kindLabel = kind === "tf" ? "判断" : kind === "multi" ? "多选" : "单选";
      const letters = kind === "tf" ? ["✓", "✕"] : ["A", "B", "C", "D", "E", "F"];
      const order = q._optOrder || q.opts.map((_, i) => i);
      const pickedSet = paperPicks[idx] || new Set();
      const inFav = favSet.has(q.id);
      const inWrong = wrongSet.has(q.id);
      const cardCls = "paper-q-card" + (res ? (res.ok ? " graded-ok" : " graded-err") : "");

      const optsHtml = order.map((origIdx, oi) => {
        const opt = q.opts[origIdx];
        let cls = "quiz-opt";
        if (!res) {
          if (pickedSet.has(oi)) cls += " selected";
        } else {
          const isAns = res.mappedAns.includes(oi);
          const isPicked = res.pickedArr.includes(oi);
          if (isAns) cls += " correct";
          else if (isPicked && !isAns) cls += " wrong";
        }
        const keyTxt = kind === "tf" ? letters[oi] : (letters[oi] + ".");
        return '<button type="button" class="' + cls + '" data-paper-opt="' + idx + ':' + oi + '"' + (paperSubmitted ? " disabled" : "") + '>' +
          '<span class="quiz-opt-key">' + keyTxt + '</span><span>' + escapeHtml(opt) + '</span></button>';
      }).join("");

      let fbHtml = "";
      if (res) {
        const ansText = kind === "tf"
          ? (q.ans[0] === 0 ? "正确（√）" : "错误（×）")
          : res.mappedAns.map((i) => letters[i]).join("、");
        fbHtml =
          '<div class="quiz-feedback ' + (res.ok ? "ok" : "err") + '">' +
            '<div><strong>' + (res.ok ? "✅ 回答正确" : (res.answered ? "❌ 回答有误，正确答案：" + ansText : "⚠️ 未作答，正确答案：" + ansText)) + '</strong></div>' +
            (q.exp ? '<div style="margin-top:4px;">' + escapeHtml(q.exp) + '</div>' : '') +
            (q.card_id ? '<div style="margin-top:6px;"><button type="button" class="mini-btn" data-quiz-jump="' + escapeHtml(q.card_id) + '">🔗 查看对应原文卡片</button></div>' : '') +
          '</div>';
      }

      return '<div class="' + cardCls + '" id="paper-q-' + idx + '" data-paper-idx="' + idx + '">' +
        '<div class="q-badge-row">' +
          '<span class="paper-q-num">' + (idx + 1) + '</span>' +
          '<span class="q-kind-badge q-kind-' + kind + '">' + kindLabel + '</span>' +
          '<span class="q-src-badge">' + escapeHtml(q.src || "教材精编") + '</span>' +
          '<span style="flex:1;"></span>' +
          '<button type="button" class="qdir-fav-btn' + (inFav ? ' is-fav' : '') + '" data-paper-fav="' + escapeHtml(q.id) + '">' + (inFav ? '★ 已收藏' : '☆ 收藏') + '</button>' +
          '<button type="button" class="qdir-wrong-btn' + (inWrong ? ' in-wrong' : '') + '" data-paper-wrong="' + escapeHtml(q.id) + '">' + (inWrong ? '✓ 错题本' : '＋ 错题') + '</button>' +
        '</div>' +
        '<p class="quiz-q-text" style="margin:0 0 10px;">' + escapeHtml(q.q) + '</p>' +
        '<div class="quiz-opts">' + optsHtml + '</div>' +
        fbHtml +
      '</div>';
    }).join("") || '<div class="qdir-empty">🎉 本卷全部答对，没有错题！</div>';

    if (footEl) footEl.hidden = paperSubmitted;
    updatePaperStatus();
  }

  function renderPaperResultCard() {
    const box = document.getElementById("paper-result-box");
    if (!box || !paperLastGrade) return;
    const g = paperLastGrade;
    const secs = Math.max(1, Math.round((Date.now() - paperStartTime) / 1000));
    const mm = Math.floor(secs / 60);
    const ss = secs % 60;
    const timeStr = (mm > 0 ? mm + "分" : "") + ss + "秒";
    box.hidden = false;
    box.innerHTML =
      '<div class="paper-result-card">' +
        '<div>' +
          '<div class="paper-result-score">' + g.correct + ' / ' + g.total + '（' + g.pct + '%）</div>' +
          '<div class="paper-result-meta">答对 ' + g.correct + ' 题 · 答错 ' + g.wrong + ' 题 · 未答 ' + g.unanswered + ' 题 · 用时 ' + timeStr + (g.wrong + g.unanswered > 0 ? '（错题与未答题已自动加入错题本）' : '（满分通关！）') + '</div>' +
        '</div>' +
        '<div class="paper-result-acts">' +
          '<button type="button" class="btn-secondary btn-sm" id="paper-only-wrong-btn">' + (paperOnlyWrong ? '👁 显示全部' : '❌ 仅看错题') + '</button>' +
          '<button type="button" class="btn-secondary btn-sm" id="paper-redo-btn">↺ 重做本卷</button>' +
          '<button type="button" class="btn-primary btn-sm" id="paper-new-btn">🎲 重组新卷</button>' +
        '</div>' +
      '</div>';
  }

  function switchQuizSubView(view) {
    quizSubView = (view === "directory" || view === "paper") ? view : "practice";
    document.querySelectorAll(".quiz-subtab[data-qview]").forEach((b) => {
      b.classList.toggle("active", b.dataset.qview === quizSubView);
    });
    const pPane = document.getElementById("quiz-practice-pane");
    const paperPane = document.getElementById("quiz-paper-pane");
    const dPane = document.getElementById("quiz-dir-pane");
    if (pPane) pPane.hidden = quizSubView !== "practice";
    if (paperPane) paperPane.hidden = quizSubView !== "paper";
    if (dPane) dPane.hidden = quizSubView !== "directory";
    if (quizSubView === "directory") renderQuizDirectory();
    if (quizSubView === "paper" && !paperQuestions.length) generateQuizPaper();
  }

  function startQuizAtQuestion(targetQ) {
    if (!targetQ) return;
    switchQuizSubView("practice");
    const scope = targetQ.mockId || targetQ.chId || "random10";
    quizMode = scope;
    quizTypeFilter = "all";
    quizSrcFilter = "all";
    document.querySelectorAll("#quiz-type-filter [data-qtype]").forEach((b) => b.classList.toggle("active", b.dataset.qtype === "all"));
    document.querySelectorAll("#quiz-src-filter [data-qsrc]").forEach((b) => b.classList.toggle("active", b.dataset.qsrc === "all"));
    const sel = document.getElementById("quiz-ch-select");
    if (sel) sel.value = scope;
    const isMock = typeof MOCK_EXAMS === "object" && MOCK_EXAMS && MOCK_EXAMS[scope];
    const pool = isMock
      ? (MOCK_EXAMS[scope].questions || []).map((q) => Object.assign({ mockId: scope }, q))
      : (CHAPTER_QUIZZES[scope] || []).map((q) => Object.assign({ chId: scope }, q));
    quizList = pool.map((q) => Object.assign({}, q, { _optOrder: buildOptionOrder(q) }));
    const foundIdx = quizList.findIndex((q) => q.id === targetQ.id);
    quizIdx = foundIdx >= 0 ? foundIdx : 0;
    quizSessionAnswers = {};
    quizSelected = new Set();
    quizAnswered = false;
    renderQuizStage();
    renderMockShortAnswers(scope);
  }

  function renderQuizDirectory() {
    const listEl = document.getElementById("qdir-list");
    const cntEl = document.getElementById("qdir-count");
    if (!listEl) return;
    const wrongSet = new Set(state.wrongQs || []);
    const favSet = new Set(state.favQs || []);
    const qTrim = qdirQuery.trim();
    const all = getAllQuestionsFlat();
    const ranked = [];
    all.forEach((q, origIdx) => {
      if (qdirMode === "wrong" && !wrongSet.has(q.id)) return;
      if (qdirMode === "fav" && !favSet.has(q.id)) return;
      if (qdirScope === "mock_all" && !q.mockId) return;
      if (qdirScope !== "all" && qdirScope !== "mock_all" && q.chId !== qdirScope) return;
      if (qdirType !== "all" && getQuestionKind(q) !== qdirType) return;
      if (qTrim) {
        const scopeLabel = q.mockId ? (MOCK_EXAMS[q.mockId]?.title || "自测卷") : (CH_NAMES[q.chId] || q.chId || "");
        const m = scoreTextMatch(qTrim, {
          title: q.q || "",
          meta: (q.src || "") + " " + scopeLabel,
          brief: (q.opts || []).join(" "),
          full: (q.q || "") + " " + (q.opts || []).join(" ") + " " + (q.exp || "")
        });
        if (m.score === 0) return;
        ranked.push({ q, score: m.score, tier: m.tier, origIdx });
      } else {
        ranked.push({ q, score: 1, tier: "all", origIdx });
      }
    });
    if (qTrim) ranked.sort((a, b) => (b.score - a.score) || (a.origIdx - b.origIdx));
    const filtered = ranked.map((r) => r.q);
    if (cntEl) cntEl.textContent = filtered.length + " / " + all.length + " 题";
    updateWrongBadge();
    updateFavBadge();
    if (!filtered.length) {
      const emptyMsg = qdirMode === "fav"
        ? "收藏夹暂无符合筛选的题目，点击任意题目的「☆ 收藏」即可收入收藏夹。"
        : (qdirMode === "wrong" ? "错题本暂无符合筛选的题目，可以在「全部题目」或刷题界面手动添加。" : "没有找到匹配的题目，请调整筛选条件。");
      listEl.innerHTML = '<div class="qdir-empty">' + emptyMsg + '</div>';
      return;
    }
    const letters = ["A", "B", "C", "D", "E", "F"];
    listEl.innerHTML = filtered.map((q, idx) => {
      const kind = getQuestionKind(q);
      const kindLabel = kind === "tf" ? "判断" : kind === "multi" ? "多选" : "单选";
      const scopeLabel = q.mockId ? (MOCK_EXAMS[q.mockId]?.title || "自测卷") : (CH_NAMES[q.chId] || q.chId || "");
      const inWrong = wrongSet.has(q.id);
      const inFav = favSet.has(q.id);
      const optsHtml = (q.opts || []).map((o, oi) => {
        const isOk = (q.ans || []).includes(oi);
        const keyTxt = kind === "tf" ? (oi === 0 ? "✓" : "✕") : (letters[oi] + ".");
        const optHtml = qTrim ? highlightMatchHtml(o, qTrim) : escapeHtml(o);
        return '<div class="qdir-opt-row' + (isOk ? ' is-correct' : '') + '">' + keyTxt + ' ' + optHtml + (isOk ? ' ✓' : '') + '</div>';
      }).join("");
      return '<div class="qdir-item' + (inWrong ? ' is-wrong' : '') + (inFav ? ' is-fav' : '') + '" data-qdir-id="' + escapeHtml(q.id) + '">' +
        '<div class="qdir-item-head">' +
          '<div class="qdir-badges">' +
            '<span class="qdir-idx">#' + (idx + 1) + '</span>' +
            '<span class="q-kind-badge q-kind-' + kind + '">' + kindLabel + '</span>' +
            '<span class="q-src-badge">' + escapeHtml(q.src || "教材精编") + '</span>' +
            (scopeLabel ? '<span class="q-src-badge">' + escapeHtml(scopeLabel) + '</span>' : '') +
          '</div>' +
          '<div class="qdir-item-acts">' +
            '<button type="button" class="qdir-fav-btn' + (inFav ? ' is-fav' : '') + '" data-qdir-fav="' + escapeHtml(q.id) + '">' + (inFav ? '★ 已收藏' : '☆ 收藏') + '</button>' +
            '<button type="button" class="qdir-wrong-btn' + (inWrong ? ' in-wrong' : '') + '" data-qdir-wrong="' + escapeHtml(q.id) + '">' + (inWrong ? '✓ 移出错题本' : '＋ 加入错题本') + '</button>' +
            '<button type="button" class="mini-btn" data-qdir-ans="' + escapeHtml(q.id) + '">看答案</button>' +
            '<button type="button" class="mini-btn" data-qdir-go="' + escapeHtml(q.id) + '">去做此题</button>' +
          '</div>' +
        '</div>' +
        '<div class="qdir-stem">' + (qTrim ? highlightMatchHtml(q.q, qTrim) : escapeHtml(q.q)) + '</div>' +
        '<div class="qdir-ans-box" hidden>' + optsHtml + (q.exp ? '<div class="qdir-exp">解析：' + (qTrim ? highlightMatchHtml(q.exp, qTrim) : escapeHtml(q.exp)) + '</div>' : '') + '</div>' +
      '</div>';
    }).join("");
  }

  function startQuiz(mode) {
    quizMode = mode;
    const sel = document.getElementById("quiz-ch-select");
    if (sel) sel.value = mode;
    const isMock = typeof MOCK_EXAMS === "object" && MOCK_EXAMS && MOCK_EXAMS[mode];
    const srcFilterWrap = document.getElementById("quiz-src-filter");
    if (srcFilterWrap) srcFilterWrap.style.opacity = isMock ? "0.45" : "1";

    let rawList = [];
    if (mode === "random10" || mode === "random20" || mode === "random30") {
      const limit = mode === "random30" ? 30 : mode === "random20" ? 20 : 10;
      const pool = applyQuizFiltersToPool(getAllQuestionsFlat(), false);
      for (let i = pool.length - 1; i > 0; i--) {
        const j = Math.floor(Math.random() * (i + 1));
        const tmp = pool[i]; pool[i] = pool[j]; pool[j] = tmp;
      }
      rawList = pool.slice(0, limit);
    } else if (mode === "fav") {
      const favSet = new Set(state.favQs || []);
      const pool = getAllQuestionsFlat().filter((q) => favSet.has(q.id));
      rawList = applyQuizFiltersToPool(pool, false);
    } else if (mode === "wrong") {
      const wrongSet = new Set(state.wrongQs || []);
      const pool = getAllQuestionsFlat().filter((q) => wrongSet.has(q.id));
      rawList = applyQuizFiltersToPool(pool, false);
    } else if (isMock) {
      const pool = (MOCK_EXAMS[mode].questions || []).map((q) => Object.assign({ mockId: mode }, q));
      rawList = applyQuizFiltersToPool(pool, true);
    } else {
      const pool = (CHAPTER_QUIZZES[mode] || []).map((q) => Object.assign({ chId: mode }, q));
      rawList = applyQuizFiltersToPool(pool, false);
    }
    quizList = rawList.map((q) => Object.assign({}, q, { _optOrder: buildOptionOrder(q) }));
    quizIdx = 0;
    quizCorrectCount = 0;
    quizSessionAnswers = {};
    quizSelected = new Set();
    quizAnswered = false;
    renderQuizStage();
    renderMockShortAnswers(mode);
  }

  function loadQuizQuestionState(idx) {
    const saved = quizSessionAnswers[idx];
    if (saved) {
      quizSelected = new Set(saved.picked);
      quizAnswered = true;
    } else {
      quizSelected = new Set();
      quizAnswered = false;
    }
  }

  function renderQuizStage() {
    const stage = document.getElementById("quiz-stage");
    const prog = document.getElementById("quiz-progress-text");
    const live = document.getElementById("quiz-score-live");
    const prevBtn = document.getElementById("quiz-prev-btn");
    const subBtn = document.getElementById("quiz-submit-btn");
    const nextBtn = document.getElementById("quiz-next-btn");
    if (!stage) return;

    if (!quizList.length) {
      prog.textContent = "0 / 0";
      live.textContent = "";
      prevBtn.style.display = "none";
      subBtn.style.display = "none";
      nextBtn.style.display = "none";
      const msg = quizMode === "fav" && !(state.favQs || []).length
        ? "当前收藏夹为空，可以在刷题或题库总览中点击「☆ 收藏本题」把重点题收进来。"
        : (quizMode === "wrong" && !(state.wrongQs || []).length
          ? "当前错题本为空，太棒了！可以切换具体章节、自测卷或尝试全书随机抽测。"
          : "当前筛选条件下没有匹配的题目，请调整上方题型或来源筛选。");
      stage.innerHTML = '<div class="quiz-summary"><p style="color:var(--muted);">' + msg + '</p></div>';
      return;
    }

    if (quizIdx >= quizList.length) {
      const correctNow = Object.values(quizSessionAnswers).filter((x) => x.ok).length;
      quizCorrectCount = correctNow;
      prog.textContent = "已完成全部 " + quizList.length + " 题";
      live.textContent = "最终得分：" + correctNow + " / " + quizList.length;
      prevBtn.style.display = "none";
      subBtn.style.display = "none";
      nextBtn.style.display = "none";
      const pct = Math.round((correctNow / quizList.length) * 100);
      const isMock = typeof MOCK_EXAMS === "object" && MOCK_EXAMS && MOCK_EXAMS[quizMode];
      if ((CHAPTER_QUIZZES[quizMode] || isMock) && quizTypeFilter === "all" && (isMock || quizSrcFilter === "all")) {
        const prevBest = state.quizScores[quizMode] ? state.quizScores[quizMode].best : 0;
        state.quizScores[quizMode] = { best: Math.max(prevBest, correctNow), total: quizList.length };
        safeSaveState();
        syncQuizBadges();
      }
      const modeTitle = isMock
        ? MOCK_EXAMS[quizMode].title
        : (CH_NAMES[quizMode] || (quizMode === "fav" ? "收藏夹专刷" : quizMode === "wrong" ? "错题本重刷" : "全书随机抽测"));
      stage.innerHTML =
        '<div class="quiz-summary">' +
          '<div style="font-size:13px;color:var(--muted);">' + escapeHtml(modeTitle) + '</div>' +
          '<div class="quiz-score-big">' + correctNow + " / " + quizList.length + "（" + pct + "%）</div>" +
          '<p style="font-size:13px;color:var(--muted);margin:0 0 14px;">' + (pct === 100 ? "全部答对！本组知识点掌握非常扎实。" : "错题已自动收入“错题本重刷”，可随时针对薄弱点回看。" + (isMock ? " 下方还有本卷简答题参考答案可供核对。" : "")) + '</p>' +
          '<div style="display:flex;gap:8px;justify-content:center;flex-wrap:wrap;">' +
            '<button type="button" class="btn-primary" id="quiz-again-btn">🔄 再测一次</button>' +
            ((state.favQs || []).length ? '<button type="button" class="btn-secondary" id="quiz-go-fav-btn">⭐ 刷收藏夹 (' + state.favQs.length + ')</button>' : '') +
            ((state.wrongQs || []).length ? '<button type="button" class="btn-secondary" id="quiz-go-wrong-btn">刷错题本 (' + state.wrongQs.length + ')</button>' : '') +
          '</div>' +
        '</div>';
      return;
    }

    const q = quizList[quizIdx];
    const kind = getQuestionKind(q);
    const kindLabel = kind === "tf" ? "判断题" : kind === "multi" ? "多选题" : "单选题";
    const srcLabel = q.src || "教材精编";
    const letters = kind === "tf" ? ["✓", "✕"] : ["A", "B", "C", "D", "E", "F"];
    const order = q._optOrder || q.opts.map((_, i) => i);
    const mappedAns = q.ans.map((origIdx) => order.indexOf(origIdx)).sort((a, b) => a - b);
    const answeredCount = Object.keys(quizSessionAnswers).length;
    const correctSoFar = Object.values(quizSessionAnswers).filter((x) => x.ok).length;
    prog.textContent = "第 " + (quizIdx + 1) + " / " + quizList.length + " 题 · " + kindLabel + "（已答 " + answeredCount + (kind === "tf" ? "）" : " · 选项已乱序）");
    live.textContent = "答对：" + correctSoFar;

    const optsHtml = order.map((origIdx, i) => {
      const opt = q.opts[origIdx];
      let cls = "quiz-opt";
      if (!quizAnswered) {
        if (quizSelected.has(i)) cls += " selected";
      } else {
        const isAns = mappedAns.includes(i);
        const isPicked = quizSelected.has(i);
        if (isAns) cls += " correct";
        else if (isPicked && !isAns) cls += " wrong";
      }
      const keyTxt = kind === "tf" ? letters[i] : (letters[i] + ".");
      return '<button type="button" class="' + cls + '" data-q-opt="' + i + '"' + (quizAnswered ? " disabled" : "") + '>' +
        '<span class="quiz-opt-key">' + keyTxt + '</span><span>' + escapeHtml(opt) + '</span></button>';
    }).join("");

    let fbHtml = "";
    if (quizAnswered) {
      const pickedArr = Array.from(quizSelected).sort((a, b) => a - b);
      const isOk = pickedArr.length === mappedAns.length && pickedArr.every((v, idx) => v === mappedAns[idx]);
      const ansText = kind === "tf"
        ? (q.ans[0] === 0 ? "正确（√）" : "错误（×）")
        : mappedAns.map((i) => letters[i]).join("、");
      fbHtml =
        '<div class="quiz-feedback ' + (isOk ? "ok" : "err") + '">' +
          '<div><strong>' + (isOk ? "✅ 回答正确！" : "❌ 回答有误，正确答案：" + ansText) + '</strong></div>' +
          (q.exp ? '<div style="margin-top:4px;">' + escapeHtml(q.exp) + '</div>' : '') +
          (q.card_id ? '<div style="margin-top:6px;"><button type="button" class="mini-btn" data-quiz-jump="' + q.card_id + '">🔗 查看对应原文卡片</button></div>' : '') +
        '</div>';
    }

    const inWrong = Array.isArray(state.wrongQs) && state.wrongQs.includes(q.id);
    const inFav = Array.isArray(state.favQs) && state.favQs.includes(q.id);
    stage.innerHTML =
      '<div class="quiz-q-card">' +
        '<div class="q-badge-row">' +
          '<span class="q-kind-badge q-kind-' + kind + '">' + kindLabel + '</span>' +
          '<span class="q-src-badge">' + escapeHtml(srcLabel) + '</span>' +
        '</div>' +
        '<div class="quiz-q-head">' +
          '<p class="quiz-q-text">' + escapeHtml(q.q) + '</p>' +
          '<div style="display:flex;gap:5px;flex-wrap:wrap;flex-shrink:0;">' +
            '<button type="button" class="qdir-fav-btn' + (inFav ? ' is-fav' : '') + '" data-toggle-fav="' + escapeHtml(q.id) + '">' + (inFav ? '★ 已收藏' : '☆ 收藏本题') + '</button>' +
            '<button type="button" class="qdir-wrong-btn' + (inWrong ? ' in-wrong' : '') + '" data-toggle-wrong="' + escapeHtml(q.id) + '">' + (inWrong ? '✓ 已在错题本' : '＋ 加入错题本') + '</button>' +
            (quizAnswered ? '<button type="button" class="mini-btn" id="quiz-retry-one-btn" title="清除本题作答并重新选择">↺ 重做此题</button>' : '') +
          '</div>' +
        '</div>' +
        '<div class="quiz-opts">' + optsHtml + '</div>' +
        fbHtml +
      '</div>';

    prevBtn.style.display = quizIdx > 0 ? "inline-flex" : "none";
    subBtn.style.display = quizAnswered ? "none" : "inline-flex";
    nextBtn.style.display = quizAnswered ? "inline-flex" : "none";
    nextBtn.textContent = quizIdx === quizList.length - 1 ? "查看成绩" : "下一题 →";
  }

  function submitCurrentQuiz() {
    if (quizAnswered || !quizList[quizIdx]) return;
    if (quizSelected.size === 0) { showToast("请先选择答案再提交"); return; }
    const q = quizList[quizIdx];
    const order = q._optOrder || q.opts.map((_, i) => i);
    const mappedAns = q.ans.map((origIdx) => order.indexOf(origIdx)).sort((a, b) => a - b);
    const pickedArr = Array.from(quizSelected).sort((a, b) => a - b);
    const isOk = pickedArr.length === mappedAns.length && pickedArr.every((v, idx) => v === mappedAns[idx]);
    quizAnswered = true;
    quizSessionAnswers[quizIdx] = { picked: pickedArr, ok: isOk };
    if (isOk) {
      state.wrongQs = (state.wrongQs || []).filter((id) => id !== q.id);
    } else {
      if (!state.wrongQs.includes(q.id)) state.wrongQs.push(q.id);
    }
    safeSaveState();
    updateWrongBadge();
    renderQuizStage();
  }

  /* ===== 3D Flip Flashcards Engine + Dual-Layer Peel-Away Deck & Mastery Overview (v2.7.0) ===== */
  let fcList = [];
  let fcIdx = 0;
  let fcDragAnim = null;
  let fcNavAnim = null;
  let fcGhostAnim = null;
  let fcNavToken = 0;
  let fcOvFilter = "all";
  let fcOvQuery = "";
  const FC_RING_CIRC = 150.8;

  function buildFcDeckTransition(dir, enhanced) {
    if (!enhanced) {
      const shift = dir >= 0 ? 10 : -10;
      return {
        useGhost: false,
        ghostOnTop: false,
        duration: 165,
        ghostFrames: null,
        cardFrames: [
          { transform: "translate3d(" + shift + "px, 0px, 0px)", opacity: 0.48 },
          { transform: "translate3d(0px, 0px, 0px)", opacity: 1 }
        ]
      };
    }
    if (dir >= 0) {
      // Next: peel current top card off to left while next card rises underneath in parallel
      return {
        useGhost: true,
        ghostOnTop: true,
        duration: 360,
        ghostFrames: [
          { offset: 0, transform: "translate3d(0px, 0px, 0px) rotateZ(0deg) scale(1)", opacity: 1 },
          { offset: 0.26, transform: "translate3d(-16%, -12px, 0px) rotateZ(-3.2deg) scale(1.015)", opacity: 1 },
          { offset: 1, transform: "translate3d(-112%, 22px, 0px) rotateZ(-13deg) scale(0.95)", opacity: 0 }
        ],
        cardFrames: [
          { offset: 0, transform: "translate3d(0px, 12px, 0px) scale(0.955)", opacity: 0.72 },
          { offset: 1, transform: "translate3d(0px, 0px, 0px) scale(1)", opacity: 1 }
        ]
      };
    }
    // Prev: glide previous card back onto deck top from left while outgoing card sinks underneath
    return {
      useGhost: true,
      ghostOnTop: false,
      duration: 360,
      ghostFrames: [
        { offset: 0, transform: "translate3d(0px, 0px, 0px) scale(1)", opacity: 0.95 },
        { offset: 1, transform: "translate3d(0px, 14px, 0px) scale(0.945)", opacity: 0 }
      ],
      cardFrames: [
        { offset: 0, transform: "translate3d(-108%, 18px, 0px) rotateZ(-11deg) scale(0.96)", opacity: 0.15 },
        { offset: 0.68, transform: "translate3d(-3%, -3px, 0px) rotateZ(-0.6deg) scale(1.006)", opacity: 1 },
        { offset: 1, transform: "translate3d(0px, 0px, 0px) rotateZ(0deg) scale(1)", opacity: 1 }
      ]
    };
  }

  function computeFlashcardStats(cards, doneMap) {
    const arr = Array.isArray(cards) ? cards : [];
    const total = arr.length;
    let done = 0;
    for (let i = 0; i < total; i++) {
      const id = typeof arr[i] === "string" ? arr[i] : (arr[i] && arr[i].dataset ? arr[i].dataset.id : "");
      if (id && doneMap && doneMap[id]) done++;
    }
    const left = Math.max(0, total - done);
    const pct = total ? Math.round((done / total) * 100) : 0;
    return { total, done, left, pct };
  }

  function cancelFcNavAnim() {
    fcNavToken++;
    if (fcNavAnim) {
      const a = fcNavAnim;
      fcNavAnim = null;
      try { a.cancel(); } catch (e) {}
    }
    if (fcGhostAnim) {
      const g = fcGhostAnim;
      fcGhostAnim = null;
      try { g.cancel(); } catch (e) {}
    }
    const ghostLayer = document.getElementById("fc-ghost-layer");
    if (ghostLayer) {
      ghostLayer.classList.remove("is-under");
      ghostLayer.innerHTML = "";
    }
    const cardEl = document.getElementById("fc-card");
    if (cardEl) {
      cardEl.classList.remove("is-settling", "is-returning");
      cardEl.style.transform = "";
      cardEl.style.opacity = "";
    }
    document.getElementById("fc-scene")?.classList.remove("is-deck-shift");
  }

  function cancelFcDragAnim() {
    if (fcDragAnim) {
      const a = fcDragAnim;
      fcDragAnim = null;
      try { a.cancel(); } catch (e) {}
    }
    const cardEl = document.getElementById("fc-card");
    if (cardEl) {
      cardEl.classList.remove("is-dragging", "is-settling");
      cardEl.style.transform = "";
      cardEl.style.setProperty("--fc-sheen", "0");
    }
  }

  function navigateFlashcard(nextIdx, dir) {
    if (!fcList.length) return;
    const targetIdx = ((nextIdx % fcList.length) + fcList.length) % fcList.length;
    const cardEl = document.getElementById("fc-card");
    const sceneEl = document.getElementById("fc-scene");
    const ghostLayer = document.getElementById("fc-ghost-layer");
    const frontEl = document.getElementById("fc-front");
    const backEl = document.getElementById("fc-back");
    if (!cardEl || typeof cardEl.animate !== "function") {
      fcIdx = targetIdx;
      renderFlashcard();
      return;
    }
    cancelFcDragAnim();
    cancelFcNavAnim();
    const token = fcNavToken;
    const wasFlipped = cardEl.classList.contains("is-flipped");
    const ghostHtml = wasFlipped ? (backEl ? backEl.innerHTML : "") : (frontEl ? frontEl.innerHTML : "");
    const enhanced = isEnhancedMotion();
    const cfg = buildFcDeckTransition(dir, enhanced);

    let ghostEl = null;
    if (cfg.useGhost && ghostLayer && ghostHtml) {
      ghostEl = document.createElement("div");
      ghostEl.className = "fc-ghost-card " + (wasFlipped ? "is-back-face" : "is-front-face");
      ghostEl.innerHTML = ghostHtml;
      ghostLayer.classList.toggle("is-under", !cfg.ghostOnTop);
      ghostLayer.innerHTML = "";
      ghostLayer.appendChild(ghostEl);
    }

    fcIdx = targetIdx;
    cardEl.classList.add("is-settling");
    if (cfg.useGhost && !cfg.ghostOnTop) cardEl.classList.add("is-returning");
    renderFlashcard();
    void cardEl.offsetWidth;

    if (sceneEl && enhanced) {
      sceneEl.classList.add("is-deck-shift");
      setTimeout(() => sceneEl.classList.remove("is-deck-shift"), 320);
    }

    const cardAnim = cardEl.animate(cfg.cardFrames, {
      duration: cfg.duration,
      easing: enhanced ? "cubic-bezier(0.22, 1, 0.36, 1)" : "cubic-bezier(0.22, 1, 0.36, 1)",
      fill: "forwards"
    });
    fcNavAnim = cardAnim;

    const finishAll = () => {
      if (token !== fcNavToken) return;
      fcNavAnim = null;
      fcGhostAnim = null;
      try { cardAnim.cancel(); } catch (e) {}
      if (ghostLayer) {
        ghostLayer.classList.remove("is-under");
        ghostLayer.innerHTML = "";
      }
      cardEl.classList.remove("is-settling", "is-returning");
      cardEl.style.transform = "";
      cardEl.style.opacity = "";
    };

    if (ghostEl && typeof ghostEl.animate === "function") {
      const gAnim = ghostEl.animate(cfg.ghostFrames, {
        duration: cfg.duration,
        easing: "cubic-bezier(0.22, 0.88, 0.34, 1)",
        fill: "forwards"
      });
      fcGhostAnim = gAnim;
      gAnim.onfinish = finishAll;
      gAnim.oncancel = () => {
        if (fcGhostAnim === gAnim) fcGhostAnim = null;
      };
    }

    cardAnim.onfinish = finishAll;
    cardAnim.oncancel = () => {
      if (fcNavAnim === cardAnim) {
        fcNavAnim = null;
        cardEl.classList.remove("is-settling", "is-returning");
        cardEl.style.transform = "";
        cardEl.style.opacity = "";
      }
    };
  }

  function renderFlashcardOverview() {
    const stats = computeFlashcardStats(fcList, state.done || {});
    const ringFg = document.getElementById("fc-ring-fg");
    const ringPct = document.getElementById("fc-ring-pct");
    const stTotal = document.getElementById("fc-stat-total");
    const stDone = document.getElementById("fc-stat-done");
    const stLeft = document.getElementById("fc-stat-left");
    const nextUndoneBtn = document.getElementById("fc-next-undone-btn");
    if (ringFg) ringFg.style.strokeDashoffset = (FC_RING_CIRC * (1 - stats.pct / 100)).toFixed(2);
    if (ringPct) ringPct.textContent = stats.pct + "%";
    if (stTotal) stTotal.textContent = "本组 " + stats.total + " 张";
    if (stDone) stDone.textContent = "✅ 已标熟 " + stats.done;
    if (stLeft) stLeft.textContent = "⏳ 剩余 " + stats.left;
    if (nextUndoneBtn) nextUndoneBtn.disabled = stats.left === 0;

    const heat = document.getElementById("fc-heatmap");
    if (heat) {
      heat.innerHTML = fcList.map((c, idx) => {
        const id = c.dataset.id;
        const isDone = !!(state.done && state.done[id]);
        const isCur = idx === fcIdx;
        const title = (c.querySelector('[data-field="title"]')?.textContent || "").trim();
        const cls = "fc-heat-cell" + (isDone ? " done" : "") + (isCur ? " current" : "");
        return '<button type="button" class="' + cls + '" data-fc-jump="' + idx + '" title="#' + (idx + 1) + ' ' + escapeHtml(title) + (isDone ? '（已标熟）' : '（未熟）') + '" aria-label="跳到第 ' + (idx + 1) + ' 张"></button>';
      }).join("");
    }

    const listEl = document.getElementById("fc-ov-list");
    const cntEl = document.getElementById("fc-ov-count");
    if (!listEl) return;
    const qTrim = fcOvQuery.trim();
    const items = [];
    fcList.forEach((c, idx) => {
      const id = c.dataset.id;
      const isDone = !!(state.done && state.done[id]);
      if (fcOvFilter === "undone" && isDone) return;
      if (fcOvFilter === "done" && !isDone) return;
      const chTitle = CH_NAMES[c.dataset.ch] || c.dataset.ch || "";
      const title = (c.querySelector('[data-field="title"]')?.textContent || "").trim();
      let score = 1;
      let tier = "all";
      if (qTrim) {
        const m = scoreTextMatch(qTrim, {
          title,
          meta: chTitle + " " + (c.dataset.pages || ""),
          brief: c.querySelector('[data-field="brief"]')?.textContent || "",
          full: c.textContent || ""
        });
        if (m.score === 0) return;
        score = m.score;
        tier = m.tier;
      }
      items.push({ idx, id, chTitle, title, isDone, isCur: idx === fcIdx, score, tier });
    });
    if (qTrim) items.sort((a, b) => (b.score - a.score) || (a.idx - b.idx));
    if (cntEl) cntEl.textContent = items.length + " / " + fcList.length;
    if (!items.length) {
      listEl.innerHTML = '<div class="qdir-empty" style="grid-column:1/-1;padding:18px 10px;">' + (fcOvFilter === "undone" && stats.left === 0 ? "🎉 本组闪卡已全部标熟！" : "当前筛选下暂无闪卡。") + '</div>';
      return;
    }
    listEl.innerHTML = items.map((it) => {
      const tierBadge = qTrim
        ? '<span class="fc-ov-tier ' + (it.tier === "fuzzy" ? "is-fuzzy" : "is-direct") + '">' + (it.tier === "fuzzy" ? "相关" : "直接") + '</span>'
        : "";
      return '<div class="fc-ov-item' + (it.isDone ? ' done' : '') + (it.isCur ? ' current' : '') + '">' +
        '<button type="button" class="fc-ov-jump" data-fc-ov-jump="' + it.idx + '">' +
          '<span class="fc-ov-meta"><span>#' + (it.idx + 1) + '</span><span>' + (qTrim ? highlightMatchHtml(it.chTitle, qTrim) : escapeHtml(it.chTitle)) + '</span>' + tierBadge + '</span>' +
          '<span class="fc-ov-title">' + (qTrim ? highlightMatchHtml(it.title, qTrim) : escapeHtml(it.title)) + '</span>' +
        '</button>' +
        '<button type="button" class="fc-ov-toggle' + (it.isDone ? ' is-done' : '') + '" data-fc-ov-master="' + escapeHtml(it.id) + '">' + (it.isDone ? '✓ 已熟' : '标熟') + '</button>' +
      '</div>';
    }).join("");
  }

  function buildFlashcards(scope) {
    const all = Array.from(document.querySelectorAll(".card"))
      .filter((c) => c.dataset.userHidden !== "1")
      .sort((a, b) => Number(a.dataset.origIdx || 99999) - Number(b.dataset.origIdx || 99999));
    if (scope === "all") fcList = all;
    else if (scope === "undone") fcList = all.filter((c) => !state.done[c.dataset.id]);
    else if (scope === "starred") fcList = all.filter((c) => !!state.starred[c.dataset.id]);
    else fcList = all.filter((c) => c.dataset.ch === scope);
    fcIdx = 0;
    cancelFcNavAnim();
    renderFlashcard();
  }

  function renderFlashcard() {
    const front = document.getElementById("fc-front");
    const back = document.getElementById("fc-back");
    const cardEl = document.getElementById("fc-card");
    const counter = document.getElementById("fc-counter");
    const masterBtn = document.getElementById("fc-master-btn");
    if (!front || !back || !cardEl) return;
    cancelFcDragAnim();
    cardEl.classList.remove("is-flipped");
    if (!fcList.length) {
      if (counter) counter.textContent = "0 / 0";
      front.innerHTML = '<p class="fc-q-title">当前筛选范围暂无闪卡</p><span class="fc-hint">请切换上方章节或范围</span>';
      back.innerHTML = "";
      renderFlashcardOverview();
      return;
    }
    const c = fcList[fcIdx];
    const id = c.dataset.id;
    const chTitle = CH_NAMES[c.dataset.ch] || c.dataset.ch;
    const title = c.querySelector('[data-field="title"]')?.textContent || "";
    const brief = c.querySelector('[data-field="brief"]')?.innerHTML || "";
    const sum = c.querySelector(".summary-text")?.innerHTML || "";
    const isDone = !!state.done[id];
    if (counter) counter.textContent = (fcIdx + 1) + " / " + fcList.length;
    if (masterBtn) masterBtn.textContent = isDone ? "✅ 已标熟（点击取消）" : "☑ 标为已标熟";
    front.innerHTML =
      '<span class="fc-corner">正面 · 考点提问</span>' +
      '<div class="fc-meta"><span>' + escapeHtml(chTitle) + '</span>' + (c.dataset.pages ? '<span class="tag tag-page">' + escapeHtml(c.dataset.pages) + '</span>' : '') + '</div>' +
      '<h3 class="fc-q-title">' + escapeHtml(title) + '</h3>' +
      '<span class="fc-hint">' + (isEnhancedMotion() ? '点击或按住左右滑动翻面 · 按 Space 翻转' : '点击卡片任意位置或按 Space 翻面') + '</span>';
    back.innerHTML =
      '<span class="fc-corner">背面 · 速背要点</span>' +
      '<div class="fc-meta" style="justify-content:flex-start;margin-top:2px;"><strong>' + escapeHtml(title) + '</strong></div>' +
      '<div class="fc-back-scroll">' +
        '<div class="fc-back-body">' + brief + '</div>' +
        (sum ? '<div class="fc-back-sum">💡 ' + sum + '</div>' : '') +
      '</div>' +
      '<div class="fc-back-foot">' + (isEnhancedMotion() ? '再次点击或按住左右滑动翻回正面' : '再次点击卡片翻回正面') + '</div>';
    renderFlashcardOverview();
  }

  /* ===== Modals ===== */
  function openModal(id) {
    const el = document.getElementById(id);
    if (el) el.classList.add("open");
  }
  function closeModal(id) {
    const el = document.getElementById(id);
    if (el) el.classList.remove("open");
  }
  function updateHiddenInfo() {
    const info = document.getElementById("hidden-cards-info");
    if (!info) return;
    const n = (state.hidden || []).length;
    info.textContent = n > 0 ? "当前共有 " + n + " 张内置卡片已隐藏，点击下方按钮可一键恢复。" : "当前没有隐藏的内置卡片。";
  }

  /* ===== Initialization & Event Bindings ===== */
  function init() {
    loadInitialState();
    captureOriginalCards();
    captureHubDefaults();
    applyStateToDOM();
    tickClock();
    setInterval(tickClock, 1000);

    // Default collapse hub & mindmaps (independent per-chapter control)
    const hubEl = document.getElementById("memory-hub");
    const hubTog = document.getElementById("hub-toggle");
    if (hubEl && hubTog) { hubEl.classList.add("collapsed"); hubTog.textContent = "展开速查总舱 ▼"; }
    syncGlobalMindmapBtn = function() {
      const btn = document.getElementById("mindmap-toggle-btn");
      if (!btn) return;
      const boxes = Array.from(document.querySelectorAll(".mindmap-box"));
      const allOpen = boxes.length > 0 && boxes.every((b) => !b.classList.contains("collapsed"));
      btn.classList.toggle("active", allOpen);
      btn.textContent = allOpen ? "🧠 收起导图" : "🧠 展开导图";
      btn.title = allOpen ? "一键收起全部章节导图" : "一键展开全部章节导图";
    };
    document.querySelectorAll(".mindmap-box").forEach((box) => {
      box.classList.add("collapsed");
      const b = box.querySelector(".mm-toggle-btn");
      if (b) b.textContent = "展开导图 ▼";
    });
    syncGlobalMindmapBtn();
    applyReciteMode(state.briefReciteMode || "off", { animate: false, persist: false, toast: false });

    // Topbar compact toggle (with mobile GPU reflow fix per skill.md §6)
    const topbar = document.getElementById("topbar");
    const tbToggle = document.getElementById("topbar-collapse-btn");
    const tbRow2 = document.querySelector(".toolbar-right");
    function setTopbarCompact(compact) {
      if (!topbar) return;
      state.compactTopbar = !!compact;
      topbar.classList.toggle("is-compact", state.compactTopbar);
      if (tbRow2) {
        tbRow2.scrollLeft = 0;
        void tbRow2.offsetHeight;
      }
      if (tbToggle) {
        tbToggle.title = state.compactTopbar ? "展开学习工具栏" : "收起学习工具栏";
        tbToggle.setAttribute("aria-expanded", String(!state.compactTopbar));
      }
      updateTopbarHeightVar();
    }
    setTopbarCompact(window.innerWidth <= 900 ? true : !!state.compactTopbar);
    window.addEventListener("resize", () => {
      updateTopbarHeightVar();
      updateNavPillInk();
    });
    updateNavPillInk();
    if (document.fonts && document.fonts.ready) {
      document.fonts.ready.then(() => requestAnimationFrame(updateNavPillInk)).catch(() => {});
    }
    if (tbToggle) tbToggle.addEventListener("click", () => { setTopbarCompact(!topbar.classList.contains("is-compact")); safeSaveState(); });

    // Topbar main tabs
    document.querySelectorAll(".nav-tab[data-view]").forEach((btn) => {
      btn.addEventListener("click", () => switchView(btn.dataset.view));
    });

    // Day/Night quick toggle
    document.getElementById("theme-mode-btn")?.addEventListener("click", () => {
      const dark = isDarkTheme(state.theme);
      applyTheme(dark ? (state.lastLightTheme || "crimson") : (state.lastDarkTheme || "tokyo-night"));
      safeSaveState();
      showToast("已切换主题：" + (THEME_LABELS[state.theme] || state.theme));
    });

    // Settings modal open
    document.getElementById("settings-btn")?.addEventListener("click", () => openModal("settings-modal"));
    document.getElementById("theme-select")?.addEventListener("change", (e) => {
      applyTheme(e.target.value);
      safeSaveState();
      showToast("已切换配色：" + (THEME_LABELS[state.theme] || state.theme));
    });
    document.getElementById("global-font-select")?.addEventListener("change", (e) => {
      applyGlobalFont(e.target.value);
      scheduleSaveState(150);
      showToast("已切换全局字体");
    });
    document.getElementById("tb-font-select")?.addEventListener("change", (e) => {
      applyGlobalFont(e.target.value);
      scheduleSaveState(150);
      showToast("已切换全局字体");
    });
    document.getElementById("online-font-toggle")?.addEventListener("change", (e) => {
      syncOnlineFonts(e.target.checked);
      safeSaveState();
    });
    document.getElementById("ambient-toggle")?.addEventListener("change", (e) => {
      applyAmbient(e.target.checked);
      safeSaveState();
    });
    document.getElementById("motion-mode-select")?.addEventListener("change", (e) => {
      applyMotionMode(e.target.value);
      safeSaveState();
      showToast(e.target.value === "enhanced" ? "已开启 ✨ 增强灵动（含高刷丝滑滚轮与 3D 动效）" : "已切换 ⚡ 普通简约（原生滚轮，更省性能）");
    });

    // Fullscreen Mode Toggle (v2.8.0)
    const fsBtn = document.getElementById("fullscreen-btn");
    function getFullscreenElement() {
      return document.fullscreenElement || document.webkitFullscreenElement || null;
    }
    function syncFullscreenUI() {
      const isFs = !!getFullscreenElement();
      document.body.classList.toggle("is-fullscreen", isFs);
      if (fsBtn) {
        fsBtn.classList.toggle("active", isFs);
        fsBtn.setAttribute("aria-pressed", isFs ? "true" : "false");
        fsBtn.title = isFs ? "退出全屏模式 (Esc)" : "进入全屏模式";
        fsBtn.querySelector(".fs-icon-enter")?.toggleAttribute("hidden", isFs);
        fsBtn.querySelector(".fs-icon-exit")?.toggleAttribute("hidden", !isFs);
      }
      requestAnimationFrame(updateNavPillInk);
    }
    function toggleFullscreen() {
      const rootEl = document.documentElement;
      const req = rootEl.requestFullscreen || rootEl.webkitRequestFullscreen;
      const exit = document.exitFullscreen || document.webkitExitFullscreen;
      if (!req) { showToast("当前浏览器不支持全屏模式"); return; }
      try {
        const res = getFullscreenElement() ? (exit ? exit.call(document) : null) : req.call(rootEl);
        if (res && typeof res.catch === "function") {
          res.catch(() => showToast("未能切换全屏模式（请确认未受浏览器限制）"));
        }
      } catch (err) {
        showToast("未能切换全屏模式");
      }
    }
    if (fsBtn) {
      const canFs = !!(document.documentElement.requestFullscreen || document.documentElement.webkitRequestFullscreen);
      if (!canFs) fsBtn.hidden = true;
      else fsBtn.addEventListener("click", toggleFullscreen);
    }
    document.addEventListener("fullscreenchange", syncFullscreenUI);
    document.addEventListener("webkitfullscreenchange", syncFullscreenUI);
    syncFullscreenUI();
    document.getElementById("builtin-cloze-toggle")?.addEventListener("change", (e) => {
      applyBuiltinCloze(e.target.checked);
      safeSaveState();
    });
    document.getElementById("mask-hl-toggle")?.addEventListener("change", (e) => {
      applyMaskUserHl(e.target.checked);
      safeSaveState();
    });
    document.getElementById("font-dec-btn")?.addEventListener("click", () => { applyFontScale((state.fontScale || 1) - 0.1); scheduleSaveState(250); });
    document.getElementById("font-inc-btn")?.addEventListener("click", () => { applyFontScale((state.fontScale || 1) + 0.1); scheduleSaveState(250); });
    document.getElementById("font-reset-btn")?.addEventListener("click", () => { applyFontScale(1); scheduleSaveState(150); showToast("字号已恢复 100%"); });
    document.getElementById("tb-font-dec")?.addEventListener("click", () => { applyFontScale((state.fontScale || 1) - 0.1); scheduleSaveState(250); });
    document.getElementById("tb-font-inc")?.addEventListener("click", () => { applyFontScale((state.fontScale || 1) + 0.1); scheduleSaveState(250); });
    document.getElementById("tb-font-reset")?.addEventListener("click", () => { applyFontScale(1); scheduleSaveState(150); showToast("字号已恢复 100%"); });
    document.getElementById("settings-open-backup-btn")?.addEventListener("click", () => {
      closeModal("settings-modal");
      updateHiddenInfo();
      document.getElementById("reset-confirm-bar").style.display = "none";
      openModal("backup-modal");
    });

    // Sidebar toggle (desktop collapse / mobile drawer) + Resizer (Issue #1)
    const sidebar = document.getElementById("sidebar");
    const overlay = document.getElementById("sidebar-overlay");
    function closeMobileSidebar() {
      sidebar?.classList.remove("open");
      overlay?.classList.remove("open");
    }
    document.getElementById("sidebar-toggle-btn")?.addEventListener("click", () => {
      if (window.innerWidth <= 900) {
        const willOpen = !sidebar.classList.contains("open");
        sidebar.classList.toggle("open", willOpen);
        overlay.classList.toggle("open", willOpen);
      } else {
        if (document.body.classList.contains("sidebar-auto-hidden")) {
          document.body.classList.remove("sidebar-auto-hidden");
          document.body.classList.remove("sidebar-collapsed");
        } else {
          document.body.classList.toggle("sidebar-collapsed");
        }
      }
      hideNavTooltip();
    });
    document.getElementById("sidebar-expand-cards-btn")?.addEventListener("click", () => {
      const allIds = Array.from(document.querySelectorAll(".nav-ch-item[data-nav-ch]")).map((li) => li.dataset.navCh);
      const expSet = new Set(Array.isArray(state.expandedNavChapters) ? state.expandedNavChapters : []);
      const allOpen = allIds.length > 0 && allIds.every((id) => expSet.has(id));
      state.expandedNavChapters = allOpen ? [] : allIds;
      syncSidebarExpandState();
      safeSaveState();
    });
    sidebar?.addEventListener("click", (e) => {
      const expBtn = e.target.closest(".nav-exp-btn[data-nav-exp]");
      if (expBtn) {
        const cid = expBtn.dataset.navExp;
        state.expandedNavChapters = Array.isArray(state.expandedNavChapters) ? state.expandedNavChapters : [];
        const idx = state.expandedNavChapters.indexOf(cid);
        const willOpen = idx < 0;
        if (willOpen) state.expandedNavChapters.push(cid);
        else state.expandedNavChapters.splice(idx, 1);
        const li = expBtn.closest(".nav-ch-item");
        const sub = li?.querySelector(".nav-sub-list");
        expBtn.classList.toggle("open", willOpen);
        expBtn.setAttribute("aria-expanded", String(willOpen));
        expBtn.title = willOpen ? "收起本章题目列表" : "展开本章具体题目";
        if (sub) animateHiddenToggle(sub, willOpen);
        const expAllBtn = document.getElementById("sidebar-expand-cards-btn");
        if (expAllBtn) {
          const expSet = new Set(state.expandedNavChapters);
          const allItems = Array.from(document.querySelectorAll(".nav-ch-item[data-nav-ch]"));
          const allOpen = allItems.length > 0 && allItems.every((x) => expSet.has(x.dataset.navCh));
          expAllBtn.textContent = allOpen ? "收起题目" : "展开题目";
          expAllBtn.title = allOpen ? "一键收起各章具体题目目录" : "一键展开各章具体题目目录";
        }
        safeSaveState();
        hideNavTooltip();
        return;
      }
      const subBtn = e.target.closest(".nav-sub-btn[data-nav-card]");
      if (subBtn) {
        jumpToCard(subBtn.dataset.navCard);
        closeMobileSidebar();
        hideNavTooltip();
      }
    });
    sidebar?.addEventListener("mouseover", (e) => {
      const subBtn = e.target.closest(".nav-sub-btn[data-nav-card]");
      if (subBtn) {
        clearTimeout(tooltipTimer);
        tooltipTimer = setTimeout(() => showNavTooltip(subBtn), 110);
      }
    });
    sidebar?.addEventListener("mouseout", (e) => {
      if (e.target.closest(".nav-sub-btn[data-nav-card]")) hideNavTooltip();
    });
    document.getElementById("sidebar-hide-btn")?.addEventListener("click", () => {
      if (window.innerWidth <= 900) closeMobileSidebar();
      else document.body.classList.add("sidebar-collapsed");
      hideNavTooltip();
    });
    overlay?.addEventListener("click", closeMobileSidebar);

    const resizer = document.getElementById("sidebar-resizer");
    if (resizer) {
      let dragging = false;
      let startX = 0;
      let startW = 268;
      resizer.addEventListener("pointerdown", (e) => {
        if (window.innerWidth <= 900) return;
        dragging = true;
        startX = e.clientX;
        startW = sidebar ? sidebar.getBoundingClientRect().width : (state.sidebarWidth || 268);
        document.body.classList.add("is-resizing");
        hideNavTooltip();
        try { resizer.setPointerCapture(e.pointerId); } catch (err) {}
        e.preventDefault();
      });
      resizer.addEventListener("pointermove", (e) => {
        if (!dragging) return;
        applySidebarWidth(startW + (e.clientX - startX));
      });
      const finishDrag = (e) => {
        if (!dragging) return;
        dragging = false;
        document.body.classList.remove("is-resizing");
        try { resizer.releasePointerCapture(e.pointerId); } catch (err) {}
        safeSaveState();
      };
      resizer.addEventListener("pointerup", finishDrag);
      resizer.addEventListener("pointercancel", finishDrag);
      resizer.addEventListener("dblclick", () => {
        applySidebarWidth(268);
        safeSaveState();
        showToast("侧边栏宽度已恢复默认");
      });
      resizer.addEventListener("keydown", (e) => {
        if (e.key === "ArrowLeft") { applySidebarWidth((state.sidebarWidth || 268) - 16); safeSaveState(); }
        if (e.key === "ArrowRight") { applySidebarWidth((state.sidebarWidth || 268) + 16); safeSaveState(); }
      });
    }

    // Sidebar Nav click + Hover Full-Title Tooltip (Issue #6)
    sidebar?.querySelectorAll(".nav-link").forEach((a) => {
      a.addEventListener("click", () => {
        if (typeof stopSmoothWheel === "function") stopSmoothWheel();
        if (activeView !== "study") switchView("study");
        if ((document.getElementById("search-input")?.value || "").trim()) setSearchQuery("", { restoreScroll: false });
        if (a.getAttribute("href") === "#memory-hub" && hubEl && hubEl.classList.contains("collapsed")) {
          hubEl.classList.remove("collapsed");
          if (hubTog) hubTog.textContent = "收起速查总舱 ▲";
        }
        sidebar.querySelectorAll(".nav-link").forEach((x) => x.classList.remove("active"));
        a.classList.add("active");
        closeMobileSidebar();
        hideNavTooltip();
      });
      a.addEventListener("mouseenter", () => {
        clearTimeout(tooltipTimer);
        tooltipTimer = setTimeout(() => showNavTooltip(a), 110);
      });
      a.addEventListener("mouseleave", hideNavTooltip);
      a.addEventListener("focusin", () => showNavTooltip(a));
      a.addEventListener("focusout", hideNavTooltip);
    });
    document.querySelector(".sidebar-scroll")?.addEventListener("scroll", hideNavTooltip, { passive: true });

    // Reading mode & study toolbar buttons (v2.9.2 merged 2-state read + 3-state recite + per-mode memory)
    document.getElementById("read-mode-btn")?.addEventListener("click", () => {
      setGlobalReadingMode(currentReadingMode === "full" ? "brief" : "full");
    });
    document.getElementById("recite-mode-btn")?.addEventListener("click", () => {
      applyReciteMode(nextReciteMode(currentReciteMode), { animate: true, persist: true, toast: true });
    });
    document.getElementById("summary-toggle-btn")?.addEventListener("click", () => {
      const on = !document.body.classList.contains("show-summaries");
      applyGlobalSummary(on);
      if (currentReadingMode === "full") {
        captureFullPrefsFromDOM();
        safeSaveState();
      }
    });
    // Hero collapsible guide + interactive micro-demos (v2.4.0)
    document.getElementById("hero-toggle-btn")?.addEventListener("click", () => {
      const heroEl = document.getElementById("hero-guide");
      animateContainerToggle(heroEl, () => applyHeroCollapsed(!state.heroCollapsed));
      safeSaveState();
    });
    document.getElementById("demo-quiz-box")?.addEventListener("click", (e) => {
      const btn = e.target.closest("[data-demo-toggle]");
      if (!btn) return;
      const tip = document.getElementById("demo-quiz-tip");
      if (btn.dataset.demoToggle === "fav") {
        const on = btn.classList.toggle("is-fav");
        btn.textContent = on ? "★ 已收藏示例" : "☆ 收藏本题";
        if (tip) tip.textContent = on ? "已加入收藏夹示例" : "已从收藏夹移除";
      } else {
        const on = btn.classList.toggle("is-wrong");
        btn.textContent = on ? "✓ 已在错题本" : "＋ 加入错题本";
        if (tip) tip.textContent = on ? "已加入错题本示例" : "已移出错题本示例";
      }
    });
    document.getElementById("demo-tl-box")?.addEventListener("click", (e) => {
      const dot = e.target.closest("[data-demo-tl]");
      if (!dot) return;
      document.querySelectorAll("#demo-tl-box .demo-tl-dot").forEach((d) => d.classList.toggle("active", d === dot));
      const cap = document.getElementById("demo-tl-caption");
      if (cap) cap.textContent = dot.dataset.demoTl || "";
    });
    document.getElementById("demo-cloze-box")?.addEventListener("click", (e) => {
      const chip = e.target.closest(".demo-cloze-chip");
      if (chip) chip.classList.toggle("masked");
    });
    document.getElementById("demo-cloze-toggle")?.addEventListener("click", () => {
      document.querySelectorAll("#demo-cloze-box .demo-cloze-chip").forEach((c) => c.classList.toggle("masked"));
    });
    document.getElementById("demo-blind-box")?.addEventListener("click", (e) => {
      const line = e.target.closest(".demo-blind-line");
      if (!line) return;
      line.classList.toggle("revealed");
      const all = Array.from(document.querySelectorAll("#demo-blind-box .demo-blind-line"));
      const rev = all.filter((x) => x.classList.contains("revealed")).length;
      const st = document.getElementById("demo-blind-status");
      if (st) st.textContent = rev + " / " + all.length;
    });
    document.getElementById("demo-mini-fc")?.addEventListener("click", (e) => {
      e.currentTarget.classList.toggle("flipped");
    });

    // Hero micro-demo 7: Direct-first & fuzzy search preview (v2.7.2)
    const DEMO_SEARCH_MAP = {
      "共同富裕": [
        { direct: true, text: "扎实推动共同富裕" },
        { direct: false, text: "共建共享同心圆…" }
      ],
      "两个结合 原则": [
        { direct: true, text: "三大重大时代课题与“两个结合”" },
        { direct: false, text: "坚持守正创新基本原则…" }
      ],
      "共富": [
        { direct: false, text: "扎实推动共同富裕（跳字命中）" },
        { direct: false, text: "促进全体人民共同富裕" }
      ]
    };
    let activeDemoQ = "共同富裕";
    document.getElementById("demo-search-box")?.addEventListener("click", (e) => {
      const chip = e.target.closest("[data-demo-q]");
      if (!chip) return;
      activeDemoQ = chip.dataset.demoQ || "共同富裕";
      document.querySelectorAll("#demo-search-box .demo-q-chip").forEach((c) => c.classList.toggle("active", c === chip));
      const pv = document.getElementById("demo-search-preview");
      const rows = DEMO_SEARCH_MAP[activeDemoQ] || [];
      if (pv) {
        pv.innerHTML = rows.map((r) =>
          '<div class="demo-s-row"><span class="demo-s-tag ' + (r.direct ? "is-direct" : "is-fuzzy") + '">' +
          (r.direct ? "直接匹配" : "模糊相关") + '</span><span>' + escapeHtml(r.text) + '</span></div>'
        ).join("");
      }
    });
    document.getElementById("demo-search-try")?.addEventListener("click", () => {
      setSearchQuery(activeDemoQ);
      document.getElementById("search-status-bar")?.scrollIntoView({ behavior: isEnhancedMotion() ? "smooth" : "auto", block: "center" });
    });

    // Hero micro-demo 8: Batch exam answer-sheet preview (v2.7.2)
    let demoPaperGraded = false;
    const demoPaperBtn = document.getElementById("demo-paper-grade");
    const demoPaperStatus = document.getElementById("demo-paper-status");
    function updateDemoPaperCount() {
      const cells = Array.from(document.querySelectorAll("#demo-paper-box .demo-sheet-cell"));
      const ansCnt = cells.filter((c) => c.classList.contains("is-ans")).length;
      if (demoPaperStatus) demoPaperStatus.textContent = "已答 " + ansCnt + "/5 · 点题号切换，点「模拟交卷」看判分";
    }
    document.getElementById("demo-paper-box")?.addEventListener("click", (e) => {
      const cell = e.target.closest(".demo-sheet-cell");
      if (!cell) return;
      if (demoPaperGraded) {
        demoPaperGraded = false;
        document.querySelectorAll("#demo-paper-box .demo-sheet-cell").forEach((c) => c.classList.remove("is-ok", "is-bad"));
        if (demoPaperBtn) demoPaperBtn.textContent = "模拟交卷";
      }
      cell.classList.toggle("is-ans");
      updateDemoPaperCount();
    });
    demoPaperBtn?.addEventListener("click", () => {
      const cells = Array.from(document.querySelectorAll("#demo-paper-box .demo-sheet-cell"));
      if (demoPaperGraded) {
        demoPaperGraded = false;
        cells.forEach((c) => {
          c.classList.remove("is-ok", "is-bad");
          c.classList.toggle("is-ans", c.dataset.demoQnum !== "4");
        });
        demoPaperBtn.textContent = "模拟交卷";
        updateDemoPaperCount();
        return;
      }
      demoPaperGraded = true;
      let okCnt = 0;
      cells.forEach((c) => {
        const isAns = c.classList.contains("is-ans");
        const isSampleOk = isAns && c.dataset.demoQnum !== "3";
        c.classList.toggle("is-ok", isSampleOk);
        c.classList.toggle("is-bad", !isSampleOk);
        if (isSampleOk) okCnt++;
      });
      demoPaperBtn.textContent = "重置示例";
      if (demoPaperStatus) demoPaperStatus.textContent = "模拟判分：" + okCnt + "/5 · 错题自动入错题本";
    });

    // Mindmap controls global toggle
    document.getElementById("mindmap-toggle-btn")?.addEventListener("click", () => {
      const boxes = Array.from(document.querySelectorAll(".mindmap-box"));
      const anyCollapsed = boxes.some((b) => b.classList.contains("collapsed"));
      boxes.forEach((box) => {
        box.classList.toggle("collapsed", !anyCollapsed);
        const b = box.querySelector(".mm-toggle-btn");
        if (b) b.textContent = anyCollapsed ? "收起导图 ▲" : "展开导图 ▼";
      });
      syncGlobalMindmapBtn();
      if (currentReadingMode === "full") {
        captureFullPrefsFromDOM();
        safeSaveState();
      }
    });
    let allCollapsed = false;
    document.getElementById("collapse-all-btn")?.addEventListener("click", (e) => {
      allCollapsed = !allCollapsed;
      document.querySelectorAll(".card").forEach((c) => c.classList.toggle("is-collapsed", allCollapsed));
      e.currentTarget.textContent = allCollapsed ? "▸ 展开全部" : "▾ 收起全部";
    });
    document.getElementById("undo-btn")?.addEventListener("click", performUndo);
    document.getElementById("add-card-btn")?.addEventListener("click", () => openModal("add-modal"));
    document.getElementById("backup-btn")?.addEventListener("click", () => {
      updateHiddenInfo();
      document.getElementById("reset-confirm-bar").style.display = "none";
      openModal("backup-modal");
    });

    // Progress reset
    let resetProgConfirm = false;
    document.getElementById("reset-prog-btn")?.addEventListener("click", (e) => {
      if (!resetProgConfirm) {
        resetProgConfirm = true;
        e.target.textContent = "确认清空?";
        setTimeout(() => { resetProgConfirm = false; e.target.textContent = "重置进度"; }, 3000);
        return;
      }
      resetProgConfirm = false;
      e.target.textContent = "重置进度";
      state.done = {};
      safeSaveState();
      applyStateToDOM();
      showToast("已重置掌握进度");
    });

    // Filters & Fuzzy Search
    document.getElementById("type-pills")?.addEventListener("click", (e) => {
      const btn = e.target.closest(".pill[data-type]");
      if (!btn) return;
      const t = btn.dataset.type;
      if (t === "all") selectedTypes.clear();
      else {
        if (selectedTypes.has(t)) selectedTypes.delete(t);
        else selectedTypes.add(t);
      }
      syncTypePills();
      applyFilters();
    });
    document.getElementById("source-pills")?.addEventListener("click", (e) => {
      const btn = e.target.closest(".pill[data-source-filter]");
      if (!btn) return;
      selectedSource = btn.dataset.sourceFilter;
      document.querySelectorAll("#source-pills .pill").forEach((p) => p.classList.toggle("active", p === btn));
      applyFilters();
    });
    document.getElementById("starred-filter-btn")?.addEventListener("click", (e) => {
      filterStarred = !filterStarred;
      const btn = e.currentTarget;
      btn.classList.toggle("active", filterStarred);
      btn.setAttribute("aria-pressed", filterStarred ? "true" : "false");
      applyFilters();
      if (filterStarred && (window.scrollY || document.documentElement.scrollTop || 0) > 240) {
        stopSmoothWheel();
        window.scrollTo({ top: 0, behavior: isEnhancedMotion() ? "smooth" : "auto" });
      }
    });
    document.getElementById("attr-pills")?.addEventListener("click", (e) => {
      const btn = e.target.closest(".pill[data-attr]");
      if (!btn) return;
      if (btn.dataset.attr === "note") { filterNote = !filterNote; btn.classList.toggle("active", filterNote); }
      if (btn.dataset.attr === "mine") { filterMine = !filterMine; btn.classList.toggle("active", filterMine); }
      applyFilters();
    });
    const searchInput = document.getElementById("search-input");
    const tbSearchBox = document.getElementById("tb-search-box");
    const tbSearchInput = document.getElementById("tb-search-input");
    const recentPop = document.getElementById("search-recent-pop");
    let recentAnchorEl = null;
    let recentCommitTimer = 0;

    function hideRecentPop() {
      if (recentPop) recentPop.hidden = true;
      recentAnchorEl = null;
    }
    function positionRecentPop(anchorEl) {
      if (!recentPop || !anchorEl) return;
      const r = anchorEl.getBoundingClientRect();
      const popW = Math.min(420, Math.max(256, r.width));
      recentPop.style.minWidth = Math.min(popW, window.innerWidth - 20) + "px";
      recentPop.style.top = Math.round(r.bottom + 6) + "px";
      const left = Math.max(10, Math.min(r.left, window.innerWidth - popW - 10));
      recentPop.style.left = Math.round(left) + "px";
    }
    function renderAndShowRecentPop(anchorEl) {
      if (!recentPop || !anchorEl) return;
      recentAnchorEl = anchorEl;
      const list = Array.isArray(state.recentSearches) ? state.recentSearches : [];
      if (list.length) {
        recentPop.innerHTML =
          '<div class="sr-head"><span>🕒 最近搜索</span><button type="button" class="sr-clear-btn" id="sr-clear-all">清空</button></div>' +
          '<div class="sr-chips">' +
          list.map((item) =>
            '<span class="sr-chip" role="button" tabindex="0" data-sr-q="' + escapeHtml(item) + '">' +
              '<span class="sr-chip-txt">' + escapeHtml(item) + '</span>' +
              '<button type="button" class="sr-del" data-sr-del="' + escapeHtml(item) + '" aria-label="删除 ' + escapeHtml(item) + '">×</button>' +
            '</span>'
          ).join("") +
          '</div>';
      } else {
        recentPop.innerHTML =
          '<div class="sr-head"><span>🕒 最近搜索</span></div>' +
          '<div class="sr-empty">暂无最近搜索，输入关键词回车或停顿后会自动记录。</div>';
      }
      positionRecentPop(anchorEl);
      recentPop.hidden = false;
    }
    function commitRecentSearch(raw) {
      const q = String(raw || "").trim();
      if (!q) return;
      state.recentSearches = pushRecentSearch(state.recentSearches, q, 8);
      safeSaveState();
      if (recentPop && !recentPop.hidden && recentAnchorEl) renderAndShowRecentPop(recentAnchorEl);
    }
    function scheduleCommitRecent(raw) {
      clearTimeout(recentCommitTimer);
      const q = String(raw || "").trim();
      if (!q) return;
      recentCommitTimer = setTimeout(() => commitRecentSearch(q), 900);
    }

    function setSearchQuery(val, opts) {
      if (searchInput && searchInput.value !== val) searchInput.value = val;
      if (tbSearchInput && tbSearchInput.value !== val) tbSearchInput.value = val;
      applyFilters(opts);
      if (String(val || "").trim()) scheduleCommitRecent(val);
      else clearTimeout(recentCommitTimer);
    }
    searchInput?.addEventListener("input", () => setSearchQuery(searchInput.value));
    tbSearchInput?.addEventListener("input", () => setSearchQuery(tbSearchInput.value));
    searchInput?.addEventListener("focus", () => renderAndShowRecentPop(searchInput));
    searchInput?.addEventListener("click", () => renderAndShowRecentPop(searchInput));
    searchInput?.addEventListener("blur", () => {
      if (searchInput.value.trim()) commitRecentSearch(searchInput.value);
      setTimeout(() => {
        if (document.activeElement !== searchInput && document.activeElement !== tbSearchInput) hideRecentPop();
      }, 120);
    });
    const handleSearchKeydown = (e, inp) => {
      if (e.key === "Enter") {
        if (inp.value.trim()) commitRecentSearch(inp.value);
        hideRecentPop();
      } else if (e.key === "Escape") {
        e.stopPropagation();
        if (inp.value.trim()) {
          setSearchQuery("");
        } else {
          hideRecentPop();
          inp.blur();
          tbSearchBox?.classList.remove("is-open");
        }
      }
    };
    searchInput?.addEventListener("keydown", (e) => handleSearchKeydown(e, searchInput));
    tbSearchInput?.addEventListener("keydown", (e) => handleSearchKeydown(e, tbSearchInput));
    document.getElementById("search-clear")?.addEventListener("click", () => {
      setSearchQuery("");
      hideRecentPop();
    });
    document.getElementById("search-expand-all-btn")?.addEventListener("click", () => {
      searchExpandAll = !searchExpandAll;
      document.querySelectorAll("#search-results-list .card").forEach((c) => {
        c.classList.toggle("search-full-reveal", searchExpandAll);
        updateSearchMoreBarLabel(c);
        syncCardPeekBtn(c);
      });
      syncSearchExpandAllBtn();
    });
    document.getElementById("search-status-clear")?.addEventListener("click", () => {
      setSearchQuery("");
      hideRecentPop();
    });
    document.getElementById("tb-search-clear")?.addEventListener("click", (e) => {
      e.stopPropagation();
      setSearchQuery("");
      tbSearchBox?.classList.remove("is-open");
      hideRecentPop();
      tbSearchInput?.blur();
    });
    tbSearchBox?.addEventListener("click", () => {
      tbSearchBox.classList.add("is-open");
      tbSearchInput?.focus();
      renderAndShowRecentPop(tbSearchBox);
    });
    document.getElementById("tb-search-trigger")?.addEventListener("click", (e) => {
      e.stopPropagation();
      tbSearchBox?.classList.add("is-open");
      tbSearchInput?.focus();
      renderAndShowRecentPop(tbSearchBox);
    });
    tbSearchInput?.addEventListener("focus", () => {
      tbSearchBox?.classList.add("is-open");
      renderAndShowRecentPop(tbSearchBox);
    });
    tbSearchInput?.addEventListener("blur", () => {
      if (tbSearchInput.value.trim()) commitRecentSearch(tbSearchInput.value);
      setTimeout(() => {
        if (!tbSearchInput.value.trim()) tbSearchBox?.classList.remove("is-open");
        if (document.activeElement !== tbSearchInput && document.activeElement !== searchInput) hideRecentPop();
      }, 120);
    });
    recentPop?.addEventListener("mousedown", (e) => e.preventDefault());
    recentPop?.addEventListener("click", (e) => {
      const delBtn = e.target.closest("[data-sr-del]");
      if (delBtn) {
        const target = delBtn.dataset.srDel;
        state.recentSearches = (state.recentSearches || []).filter((x) => x !== target);
        safeSaveState();
        if (recentAnchorEl) renderAndShowRecentPop(recentAnchorEl);
        return;
      }
      if (e.target.closest("#sr-clear-all")) {
        state.recentSearches = [];
        safeSaveState();
        if (recentAnchorEl) renderAndShowRecentPop(recentAnchorEl);
        return;
      }
      const chip = e.target.closest("[data-sr-q]");
      if (chip) {
        const qVal = chip.dataset.srQ || "";
        commitRecentSearch(qVal);
        setSearchQuery(qVal);
        hideRecentPop();
      }
    });
    document.addEventListener("mousedown", (e) => {
      if (!recentPop || recentPop.hidden) return;
      if (e.target.closest("#search-recent-pop, #tb-search-box, #search-input")) return;
      hideRecentPop();
    });
    window.addEventListener("resize", () => {
      if (recentPop && !recentPop.hidden && recentAnchorEl) positionRecentPop(recentAnchorEl);
    }, { passive: true });
    window.addEventListener("scroll", () => {
      if (recentPop && !recentPop.hidden && recentAnchorEl === searchInput) hideRecentPop();
    }, { passive: true });
    document.getElementById("empty-reset-btn")?.addEventListener("click", clearAllFilters);

    // Hub tabs & collapse
    hubTog?.addEventListener("click", () => {
      animateContainerToggle(hubEl, () => {
        const collapsed = hubEl.classList.toggle("collapsed");
        hubTog.textContent = collapsed ? "展开速查总舱 ▼" : "收起速查总舱 ▲";
      });
    });
    document.querySelectorAll(".hub-tab[data-pane]").forEach((tab) => {
      tab.addEventListener("click", () => {
        const mutate = () => {
          document.querySelectorAll(".hub-tab").forEach((x) => x.classList.remove("active"));
          tab.classList.add("active");
          document.querySelectorAll(".hub-pane").forEach((p) => p.classList.toggle("active", p.id === "pane-" + tab.dataset.pane));
          if (hubEl.classList.contains("collapsed")) {
            hubEl.classList.remove("collapsed");
            if (hubTog) hubTog.textContent = "收起速查总舱 ▲";
          }
        };
        if (hubEl && hubEl.classList.contains("collapsed")) animateContainerToggle(hubEl, mutate);
        else mutate();
      });
    });
    document.getElementById("toggle-all-mnem")?.addEventListener("click", () => {
      const cards = Array.from(document.querySelectorAll(".mnem-card"));
      const anyClosed = cards.some((c) => !c.classList.contains("open"));
      cards.forEach((c) => c.classList.toggle("open", anyClosed));
    });
    hubEl?.addEventListener("click", (e) => {
      const jl = e.target.closest(".jump-card-link[data-jump]");
      if (jl) { e.preventDefault(); jumpToCard(jl.dataset.jump); return; }

      // Positioning table controls
      if (e.target.closest("#pos-mask-btn")) {
        posMaskOn = !posMaskOn;
        renderHubPosTable();
        return;
      }
      if (e.target.closest("#pos-manage-btn")) {
        posManageMode = !posManageMode;
        renderHubPosTable();
        return;
      }
      if (posMaskOn) {
        const kw = e.target.closest("#pane-pos .kw, #pane-pos .u-cloze");
        if (kw) { kw.classList.toggle("revealed"); return; }
      }
      if (e.target.closest("#pos-add-btn")) {
        posEditingIdx = null;
        const form = document.getElementById("pos-edit-form");
        if (form) {
          form.hidden = false;
          document.getElementById("pos-in-ch").value = "";
          document.getElementById("pos-in-term").value = "";
          document.getElementById("pos-in-desc").value = "";
          document.getElementById("pos-in-ch").focus();
        }
        return;
      }
      if (e.target.closest("#pos-cancel-btn")) {
        posEditingIdx = null;
        const form = document.getElementById("pos-edit-form");
        if (form) form.hidden = true;
        return;
      }
      if (e.target.closest("#pos-wrap-cloze-btn")) {
        const inp = document.getElementById("pos-in-desc");
        if (inp) {
          const s = inp.selectionStart || 0, t = inp.selectionEnd || 0;
          const v = inp.value;
          if (t > s) inp.value = v.slice(0, s) + "{{" + v.slice(s, t) + "}}" + v.slice(t);
          else inp.value = v + "{{挖空词}}";
          inp.focus();
        }
        return;
      }
      const posEditBtn = e.target.closest("[data-pos-edit]");
      if (posEditBtn) {
        const idx = Number(posEditBtn.dataset.posEdit);
        const rows = getCurrentPosRows();
        const r = rows[idx];
        if (r) {
          posEditingIdx = idx;
          const form = document.getElementById("pos-edit-form");
          const tmp = document.createElement("div");
          tmp.innerHTML = r.descHtml || "";
          tmp.querySelectorAll(".kw, .u-cloze").forEach((sp) => {
            sp.replaceWith(document.createTextNode("{{" + sp.textContent + "}}"));
          });
          if (form) {
            form.hidden = false;
            document.getElementById("pos-in-ch").value = r.ch;
            document.getElementById("pos-in-term").value = r.term;
            document.getElementById("pos-in-desc").value = tmp.textContent;
            document.getElementById("pos-in-desc").focus();
          }
        }
        return;
      }
      const posDelBtn = e.target.closest("[data-pos-del]");
      if (posDelBtn) {
        const idx = Number(posDelBtn.dataset.posDel);
        const rows = getCurrentPosRows();
        rows.splice(idx, 1);
        state.hubPosRows = rows;
        safeSaveState();
        renderHubPosTable();
        showToast("已删除该定位词条目");
        return;
      }
      const posResetBtn = e.target.closest("#pos-reset-btn");
      if (posResetBtn) {
        if (posResetBtn.dataset.confirm !== "1") {
          posResetBtn.dataset.confirm = "1";
          posResetBtn.textContent = "确认恢复?";
          setTimeout(() => { posResetBtn.dataset.confirm = ""; posResetBtn.textContent = "↺ 恢复默认表"; }, 3000);
          return;
        }
        posResetBtn.dataset.confirm = "";
        posResetBtn.textContent = "↺ 恢复默认表";
        state.hubPosRows = null;
        safeSaveState();
        renderHubPosTable();
        showToast("定位词防混表已恢复默认");
        return;
      }

      // Timeline controls
      const eraBtn = e.target.closest("#tl-era-pills .tl-era-pill");
      if (eraBtn) {
        tlEraFilter = eraBtn.dataset.era;
        renderHubTimeline();
        return;
      }
      if (e.target.closest("#tl-layout-btn")) {
        const order = ["auto", "horizontal", "vertical"];
        const next = order[(order.indexOf(state.timelineLayout || "auto") + 1) % order.length];
        state.timelineLayout = next;
        safeSaveState();
        renderHubTimeline();
        return;
      }
      if (e.target.closest("#tl-mask-btn")) {
        tlMaskOn = !tlMaskOn;
        renderHubTimeline();
        return;
      }
      if (tlMaskOn && e.target.closest("#tl-spotlight .tl-spot-desc")) {
        e.target.closest("#tl-spotlight .tl-spot-desc").classList.toggle("revealed");
        return;
      }
      if (e.target.closest("#tl-scroll-prev")) {
        document.getElementById("tl-axis-viewport")?.scrollBy({ left: -320, behavior: "smooth" });
        return;
      }
      if (e.target.closest("#tl-scroll-next")) {
        document.getElementById("tl-axis-viewport")?.scrollBy({ left: 320, behavior: "smooth" });
        return;
      }
      const tlPick = e.target.closest("[data-tl-pick]");
      if (tlPick) {
        tlActiveId = tlPick.dataset.tlPick;
        renderHubTimeline();
        return;
      }
      if (e.target.closest("#tl-prev-node") || e.target.closest("#tl-next-node")) {
        const allItems = getCurrentTimelineItems();
        const filtered = tlEraFilter === "all" ? allItems : allItems.filter((it) => it.era === tlEraFilter);
        const cur = filtered.findIndex((it) => it.id === tlActiveId);
        const delta = e.target.closest("#tl-prev-node") ? -1 : 1;
        const nxt = filtered[cur + delta];
        if (nxt) {
          tlActiveId = nxt.id;
          renderHubTimeline();
          const nodeEl = document.querySelector('.tl-node[data-tl-pick="' + nxt.id + '"]');
          nodeEl?.scrollIntoView({ behavior: "smooth", inline: "center", block: "nearest" });
        }
        return;
      }
      if (e.target.closest("#tl-add-btn")) {
        tlEditingId = null;
        const form = document.getElementById("tl-edit-form");
        if (form) {
          form.hidden = false;
          document.getElementById("tl-in-year").value = "";
          document.getElementById("tl-in-era").value = "newera";
          document.getElementById("tl-in-desc").value = "";
          document.getElementById("tl-in-year").focus();
        }
        return;
      }
      if (e.target.closest("#tl-cancel-btn")) {
        tlEditingId = null;
        const form = document.getElementById("tl-edit-form");
        if (form) form.hidden = true;
        return;
      }
      if (e.target.closest("#tl-wrap-cloze-btn")) {
        const inp = document.getElementById("tl-in-desc");
        if (inp) {
          const s = inp.selectionStart || 0, t = inp.selectionEnd || 0;
          const v = inp.value;
          if (t > s) inp.value = v.slice(0, s) + "{{" + v.slice(s, t) + "}}" + v.slice(t);
          else inp.value = v + "{{关键事件}}";
          inp.focus();
        }
        return;
      }
      const tlEditBtn = e.target.closest("[data-tl-edit]");
      if (tlEditBtn) {
        const id = tlEditBtn.dataset.tlEdit;
        const it = getCurrentTimelineItems().find((x) => x.id === id);
        if (it) {
          tlEditingId = id;
          const tmp = document.createElement("div");
          tmp.innerHTML = it.descHtml || "";
          tmp.querySelectorAll(".kw, .u-cloze").forEach((sp) => {
            sp.replaceWith(document.createTextNode("{{" + sp.textContent + "}}"));
          });
          const form = document.getElementById("tl-edit-form");
          if (form) {
            form.hidden = false;
            document.getElementById("tl-in-year").value = it.year;
            document.getElementById("tl-in-era").value = it.era;
            document.getElementById("tl-in-desc").value = tmp.textContent;
            document.getElementById("tl-in-desc").focus();
          }
        }
        return;
      }
      const tlDelBtn = e.target.closest("[data-tl-del]");
      if (tlDelBtn) {
        const id = tlDelBtn.dataset.tlDel;
        state.timelineItems = getCurrentTimelineItems().filter((x) => x.id !== id);
        if (tlActiveId === id) tlActiveId = "";
        safeSaveState();
        renderHubTimeline();
        showToast("已删除该时间节点");
        return;
      }
      const tlResetBtn = e.target.closest("#tl-reset-btn");
      if (tlResetBtn) {
        if (tlResetBtn.dataset.confirm !== "1") {
          tlResetBtn.dataset.confirm = "1";
          tlResetBtn.textContent = "确认恢复?";
          setTimeout(() => { tlResetBtn.dataset.confirm = ""; tlResetBtn.textContent = "↺ 恢复默认"; }, 3000);
          return;
        }
        tlResetBtn.dataset.confirm = "";
        tlResetBtn.textContent = "↺ 恢复默认";
        state.timelineItems = null;
        tlActiveId = "";
        safeSaveState();
        renderHubTimeline();
        showToast("时间轴已恢复默认");
        return;
      }
    });

    hubEl?.addEventListener("submit", (e) => {
      if (e.target.id === "pos-edit-form") {
        e.preventDefault();
        const ch = document.getElementById("pos-in-ch").value.trim();
        const term = document.getElementById("pos-in-term").value.trim();
        const descRaw = document.getElementById("pos-in-desc").value.trim();
        if (!ch || !term || !descRaw) return;
        const rows = getCurrentPosRows();
        const rowObj = { ch, term, descHtml: formatInlineShorthand(descRaw) };
        if (posEditingIdx !== null && rows[posEditingIdx]) rows[posEditingIdx] = rowObj;
        else rows.push(rowObj);
        state.hubPosRows = rows;
        posEditingIdx = null;
        e.target.hidden = true;
        safeSaveState();
        renderHubPosTable();
        showToast("已保存定位词条目");
      } else if (e.target.id === "tl-edit-form") {
        e.preventDefault();
        const year = document.getElementById("tl-in-year").value.trim();
        const era = document.getElementById("tl-in-era").value || classifyTimelineEra(year);
        const descRaw = document.getElementById("tl-in-desc").value.trim();
        if (!year || !descRaw) return;
        const items = getCurrentTimelineItems();
        if (tlEditingId) {
          const it = items.find((x) => x.id === tlEditingId);
          if (it) { it.year = year; it.era = era; it.descHtml = formatInlineShorthand(descRaw); }
          tlActiveId = tlEditingId;
        } else {
          const newId = "tl-u-" + Date.now();
          items.push({ id: newId, year, era, descHtml: formatInlineShorthand(descRaw) });
          tlActiveId = newId;
        }
        state.timelineItems = items;
        tlEditingId = null;
        e.target.hidden = true;
        safeSaveState();
        renderHubTimeline();
        showToast("已保存时间节点");
      }
    });

    // Hub selection popover + Timeline wheel/drag pan
    hubEl?.addEventListener("mouseup", () => {
      setTimeout(() => {
        const sel = window.getSelection();
        if (!sel || sel.isCollapsed || sel.rangeCount === 0) return;
        const range = sel.getRangeAt(0);
        const box = getHighlightContainer(range.startContainer);
        if (!box) return;
        activeMarkTarget = null;
        positionSelPopover(range);
      }, 16);
    });
    hubEl?.addEventListener("wheel", (e) => {
      const vp = e.target.closest("#tl-axis-viewport");
      if (!vp || isTimelineVertical()) return;
      if (Math.abs(e.deltaY) > Math.abs(e.deltaX)) {
        e.preventDefault();
        vp.scrollLeft += e.deltaY;
      }
    }, { passive: false });
    let tlDragging = false, tlStartX = 0, tlStartScroll = 0;
    hubEl?.addEventListener("mousedown", (e) => {
      const vp = e.target.closest("#tl-axis-viewport");
      if (!vp || isTimelineVertical() || e.target.closest("button")) return;
      tlDragging = true;
      tlStartX = e.clientX;
      tlStartScroll = vp.scrollLeft;
      vp.classList.add("dragging");
    });
    document.addEventListener("mousemove", (e) => {
      if (!tlDragging) return;
      const vp = document.getElementById("tl-axis-viewport");
      if (vp) vp.scrollLeft = tlStartScroll - (e.clientX - tlStartX);
    });
    document.addEventListener("mouseup", () => {
      if (!tlDragging) return;
      tlDragging = false;
      document.getElementById("tl-axis-viewport")?.classList.remove("dragging");
    });
    window.addEventListener("resize", () => {
      if (state.timelineLayout === "auto") renderHubTimeline();
    });

    // Chapters + Search Results unified delegated clicks (v2.10.0)
    const root = document.getElementById("study-cards-stage");
    root?.addEventListener("change", (e) => {
      const chk = e.target.closest(".prog-chk");
      if (!chk) return;
      const id = chk.dataset.key;
      if (chk.checked) state.done[id] = true;
      else delete state.done[id];
      chk.closest(".card")?.classList.toggle("is-done", chk.checked);
      safeSaveState();
      updateProgress();
    });

    root?.addEventListener("click", (e) => {
      // Chapter quiz button -> inline quiz view
      const qBtn = e.target.closest(".ch-quiz-btn[data-open-quiz]");
      if (qBtn) {
        switchView("quiz");
        startQuiz(qBtn.dataset.openQuiz);
        return;
      }

      // Mindmap controls (independent per chapter)
      const mmTog = e.target.closest(".mm-toggle-btn");
      if (mmTog) {
        const box = mmTog.closest(".mindmap-box");
        animateContainerToggle(box, () => {
          const col = box.classList.toggle("collapsed");
          mmTog.textContent = col ? "展开导图 ▼" : "收起导图 ▲";
        });
        syncGlobalMindmapBtn();
        if (currentReadingMode === "full") {
          captureFullPrefsFromDOM();
          safeSaveState();
        }
        return;
      }
      const mmExpAll = e.target.closest(".mm-expand-all-btn");
      if (mmExpAll) {
        const box = mmExpAll.closest(".mindmap-box");
        if (box.classList.contains("collapsed")) {
          box.classList.remove("collapsed");
          const tb = box.querySelector(".mm-toggle-btn");
          if (tb) tb.textContent = "收起导图 ▲";
          syncGlobalMindmapBtn();
        }
        const items = Array.from(box.querySelectorAll(".mm-item"));
        const anyClosed = items.some((i) => !i.classList.contains("expanded"));
        items.forEach((i) => i.classList.toggle("expanded", anyClosed));
        mmExpAll.textContent = anyClosed ? "收起全部要点" : "展开全部要点";
        return;
      }
      const mmNode = e.target.closest(".mm-node");
      if (mmNode) {
        const item = mmNode.closest(".mm-item");
        item?.classList.toggle("expanded");
        const box = mmNode.closest(".mindmap-box");
        const expAllBtn = box?.querySelector(".mm-expand-all-btn");
        if (expAllBtn && box) {
          const items = Array.from(box.querySelectorAll(".mm-item"));
          expAllBtn.textContent = items.length > 0 && items.every((i) => i.classList.contains("expanded")) ? "收起全部要点" : "展开全部要点";
        }
        return;
      }
      const mmJump = e.target.closest(".mm-go-btn[data-jump], .mm-chip[data-jump]");
      if (mmJump) { jumpToCard(mmJump.dataset.jump); return; }

      // Blind mode commands & unit click reveal
      const blindCmd = e.target.closest("[data-blind-cmd]");
      if (blindCmd) {
        const card = blindCmd.closest(".card");
        if (!card) return;
        if (blindCmd.dataset.blindCmd === "exit") {
          applyInPlaceBlind(card, false);
        } else if (blindCmd.dataset.blindCmd === "toggle-all") {
          const units = Array.from(card.querySelectorAll(".blind-unit"));
          const allShown = units.every((u) => u.classList.contains("blind-revealed"));
          units.forEach((u) => u.classList.toggle("blind-revealed", !allShown));
          updateBlindBarStatus(card);
        }
        return;
      }
      const blindUnit = e.target.closest(".card.is-blind .blind-unit");
      if (blindUnit && !e.target.closest("button, a, input")) {
        const sel = window.getSelection();
        if (sel && !sel.isCollapsed) return;
        blindUnit.classList.toggle("blind-revealed");
        updateBlindBarStatus(blindUnit.closest(".card"));
        return;
      }

      // Cloze reveal click (click-only; hover never reveals)
      if (document.body.classList.contains("mode-mask")) {
        const maskSel = ".u-cloze"
          + (document.body.classList.contains("mask-user-hl") ? ", mark.u-hl, span.u-wave" : "")
          + (document.body.classList.contains("builtin-cloze-off") ? "" : ", .kw");
        const masked = e.target.closest(maskSel);
        if (masked) { masked.classList.toggle("revealed"); return; }
      }

      // Per-card search expand / focus toggle (does NOT exit search)
      const searchMoreBtn = e.target.closest('[data-search-toggle="expand"]');
      if (searchMoreBtn) {
        e.stopPropagation();
        const cardEl = searchMoreBtn.closest(".card");
        if (cardEl) {
          animateContainerToggle(cardEl, () => {
            cardEl.classList.toggle("search-full-reveal");
            updateSearchMoreBarLabel(cardEl);
            syncCardPeekBtn(cardEl);
          });
        }
        return;
      }

      // Card action buttons FIRST so buttons inside search results always work (v2.10.0)
      const card = e.target.closest(".card");
      const actEl = card ? e.target.closest("[data-action]") : null;
      if (card && actEl) {
        const id = card.dataset.id;
        const act = actEl.dataset.action;
        const inSearchCard = card.classList.contains("is-search-card");

        if (act === "blind") {
          const willBlind = !card.classList.contains("is-blind");
          if (inSearchCard && willBlind) {
            card.classList.add("search-full-reveal");
            updateSearchMoreBarLabel(card);
          }
          applyInPlaceBlind(card, willBlind);
        } else if (act === "peek") {
          const isGlobalFull = document.body.classList.contains("mode-full");
          animateContainerToggle(card, () => {
            if (inSearchCard) {
              const curVis = isCardDetailVisible(card);
              if (curVis) {
                card.classList.remove("search-reveal-detail", "force-open");
                card.classList.add("force-close");
                card.classList.remove("search-full-reveal");
              } else {
                card.classList.remove("force-close");
                card.classList.add("search-reveal-detail", "search-full-reveal", "force-open");
              }
              updateSearchMoreBarLabel(card);
            } else if (isGlobalFull) {
              card.classList.remove("force-open");
              card.classList.toggle("force-close");
            } else {
              card.classList.remove("force-close");
              card.classList.toggle("force-open");
            }
            syncCardPeekBtn(card);
          });
          if (card.classList.contains("is-blind")) applyInPlaceBlind(card, true);
        } else if (act === "viz") {
          animateContainerToggle(card, () => {
            const on = card.classList.toggle("show-viz");
            if (inSearchCard) card.classList.toggle("search-reveal-viz", on);
            actEl.classList.toggle("active", on);
          });
        } else if (act === "summary") {
          animateContainerToggle(card, () => {
            const on = card.classList.toggle("show-summary");
            if (inSearchCard) card.classList.toggle("search-reveal-summary", on);
            actEl.classList.toggle("active", on);
          });
        } else if (act === "star") {
          if (state.starred[id]) delete state.starred[id];
          else state.starred[id] = true;
          actEl.textContent = state.starred[id] ? "★" : "☆";
          actEl.classList.toggle("starred", !!state.starred[id]);
          safeSaveState();
          updateProgress();
          if (filterMine || filterStarred) applyFilters();
        } else if (act === "edit") {
          openStructuredEditModal(card);
        } else if (act === "memo") {
          const box = card.querySelector(".user-memo-box");
          if (box) {
            const willShow = inSearchCard
              ? !(card.classList.contains("search-reveal-memo") || !box.hidden)
              : box.hidden;
            actEl.classList.toggle("active", willShow);
            if (inSearchCard) card.classList.toggle("search-reveal-memo", willShow);
            animateHiddenToggle(box, willShow);
            if (willShow) setTimeout(() => box.querySelector(".user-memo-editor")?.focus(), 40);
          }
        } else if (act === "clear-memo") {
          const ed = card.querySelector(".user-memo-editor");
          const box = card.querySelector(".user-memo-box");
          if (ed) ed.textContent = "";
          delete state.memos[id];
          safeSaveState();
          if (box) box.hidden = true;
          card.classList.remove("search-reveal-memo");
          card.querySelector(".memo-btn")?.classList.remove("active");
          if (filterMine) applyFilters();
        } else if (act === "delete") {
          if (card.dataset.custom === "1") {
            const removed = (state.customCards || []).find((x) => x.id === id);
            state.customCards = (state.customCards || []).filter((x) => x.id !== id);
            card.remove();
            safeSaveState();
            renderSidebarCardTrees();
            updateProgress();
            applyFilters();
            showToast("已删除自定义卡片", () => {
              if (removed) { state.customCards.push(removed); safeSaveState(); applyStateToDOM(); }
            });
          } else {
            if (!state.hidden.includes(id)) state.hidden.push(id);
            card.dataset.userHidden = "1";
            safeSaveState();
            renderSidebarCardTrees();
            updateProgress();
            applyFilters();
            updateHiddenInfo();
            showToast("已隐藏该卡片（可在备份弹窗恢复）", () => {
              state.hidden = state.hidden.filter((x) => x !== id);
              delete card.dataset.userHidden;
              safeSaveState();
              renderSidebarCardTrees();
              updateProgress();
              applyFilters();
              updateHiddenInfo();
            });
          }
        }
        return;
      }

      // Card existing mark popover
      const mark = e.target.closest("mark.u-hl, span.u-wave");
      if (mark) {
        const sel = window.getSelection();
        if (!sel || sel.isCollapsed) {
          e.stopPropagation();
          activeMarkTarget = mark;
          positionSelPopover(mark.getBoundingClientRect());
          return;
        }
      }

      // Click ANYWHERE on a search-result card (excluding controls/editable/selection) -> smooth locate & exit search (v2.10.0)
      const searchCard = e.target.closest("#search-results-list .card");
      if (searchCard && !e.target.closest("button, input, label, a, [data-action], [data-search-toggle], [data-blind-cmd], .user-memo-editor, [contenteditable], mark.u-hl, span.u-wave")) {
        const sel = window.getSelection();
        if (!sel || sel.isCollapsed) {
          const beforeTop = searchCard.getBoundingClientRect().top;
          const tbH = (document.getElementById("topbar")?.offsetHeight || 96) + 18;
          const targetTop = Math.max(tbH, Math.min(beforeTop, Math.round(window.innerHeight * 0.36)));
          const hitSections = (searchCard.dataset.searchHitSections || "").split(",").filter(Boolean);
          const preserveId = searchCard.dataset.id;

          setSearchQuery("", { restoreScroll: false, preserveCardId: preserveId });
          hideRecentPop();
          tbSearchBox?.classList.remove("is-open");
          tbSearchInput?.blur();
          searchInput?.blur();

          searchCard.classList.remove("is-collapsed");
          if (hitSections.includes("detail") && !document.body.classList.contains("mode-full")) {
            searchCard.classList.remove("force-close");
            searchCard.classList.add("force-open");
            syncCardPeekBtn(searchCard);
          }
          if (hitSections.includes("viz")) {
            searchCard.classList.add("show-viz");
            searchCard.querySelector(".viz-btn")?.classList.add("active");
          }
          if (hitSections.includes("summary") && !document.body.classList.contains("show-summaries")) {
            searchCard.classList.add("show-summary");
            searchCard.querySelector(".sum-btn")?.classList.add("active");
          }
          if (hitSections.includes("memo")) {
            const memoBox = searchCard.querySelector(".user-memo-box");
            if (memoBox) memoBox.hidden = false;
            searchCard.querySelector(".memo-btn")?.classList.add("active");
          }

          lockViewportAnchor(searchCard, targetTop);

          const chEl = searchCard.closest(".chapter");
          if (isEnhancedMotion() && typeof searchCard.animate === "function") {
            if (chEl && typeof chEl.animate === "function") {
              chEl.animate([{ opacity: 0.55 }, { opacity: 1 }], {
                duration: 280,
                easing: "cubic-bezier(0.22, 1, 0.36, 1)"
              });
            }
            searchCard.animate([{ transform: "scale(1.012)" }, { transform: "scale(1)" }], {
              duration: 320,
              easing: "cubic-bezier(0.22, 1, 0.36, 1)"
            });
          }
          searchCard.classList.add("flash-focus");
          setTimeout(() => searchCard.classList.remove("flash-focus"), 1500);
          showToast("已定位到当前卡片并退出搜索");
          return;
        }
      }

      // Card title collapse (normal study view only)
      const titleEl = e.target.closest(".card-title");
      if (titleEl && !titleEl.closest("#search-results-list")) {
        const cardEl = titleEl.closest(".card");
        animateContainerToggle(cardEl, () => cardEl?.classList.toggle("is-collapsed"));
        return;
      }
    });

    // Auto-save personal memo
    root?.addEventListener("input", (e) => {
      const ed = e.target.closest(".user-memo-editor");
      if (!ed) return;
      const card = ed.closest(".card");
      if (!card) return;
      const txt = ed.textContent.trim();
      if (txt) state.memos[card.dataset.id] = txt;
      else delete state.memos[card.dataset.id];
      safeSaveState();
    });

    // Selection popover trigger
    root?.addEventListener("mouseup", () => {
      setTimeout(() => {
        const sel = window.getSelection();
        if (!sel || sel.isCollapsed || sel.rangeCount === 0) { hideSelPopover(); return; }
        const range = sel.getRangeAt(0);
        const box = getHighlightContainer(range.startContainer);
        if (!box || box.closest(".blind-unit:not(.blind-revealed)")) { hideSelPopover(); return; }
        activeMarkTarget = null;
        positionSelPopover(range);
      }, 16);
    });
    document.addEventListener("touchend", (e) => {
      if (e.target.closest("#sel-popover") || e.target.closest(".modal")) return;
      setTimeout(() => {
        const sel = window.getSelection();
        if (!sel || sel.isCollapsed || sel.rangeCount === 0) return;
        const range = sel.getRangeAt(0);
        if (!getHighlightContainer(range.startContainer)) return;
        activeMarkTarget = null;
        positionSelPopover(range);
      }, 45);
    });
    document.addEventListener("mousedown", (e) => {
      if (!e.target.closest("#sel-popover")) {
        hideSelPopover();
        if (!e.target.closest("mark.u-hl, span.u-wave")) activeMarkTarget = null;
      }
    });
    document.getElementById("sel-popover")?.addEventListener("mousedown", (e) => e.preventDefault());
    document.getElementById("sel-popover")?.addEventListener("click", (e) => {
      const btn = e.target.closest("[data-pop]");
      if (!btn) return;
      applyHighlightAction(btn.dataset.pop);
      hideSelPopover();
    });

    // ===== Structured WYSIWYG Edit Modal + Multi-Line Safe Font/Color Bar =====
    let editingCardRef = null;
    let savedEditRange = null;
    const ecPointsList = document.getElementById("ec-points-list");
    const ecFmtBar = document.getElementById("ec-fmt-bar");
    const ecLeadEl = document.getElementById("ec-lead");
    const ecSummaryEl = document.getElementById("ec-summary");
    const ecDetailEl = document.getElementById("ec-detail");
    const editModal = document.getElementById("edit-card-modal");

    function captureEditSelection() {
      if (!editModal || !editModal.classList.contains("open")) return;
      const sel = window.getSelection();
      if (!sel || sel.rangeCount === 0) return;
      const r = sel.getRangeAt(0);
      const anc = r.commonAncestorContainer.nodeType === 3 ? r.commonAncestorContainer.parentElement : r.commonAncestorContainer;
      const ed = anc ? anc.closest("#edit-card-modal .ec-rich-input") : null;
      if (ed && !r.collapsed) savedEditRange = r.cloneRange();
    }
    document.addEventListener("selectionchange", captureEditSelection);
    editModal?.addEventListener("mouseup", captureEditSelection);
    editModal?.addEventListener("keyup", captureEditSelection);

    function applyEcFormat(action) {
      let range = null;
      const sel = window.getSelection();
      if (sel && sel.rangeCount > 0) {
        const cur = sel.getRangeAt(0);
        const anc = cur.commonAncestorContainer.nodeType === 3 ? cur.commonAncestorContainer.parentElement : cur.commonAncestorContainer;
        if (anc && anc.closest("#edit-card-modal .ec-rich-input")) {
          range = cur;
        }
      }
      if ((!range || range.collapsed) && savedEditRange) {
        range = savedEditRange.cloneRange();
      }
      if (!range || range.collapsed) {
        showToast("请先在下方输入框中选中文字（支持跨多行），再点格式/字体/颜色");
        return;
      }
      const anc = range.commonAncestorContainer.nodeType === 3 ? range.commonAncestorContainer.parentElement : range.commonAncestorContainer;
      const editor = anc ? anc.closest("#edit-card-modal .ec-rich-input") : null;
      if (!editor) {
        showToast("请先在要点、助记或原文框中选中文字");
        return;
      }
      const count = formatRangeByTextNodes(range, editor, action);
      if (!count) {
        showToast("选中区域不包含可修改的文字");
        return;
      }
      ensureTrailingPlainCaret(editor);
      captureEditSelection();
    }

    if (ecFmtBar) {
      ecFmtBar.addEventListener("mousedown", (e) => {
        // Keep selection intact when clicking toolbar buttons; capture before native select/color picker opens
        if (e.target.closest("select, input[type='color']")) {
          captureEditSelection();
          return;
        }
        if (e.target.closest("button")) e.preventDefault();
      });
      ecFmtBar.addEventListener("click", (e) => {
        const fmtBtn = e.target.closest("[data-ec-fmt]");
        if (fmtBtn) {
          applyEcFormat(fmtBtn.dataset.ecFmt);
          return;
        }
        const colorBtn = e.target.closest("[data-ec-color]");
        if (colorBtn) {
          applyEcFormat("color:" + colorBtn.dataset.ecColor);
          return;
        }
      });
      document.getElementById("ec-font-select")?.addEventListener("change", (e) => {
        const fk = e.target.value;
        if (!fk) return;
        applyEcFormat("font:" + fk);
        e.target.value = "";
      });
      document.getElementById("ec-color-picker")?.addEventListener("change", (e) => {
        const hex = e.target.value;
        if (hex) applyEcFormat("color:" + hex);
      });
    }

    document.getElementById("edit-card-form")?.addEventListener("paste", (e) => {
      const rich = e.target.closest(".ec-rich-input");
      if (!rich) return;
      e.preventDefault();
      const text = (e.clipboardData || window.clipboardData).getData("text/plain");
      if (document.queryCommandSupported && document.queryCommandSupported("insertText")) {
        document.execCommand("insertText", false, text);
      } else {
        const sel = window.getSelection();
        if (sel && sel.rangeCount > 0) {
          const r = sel.getRangeAt(0);
          r.deleteContents();
          r.insertNode(document.createTextNode(text));
        }
      }
    });

    function renumberEcPoints() {
      ecPointsList?.querySelectorAll(".ec-pt-row").forEach((r, idx) => {
        const num = r.querySelector(".ec-pt-num");
        if (num) num.textContent = CIRCLED_NUMS[idx] || ("(" + (idx + 1) + ")");
      });
    }
    function renderEcPointRow(htmlVal, shouldFocus) {
      const row = document.createElement("div");
      row.className = "ec-pt-row";
      row.innerHTML =
        '<span class="ec-pt-num">①</span>' +
        '<div class="ec-pt-input ec-rich-input" contenteditable="true" data-placeholder="直接输入本条要点文字..."></div>' +
        '<button class="ec-pt-btn" type="button" data-ec-move="up" title="上移">↑</button>' +
        '<button class="ec-pt-btn" type="button" data-ec-move="down" title="下移">↓</button>' +
        '<button class="ec-pt-btn del" type="button" data-ec-move="del" title="删除">×</button>';
      const ed = row.querySelector(".ec-pt-input");
      ed.innerHTML = htmlVal || "";
      ensureTrailingPlainCaret(ed);
      ecPointsList.appendChild(row);
      renumberEcPoints();
      if (shouldFocus) ed.focus();
    }
    function openStructuredEditModal(card) {
      if (!card) return;
      hideSelPopover();
      editingCardRef = card;
      savedEditRange = null;
      // Strip transient blind classes when loading into editor
      const cleanSrc = (el) => {
        if (!el) return "";
        const c = el.cloneNode(true);
        stripSearchHighlights(c);
        c.querySelectorAll(".blind-unit, .blind-revealed").forEach((x) => {
          x.classList.remove("blind-unit", "blind-revealed");
        });
        return c.innerHTML.trim();
      };
      const titleEl = card.querySelector('[data-field="title"]');
      const briefEl = card.querySelector('[data-field="brief"]');
      const leadEl = briefEl ? briefEl.querySelector(".pt-lead") : null;
      const detailContent = card.querySelector(".detail-content");
      const sumTextEl = card.querySelector(".summary-text");
      document.getElementById("ec-title").value = titleEl ? titleEl.textContent.trim() : "";
      if (ecLeadEl) { ecLeadEl.innerHTML = cleanSrc(leadEl); ensureTrailingPlainCaret(ecLeadEl); }
      if (ecSummaryEl) { ecSummaryEl.innerHTML = cleanSrc(sumTextEl); ensureTrailingPlainCaret(ecSummaryEl); }
      if (ecDetailEl) { ecDetailEl.innerHTML = cleanSrc(detailContent); ensureTrailingPlainCaret(ecDetailEl); }
      ecPointsList.innerHTML = "";
      const rows = briefEl ? briefEl.querySelectorAll(".pt-row, .diff-pt") : [];
      if (rows.length > 0) {
        rows.forEach((r) => {
          const t = r.querySelector(".pt-txt, .diff-txt");
          renderEcPointRow(cleanSrc(t || r), false);
        });
      } else if (briefEl) {
        const clone = briefEl.cloneNode(true);
        clone.querySelector(".pt-lead")?.remove();
        clone.querySelectorAll(".blind-unit, .blind-revealed").forEach((x) => x.classList.remove("blind-unit", "blind-revealed"));
        renderEcPointRow(clone.innerHTML.trim(), false);
      } else {
        renderEcPointRow("", false);
      }
      const restoreBtn = document.getElementById("ec-restore-btn");
      if (restoreBtn) restoreBtn.style.display = ORIGINAL_CARD_MAP[card.dataset.id] ? "" : "none";
      openModal("edit-card-modal");
    }

    document.getElementById("ec-add-pt-btn")?.addEventListener("click", () => renderEcPointRow("", true));
    ecPointsList?.addEventListener("click", (e) => {
      const btn = e.target.closest("[data-ec-move]");
      if (!btn) return;
      const row = btn.closest(".ec-pt-row");
      const act = btn.dataset.ecMove;
      if (act === "up" && row.previousElementSibling) ecPointsList.insertBefore(row, row.previousElementSibling);
      else if (act === "down" && row.nextElementSibling) ecPointsList.insertBefore(row.nextElementSibling, row);
      else if (act === "del") {
        if (ecPointsList.querySelectorAll(".ec-pt-row").length > 1) row.remove();
        else row.querySelector(".ec-pt-input").innerHTML = "";
      }
      renumberEcPoints();
    });
    document.getElementById("edit-card-form")?.addEventListener("submit", (e) => {
      e.preventDefault();
      if (!editingCardRef) return;
      pushUndoSnapshot(editingCardRef);
      const t = editingCardRef.querySelector('[data-field="title"]');
      const b = editingCardRef.querySelector('[data-field="brief"]');
      const d = editingCardRef.querySelector(".detail-content");
      const leadVal = cleanRichHtml(ecLeadEl);
      if (t) t.textContent = document.getElementById("ec-title").value.trim();
      const vals = Array.from(ecPointsList.querySelectorAll(".ec-pt-input")).map(cleanRichHtml).filter(Boolean);
      const isHw = editingCardRef.dataset.source === "handwritten";
      if (b) {
        const leadHtml = leadVal ? '<div class="pt-lead">' + leadVal + '</div>' : "";
        if (vals.length > 1) {
          const clsList = isHw ? "diff-list" : "pt-list";
          const clsRow = isHw ? "diff-pt" : "pt-row";
          const clsNum = isHw ? "diff-num" : "pt-num";
          const clsTxt = isHw ? "diff-txt" : "pt-txt";
          b.innerHTML = leadHtml + '<div class="' + clsList + '">' + vals.map((v, i) =>
            '<div class="' + clsRow + '"><span class="' + clsNum + '">' + (CIRCLED_NUMS[i] || ("(" + (i + 1) + ")")) + '</span><span class="' + clsTxt + '">' + v + '</span></div>'
          ).join("") + '</div>';
        } else {
          b.innerHTML = leadHtml + (vals[0] || "");
        }
      }
      if (d) d.innerHTML = cleanRichHtml(ecDetailEl);
      setCardSummaryHtml(editingCardRef, cleanRichHtml(ecSummaryEl));
      saveCardEdits(editingCardRef);
      renderSidebarCardTrees();
      if (editingCardRef.classList.contains("is-blind")) applyInPlaceBlind(editingCardRef, true);
      closeModal("edit-card-modal");
      editingCardRef = null;
      savedEditRange = null;
      showToast("卡片修改已保存（Ctrl+Z 可撤回）");
    });
    document.getElementById("ec-restore-btn")?.addEventListener("click", () => {
      if (!editingCardRef) return;
      const orig = ORIGINAL_CARD_MAP[editingCardRef.dataset.id];
      if (!orig) return;
      pushUndoSnapshot(editingCardRef);
      editingCardRef.querySelector('[data-field="title"]').textContent = orig.title;
      editingCardRef.querySelector('[data-field="brief"]').innerHTML = orig.brief;
      const d = editingCardRef.querySelector(".detail-content");
      if (d) d.innerHTML = orig.detail;
      setCardSummaryHtml(editingCardRef, orig.summary);
      delete state.edits[editingCardRef.dataset.id];
      safeSaveState();
      renderSidebarCardTrees();
      if (editingCardRef.classList.contains("is-blind")) applyInPlaceBlind(editingCardRef, true);
      closeModal("edit-card-modal");
      editingCardRef = null;
      showToast("已恢复该卡片原版内容（Ctrl+Z 可撤回）");
    });

    // Quiz bindings (practice + directory/wrong-book)
    document.querySelectorAll(".quiz-subtab[data-qview]").forEach((btn) => {
      btn.addEventListener("click", () => switchQuizSubView(btn.dataset.qview));
    });
    document.getElementById("qdir-mode-pills")?.addEventListener("click", (e) => {
      const btn = e.target.closest("[data-qdir-mode]");
      if (!btn) return;
      qdirMode = btn.dataset.qdirMode;
      document.querySelectorAll("#qdir-mode-pills [data-qdir-mode]").forEach((b) => b.classList.toggle("active", b === btn));
      renderQuizDirectory();
    });
    document.getElementById("qdir-scope-select")?.addEventListener("change", (e) => { qdirScope = e.target.value; renderQuizDirectory(); });
    document.getElementById("qdir-type-select")?.addEventListener("change", (e) => { qdirType = e.target.value; renderQuizDirectory(); });
    document.getElementById("qdir-search")?.addEventListener("input", (e) => { qdirQuery = e.target.value; renderQuizDirectory(); });
    document.getElementById("qdir-start-fav-btn")?.addEventListener("click", () => {
      switchQuizSubView("practice");
      startQuiz("fav");
    });
    document.getElementById("qdir-clear-fav-btn")?.addEventListener("click", (e) => {
      const btn = e.currentTarget;
      if (!(state.favQs || []).length) { showToast("收藏夹已经是空的"); return; }
      if (btn.dataset.confirm !== "1") {
        btn.dataset.confirm = "1";
        btn.textContent = "确认清空?";
        setTimeout(() => { btn.dataset.confirm = ""; btn.textContent = "清空收藏夹"; }, 3000);
        return;
      }
      btn.dataset.confirm = "";
      btn.textContent = "清空收藏夹";
      state.favQs = [];
      safeSaveState();
      updateFavBadge();
      renderQuizDirectory();
      showToast("已清空收藏夹");
    });
    document.getElementById("qdir-start-wrong-btn")?.addEventListener("click", () => {
      switchQuizSubView("practice");
      startQuiz("wrong");
    });
    document.getElementById("qdir-clear-wrong-btn")?.addEventListener("click", (e) => {
      const btn = e.currentTarget;
      if (!(state.wrongQs || []).length) { showToast("错题本已经是空的"); return; }
      if (btn.dataset.confirm !== "1") {
        btn.dataset.confirm = "1";
        btn.textContent = "确认清空?";
        setTimeout(() => { btn.dataset.confirm = ""; btn.textContent = "清空错题本"; }, 3000);
        return;
      }
      btn.dataset.confirm = "";
      btn.textContent = "清空错题本";
      state.wrongQs = [];
      safeSaveState();
      updateWrongBadge();
      renderQuizDirectory();
      showToast("已清空错题本");
    });
    document.getElementById("qdir-list")?.addEventListener("click", (e) => {
      const fBtn = e.target.closest("[data-qdir-fav]");
      if (fBtn) {
        toggleFavQuestion(fBtn.dataset.qdirFav);
        renderQuizDirectory();
        return;
      }
      const wBtn = e.target.closest("[data-qdir-wrong]");
      if (wBtn) {
        toggleWrongQuestion(wBtn.dataset.qdirWrong);
        renderQuizDirectory();
        return;
      }
      const aBtn = e.target.closest("[data-qdir-ans]");
      if (aBtn) {
        const box = aBtn.closest(".qdir-item")?.querySelector(".qdir-ans-box");
        if (box) {
          const willShow = box.hidden;
          aBtn.textContent = willShow ? "收起答案" : "看答案";
          animateHiddenToggle(box, willShow);
        }
        return;
      }
      const gBtn = e.target.closest("[data-qdir-go]");
      if (gBtn) {
        const target = getAllQuestionsFlat().find((x) => x.id === gBtn.dataset.qdirGo);
        if (target) startQuizAtQuestion(target);
      }
    });

    document.getElementById("quiz-ch-select")?.addEventListener("change", (e) => startQuiz(e.target.value));
    document.getElementById("quiz-type-filter")?.addEventListener("click", (e) => {
      const btn = e.target.closest("[data-qtype]");
      if (!btn) return;
      quizTypeFilter = btn.dataset.qtype;
      document.querySelectorAll("#quiz-type-filter [data-qtype]").forEach((b) => b.classList.toggle("active", b === btn));
      startQuiz(quizMode);
    });
    document.getElementById("quiz-src-filter")?.addEventListener("click", (e) => {
      const btn = e.target.closest("[data-qsrc]");
      if (!btn) return;
      quizSrcFilter = btn.dataset.qsrc;
      document.querySelectorAll("#quiz-src-filter [data-qsrc]").forEach((b) => b.classList.toggle("active", b === btn));
      startQuiz(quizMode);
    });
    document.getElementById("mock-short-box")?.addEventListener("click", (e) => {
      if (e.target.closest("#mock-sa-toggle-all")) {
        const items = Array.from(document.querySelectorAll("#mock-short-box .mock-sa-item"));
        const anyClosed = items.some((x) => !x.classList.contains("open"));
        items.forEach((x) => {
          x.classList.toggle("open", anyClosed);
          const tb = x.querySelector("[data-sa-toggle]");
          if (tb) tb.textContent = anyClosed ? "🙈 收起答案" : "👁 查看参考答案";
        });
        return;
      }
      const btn = e.target.closest("[data-sa-toggle]");
      if (!btn) return;
      const item = btn.closest(".mock-sa-item");
      animateContainerToggle(item, () => {
        const open = item.classList.toggle("open");
        btn.textContent = open ? "🙈 收起答案" : "👁 查看参考答案";
      });
    });
    document.getElementById("quiz-restart-btn")?.addEventListener("click", () => {
      startQuiz(quizMode);
      showToast("已清空本题组作答，重新开始");
    });
    document.getElementById("quiz-stage")?.addEventListener("click", (e) => {
      const opt = e.target.closest("[data-q-opt]");
      if (opt && !quizAnswered) {
        const i = Number(opt.dataset.qOpt);
        const q = quizList[quizIdx];
        if (q.multi) {
          if (quizSelected.has(i)) quizSelected.delete(i);
          else quizSelected.add(i);
        } else {
          quizSelected = new Set([i]);
        }
        renderQuizStage();
        return;
      }
      if (e.target.closest("#quiz-retry-one-btn")) {
        delete quizSessionAnswers[quizIdx];
        if (quizList[quizIdx]) quizList[quizIdx]._optOrder = buildOptionOrder(quizList[quizIdx]);
        quizSelected = new Set();
        quizAnswered = false;
        renderQuizStage();
        return;
      }
      const toggleFavBtn = e.target.closest("[data-toggle-fav]");
      if (toggleFavBtn) {
        toggleFavQuestion(toggleFavBtn.dataset.toggleFav);
        renderQuizStage();
        return;
      }
      const toggleWrongBtn = e.target.closest("[data-toggle-wrong]");
      if (toggleWrongBtn) {
        toggleWrongQuestion(toggleWrongBtn.dataset.toggleWrong);
        renderQuizStage();
        return;
      }
      const jp = e.target.closest("[data-quiz-jump]");
      if (jp) { jumpToCard(jp.dataset.quizJump); return; }
      if (e.target.closest("#quiz-again-btn")) { startQuiz(quizMode); return; }
      if (e.target.closest("#quiz-go-fav-btn")) { startQuiz("fav"); return; }
      if (e.target.closest("#quiz-go-wrong-btn")) { startQuiz("wrong"); return; }
    });
    // Exam paper bindings (v2.5.0)
    document.getElementById("paper-generate-btn")?.addEventListener("click", generateQuizPaper);
    document.getElementById("paper-scope-select")?.addEventListener("change", generateQuizPaper);
    document.getElementById("paper-count-select")?.addEventListener("change", generateQuizPaper);
    document.getElementById("paper-type-select")?.addEventListener("change", generateQuizPaper);
    document.getElementById("paper-questions")?.addEventListener("click", (e) => {
      const jp = e.target.closest("[data-quiz-jump]");
      if (jp) { jumpToCard(jp.dataset.quizJump); return; }
      const fBtn = e.target.closest("[data-paper-fav]");
      if (fBtn) {
        const added = toggleFavQuestion(fBtn.dataset.paperFav);
        fBtn.classList.toggle("is-fav", added);
        fBtn.textContent = added ? "★ 已收藏" : "☆ 收藏";
        return;
      }
      const wBtn = e.target.closest("[data-paper-wrong]");
      if (wBtn) {
        const added = toggleWrongQuestion(wBtn.dataset.paperWrong);
        wBtn.classList.toggle("in-wrong", added);
        wBtn.textContent = added ? "✓ 错题本" : "＋ 错题";
        return;
      }
      const optBtn = e.target.closest("[data-paper-opt]");
      if (!optBtn || paperSubmitted) return;
      const parts = optBtn.dataset.paperOpt.split(":");
      const qIdx = Number(parts[0]);
      const optIdx = Number(parts[1]);
      const q = paperQuestions[qIdx];
      if (!q) return;
      if (!paperPicks[qIdx]) paperPicks[qIdx] = new Set();
      if (q.multi) {
        if (paperPicks[qIdx].has(optIdx)) paperPicks[qIdx].delete(optIdx);
        else paperPicks[qIdx].add(optIdx);
      } else {
        paperPicks[qIdx] = new Set([optIdx]);
      }
      const card = document.getElementById("paper-q-" + qIdx);
      card?.querySelectorAll("[data-paper-opt]").forEach((b) => {
        const oi = Number(b.dataset.paperOpt.split(":")[1]);
        b.classList.toggle("selected", paperPicks[qIdx].has(oi));
      });
      const subBtn = document.getElementById("paper-submit-btn");
      if (subBtn && subBtn.dataset.confirm === "1") {
        subBtn.dataset.confirm = "";
        subBtn.textContent = "✅ 提交整卷判分";
        const warn = document.getElementById("paper-submit-warn");
        if (warn) warn.hidden = true;
      }
      updatePaperStatus();
    });
    document.getElementById("paper-sheet-nav")?.addEventListener("click", (e) => {
      const dot = e.target.closest("[data-paper-jump]");
      if (!dot) return;
      const el = document.getElementById("paper-q-" + dot.dataset.paperJump);
      el?.scrollIntoView({ behavior: isEnhancedMotion() ? "smooth" : "auto", block: "center" });
    });
    document.getElementById("paper-submit-btn")?.addEventListener("click", (e) => {
      if (paperSubmitted || !paperQuestions.length) return;
      const btn = e.currentTarget;
      const preview = gradeQuizPaper(paperQuestions, paperPicks);
      const warn = document.getElementById("paper-submit-warn");
      if (preview.unanswered > 0 && btn.dataset.confirm !== "1") {
        btn.dataset.confirm = "1";
        btn.textContent = "确认交卷判分";
        if (warn) {
          warn.hidden = false;
          warn.textContent = "⚠️ 还有 " + preview.unanswered + " 题未答，再次点击确认提交";
        }
        setTimeout(() => {
          if (!paperSubmitted && btn.dataset.confirm === "1") {
            btn.dataset.confirm = "";
            btn.textContent = "✅ 提交整卷判分";
            if (warn) warn.hidden = true;
          }
        }, 4200);
        return;
      }
      btn.dataset.confirm = "";
      if (warn) warn.hidden = true;
      paperSubmitted = true;
      paperLastGrade = preview;
      state.wrongQs = Array.isArray(state.wrongQs) ? state.wrongQs : [];
      paperQuestions.forEach((q, idx) => {
        if (!preview.results[idx].ok && !state.wrongQs.includes(q.id)) {
          state.wrongQs.push(q.id);
        }
      });
      safeSaveState();
      updateWrongBadge();
      renderPaperResultCard();
      renderQuizPaper();
      document.getElementById("paper-result-box")?.scrollIntoView({ behavior: isEnhancedMotion() ? "smooth" : "auto", block: "center" });
    });
    document.getElementById("paper-result-box")?.addEventListener("click", (e) => {
      if (e.target.closest("#paper-only-wrong-btn")) {
        paperOnlyWrong = !paperOnlyWrong;
        renderPaperResultCard();
        renderQuizPaper();
      } else if (e.target.closest("#paper-redo-btn")) {
        paperPicks = {};
        paperSubmitted = false;
        paperOnlyWrong = false;
        paperLastGrade = null;
        paperStartTime = Date.now();
        paperQuestions.forEach((q) => { q._optOrder = buildOptionOrder(q); });
        const box = document.getElementById("paper-result-box");
        if (box) { box.hidden = true; box.innerHTML = ""; }
        const subBtn = document.getElementById("paper-submit-btn");
        if (subBtn) { subBtn.dataset.confirm = ""; subBtn.textContent = "✅ 提交整卷判分"; }
        renderQuizPaper();
      } else if (e.target.closest("#paper-new-btn")) {
        generateQuizPaper();
      }
    });

    document.getElementById("quiz-submit-btn")?.addEventListener("click", submitCurrentQuiz);
    document.getElementById("quiz-prev-btn")?.addEventListener("click", () => {
      if (quizIdx > 0) { quizIdx--; loadQuizQuestionState(quizIdx); renderQuizStage(); }
    });
    document.getElementById("quiz-next-btn")?.addEventListener("click", () => {
      quizIdx++;
      if (quizIdx < quizList.length) loadQuizQuestionState(quizIdx);
      renderQuizStage();
    });

    // Flashcards bindings
    document.getElementById("fc-scope-select")?.addEventListener("change", (e) => buildFlashcards(e.target.value));
    document.getElementById("fc-shuffle-btn")?.addEventListener("click", () => {
      for (let i = fcList.length - 1; i > 0; i--) {
        const j = Math.floor(Math.random() * (i + 1));
        const tmp = fcList[i]; fcList[i] = fcList[j]; fcList[j] = tmp;
      }
      fcIdx = 0;
      renderFlashcard();
      showToast("已打乱闪卡顺序");
    });
    const fcCardEl = document.getElementById("fc-card");
    let fcPointerDown = false, fcPointerId = null, fcLockedHoriz = false, fcSuppressClick = false;
    let fcStartX = 0, fcStartY = 0, fcLastX = 0, fcLastT = 0, fcVelX = 0;

    fcCardEl?.addEventListener("pointerdown", (e) => {
      if (!isEnhancedMotion()) return;
      if (e.button !== 0 && e.pointerType === "mouse") return;
      if (e.target.closest("a, button, input")) return;
      cancelFcNavAnim();
      cancelFcDragAnim();
      fcPointerDown = true;
      fcPointerId = e.pointerId;
      fcLockedHoriz = false;
      fcStartX = fcLastX = e.clientX;
      fcStartY = e.clientY;
      fcLastT = performance.now();
      fcVelX = 0;
    });
    fcCardEl?.addEventListener("pointermove", (e) => {
      if (!fcPointerDown || e.pointerId !== fcPointerId) return;
      const dx = e.clientX - fcStartX;
      const dy = e.clientY - fcStartY;
      if (!fcLockedHoriz) {
        if (Math.abs(dx) > 10 && Math.abs(dx) > Math.abs(dy) * 1.2) {
          fcLockedHoriz = true;
          fcCardEl.classList.add("is-dragging");
          try { fcCardEl.setPointerCapture(e.pointerId); } catch (err) {}
        } else {
          return;
        }
      }
      const now = performance.now();
      const dt = Math.max(1, now - fcLastT);
      fcVelX = (e.clientX - fcLastX) / dt;
      fcLastX = e.clientX;
      fcLastT = now;

      const isFlipped = fcCardEl.classList.contains("is-flipped");
      const out = computeDragFlipOutcome(dx, fcVelX, fcCardEl.offsetWidth, isFlipped);
      const lift = 1 + Math.min(0.025, Math.abs(out.deltaDeg) / 4000);
      fcCardEl.style.transform = "rotateY(" + out.curDeg.toFixed(1) + "deg) scale(" + lift.toFixed(3) + ")";
      const sheen = Math.min(1, Math.abs(Math.sin((out.deltaDeg * Math.PI) / 180)));
      fcCardEl.style.setProperty("--fc-sheen", sheen.toFixed(2));
    });
    const finishFcDrag = (e) => {
      if (!fcPointerDown || (e.pointerId !== undefined && e.pointerId !== fcPointerId)) return;
      const wasLocked = fcLockedHoriz;
      const dx = e.clientX - fcStartX;
      const dy = e.clientY - fcStartY;
      fcPointerDown = false;
      fcLockedHoriz = false;
      try { if (fcPointerId !== null) fcCardEl.releasePointerCapture(fcPointerId); } catch (err) {}
      fcPointerId = null;

      if (!wasLocked) {
        if (e.type !== "pointercancel" && Math.hypot(dx, dy) < 8) {
          fcCardEl.classList.toggle("is-flipped");
          fcSuppressClick = true;
          setTimeout(() => { fcSuppressClick = false; }, 120);
        }
        return;
      }

      fcSuppressClick = true;
      setTimeout(() => { fcSuppressClick = false; }, 120);
      const isFlipped = fcCardEl.classList.contains("is-flipped");
      const out = computeDragFlipOutcome(dx, fcVelX, fcCardEl.offsetWidth, isFlipped);
      if (e.type === "pointercancel") {
        out.shouldFlip = false;
        out.targetDeg = out.baseDeg;
      }
      const nextFlipped = out.shouldFlip ? !isFlipped : isFlipped;
      // Keep transition disabled through settle + class flip to eliminate 1-frame snapback/double-spin
      fcCardEl.classList.remove("is-dragging");
      fcCardEl.classList.add("is-settling");
      const finalizeSettle = (animRef) => {
        if (animRef && fcDragAnim === animRef) fcDragAnim = null;
        fcCardEl.style.transform = "";
        fcCardEl.style.setProperty("--fc-sheen", "0");
        fcCardEl.classList.toggle("is-flipped", nextFlipped);
        if (animRef) { try { animRef.cancel(); } catch (err) {} }
        void fcCardEl.offsetWidth;
        fcCardEl.classList.remove("is-settling");
      };

      if (typeof fcCardEl.animate === "function") {
        const anim = fcCardEl.animate(
          [
            { transform: "rotateY(" + out.curDeg.toFixed(1) + "deg)" },
            { transform: "rotateY(" + out.targetDeg.toFixed(1) + "deg)" }
          ],
          {
            duration: out.shouldFlip ? 320 : 240,
            easing: "cubic-bezier(0.22, 1, 0.36, 1)",
            fill: "forwards"
          }
        );
        fcDragAnim = anim;
        anim.onfinish = () => {
          if (fcDragAnim !== anim) return;
          finalizeSettle(anim);
        };
        anim.oncancel = () => {
          if (fcDragAnim === anim) {
            fcDragAnim = null;
            fcCardEl.style.transform = "";
            fcCardEl.style.setProperty("--fc-sheen", "0");
            fcCardEl.classList.remove("is-settling");
          }
        };
      } else {
        finalizeSettle(null);
      }
    };
    fcCardEl?.addEventListener("pointerup", finishFcDrag);
    fcCardEl?.addEventListener("pointercancel", finishFcDrag);
    fcCardEl?.addEventListener("click", (e) => {
      if (e.target.closest("a, button")) return;
      if (fcSuppressClick) { fcSuppressClick = false; return; }
      cancelFcNavAnim();
      cancelFcDragAnim();
      fcCardEl.classList.toggle("is-flipped");
    });
    function toggleCardMasteryById(id) {
      if (!id) return;
      if (state.done[id]) delete state.done[id];
      else state.done[id] = true;
      const domCard = document.getElementById("card-" + id);
      if (domCard) {
        const chk = domCard.querySelector(".prog-chk");
        if (chk) chk.checked = !!state.done[id];
        domCard.classList.toggle("is-done", !!state.done[id]);
      }
      safeSaveState();
      updateProgress();
      const curCard = fcList[fcIdx];
      const masterBtn = document.getElementById("fc-master-btn");
      if (curCard && masterBtn && curCard.dataset.id === id) {
        masterBtn.textContent = state.done[id] ? "✅ 已标熟（点击取消）" : "☑ 标为已标熟";
      }
      renderFlashcardOverview();
    }

    document.getElementById("fc-prev-btn")?.addEventListener("click", () => {
      if (!fcList.length) return;
      navigateFlashcard(fcIdx - 1, -1);
    });
    document.getElementById("fc-next-btn")?.addEventListener("click", () => {
      if (!fcList.length) return;
      navigateFlashcard(fcIdx + 1, 1);
    });
    document.getElementById("fc-master-btn")?.addEventListener("click", () => {
      const c = fcList[fcIdx];
      if (!c) return;
      toggleCardMasteryById(c.dataset.id);
    });
    document.getElementById("fc-next-undone-btn")?.addEventListener("click", () => {
      if (!fcList.length) return;
      for (let step = 1; step <= fcList.length; step++) {
        const idx = (fcIdx + step) % fcList.length;
        if (!state.done[fcList[idx].dataset.id]) {
          navigateFlashcard(idx, 1);
          return;
        }
      }
      showToast("🎉 本组闪卡已全部标熟！");
    });
    document.getElementById("fc-overview-toggle-btn")?.addEventListener("click", (e) => {
      const drawer = document.getElementById("fc-overview-drawer");
      if (!drawer) return;
      const willShow = drawer.hidden;
      e.currentTarget.setAttribute("aria-expanded", String(willShow));
      e.currentTarget.textContent = willShow ? "📊 收起总览 ▲" : "📊 卡片总览 ▼";
      animateHiddenToggle(drawer, willShow);
      if (willShow) renderFlashcardOverview();
    });
    document.getElementById("fc-heatmap")?.addEventListener("click", (e) => {
      const cell = e.target.closest("[data-fc-jump]");
      if (!cell) return;
      const target = Number(cell.dataset.fcJump);
      if (target === fcIdx) return;
      navigateFlashcard(target, target > fcIdx ? 1 : -1);
    });
    document.getElementById("fc-ov-filter")?.addEventListener("click", (e) => {
      const btn = e.target.closest("[data-fc-ov]");
      if (!btn) return;
      fcOvFilter = btn.dataset.fcOv;
      document.querySelectorAll("#fc-ov-filter [data-fc-ov]").forEach((b) => b.classList.toggle("active", b === btn));
      renderFlashcardOverview();
    });
    document.getElementById("fc-ov-search")?.addEventListener("input", (e) => {
      fcOvQuery = e.target.value;
      renderFlashcardOverview();
    });
    document.getElementById("fc-ov-list")?.addEventListener("click", (e) => {
      const mBtn = e.target.closest("[data-fc-ov-master]");
      if (mBtn) {
        toggleCardMasteryById(mBtn.dataset.fcOvMaster);
        return;
      }
      const jBtn = e.target.closest("[data-fc-ov-jump]");
      if (jBtn) {
        const target = Number(jBtn.dataset.fcOvJump);
        if (target !== fcIdx) navigateFlashcard(target, target > fcIdx ? 1 : -1);
        document.getElementById("fc-scene")?.scrollIntoView({ behavior: isEnhancedMotion() ? "smooth" : "auto", block: "center" });
      }
    });

    // Add Custom Card
    document.getElementById("add-card-form")?.addEventListener("submit", (e) => {
      e.preventDefault();
      const ch = document.getElementById("new-ch").value;
      const type = document.getElementById("new-type").value;
      const title = document.getElementById("new-title").value.trim();
      const pages = document.getElementById("new-pages").value.trim();
      const brief = document.getElementById("new-brief").value.trim();
      const detail = document.getElementById("new-detail").value.trim();
      const summary = document.getElementById("new-summary").value.trim();
      if (!title || !brief) return;
      const newCard = { id: "u-" + Date.now(), ch, type, title, pages, brief, detail, summary };
      state.customCards.push(newCard);
      safeSaveState();
      applyStateToDOM();
      closeModal("add-modal");
      e.target.reset();
      jumpToCard(newCard.id);
      showToast("已新增自定义考点卡片");
    });

    // Backup / Export / Import
    document.getElementById("export-json-btn")?.addEventListener("click", () => {
      const blob = new Blob([JSON.stringify(state, null, 2)], { type: "application/json" });
      const url = URL.createObjectURL(blob);
      const a = document.createElement("a");
      a.href = url;
      a.download = "习概复习笔记备份.json";
      a.click();
      URL.revokeObjectURL(url);
      showToast("已导出 JSON 备份文件");
    });
    function mergeImportedState(parsed) {
      if (!parsed || typeof parsed !== "object") return false;
      state.done = Object.assign({}, state.done, parsed.done || {});
      state.starred = Object.assign({}, state.starred, parsed.starred || {});
      state.edits = Object.assign({}, state.edits, parsed.edits || {});
      state.memos = Object.assign({}, state.memos, parsed.memos || {});
      state.quizScores = Object.assign({}, state.quizScores, parsed.quizScores || {});
      state.hidden = Array.from(new Set([].concat(state.hidden || [], parsed.hidden || [])));
      state.wrongQs = Array.from(new Set([].concat(state.wrongQs || [], parsed.wrongQs || [])));
      state.favQs = Array.from(new Set([].concat(state.favQs || [], parsed.favQs || [])));
      if (Array.isArray(parsed.recentSearches)) {
        state.recentSearches = Array.from(new Set([].concat(state.recentSearches || [], parsed.recentSearches))).filter((x) => typeof x === "string" && x.trim()).slice(0, 8);
      }
      if (["off", "mask", "blind"].includes(parsed.briefReciteMode)) state.briefReciteMode = parsed.briefReciteMode;
      if (parsed.fullPrefs && typeof parsed.fullPrefs === "object") {
        state.fullPrefs = {
          summary: !!parsed.fullPrefs.summary,
          mindmap: !!parsed.fullPrefs.mindmap,
          openMindmapChs: Array.isArray(parsed.fullPrefs.openMindmapChs) ? parsed.fullPrefs.openMindmapChs.filter((x) => typeof x === "string") : []
        };
      }
      const ids = new Set((state.customCards || []).map((c) => c.id));
      (parsed.customCards || []).forEach((c) => {
        if (c && c.id && !ids.has(c.id)) { state.customCards.push(c); ids.add(c.id); }
      });
      if (parsed.fontScale) state.fontScale = parsed.fontScale;
      if (parsed.theme) state.theme = parsed.theme;
      if (parsed.fontFamily) state.fontFamily = parsed.fontFamily;
      if (typeof parsed.onlineFonts === "boolean") state.onlineFonts = parsed.onlineFonts;
      if (parsed.sidebarWidth) state.sidebarWidth = parsed.sidebarWidth;
      if (Array.isArray(parsed.expandedNavChapters)) state.expandedNavChapters = parsed.expandedNavChapters;
      if (typeof parsed.heroCollapsed === "boolean") state.heroCollapsed = parsed.heroCollapsed;
      if (["enhanced", "default"].includes(parsed.motionMode)) state.motionMode = parsed.motionMode;
      if (Array.isArray(parsed.hubPosRows)) state.hubPosRows = parsed.hubPosRows;
      if (Array.isArray(parsed.timelineItems)) state.timelineItems = parsed.timelineItems;
      if (["auto", "horizontal", "vertical"].includes(parsed.timelineLayout)) state.timelineLayout = parsed.timelineLayout;
      safeSaveState();
      applyStateToDOM();
      return true;
    }
    document.getElementById("import-json-input")?.addEventListener("change", (e) => {
      const file = e.target.files && e.target.files[0];
      if (!file) return;
      const reader = new FileReader();
      reader.onload = () => {
        const raw = String(reader.result || "");
        let parsed = null;
        try {
          if (file.name.toLowerCase().endsWith(".html") || raw.trim().startsWith("<!DOCTYPE") || raw.includes("<html")) {
            const mScript = raw.match(/<script[^>]*id=["']embedded-(?:user-)?state["'][^>]*>([\s\S]*?)<\/script>/i);
            if (mScript && mScript[1]) parsed = JSON.parse(mScript[1].trim());
            else {
              const mConst = raw.match(/const\s+EMBEDDED_STATE\s*=\s*(\{[\s\S]*?\});/);
              if (mConst && mConst[1]) parsed = JSON.parse(mConst[1]);
            }
          } else {
            parsed = JSON.parse(raw);
          }
          if (mergeImportedState(parsed)) {
            closeModal("backup-modal");
            showToast("已无损合并导入划重点、修改、批注与进度");
          } else {
            showToast("未在文件中检测到可导入的复习数据");
          }
        } catch (err) {
          showToast("文件解析失败，请确认是本应用导出的 .html 或 .json");
        }
      };
      reader.readAsText(file);
      e.target.value = "";
    });
    document.getElementById("export-html-btn")?.addEventListener("click", () => {
      const hadRanked = rankedCards.length > 0;
      if (hadRanked) restoreSearchOrder();
      const clone = document.documentElement.cloneNode(true);
      if (hadRanked) applyFilters();
      const emb = clone.querySelector("#embedded-user-state");
      if (emb) emb.textContent = JSON.stringify(state);
      clone.querySelectorAll(".modal-backdrop.open").forEach((m) => m.classList.remove("open"));
      clone.querySelectorAll(".blind-bar").forEach((b) => b.remove());
      clone.querySelectorAll(".is-blind").forEach((c) => c.classList.remove("is-blind"));
      clone.querySelectorAll(".blind-unit, .blind-revealed").forEach((u) => u.classList.remove("blind-unit", "blind-revealed"));
      clone.querySelector("#sel-popover")?.classList.remove("show");
      clone.querySelector("#toast")?.classList.remove("show");
      const tip = clone.querySelector("#nav-tooltip");
      if (tip) tip.hidden = true;
      const srPop = clone.querySelector("#search-recent-pop");
      if (srPop) srPop.hidden = true;
      const htmlStr = "<!DOCTYPE html>\n" + clone.outerHTML;
      const blob = new Blob([htmlStr], { type: "text/html;charset=utf-8" });
      const url = URL.createObjectURL(blob);
      const a = document.createElement("a");
      a.href = url;
      a.download = "习概全书总复习_我的定制版.html";
      a.click();
      URL.revokeObjectURL(url);
      showToast("已下载包含你所有修改的独立 HTML");
    });
    document.getElementById("restore-hidden-btn")?.addEventListener("click", () => {
      state.hidden = [];
      safeSaveState();
      applyStateToDOM();
      updateHiddenInfo();
      showToast("已恢复全部隐藏卡片");
    });
    document.getElementById("confirm-reset-all-btn")?.addEventListener("click", () => {
      document.getElementById("reset-confirm-bar").style.display = "block";
    });
    document.getElementById("cancel-reset-all-btn")?.addEventListener("click", () => {
      document.getElementById("reset-confirm-bar").style.display = "none";
    });
    document.getElementById("do-reset-all-btn")?.addEventListener("click", () => {
      Object.keys(ORIGINAL_CARD_MAP).forEach((id) => {
        const card = document.getElementById("card-" + id);
        if (!card) return;
        const orig = ORIGINAL_CARD_MAP[id];
        card.querySelector('[data-field="title"]').textContent = orig.title;
        card.querySelector('[data-field="brief"]').innerHTML = orig.brief;
        const d = card.querySelector(".detail-content");
        if (d) d.innerHTML = orig.detail;
        setCardSummaryHtml(card, orig.summary);
        card.classList.remove("force-open", "force-close", "is-blind");
      });
      state = Object.assign({}, DEFAULT_STATE, {
        done: {}, starred: {}, edits: {}, memos: {}, quizScores: {},
        expandedNavChapters: [], hidden: [], customCards: [], wrongQs: [], favQs: []
      });
      posMaskOn = false;
      posManageMode = false;
      tlMaskOn = false;
      tlActiveId = "";
      safeSaveState();
      applyStateToDOM();
      closeModal("backup-modal");
      showToast("已重置全部自定义内容");
    });

    // Modal close buttons & backdrop click
    document.querySelectorAll("[data-close-modal]").forEach((btn) => {
      btn.addEventListener("click", () => closeModal(btn.dataset.closeModal));
    });
    document.querySelectorAll(".modal-backdrop").forEach((bd) => {
      bd.addEventListener("click", (e) => { if (e.target === bd) bd.classList.remove("open"); });
    });

    // Keyboard shortcuts
    document.addEventListener("keydown", (e) => {
      if (e.key === "Escape") {
        document.querySelectorAll(".modal-backdrop.open").forEach((m) => m.classList.remove("open"));
        hideSelPopover();
        hideNavTooltip();
        return;
      }
      const tag = (document.activeElement?.tagName || "").toLowerCase();
      const isEditable = tag === "input" || tag === "textarea" || tag === "select" || !!document.activeElement?.isContentEditable;
      if (e.key === "/" && !isEditable && activeView === "study" && !document.querySelector(".modal-backdrop.open")) {
        e.preventDefault();
        if (window.innerWidth >= 1200 && tbSearchBox && tbSearchInput) {
          tbSearchBox.classList.add("is-open");
          tbSearchInput.focus();
        } else {
          searchInput?.focus();
        }
        return;
      }
      if ((e.ctrlKey || e.metaKey) && !e.shiftKey && e.key.toLowerCase() === "z" && !isEditable && undoStack.length > 0) {
        e.preventDefault();
        performUndo();
        return;
      }
      if (activeView === "flashcard" && !isEditable && !document.querySelector(".modal-backdrop.open")) {
        if (e.key === " " || e.code === "Space") { e.preventDefault(); cancelFcNavAnim(); cancelFcDragAnim(); fcCardEl?.classList.toggle("is-flipped"); }
        else if (e.key === "ArrowLeft") { document.getElementById("fc-prev-btn")?.click(); }
        else if (e.key === "ArrowRight") { document.getElementById("fc-next-btn")?.click(); }
      }
    });

    // Toast undo button
    document.getElementById("toast-undo")?.addEventListener("click", () => {
      if (typeof lastUndoFn === "function") {
        const fn = lastUndoFn;
        lastUndoFn = null;
        document.getElementById("toast").classList.remove("show");
        fn();
      }
    });

    // Detailed Scroll-Spy (chapter + exact card) + Sidebar Auto-Follow + Silky Back-to-Top Ring
    const bttBtn = document.getElementById("back-to-top");
    const bttRing = document.getElementById("btt-ring-fg");
    const RING_CIRC = 125.66;
    const chSections = Array.from(document.querySelectorAll(".chapter"));
    const allNavLinks = Array.from(document.querySelectorAll(".nav-link"));
    const sbScrollEl = document.querySelector(".sidebar-scroll");
    const locPill = document.getElementById("sidebar-loc-pill");
    const locTxt = document.getElementById("sidebar-loc-txt");
    let sidebarManualScrollUntil = 0;
    let lastSpyHref = "";
    let lastSpyCardId = "";
    ["wheel", "touchstart", "pointerdown"].forEach((ev) => {
      sbScrollEl?.addEventListener(ev, () => { sidebarManualScrollUntil = Date.now() + 1400; }, { passive: true });
    });
    locPill?.addEventListener("click", () => {
      const targetId = locPill.dataset.targetCard;
      const targetCh = locPill.dataset.targetCh;
      if (targetCh) {
        state.expandedNavChapters = Array.isArray(state.expandedNavChapters) ? state.expandedNavChapters : [];
        if (!state.expandedNavChapters.includes(targetCh)) {
          state.expandedNavChapters.push(targetCh);
          syncSidebarExpandState();
          safeSaveState();
        }
      }
      if (targetId) {
        const subBtn = sidebar?.querySelector('.nav-sub-btn[data-nav-card="' + targetId + '"]');
        subBtn?.scrollIntoView({ behavior: isEnhancedMotion() ? "smooth" : "auto", block: "center" });
      }
    });

    function autoFollowSidebarTarget(targetEl) {
      if (!sbScrollEl || !targetEl || window.innerWidth <= 900) return;
      if (Date.now() < sidebarManualScrollUntil) return;
      if (document.body.classList.contains("sidebar-collapsed") || document.body.classList.contains("sidebar-auto-hidden")) return;
      const sr = sbScrollEl.getBoundingClientRect();
      const tr = targetEl.getBoundingClientRect();
      const pad = 44;
      if (tr.top < sr.top + pad || tr.bottom > sr.bottom - pad) {
        const desired = sbScrollEl.scrollTop + (tr.top - sr.top) - (sr.height * 0.36);
        sbScrollEl.scrollTo({
          top: Math.max(0, desired),
          behavior: isEnhancedMotion() ? "smooth" : "auto"
        });
      }
    }

    let scrollTick = false;
    let cachedMaxScroll = Math.max(1, document.documentElement.scrollHeight - window.innerHeight);
    let cachedTbH = (document.getElementById("topbar")?.offsetHeight || 96) + 96;
    let spyLastRun = 0;
    let spyTrailTimer = 0;
    let prevActiveNavLink = null;
    let prevActiveSubBtn = null;
    const subBtnByCard = new Map();
    document.querySelectorAll(".nav-sub-btn[data-nav-card]").forEach((b) => {
      subBtnByCard.set(b.dataset.navCard, b);
    });
    function refreshScrollMetrics() {
      cachedMaxScroll = Math.max(1, document.documentElement.scrollHeight - window.innerHeight);
      cachedTbH = (document.getElementById("topbar")?.offsetHeight || 96) + 96;
    }
    window.__refreshSpyNow = () => { runScrollSpy(); onScrollUpdate(); };
    window.addEventListener("resize", refreshScrollMetrics, { passive: true });

    function runScrollSpy() {
      spyLastRun = performance.now();
      refreshScrollMetrics();
      if (activeView !== "study") return;
      const tbH = cachedTbH;
      let activeHref = "";
      let activeChEl = null;
      if (hubEl && hubEl.getBoundingClientRect().top <= tbH) activeHref = "#memory-hub";
      for (let i = 0; i < chSections.length; i++) {
        if (chSections[i].style.display === "none") continue;
        if (chSections[i].getBoundingClientRect().top <= tbH) {
          activeHref = "#" + chSections[i].id;
          activeChEl = chSections[i];
        } else break;
      }
      let activeCardEl = null;
      if (activeChEl) {
        const visCards = Array.from(activeChEl.querySelectorAll(".card"))
          .filter((c) => c.dataset.userHidden !== "1" && c.style.display !== "none");
        for (let j = 0; j < visCards.length; j++) {
          if (visCards[j].getBoundingClientRect().top <= tbH + 40) activeCardEl = visCards[j];
          else break;
        }
        if (!activeCardEl && visCards.length) activeCardEl = visCards[0];
      }
      const activeCardId = activeCardEl ? activeCardEl.dataset.id : "";
      if (activeHref) {
        const nextNav = allNavLinks.find((a) => a.getAttribute("href") === activeHref) || null;
        if (nextNav !== prevActiveNavLink) {
          prevActiveNavLink?.classList.remove("active");
          nextNav?.classList.add("active");
          prevActiveNavLink = nextNav;
        }
      }
      if (activeCardId !== activeSubCardId) {
        activeSubCardId = activeCardId;
        const nextSub = activeCardId ? (subBtnByCard.get(activeCardId) || sidebar?.querySelector('.nav-sub-btn[data-nav-card="' + activeCardId + '"]') || null) : null;
        if (nextSub !== prevActiveSubBtn) {
          prevActiveSubBtn?.classList.remove("active");
          nextSub?.classList.add("active");
          prevActiveSubBtn = nextSub;
        }
      }
      if (locPill && locTxt) {
        if (activeHref === "#memory-hub") {
          locPill.hidden = false;
          locTxt.textContent = "考前速查总舱";
          locPill.dataset.targetCh = "";
          locPill.dataset.targetCard = "";
        } else if (activeChEl && activeCardEl) {
          const chNum = activeChEl.querySelector(".ch-num")?.textContent.trim() || "";
          const cTitle = activeCardEl.querySelector('[data-field="title"]')?.textContent.trim() || "";
          locPill.hidden = false;
          locTxt.textContent = (chNum ? chNum + " · " : "") + cTitle;
          locPill.dataset.targetCh = activeChEl.id;
          locPill.dataset.targetCard = activeCardId;
        } else {
          locPill.hidden = true;
        }
      }
      if (activeHref !== lastSpyHref || activeCardId !== lastSpyCardId) {
        lastSpyHref = activeHref;
        lastSpyCardId = activeCardId;
        const activeSub = activeCardId ? (subBtnByCard.get(activeCardId) || sidebar?.querySelector('.nav-sub-btn[data-nav-card="' + activeCardId + '"]')) : null;
        const subVisible = activeSub && !activeSub.closest(".nav-sub-list")?.hidden;
        const activeChLink = activeHref ? prevActiveNavLink : null;
        autoFollowSidebarTarget(subVisible ? activeSub : activeChLink);
      }
    }

    function onScrollUpdate() {
      scrollTick = false;
      const scrollTop = window.scrollY || document.documentElement.scrollTop || 0;
      const ratio = Math.max(0, Math.min(1, scrollTop / cachedMaxScroll));
      bttBtn?.classList.toggle("show", scrollTop > 220);
      if (bttRing) bttRing.style.strokeDashoffset = (RING_CIRC * (1 - ratio)).toFixed(2);
      if (activeView === "study") {
        const now = performance.now();
        if (now - spyLastRun >= 100) {
          clearTimeout(spyTrailTimer);
          spyTrailTimer = 0;
          runScrollSpy();
        } else if (!spyTrailTimer) {
          spyTrailTimer = setTimeout(() => {
            spyTrailTimer = 0;
            runScrollSpy();
          }, 120);
        }
      }
    }

    // High-Refresh-Rate Smooth Mouse-Wheel Scrolling (v2.8.2) — enhanced mode only, float precision 60/120/144Hz
    function isDiscreteMouseWheel(deltaY, deltaX, deltaMode) {
      if (deltaMode !== 0) return true;
      return Math.abs(deltaY) >= 36 && Math.abs(deltaX) < 1;
    }
    function normalizeWheelDelta(deltaY, deltaMode, viewportH) {
      let px = deltaY;
      if (deltaMode === 1) px = deltaY * 36;
      else if (deltaMode === 2) px = deltaY * Math.round((viewportH || 800) * 0.85);
      return Math.max(-320, Math.min(320, px));
    }
    function computeSmoothWheelStep(curY, targetY, dtMs) {
      const diff = targetY - curY;
      if (Math.abs(diff) < 0.35) return { nextY: targetY, done: true };
      const dt = Math.max(2, Math.min(32, dtMs || 8.33));
      const alpha = 1 - Math.exp(-dt / 68);
      return { nextY: curY + diff * alpha, done: false };
    }
    function findScrollableAncestor(startEl, deltaY) {
      let el = startEl && startEl.nodeType === 1 ? startEl : (startEl ? startEl.parentElement : null);
      while (el && el !== document.body && el !== document.documentElement) {
        const cs = window.getComputedStyle(el);
        const oy = cs ? cs.overflowY : "";
        if ((oy === "auto" || oy === "scroll" || oy === "overlay") && el.scrollHeight > el.clientHeight + 2) {
          const canUp = deltaY < 0 && el.scrollTop > 1;
          const canDown = deltaY > 0 && (el.scrollTop + el.clientHeight < el.scrollHeight - 1);
          if (canUp || canDown) return el;
        }
        el = el.parentElement;
      }
      return null;
    }
    let wheelRaf = 0;
    let wheelTargetY = 0;
    let wheelCurY = 0;
    let wheelMaxScroll = 0;
    let wheelLastTime = 0;
    let wheelLastWrittenY = 0;
    let wheelFrames = 0;
    stopSmoothWheel = function() {
      if (wheelRaf) { cancelAnimationFrame(wheelRaf); wheelRaf = 0; }
      wheelLastTime = 0;
      wheelFrames = 0;
      document.documentElement.classList.remove("is-wheel-scrolling");
    };
    function tickSmoothWheel(now) {
      if (wheelFrames > 0) {
        const actualY = window.scrollY || document.documentElement.scrollTop || 0;
        if (Math.abs(actualY - wheelLastWrittenY) > 16) {
          stopSmoothWheel();
          return;
        }
      }
      let dt = 8.33;
      if (wheelLastTime > 0) {
        const rawDt = now - wheelLastTime;
        dt = rawDt > 0 ? rawDt : 8.33;
      }
      wheelLastTime = now;
      wheelFrames++;
      const step = computeSmoothWheelStep(wheelCurY, wheelTargetY, dt);
      wheelCurY = step.nextY;
      wheelLastWrittenY = wheelCurY;
      window.scrollTo(0, wheelCurY);
      if (step.done) stopSmoothWheel();
      else wheelRaf = requestAnimationFrame(tickSmoothWheel);
    }
    window.addEventListener("wheel", (e) => {
      if (!isEnhancedMotion() || e.defaultPrevented) return;
      if (e.ctrlKey || e.metaKey || e.altKey || e.shiftKey) return;
      if (document.querySelector(".modal-backdrop.open")) return;
      if (!isDiscreteMouseWheel(e.deltaY, e.deltaX, e.deltaMode)) return;
      if (findScrollableAncestor(e.target, e.deltaY)) return;
      const curY = wheelRaf ? wheelCurY : (window.scrollY || document.documentElement.scrollTop || 0);
      wheelMaxScroll = Math.max(0, document.documentElement.scrollHeight - window.innerHeight);
      if (wheelMaxScroll <= 0) return;
      const delta = normalizeWheelDelta(e.deltaY, e.deltaMode, window.innerHeight);
      if (delta === 0) return;
      const baseTarget = wheelRaf ? wheelTargetY : curY;
      const nextTarget = Math.max(Math.max(0, curY - 880), Math.min(Math.min(wheelMaxScroll, curY + 880), baseTarget + delta));
      if (Math.abs(nextTarget - curY) < 0.5 && !wheelRaf) return;
      e.preventDefault();
      wheelTargetY = nextTarget;
      document.documentElement.classList.add("is-wheel-scrolling");
      if (!wheelRaf) {
        wheelCurY = curY;
        wheelLastWrittenY = curY;
        wheelLastTime = 0;
        wheelFrames = 0;
        wheelRaf = requestAnimationFrame(tickSmoothWheel);
      }
    }, { passive: false });
    window.addEventListener("mousedown", stopSmoothWheel, { passive: true });
    window.addEventListener("touchstart", stopSmoothWheel, { passive: true });
    window.addEventListener("keydown", (e) => {
      if ([" ", "Spacebar", "PageUp", "PageDown", "Home", "End", "ArrowUp", "ArrowDown"].includes(e.key)) {
        stopSmoothWheel();
      }
    }, { passive: true });

    window.addEventListener("scroll", () => {
      if (!scrollTick) { scrollTick = true; requestAnimationFrame(onScrollUpdate); }
    }, { passive: true });
    onScrollUpdate();
    bttBtn?.addEventListener("click", () => {
      stopSmoothWheel();
      const startY = window.scrollY || document.documentElement.scrollTop || 0;
      if (startY <= 0) return;
      const htmlEl = document.documentElement;
      const prevBehavior = htmlEl.style.scrollBehavior;
      htmlEl.style.scrollBehavior = "auto";
      const duration = 175;
      const startTime = performance.now();
      function step(now) {
        const t = Math.min(1, (now - startTime) / duration);
        const ease = t === 1 ? 1 : 1 - Math.pow(2, -10 * t);
        window.scrollTo(0, Math.round(startY * (1 - ease)));
        if (t < 1) requestAnimationFrame(step);
        else htmlEl.style.scrollBehavior = prevBehavior;
      }
      requestAnimationFrame(step);
    });
  }

  if (document.readyState === "loading") document.addEventListener("DOMContentLoaded", init);
  else init();
})();
"""
