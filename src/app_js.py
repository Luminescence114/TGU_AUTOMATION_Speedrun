# -*- coding: utf-8 -*-
"""Interactive application engine for Xigai Review Guide v2.0.0."""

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
    sidebarWrap: false,
    compactTopbar: false,
    quizScores: {},
    wrongQs: []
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

  function applySidebarWrap(wrapped) {
    state.sidebarWrap = !!wrapped;
    const sb = document.getElementById("sidebar");
    const btn = document.getElementById("sidebar-wrap-btn");
    if (sb) sb.classList.toggle("is-wrapped", state.sidebarWrap);
    if (btn) {
      btn.textContent = state.sidebarWrap ? "单行省略" : "展开全称";
      btn.title = state.sidebarWrap ? "切换为紧凑单行省略显示" : "展开显示完整章节全称";
    }
    if (state.sidebarWrap) hideNavTooltip();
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

  /* ===== View Tab Switcher (Study / Quiz / Flashcards) ===== */
  let activeView = "study";
  function switchView(view) {
    activeView = view;
    document.querySelectorAll(".nav-tab[data-view]").forEach((btn) => {
      btn.classList.toggle("active", btn.dataset.view === view);
    });
    document.querySelectorAll(".view-pane").forEach((pane) => {
      pane.classList.toggle("active", pane.id === "view-" + view);
    });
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

  function setGlobalReadingMode(mode) {
    const isFull = mode === "full";
    document.body.classList.toggle("mode-full", isFull);
    document.body.classList.toggle("mode-brief", !isFull);
    const briefBtn = document.getElementById("mode-brief-btn");
    const fullBtn = document.getElementById("mode-full-btn");
    if (briefBtn) briefBtn.classList.toggle("active", !isFull);
    if (fullBtn) fullBtn.classList.toggle("active", isFull);
    document.querySelectorAll(".card").forEach((card) => {
      card.classList.remove("force-open", "force-close");
      syncCardPeekBtn(card);
      if (card.classList.contains("is-blind")) applyInPlaceBlind(card, true);
    });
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
    undoStack.push({
      cardId: card.dataset.id,
      title: t ? t.textContent : "",
      brief: b ? b.innerHTML : "",
      detail: d ? d.innerHTML : "",
      summary: s ? s.innerHTML : ""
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
  const INLINE_FMT_SELECTOR = "span.kw, span.u-cloze, span.tb-hl, mark.u-hl, mark, strong, b, span.u-ff, span.u-tc";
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
    let guard = 0;
    while (textNode.parentElement && textNode.parentElement !== rootEl && guard++ < 24) {
      const parent = textNode.parentElement;
      if (isBlockEl(parent)) break;
      if (!parent.matches(matchSelector)) {
        // Check if an outer inline ancestor matches (stopping at block boundary)
        let hasOuter = false;
        let cur = parent.parentElement;
        while (cur && cur !== rootEl && !isBlockEl(cur)) {
          if (cur.matches(matchSelector)) { hasOuter = true; break; }
          cur = cur.parentElement;
        }
        if (!hasOuter) break;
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
    if (action.startsWith("hl-")) return { tag: "mark", cls: "u-hl " + action, group: "mark.u-hl, mark" };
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

  /* ===== Smart Fuzzy Search (skill.md §5.1) ===== */
  function isSubsequence(needle, hay) {
    let i = 0;
    for (let j = 0; j < hay.length && i < needle.length; j++) {
      if (hay[j] === needle[i]) i++;
    }
    return i === needle.length;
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

  function scoreCardMatch(card, query) {
    const tokens = query.trim().toLowerCase().split(/\s+/).filter(Boolean);
    if (!tokens.length) return 1;
    const titleEl = card.querySelector('[data-field="title"]');
    const title = (titleEl ? titleEl.textContent : "").toLowerCase();
    const pages = (card.dataset.pages || "").toLowerCase();
    const brief = (card.querySelector('[data-field="brief"]')?.textContent || "").toLowerCase();
    const full = (card.textContent || "").toLowerCase();
    const fullWords = full.match(/[a-z0-9]+/g) || [];
    let score = 0;

    for (const tk of tokens) {
      let tkScore = 0;
      if (title.includes(tk)) tkScore = 100;
      else if (pages.includes(tk)) tkScore = 80;
      else if (brief.includes(tk)) tkScore = 50;
      else if (full.includes(tk)) tkScore = 30;
      else if (tk.length >= 2 && /[\u4e00-\u9fa5]/.test(tk) && isSubsequence(tk, title)) tkScore = 40;
      else if (tk.length >= 2 && /[\u4e00-\u9fa5]/.test(tk) && isSubsequence(tk, brief)) tkScore = 22;
      else if (tk.length >= 2 && /[\u4e00-\u9fa5]/.test(tk) && isSubsequence(tk, full)) tkScore = 12;
      else if (tk.length >= 3 && /^[a-z0-9]+$/.test(tk)) {
        for (const w of fullWords) {
          if (levenshtein(tk, w) <= 1) { tkScore = 15; break; }
        }
      }
      if (tkScore === 0) return 0;
      score += tkScore;
    }
    return score;
  }

  /* ===== Filters, Progress & DOM Sync ===== */
  const selectedTypes = new Set();
  let selectedSource = "all";
  let filterNote = false;
  let filterMine = false;

  function cardHasMyMarks(card) {
    const id = card.dataset.id;
    if (state.starred && state.starred[id]) return true;
    if (state.memos && state.memos[id]) return true;
    if (card.querySelector("mark.u-hl, span.u-cloze, span.u-ff, span.u-tc")) return true;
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

  function applyFilters() {
    const q = (document.getElementById("search-input")?.value || "").trim();
    const clearBtn = document.getElementById("search-clear");
    if (clearBtn) clearBtn.classList.toggle("show", q.length > 0);
    const statusBar = document.getElementById("search-status-bar");
    const statusTxt = document.getElementById("search-status-text");

    let totalActive = 0;
    let shown = 0;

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
        if (ok && filterNote && card.dataset.note !== "1") ok = false;
        if (ok && filterMine && !cardHasMyMarks(card)) ok = false;
        if (ok && q) {
          if (scoreCardMatch(card, q) === 0) ok = false;
        }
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

    const mc = document.getElementById("match-count");
    if (mc) mc.textContent = "显示 " + shown + " / " + totalActive + " 条";
    if (statusBar && statusTxt) {
      if (q) {
        statusBar.classList.add("show");
        statusTxt.textContent = "智能模糊搜索「" + q + "」：命中 " + shown + " 条相关考点";
      } else {
        statusBar.classList.remove("show");
      }
    }
    const emptyEl = document.getElementById("empty-state");
    if (emptyEl) emptyEl.classList.toggle("show", shown === 0);
  }

  function clearAllFilters() {
    selectedTypes.clear();
    selectedSource = "all";
    filterNote = false;
    filterMine = false;
    const si = document.getElementById("search-input");
    if (si) si.value = "";
    syncTypePills();
    document.querySelectorAll("#source-pills .pill").forEach((p) => p.classList.toggle("active", p.dataset.sourceFilter === "all"));
    document.querySelectorAll("#attr-pills .pill").forEach((p) => p.classList.remove("active"));
    applyFilters();
  }

  function jumpToCard(cid) {
    if (activeView !== "study") switchView("study");
    const card = document.getElementById("card-" + cid);
    if (!card) return;
    if (card.dataset.userHidden === "1") {
      state.hidden = (state.hidden || []).filter((x) => x !== cid);
      delete card.dataset.userHidden;
      safeSaveState();
    }
    if (card.style.display === "none") clearAllFilters();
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
    applySidebarWrap(!!state.sidebarWrap);

    // Mount custom cards
    document.querySelectorAll('.card[data-custom="1"]').forEach((c) => c.remove());
    (state.customCards || []).forEach((c) => {
      const ch = document.getElementById(c.ch);
      const list = ch ? ch.querySelector(".card-list") : null;
      if (list) list.appendChild(buildCustomCardElement(c));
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

    updateProgress();
    syncQuizBadges();
    applyFilters();
  }

  /* ===== Selection Popover (Card Reading Mode) ===== */
  function getHighlightContainer(node) {
    const el = node && node.nodeType === 3 ? node.parentElement : node;
    return el ? el.closest(".brief-body, .detail-content, .summary-text, .tb-note-text") : null;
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

  function applyHighlightAction(action) {
    if (activeMarkTarget && document.body.contains(activeMarkTarget)) {
      const card = activeMarkTarget.closest(".card");
      if (!card) { activeMarkTarget = null; return false; }
      pushUndoSnapshot(card);
      if (action === "eraser" || action === "clear") {
        const p = activeMarkTarget.parentNode;
        while (activeMarkTarget.firstChild) p.insertBefore(activeMarkTarget.firstChild, activeMarkTarget);
        p.removeChild(activeMarkTarget);
        p.normalize();
        activeMarkTarget = null;
        saveCardEdits(card);
        showToast("已清除标注（Ctrl+Z 可撤回）");
        return true;
      }
      if (action === "kw" || action === "u-cloze") {
        const span = document.createElement("span");
        span.className = action;
        while (activeMarkTarget.firstChild) span.appendChild(activeMarkTarget.firstChild);
        activeMarkTarget.replaceWith(span);
      } else {
        activeMarkTarget.className = "u-hl " + action;
      }
      activeMarkTarget = null;
      saveCardEdits(card);
      showToast("已切换标注样式（Ctrl+Z 可撤回）");
      return true;
    }

    const sel = window.getSelection();
    if (!sel || sel.isCollapsed || sel.rangeCount === 0) return false;
    const range = sel.getRangeAt(0);
    const startBox = getHighlightContainer(range.startContainer);
    const endBox = getHighlightContainer(range.endContainer);
    if (!startBox || !endBox || startBox !== endBox) {
      showToast("请在同一个卡片正文或原文区域内划选文字");
      return false;
    }
    const card = startBox.closest(".card");
    if (!card) return false;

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
    if (!sb || sb.classList.contains("is-wrapped")) return;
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

  /* ===== Inline Quiz Engine (Merged Bank + 4 Mock Exams + Reset & Retry) ===== */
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
      const msg = quizMode === "wrong" && !(state.wrongQs || []).length
        ? "当前错题本为空，太棒了！可以切换具体章节、自测卷或尝试全书随机抽测。"
        : "当前筛选条件下没有匹配的题目，请调整上方题型或来源筛选。";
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
        : (CH_NAMES[quizMode] || (quizMode === "wrong" ? "错题本重刷" : "全书随机抽测"));
      stage.innerHTML =
        '<div class="quiz-summary">' +
          '<div style="font-size:13px;color:var(--muted);">' + escapeHtml(modeTitle) + '</div>' +
          '<div class="quiz-score-big">' + correctNow + " / " + quizList.length + "（" + pct + "%）</div>" +
          '<p style="font-size:13px;color:var(--muted);margin:0 0 14px;">' + (pct === 100 ? "全部答对！本组知识点掌握非常扎实。" : "错题已自动收入“错题本重刷”，可随时针对薄弱点回看。" + (isMock ? " 下方还有本卷简答题参考答案可供核对。" : "")) + '</p>' +
          '<div style="display:flex;gap:8px;justify-content:center;flex-wrap:wrap;">' +
            '<button type="button" class="btn-primary" id="quiz-again-btn">🔄 再测一次</button>' +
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

    stage.innerHTML =
      '<div class="quiz-q-card">' +
        '<div class="q-badge-row">' +
          '<span class="q-kind-badge q-kind-' + kind + '">' + kindLabel + '</span>' +
          '<span class="q-src-badge">' + escapeHtml(srcLabel) + '</span>' +
        '</div>' +
        '<div class="quiz-q-head">' +
          '<p class="quiz-q-text">' + escapeHtml(q.q) + '</p>' +
          (quizAnswered ? '<button type="button" class="mini-btn" id="quiz-retry-one-btn" title="清除本题作答并重新选择">↺ 重做此题</button>' : '') +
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
    renderQuizStage();
  }

  /* ===== 3D Flip Flashcards Engine ===== */
  let fcList = [];
  let fcIdx = 0;

  function buildFlashcards(scope) {
    const all = Array.from(document.querySelectorAll(".card")).filter((c) => c.dataset.userHidden !== "1");
    if (scope === "all") fcList = all;
    else if (scope === "undone") fcList = all.filter((c) => !state.done[c.dataset.id]);
    else if (scope === "starred") fcList = all.filter((c) => !!state.starred[c.dataset.id]);
    else fcList = all.filter((c) => c.dataset.ch === scope);
    fcIdx = 0;
    renderFlashcard();
  }

  function renderFlashcard() {
    const front = document.getElementById("fc-front");
    const back = document.getElementById("fc-back");
    const cardEl = document.getElementById("fc-card");
    const counter = document.getElementById("fc-counter");
    const masterBtn = document.getElementById("fc-master-btn");
    if (!front || !back || !cardEl) return;
    cardEl.classList.remove("is-flipped");
    if (!fcList.length) {
      if (counter) counter.textContent = "0 / 0";
      front.innerHTML = '<p class="fc-q-title">当前筛选范围暂无闪卡</p><span class="fc-hint">请切换上方章节或范围</span>';
      back.innerHTML = "";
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
    if (masterBtn) masterBtn.textContent = isDone ? "✅ 已掌握（点击取消）" : "☑ 标为已掌握";
    front.innerHTML =
      '<span class="fc-corner">正面 · 考点提问</span>' +
      '<div class="fc-meta"><span>' + escapeHtml(chTitle) + '</span>' + (c.dataset.pages ? '<span class="tag tag-page">' + escapeHtml(c.dataset.pages) + '</span>' : '') + '</div>' +
      '<h3 class="fc-q-title">' + escapeHtml(title) + '</h3>' +
      '<span class="fc-hint">点击卡片任意位置或按 Space 翻面</span>';
    back.innerHTML =
      '<span class="fc-corner">背面 · 速背要点</span>' +
      '<div class="fc-meta" style="justify-content:flex-start;margin-top:10px;"><strong>' + escapeHtml(title) + '</strong></div>' +
      '<div class="fc-back-body">' + brief + '</div>' +
      (sum ? '<div class="fc-back-sum">💡 ' + sum + '</div>' : '') +
      '<div class="fc-back-foot">再次点击卡片翻回正面</div>';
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
    applyStateToDOM();
    tickClock();
    setInterval(tickClock, 1000);

    // Default collapse hub & mindmaps (independent per-chapter control)
    const hubEl = document.getElementById("memory-hub");
    const hubTog = document.getElementById("hub-toggle");
    if (hubEl && hubTog) { hubEl.classList.add("collapsed"); hubTog.textContent = "展开速查总舱 ▼"; }
    function syncGlobalMindmapBtn() {
      const btn = document.getElementById("mindmap-toggle-btn");
      if (!btn) return;
      const boxes = Array.from(document.querySelectorAll(".mindmap-box"));
      const allOpen = boxes.length > 0 && boxes.every((b) => !b.classList.contains("collapsed"));
      btn.classList.toggle("active", allOpen);
      btn.textContent = allOpen ? "🧠 收起导图" : "🧠 展开导图";
      btn.title = allOpen ? "一键收起全部章节导图" : "一键展开全部章节导图";
    }
    document.querySelectorAll(".mindmap-box").forEach((box) => {
      box.classList.add("collapsed");
      const b = box.querySelector(".mm-toggle-btn");
      if (b) b.textContent = "展开导图 ▼";
    });
    syncGlobalMindmapBtn();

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
    window.addEventListener("resize", updateTopbarHeightVar);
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
        document.body.classList.toggle("sidebar-collapsed");
      }
      hideNavTooltip();
    });
    document.getElementById("sidebar-wrap-btn")?.addEventListener("click", () => {
      applySidebarWrap(!state.sidebarWrap);
      safeSaveState();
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
        if (activeView !== "study") switchView("study");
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

    // Reading mode & study toolbar buttons
    document.getElementById("mode-brief-btn")?.addEventListener("click", () => setGlobalReadingMode("brief"));
    document.getElementById("mode-full-btn")?.addEventListener("click", () => setGlobalReadingMode("full"));
    document.getElementById("mask-btn")?.addEventListener("click", (e) => {
      const on = document.body.classList.toggle("mode-mask");
      e.currentTarget.classList.toggle("active", on);
      if (!on) document.querySelectorAll(".revealed").forEach((el) => el.classList.remove("revealed"));
    });
    document.getElementById("blind-btn")?.addEventListener("click", (e) => {
      globalBlind = !globalBlind;
      e.currentTarget.classList.toggle("active", globalBlind);
      document.querySelectorAll(".card").forEach((card) => applyInPlaceBlind(card, globalBlind));
      showToast(globalBlind ? "已开启全页原位盲背（点击任意条目逐条核对）" : "已退出全页盲背");
    });
    document.getElementById("summary-toggle-btn")?.addEventListener("click", (e) => {
      const on = document.body.classList.toggle("show-summaries");
      e.currentTarget.classList.toggle("active", on);
    });
    document.getElementById("mindmap-toggle-btn")?.addEventListener("click", () => {
      const boxes = Array.from(document.querySelectorAll(".mindmap-box"));
      const anyCollapsed = boxes.some((b) => b.classList.contains("collapsed"));
      boxes.forEach((box) => {
        box.classList.toggle("collapsed", !anyCollapsed);
        const b = box.querySelector(".mm-toggle-btn");
        if (b) b.textContent = anyCollapsed ? "收起导图 ▲" : "展开导图 ▼";
      });
      syncGlobalMindmapBtn();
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
    document.getElementById("attr-pills")?.addEventListener("click", (e) => {
      const btn = e.target.closest(".pill[data-attr]");
      if (!btn) return;
      if (btn.dataset.attr === "note") { filterNote = !filterNote; btn.classList.toggle("active", filterNote); }
      if (btn.dataset.attr === "mine") { filterMine = !filterMine; btn.classList.toggle("active", filterMine); }
      applyFilters();
    });
    const searchInput = document.getElementById("search-input");
    searchInput?.addEventListener("input", applyFilters);
    document.getElementById("search-clear")?.addEventListener("click", () => { if (searchInput) searchInput.value = ""; applyFilters(); });
    document.getElementById("search-status-clear")?.addEventListener("click", () => { if (searchInput) searchInput.value = ""; applyFilters(); });
    document.getElementById("empty-reset-btn")?.addEventListener("click", clearAllFilters);

    // Hub tabs & collapse
    hubTog?.addEventListener("click", () => {
      const collapsed = hubEl.classList.toggle("collapsed");
      hubTog.textContent = collapsed ? "展开速查总舱 ▼" : "收起速查总舱 ▲";
    });
    document.querySelectorAll(".hub-tab[data-pane]").forEach((tab) => {
      tab.addEventListener("click", () => {
        document.querySelectorAll(".hub-tab").forEach((x) => x.classList.remove("active"));
        tab.classList.add("active");
        document.querySelectorAll(".hub-pane").forEach((p) => p.classList.toggle("active", p.id === "pane-" + tab.dataset.pane));
        if (hubEl.classList.contains("collapsed")) {
          hubEl.classList.remove("collapsed");
          if (hubTog) hubTog.textContent = "收起速查总舱 ▲";
        }
      });
    });
    document.getElementById("toggle-all-mnem")?.addEventListener("click", () => {
      const cards = Array.from(document.querySelectorAll(".mnem-card"));
      const anyClosed = cards.some((c) => !c.classList.contains("open"));
      cards.forEach((c) => c.classList.toggle("open", anyClosed));
    });
    hubEl?.addEventListener("click", (e) => {
      const jl = e.target.closest(".jump-card-link[data-jump]");
      if (jl) { e.preventDefault(); jumpToCard(jl.dataset.jump); }
    });

    // Chapters delegated clicks
    const root = document.getElementById("chapters-root");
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
        const col = box.classList.toggle("collapsed");
        mmTog.textContent = col ? "展开导图 ▼" : "收起导图 ▲";
        syncGlobalMindmapBtn();
        return;
      }
      const mmExpAll = e.target.closest(".mm-expand-all-btn");
      if (mmExpAll) {
        const box = mmExpAll.closest(".mindmap-box");
        const items = Array.from(box.querySelectorAll(".mm-item"));
        const anyClosed = items.some((i) => !i.classList.contains("expanded"));
        items.forEach((i) => i.classList.toggle("expanded", anyClosed));
        return;
      }
      const mmNode = e.target.closest(".mm-node");
      if (mmNode) {
        mmNode.closest(".mm-item")?.classList.toggle("expanded");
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

      // Cloze reveal click
      if (document.body.classList.contains("mode-mask")) {
        const masked = e.target.closest(".u-cloze, mark.u-hl" + (document.body.classList.contains("builtin-cloze-off") ? "" : ", .kw"));
        if (masked) { masked.classList.toggle("revealed"); return; }
      }

      // Card title collapse
      const titleEl = e.target.closest(".card-title");
      if (titleEl) {
        titleEl.closest(".card")?.classList.toggle("is-collapsed");
        return;
      }

      // Card existing mark popover
      const mark = e.target.closest("mark.u-hl");
      if (mark) {
        const sel = window.getSelection();
        if (!sel || sel.isCollapsed) {
          e.stopPropagation();
          activeMarkTarget = mark;
          positionSelPopover(mark.getBoundingClientRect());
          return;
        }
      }

      const card = e.target.closest(".card");
      if (!card) return;
      const id = card.dataset.id;
      const actEl = e.target.closest("[data-action]");
      if (!actEl) return;
      const act = actEl.dataset.action;

      if (act === "blind") {
        applyInPlaceBlind(card, !card.classList.contains("is-blind"));
      } else if (act === "peek") {
        const isGlobalFull = document.body.classList.contains("mode-full");
        if (isGlobalFull) {
          card.classList.remove("force-open");
          card.classList.toggle("force-close");
        } else {
          card.classList.remove("force-close");
          card.classList.toggle("force-open");
        }
        syncCardPeekBtn(card);
        if (card.classList.contains("is-blind")) applyInPlaceBlind(card, true);
      } else if (act === "viz") {
        const on = card.classList.toggle("show-viz");
        actEl.classList.toggle("active", on);
      } else if (act === "summary") {
        const on = card.classList.toggle("show-summary");
        actEl.classList.toggle("active", on);
      } else if (act === "star") {
        if (state.starred[id]) delete state.starred[id];
        else state.starred[id] = true;
        actEl.textContent = state.starred[id] ? "★" : "☆";
        actEl.classList.toggle("starred", !!state.starred[id]);
        safeSaveState();
        if (filterMine) applyFilters();
      } else if (act === "edit") {
        openStructuredEditModal(card);
      } else if (act === "memo") {
        const box = card.querySelector(".user-memo-box");
        if (box) {
          box.hidden = !box.hidden;
          actEl.classList.toggle("active", !box.hidden);
          if (!box.hidden) box.querySelector(".user-memo-editor")?.focus();
        }
      } else if (act === "clear-memo") {
        const ed = card.querySelector(".user-memo-editor");
        const box = card.querySelector(".user-memo-box");
        if (ed) ed.textContent = "";
        delete state.memos[id];
        safeSaveState();
        if (box) box.hidden = true;
        card.querySelector(".memo-btn")?.classList.remove("active");
        if (filterMine) applyFilters();
      } else if (act === "delete") {
        if (card.dataset.custom === "1") {
          const removed = (state.customCards || []).find((x) => x.id === id);
          state.customCards = (state.customCards || []).filter((x) => x.id !== id);
          card.remove();
          safeSaveState();
          updateProgress();
          applyFilters();
          showToast("已删除自定义卡片", () => {
            if (removed) { state.customCards.push(removed); safeSaveState(); applyStateToDOM(); }
          });
        } else {
          if (!state.hidden.includes(id)) state.hidden.push(id);
          card.dataset.userHidden = "1";
          safeSaveState();
          updateProgress();
          applyFilters();
          updateHiddenInfo();
          showToast("已隐藏该卡片（可在备份弹窗恢复）", () => {
            state.hidden = state.hidden.filter((x) => x !== id);
            delete card.dataset.userHidden;
            safeSaveState();
            updateProgress();
            applyFilters();
            updateHiddenInfo();
          });
        }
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
        if (!e.target.closest("mark.u-hl")) activeMarkTarget = null;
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
      if (editingCardRef.classList.contains("is-blind")) applyInPlaceBlind(editingCardRef, true);
      closeModal("edit-card-modal");
      editingCardRef = null;
      showToast("已恢复该卡片原版内容（Ctrl+Z 可撤回）");
    });

    // Quiz bindings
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
      const open = item.classList.toggle("open");
      btn.textContent = open ? "🙈 收起答案" : "👁 查看参考答案";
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
      const jp = e.target.closest("[data-quiz-jump]");
      if (jp) { jumpToCard(jp.dataset.quizJump); return; }
      if (e.target.closest("#quiz-again-btn")) { startQuiz(quizMode); return; }
      if (e.target.closest("#quiz-go-wrong-btn")) { startQuiz("wrong"); return; }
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
    fcCardEl?.addEventListener("click", (e) => {
      if (e.target.closest("a, button")) return;
      fcCardEl.classList.toggle("is-flipped");
    });
    document.getElementById("fc-prev-btn")?.addEventListener("click", () => {
      if (!fcList.length) return;
      fcIdx = (fcIdx - 1 + fcList.length) % fcList.length;
      renderFlashcard();
    });
    document.getElementById("fc-next-btn")?.addEventListener("click", () => {
      if (!fcList.length) return;
      fcIdx = (fcIdx + 1) % fcList.length;
      renderFlashcard();
    });
    document.getElementById("fc-master-btn")?.addEventListener("click", () => {
      const c = fcList[fcIdx];
      if (!c) return;
      const id = c.dataset.id;
      if (state.done[id]) delete state.done[id];
      else state.done[id] = true;
      safeSaveState();
      applyStateToDOM();
      renderFlashcard();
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
      const ids = new Set((state.customCards || []).map((c) => c.id));
      (parsed.customCards || []).forEach((c) => {
        if (c && c.id && !ids.has(c.id)) { state.customCards.push(c); ids.add(c.id); }
      });
      if (parsed.fontScale) state.fontScale = parsed.fontScale;
      if (parsed.theme) state.theme = parsed.theme;
      if (parsed.fontFamily) state.fontFamily = parsed.fontFamily;
      if (typeof parsed.onlineFonts === "boolean") state.onlineFonts = parsed.onlineFonts;
      if (parsed.sidebarWidth) state.sidebarWidth = parsed.sidebarWidth;
      if (typeof parsed.sidebarWrap === "boolean") state.sidebarWrap = parsed.sidebarWrap;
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
      const clone = document.documentElement.cloneNode(true);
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
      state = Object.assign({}, DEFAULT_STATE);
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
      if ((e.ctrlKey || e.metaKey) && !e.shiftKey && e.key.toLowerCase() === "z" && !isEditable && undoStack.length > 0) {
        e.preventDefault();
        performUndo();
        return;
      }
      if (activeView === "flashcard" && !isEditable && !document.querySelector(".modal-backdrop.open")) {
        if (e.key === " " || e.code === "Space") { e.preventDefault(); fcCardEl?.classList.toggle("is-flipped"); }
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

    // Scroll-spy & silky back-to-top ring
    const bttBtn = document.getElementById("back-to-top");
    const bttRing = document.getElementById("btt-ring-fg");
    const RING_CIRC = 125.66;
    const chSections = Array.from(document.querySelectorAll(".chapter"));
    const allNavLinks = Array.from(document.querySelectorAll(".nav-link"));
    let scrollTick = false;
    function onScrollUpdate() {
      scrollTick = false;
      const scrollTop = window.scrollY || document.documentElement.scrollTop || 0;
      const docH = Math.max(1, document.documentElement.scrollHeight - window.innerHeight);
      const ratio = Math.max(0, Math.min(1, scrollTop / docH));
      bttBtn?.classList.toggle("show", scrollTop > 220);
      if (bttRing) bttRing.style.strokeDashoffset = (RING_CIRC * (1 - ratio)).toFixed(2);
      if (activeView === "study") {
        let activeHref = "";
        if (hubEl && hubEl.getBoundingClientRect().top <= 180) activeHref = "#memory-hub";
        for (let i = 0; i < chSections.length; i++) {
          if (chSections[i].style.display === "none") continue;
          if (chSections[i].getBoundingClientRect().top <= 180) activeHref = "#" + chSections[i].id;
          else break;
        }
        if (activeHref) {
          allNavLinks.forEach((a) => a.classList.toggle("active", a.getAttribute("href") === activeHref));
        }
      }
    }
    window.addEventListener("scroll", () => {
      if (!scrollTick) { scrollTick = true; requestAnimationFrame(onScrollUpdate); }
    }, { passive: true });
    bttBtn?.addEventListener("click", () => {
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
