# -*- coding: utf-8 -*-
"""Unified interactive JS engine — cohesive expandable cards with inline diagrams & animations."""

APP_JS = r"""
(function() {
  'use strict';

  const STORAGE_KEY = 'icn_review_guide_v3_state';
  const CIRCLE_NUMS = ['①','②','③','④','⑤','⑥','⑦','⑧','⑨','⑩','⑪','⑫'];

  function safeLoad() {
    try {
      const raw = window.localStorage.getItem(STORAGE_KEY);
      if (raw) return JSON.parse(raw);
      // Auto-migrate from v2 localStorage if present
      const v2 = window.localStorage.getItem('icn_review_guide_v2_state');
      if (v2) {
        const parsed = JSON.parse(v2);
        return {
          theme: parsed.theme, fontScale: parsed.fontScale,
          mastered: parsed.mastered || {}, starred: parsed.starred || {},
          notes: parsed.notes || {}, cardEdits: parsed.cardEdits || {},
          customCards: parsed.customCards || [], wrongQuizIds: parsed.wrongQuizIds || {},
          paperDrafts: parsed.paperDrafts || {}, paperScores: parsed.paperScores || {},
        };
      }
    } catch (e) {}
    if (window.__EXPORTED_STATE__) return window.__EXPORTED_STATE__;
    return {};
  }
  function safeSave() {
    try {
      window.localStorage.setItem(STORAGE_KEY, JSON.stringify(state));
    } catch (e) {}
  }

  const saved = safeLoad();
  const DARK_THEMES = new Set(['tokyo-night', 'kanagawa', 'rosepine-moon', 'flexoki-dark']);
  const LEGACY_THEME_MAP = {
    'rosepine': 'crimson', 'everforest-light': 'vitesse-light',
    'catppuccin-latte': 'aurora-mist', 'nord': 'aurora-mist',
    'catppuccin-mocha': 'tokyo-night', 'everforest-dark': 'kanagawa',
  };

  const state = Object.assign({
    theme: 'crimson',
    lastLightTheme: 'crimson',
    lastDarkTheme: 'tokyo-night',
    ambientBg: true,
    fontScale: 1,
    activeTab: 'study',      // 'study' | 'practice' | 'papers'
    practiceSub: 'quiz',     // 'quiz' | 'flashcards'
    activeChapter: 'ch1',
    selectedQtypes: [],
    sourceFilter: 'all',
    search: '',
    globalDetail: false,
    globalCloze: false,
    globalBlind: false,
    builtinClozeEnabled: true,
    dockOpen: false,
    dockTab: 'confusion',
    mmOpen: false,
    sidebarOpen: true,
    topbarCompact: false,
    structOpenChs: { ch1: true, ch2: true, ch3: false, ch4: false, ch5: false },
    mmExpandedGroups: {},
    mmExpandedNodes: {},
    collapsedCards: {},      // cid -> true when collapsed
    collapsedVisuals: {},    // cid -> true when visual sub-block collapsed
    mastered: {},
    starred: {},
    notes: {},
    cardEdits: {},
    labHighlights: {},
    customCards: [],
    wrongQuizIds: {},
    paperDrafts: {},
    paperScores: {},
    activePaper: 0,
  }, saved);

  const localCardState = {}; // cid -> { detail, cloze, blind, note, edit, carIdx }
  let activeQuizMode = 'all';
  let activeQuizList = [];
  let quizUserAns = {};
  let fcFilter = 'all';
  let fcList = FLASHCARDS.slice();
  let fcIdx = 0;
  let paperTimerId = null;
  let paperSecLeft = 120 * 60;
  let paperTimerRunning = false;
  let confirmCallback = null;

  function $(sel, root) { return (root || document).querySelector(sel); }
  function $$(sel, root) { return Array.from((root || document).querySelectorAll(sel)); }
  function escHtml(s) {
    return String(s == null ? '' : s)
      .replace(/&/g, '&amp;').replace(/</g, '&lt;')
      .replace(/>/g, '&gt;').replace(/"/g, '&quot;');
  }
  function showToast(msg) {
    const el = $('#appToast');
    if (!el) return;
    el.textContent = msg;
    el.classList.add('show');
    clearTimeout(showToast._t);
    showToast._t = setTimeout(() => el.classList.remove('show'), 2500);
  }
  function openConfirm(title, body, onOk) {
    $('#confirmTitle').textContent = title;
    $('#confirmBody').textContent = body;
    confirmCallback = onOk;
    $('#confirmModal').classList.add('open');
  }
  function closeConfirm() {
    $('#confirmModal').classList.remove('open');
    confirmCallback = null;
  }

  function renderMath(html) {
    return String(html || '').replace(/\$([^$]+)\$/g, (_, expr) => {
      let s = expr
        .replace(/\\text\{([^}]+)\}/g, '$1')
        .replace(/\\mathbf\{([^}]+)\}/g, '<strong>$1</strong>')
        .replace(/\\log_2/g, 'log<sub>2</sub>')
        .replace(/\\ge/g, '≥').replace(/\\le/g, '≤')
        .replace(/\\to/g, '→').replace(/\\infty/g, '∞')
        .replace(/\\approx/g, '≈').replace(/\\Omega/g, 'Ω').replace(/\\mu/g, 'μ')
        .replace(/\\\|/g, '‖').replace(/\\;/g, ' ').replace(/\\,/g, '')
        .replace(/([A-Za-z0-9])\^\{([^}]+)\}/g, '$1<sup>$2</sup>')
        .replace(/([A-Za-z0-9])\^([A-Za-z0-9\-]+)/g, '$1<sup>$2</sup>')
        .replace(/([A-Za-z0-9])_\{([^}]+)\}/g, '$1<sub>$2</sub>')
        .replace(/([A-Za-z0-9])_([A-Za-z0-9]+)/g, '$1<sub>$2</sub>');
      return '<span style="font-family:var(--font-mono);font-weight:700;">' + s + '</span>';
    });
  }

  function getAllCards() { return CARDS_DATA.concat(state.customCards || []); }
  function getEffectiveCard(card) {
    const ed = state.cardEdits[card.id];
    return ed ? Object.assign({}, card, ed) : card;
  }

  function applyTopbarCompact() {
    const tb = $('#appTopbar');
    const btn = $('#topbarToggleBtn');
    const compact = !!state.topbarCompact;
    if (tb) {
      const tr = $('.toolbar-right', tb);
      if (compact && tr) tr.scrollLeft = 0;
      tb.classList.toggle('is-compact', compact);
      // Force clean sticky-layer repaint on mobile browsers to prevent residual ghost bars
      void tb.offsetHeight;
    }
    if (btn) {
      btn.title = compact ? '展开顶栏工具条' : '收起顶栏工具条（精简单行）';
      btn.setAttribute('aria-expanded', String(!compact));
    }
    const cb = $('#settingTopbarCompact');
    if (cb) cb.checked = compact;
  }

  function enhanceSvgFrames(root) {
    const scope = root || document;
    $$('.svg-frame', scope).forEach(frame => {
      if (frame.dataset.svgEnhanced === '1') return;
      const svg = $('svg', frame);
      if (!svg) return;
      frame.dataset.svgEnhanced = '1';
      const vb = (svg.getAttribute('viewBox') || '').trim().split(/[\s,]+/).map(Number);
      const vbW = vb.length === 4 ? vb[2] : 0;
      const vbH = vb.length === 4 ? vb[3] : 0;
      const ratio = vbH > 0 ? vbW / vbH : 0;
      const isWide = vbW >= 620 || ratio >= 2.25;
      if (isWide) frame.classList.add('is-wide-svg');

      const bar = document.createElement('div');
      bar.className = 'svg-frame-bar';
      bar.innerHTML = `<span class="svg-scroll-hint">↔ 左右滑动 · 点图看大图</span><button type="button" class="svg-zoom-btn" data-svg-zoom="1">🔍 查看大图</button>`;

      const scroller = document.createElement('div');
      scroller.className = 'svg-scroll-inner';
      while (frame.firstChild) scroller.appendChild(frame.firstChild);
      frame.appendChild(bar);
      frame.appendChild(scroller);
    });
  }

  function applySettingsUi() {
    const builtinOn = state.builtinClozeEnabled !== false;
    document.documentElement.classList.toggle('builtin-cloze-off', !builtinOn);
    const cbCloze = $('#settingBuiltinCloze');
    if (cbCloze) cbCloze.checked = builtinOn;
    const cbCompact = $('#settingTopbarCompact');
    if (cbCompact) cbCompact.checked = !!state.topbarCompact;
    const cbSidebar = $('#settingSidebarOpen');
    if (cbSidebar) cbSidebar.checked = state.sidebarOpen !== false;
    const cbAmb = $('#settingAmbientBg');
    if (cbAmb) cbAmb.checked = state.ambientBg !== false;
  }

  function applyThemeAndFont() {
    if (LEGACY_THEME_MAP[state.theme]) state.theme = LEGACY_THEME_MAP[state.theme];
    const t = state.theme || 'crimson';
    const isDark = DARK_THEMES.has(t);
    if (isDark) state.lastDarkTheme = t;
    else state.lastLightTheme = t;
    document.documentElement.setAttribute('data-theme', t);
    document.documentElement.setAttribute('data-mode', isDark ? 'dark' : 'light');
    document.documentElement.classList.toggle('ambient-off', state.ambientBg === false);
    document.documentElement.style.setProperty('--font-scale', String(state.fontScale || 1));
    const sel = $('#themeSelect');
    if (sel) sel.value = t;
    const dn = $('#dayNightBtn');
    if (dn) {
      dn.textContent = isDark ? '☀️' : '🌙';
      dn.title = isDark ? '切换到白天护眼模式' : '切换到黑夜护眼模式';
    }
    const pct = $('#fontScaleLabel');
    if (pct) pct.textContent = Math.round((state.fontScale || 1) * 100) + '%';
    const cbAmb = $('#settingAmbientBg');
    if (cbAmb) cbAmb.checked = state.ambientBg !== false;
  }

  function updateMasteryPill() {
    const all = getAllCards();
    const done = all.filter(c => state.mastered[c.id]).length;
    const pill = $('#masteryPill');
    if (pill) pill.textContent = `✅ ${done}/${all.length}`;
  }

  function renderDrawers() {
    $('#masterDock').classList.toggle('open', !!state.dockOpen);
    $('#toggleDockBtn').classList.toggle('active', !!state.dockOpen);
    $$('.dock-tab', $('#masterDock')).forEach(btn => btn.classList.toggle('active', btn.dataset.dock === state.dockTab));
    $$('.dock-subpanel', $('#masterDock')).forEach(p => p.classList.toggle('active', p.dataset.dockPanel === state.dockTab));

    $('#mindmapDrawer').classList.toggle('open', !!state.mmOpen);
    $('#toggleMmBtn').classList.toggle('active', !!state.mmOpen);
    const lay = $('#studyLayout');
    if (lay) lay.classList.toggle('sidebar-hidden', state.sidebarOpen === false);
    const sbBtn = $('#toggleSidebarBtn');
    if (sbBtn) sbBtn.classList.toggle('active', state.sidebarOpen !== false);
    const cbSidebar = $('#settingSidebarOpen');
    if (cbSidebar) cbSidebar.checked = state.sidebarOpen !== false;
  }

  function switchMainTab(tabId) {
    state.activeTab = tabId;
    safeSave();
    $$('.nav-tab').forEach(b => b.classList.toggle('active', b.dataset.tab === tabId));
    $$('.view-pane').forEach(p => p.classList.toggle('active', p.id === 'pane-' + tabId));
    if (tabId === 'practice') renderPracticeTab();
    if (tabId === 'papers') renderPaperView();
  }

  function renderPracticeTab() {
    const isQuiz = state.practiceSub !== 'flashcards';
    $('#subQuizBtn').classList.toggle('active', isQuiz);
    $('#subFcBtn').classList.toggle('active', !isQuiz);
    $('#practiceQuizWrap').style.display = isQuiz ? 'block' : 'none';
    $('#practiceFcWrap').style.display = isQuiz ? 'none' : 'block';
    if (isQuiz) renderQuizView();
    else renderFlashcard();
  }

  // ===== Unified Control Deck =====
  function renderChapterRow() {
    const row = $('#chapterRow');
    const allCards = getAllCards();
    const items = CHAPTERS.map(ch => ({
      id: ch.id,
      label: `${ch.code} ${ch.name}`,
      wt: `${ch.weight} · ${allCards.filter(c => c.ch === ch.id).length}项`
    })).concat([{ id: 'all', label: '全部章节', wt: allCards.length + '项' }]);

    row.innerHTML = items.map(it => `
      <button type="button" class="ch-pill ${state.activeChapter === it.id ? 'active' : ''}" data-ch="${it.id}">
        <span>${escHtml(it.label)}</span>
        <span class="ch-wt">${escHtml(it.wt)}</span>
      </button>
    `).join('');
  }

  function renderFilterChips() {
    const qRow = $('#qtypeFilterRow');
    qRow.innerHTML =
      `<button type="button" class="chip ${state.selectedQtypes.length === 0 ? 'active' : ''}" data-qtype="all">全部题型</button>` +
      QTYPES.map(q => `
        <button type="button" class="chip ${state.selectedQtypes.includes(q.id) ? 'active' : ''}" data-qtype="${q.id}">
          ${escHtml(q.label)}
        </button>
      `).join('') +
      `<span style="width:1px;height:16px;background:var(--border);margin:0 3px;"></span>` +
      [
        { id: 'all', label: '全部' },
        { id: 'note', label: '✍️ 补充/差异', cls: 'note-chip' },
        { id: 'starred', label: '⭐ 收藏' },
        { id: 'unmastered', label: '⬜ 未掌握' },
      ].map(o => `<button type="button" class="chip ${o.cls || ''} ${state.sourceFilter === o.id ? 'active' : ''}" data-src="${o.id}">${o.label}</button>`).join('');

    const searchEl = $('#cardSearchInput');
    if (searchEl && searchEl.value !== (state.search || '')) searchEl.value = state.search || '';
  }

  // ===== Smart Fuzzy Search Engine (Multi-token, Subsequence, Typo Tolerance, Synonyms, Cross-Chapter) =====
  const SEARCH_SYNONYMS = {
    '485': ['rs485', 'rs-485', '差分'], 'rs485': ['485', '差分'],
    '232': ['rs232', 'rs-232'], 'rs232': ['232'],
    'csmacd': ['csma/cd', '冲突检测', '载波监听', '争用'], '冲突': ['csmacd', '碰撞', '退避'],
    'crc': ['循环冗余', '生成多项式', '模2除'], '循环冗余': ['crc'],
    'tdm': ['时分复用', 'stdm'], 'stdm': ['统计时分', 'tdm'], '复用': ['tdm', 'stdm', 'fdm'],
    'osi': ['七层', '参考模型', '物理层', '数据链路层'], '七层': ['osi'],
    'can': ['控制器局域网', '仲裁', '轿车', '差分'], '仲裁': ['can', '非破坏性', '优先级'],
    '网关': ['中央控制器', 'ta7v05', 'gateway'], '中央控制器': ['网关', 'ecu'],
    '大灯': ['灯光', '前灯光', '后灯光'], '刹车': ['abs', '防抱死', '制动'],
    '令牌': ['token', '令牌环', '令牌总线'], 'token': ['令牌'],
    'nrz': ['不归零'], 'rz': ['归零'], 'manchester': ['曼彻斯特'], '曼彻斯特': ['manchester'],
    '以太网': ['ethernet', '10/100', 'csma'], 'ethernet': ['以太网'],
    '现场总线': ['fcs', 'iec'], 'fcs': ['现场总线'],
  };

  function stripTagsNorm(s) {
    return String(s || '')
      .replace(/<[^>]+>/g, ' ')
      .toLowerCase()
      .replace(/[\u3000\s]+/g, ' ')
      .replace(/[\/\-—·,，。、；;：:（）()【】\[\]《》“”"']/g, '');
  }

  function editDist(a, b) {
    const m = a.length, n = b.length;
    if (Math.abs(m - n) > 2) return 99;
    let prev = new Array(n + 1);
    let curr = new Array(n + 1);
    for (let j = 0; j <= n; j++) prev[j] = j;
    for (let i = 1; i <= m; i++) {
      curr[0] = i;
      let rowMin = curr[0];
      for (let j = 1; j <= n; j++) {
        const cost = a[i - 1] === b[j - 1] ? 0 : 1;
        curr[j] = Math.min(prev[j] + 1, curr[j - 1] + 1, prev[j - 1] + cost);
        if (curr[j] < rowMin) rowMin = curr[j];
      }
      if (rowMin > 2) return 99;
      const tmp = prev; prev = curr; curr = tmp;
    }
    return prev[n];
  }

  function fuzzySubseqScore(tok, text) {
    if (!tok || !text) return 0;
    if (text.includes(tok)) return 100;
    // Ordered subsequence check (great for Chinese abbreviations like "非破坏仲裁", "曼特", "现总")
    if (tok.length >= 2) {
      let ti = 0, firstIdx = -1, lastIdx = -1;
      for (let i = 0; i < text.length && ti < tok.length; i++) {
        if (text[i] === tok[ti]) {
          if (firstIdx < 0) firstIdx = i;
          lastIdx = i;
          ti++;
        }
      }
      if (ti === tok.length) {
        const span = lastIdx - firstIdx + 1;
        // Require reasonably compact match window so random scattered chars don't false-match
        if (span <= Math.max(tok.length * 4, 14)) {
          return Math.max(35, Math.round(78 - (span - tok.length) * 3));
        }
      }
    }
    // Alphanumeric typo tolerance (e.g. "csmca", "profbus", "tokne", "modbs")
    if (/^[a-z0-9]{3,}$/.test(tok)) {
      const maxD = tok.length >= 6 ? 2 : 1;
      const words = text.match(/[a-z0-9]{2,}/g) || [];
      let best = 0;
      for (let i = 0; i < words.length; i++) {
        const d = editDist(tok, words[i]);
        if (d <= maxD) best = Math.max(best, d === 1 ? 66 : 45);
      }
      if (best > 0) return best;
    }
    return 0;
  }

  function scoreTokenInFields(tok, fields) {
    const candidates = [tok];
    if (SEARCH_SYNONYMS[tok]) SEARCH_SYNONYMS[tok].forEach(s => candidates.push(stripTagsNorm(s)));
    let best = 0;
    for (let ci = 0; ci < candidates.length; ci++) {
      const cand = candidates[ci];
      const synWeight = ci === 0 ? 1 : 0.85;
      for (let fi = 0; fi < fields.length; fi++) {
        const sc = fuzzySubseqScore(cand, fields[fi].text);
        if (sc > 0) best = Math.max(best, sc * fields[fi].w * synWeight);
      }
    }
    return best;
  }

  function scoreCardMatch(c, rawQuery) {
    const tokens = rawQuery.trim().toLowerCase().split(/[\s+]+/).map(stripTagsNorm).filter(Boolean);
    if (!tokens.length) return 1;
    const fields = [
      { text: stripTagsNorm(c.title), w: 3.0 },
      { text: stripTagsNorm((c.mindChips || []).join(' ') + ' ' + (c.ref || '')), w: 2.0 },
      { text: stripTagsNorm((c.points || []).join(' ') + ' ' + (c.mnemonic || '')), w: 1.5 },
      { text: stripTagsNorm((c.detail || '') + ' ' + (state.notes[c.id] || '')), w: 1.0 },
    ];
    let total = 0;
    for (let i = 0; i < tokens.length; i++) {
      const sc = scoreTokenInFields(tokens[i], fields);
      if (sc <= 0) return 0;
      total += sc;
    }
    return total;
  }

  function getFilteredCards() {
    const kw = (state.search || '').trim();
    const scored = [];
    getAllCards().map(getEffectiveCard).forEach(c => {
      // When searching, search across ALL chapters automatically!
      if (!kw && state.activeChapter !== 'all' && c.ch !== state.activeChapter) return;
      if (state.selectedQtypes.length > 0 && !state.selectedQtypes.includes(c.qtype)) return;
      if (state.sourceFilter === 'note' && c.source !== 'note') return;
      if (state.sourceFilter === 'starred' && !state.starred[c.id]) return;
      if (state.sourceFilter === 'unmastered' && state.mastered[c.id]) return;
      const sc = kw ? scoreCardMatch(c, kw) : 1;
      if (sc > 0) scored.push({ card: c, score: sc });
    });
    if (kw) scored.sort((a, b) => b.score - a.score);
    return scored.map(x => x.card);
  }

  // ===== 4-Level Expandable Mind Map (Inside Collapsible Drawer) =====
  function renderMindMap(cards) {
    const body = $('#mindmapBody');
    if (!cards.length) {
      body.innerHTML = '<div style="color:var(--text-3);font-size:13px;">当前筛选下暂无知识点。</div>';
      return;
    }
    const chObj = CHAPTERS.find(x => x.id === state.activeChapter);
    const rootTitle = chObj ? `${chObj.code} ${chObj.name}（${chObj.weight}）` : `全书考点导图（${cards.length} 项）`;
    const byQ = {};
    cards.forEach(c => { (byQ[c.qtype] = byQ[c.qtype] || []).push(c); });

    const groupsHtml = QTYPES.filter(q => byQ[q.id] && byQ[q.id].length).map(q => {
      const gKey = (state.activeChapter || 'all') + ':' + q.id;
      const gOpen = state.mmExpandedGroups[gKey] !== false;
      const nodesHtml = gOpen ? `<div class="mm-nodes">` + byQ[q.id].map(c => {
        const nOpen = !!state.mmExpandedNodes[c.id];
        const chips = (c.mindChips || []).map(ch => `<span class="mm-chip">${escHtml(ch)}</span>`).join('');
        return `
          <div class="mm-node">
            <div class="mm-node-row">
              <button type="button" class="mm-node-link" data-jump="${c.id}">
                ${state.mastered[c.id] ? '✅ ' : ''}${c.source === 'note' ? '✍️ ' : ''}${escHtml(c.title)}
              </button>
              ${chips ? `<button type="button" class="btn btn-sm btn-ghost" data-mm-node="${c.id}">${nOpen ? '收起关键词 ▴' : '关键词 ▾'}</button>` : ''}
            </div>
            ${nOpen && chips ? `<div class="mm-chips">${chips}</div>` : ''}
          </div>
        `;
      }).join('') + `</div>` : '';

      return `
        <div>
          <div class="mm-group-head" data-mm-group="${gKey}">
            <span>${gOpen ? '▾' : '▸'}</span>
            <span>${escHtml(q.label)}（${byQ[q.id].length} 项 · ${escHtml(q.score)}）</span>
          </div>
          ${nodesHtml}
        </div>
      `;
    }).join('');

    body.innerHTML = `<div class="mm-root">${escHtml(rootTitle)}</div><div class="mm-groups">${groupsHtml}</div>`;
  }

  // ===== Render Inline Diagram / Animation Block Directly Inside Card =====
  function renderVisualHtml(card, st) {
    const v = card.visual;
    if (!v) return '';
    const visCollapsed = !!state.collapsedVisuals[card.id];
    let inner = '';
    if (v.type === 'svg') {
      inner = (v.ids || []).map(idx => `<div class="svg-frame">${SVG_BANK[idx] || ''}</div>`).join('');
    } else if (v.type === 'lab') {
      inner = `<div class="card-lab-mount" data-lab-mount="${v.labId}" data-card-id="${card.id}"></div>`;
    } else if (v.type === 'combo') {
      inner = (v.svgIds || []).map(idx => `<div class="svg-frame">${SVG_BANK[idx] || ''}</div>`).join('') +
        `<div class="card-lab-mount" data-lab-mount="${v.labId}" data-card-id="${card.id}" style="margin-top:10px;"></div>`;
    } else if (v.type === 'car-gallery') {
      const labels = ['P75 总拓扑', 'P77 车身系统', 'P76 娱乐系统', 'P78 动力系统'];
      const cur = st.carIdx || 0;
      const tabs = labels.map((lb, i) => `<button type="button" class="btn btn-sm ${cur === i ? 'active' : ''}" data-car-svg="${card.id}:${i}">${lb}</button>`).join('');
      inner = `
        <div style="display:flex;flex-wrap:wrap;gap:6px;margin-bottom:8px;">${tabs}</div>
        <div class="car3d-mount" data-car3d-idx="${cur}" data-card-id="${card.id}"></div>
        <div style="font-size:11.5px;font-weight:700;color:var(--text-3);margin:2px 0 4px;">📐 考场手绘原版框图模板（对照上方立体图记忆，画图直接套用）：</div>
        <div class="svg-frame">${SVG_BANK[v.svgIds[cur]] || ''}</div>
        <div class="card-lab-mount" data-lab-mount="${v.labId}" data-card-id="${card.id}" style="margin-top:10px;"></div>
      `;
    }
    return `
      <div class="inline-visual ${visCollapsed ? 'vis-collapsed' : ''}">
        <div class="inline-visual-head" data-toggle-vis="${card.id}">
          <span>📊 ${escHtml(v.title || '结构图解与交互演示')}</span>
          <span style="font-size:12px;color:var(--text-3);">${visCollapsed ? '展开图解 ▾' : '收起图解 ▴'}</span>
        </div>
        <div class="inline-visual-body">${inner}</div>
      </div>
    `;
  }


  // ===== Left Overall Course Structure Tree =====
  let activeSpyCardId = null;
  function renderStructTree() {
    const tree = $('#structTree');
    if (!tree) return;
    const all = getAllCards().map(getEffectiveCard);
    tree.innerHTML = CHAPTERS.map(ch => {
      const chCards = all.filter(c => c.ch === ch.id);
      const isCurCh = state.activeChapter === ch.id;
      const isOpen = state.structOpenChs[ch.id] !== undefined ? !!state.structOpenChs[ch.id] : isCurCh;
      const doneCnt = chCards.filter(c => state.mastered[c.id]).length;
      const itemsHtml = isOpen ? `<div class="struct-items">` + chCards.map(c => `
        <button type="button" class="struct-item ${state.mastered[c.id] ? 'done' : ''} ${activeSpyCardId === c.id ? 'active' : ''}" data-tree-jump="${c.id}" data-tree-ch="${ch.id}" title="${escHtml(c.title)}">
          <span class="struct-dot"></span>
          <span class="struct-item-txt">${escHtml(c.title)}</span>
        </button>
      `).join('') + `</div>` : '';
      return `
        <div class="struct-ch">
          <button type="button" class="struct-ch-btn ${isCurCh ? 'active' : ''}" data-tree-toggle="${ch.id}">
            <span>${isOpen ? '▾' : '▸'} ${escHtml(ch.code)} ${escHtml(ch.name)}</span>
            <span class="struct-ch-wt">${doneCnt}/${chCards.length}</span>
          </button>
          ${itemsHtml}
        </div>
      `;
    }).join('');
  }

  let scrollTopRaf = null;
  function smoothScrollToTop() {
    if (scrollTopRaf) cancelAnimationFrame(scrollTopRaf);
    const startY = window.scrollY || document.documentElement.scrollTop || 0;
    if (startY <= 0) return;
    const htmlEl = document.documentElement;
    const prevBehavior = htmlEl.style.scrollBehavior;
    htmlEl.style.scrollBehavior = 'auto';
    const dur = Math.min(220, Math.max(120, startY * 0.08));
    const t0 = performance.now();
    const easeOutExpo = t => (t >= 1 ? 1 : 1 - Math.pow(2, -9 * t));
    function step(now) {
      const p = Math.min(1, Math.max(0.08, (now - t0) / dur));
      window.scrollTo(0, Math.round(startY * (1 - easeOutExpo(p))));
      if (p < 1) {
        scrollTopRaf = requestAnimationFrame(step);
      } else {
        window.scrollTo(0, 0);
        htmlEl.style.scrollBehavior = prevBehavior;
        scrollTopRaf = null;
      }
    }
    step(t0);
  }

  // ===== Render Unified Accordion Study Cards =====
  function renderStudyContent() {
    const cards = getFilteredCards();
    renderMindMap(cards);
    renderStructTree();

    // Update expand/collapse-all button label
    const allCollapsed = cards.length > 0 && cards.every(c => state.collapsedCards[c.id]);
    const expBtn = $('#toggleAllCardsBtn');
    if (expBtn) expBtn.textContent = allCollapsed ? '展开全部考点' : '收起全部考点';

    const list = $('#cardsList');
    if (!cards.length) {
      list.innerHTML = `<div class="study-card" style="text-align:center;padding:34px 20px;color:var(--text-3);">没有匹配的知识点，试试清空搜索或切换章节/筛选条件。</div>`;
      return;
    }

    const qMap = {};
    QTYPES.forEach(q => { qMap[q.id] = q.label; });

    const kwActive = (state.search || '').trim();
    const searchBanner = kwActive
      ? `<div class="search-status-bar"><span>🔍 全书模糊搜索「${escHtml(kwActive)}」：找到 ${cards.length} 个相关考点（按匹配度排序）</span><button type="button" class="btn btn-sm" id="clearSearchBtn">清空搜索</button></div>`
      : '';

    list.innerHTML = searchBanner + cards.map(c => {
      const st = localCardState[c.id] || {};
      const isCollapsed = !!state.collapsedCards[c.id];
      const showDetail = st.detail !== undefined ? st.detail : state.globalDetail;
      const clozeOn = st.cloze !== undefined ? st.cloze : state.globalCloze;
      const blindOn = st.blind !== undefined ? st.blind : state.globalBlind;
      const isMastered = !!state.mastered[c.id];
      const isStarred = !!state.starred[c.id];
      const isCustom = String(c.id).startsWith('custom-');
      const noteText = state.notes[c.id] || '';
      const isEdit = !!st.edit;

      const pointsHtml = (c.points || []).map((pt, idx) => `
        <div class="pt-row" data-pt-idx="${idx}">
          <span class="pt-num">${CIRCLE_NUMS[idx] || (idx + 1)}</span>
          <div class="pt-text" ${isEdit ? 'contenteditable="true"' : ''} data-edit-pt="${idx}">${renderMath(pt)}</div>
          <div class="pt-blank">
            <span class="pt-blank-line"></span>
            <span>点击展开核对</span>
          </div>
          ${isEdit ? `
            <span class="pt-edit-ctrls">
              <button type="button" class="pt-edit-btn" data-pt-move="${idx}:-1" title="上移">↑</button>
              <button type="button" class="pt-edit-btn" data-pt-move="${idx}:1" title="下移">↓</button>
              <button type="button" class="pt-edit-btn del" data-pt-del="${idx}" title="删除本条要点">✕</button>
            </span>
          ` : ''}
        </div>
      `).join('');

      const visTag = c.visual ? (c.visual.type === 'lab' || c.visual.labId ? '🧪 含交互动画' : '📊 含结构图') : '';

      return `
        <article class="study-card ${isCollapsed ? 'collapsed' : ''} ${isEdit ? 'is-editing' : ''} ${c.source === 'note' ? 'is-note' : ''} ${isMastered ? 'is-mastered' : ''} ${showDetail ? 'show-detail' : ''} ${clozeOn ? 'cloze-on' : ''} ${blindOn ? 'blind-on' : ''} ${st.note || noteText ? 'show-note' : ''}" id="card-${c.id}" data-card-id="${c.id}">
          <div class="card-head" data-toggle-card="${c.id}">
            <div class="card-head-main">
              <div class="card-badges">
                <span class="badge badge-qtype">${escHtml(qMap[c.qtype] || c.qtype)}</span>
                ${c.freq ? `<span class="badge badge-freq">${escHtml(c.freq)}</span>` : ''}
                ${c.source === 'note' ? `<span class="badge badge-note">✍️ 补充/差异</span>` : ''}
                ${visTag ? `<span class="badge badge-vis">${visTag}</span>` : ''}
                <span class="badge badge-ref">${escHtml(c.ref || '')}</span>
              </div>
              <h3 class="card-title" ${isEdit ? 'contenteditable="true"' : ''} data-edit-title="1">${escHtml(c.title)}</h3>
            </div>
            <div class="card-head-right">
              <button type="button" class="btn btn-sm ${isStarred ? 'active' : ''}" data-act="star" title="收藏">${isStarred ? '⭐' : '☆'}</button>
              <button type="button" class="btn btn-sm ${isMastered ? 'active' : ''}" data-act="master" title="标记掌握">${isMastered ? '✅' : '⬜'}</button>
              <span class="chevron" title="展开或收缩">▾</span>
            </div>
          </div>

          <div class="card-body">
            <div class="card-tools">
              <button type="button" class="btn btn-sm ${showDetail ? 'active' : ''}" data-act="detail">${showDetail ? '📖 完整原文' : '⚡ 速背要点'}</button>
              <button type="button" class="btn btn-sm ${clozeOn ? 'active' : ''}" data-act="cloze">🔍 挖空</button>
              <button type="button" class="btn btn-sm ${blindOn ? 'active' : ''}" data-act="blind">🙈 盲背</button>
              <button type="button" class="btn btn-sm ${st.note ? 'active' : ''}" data-act="note">📝 批注</button>
              <button type="button" class="btn btn-sm ${isEdit ? 'active' : ''}" data-act="edit">${isEdit ? '💾 保存' : '✏️ 编辑'}</button>
              ${isCustom ? `<button type="button" class="btn btn-sm" style="color:var(--err);" data-act="del">🗑️ 删除</button>` : ''}
            </div>

            ${isEdit ? `<div class="edit-mode-banner"><span>✏️ 编辑模式：选中文字可设/删挖空，光标点入挖空可直接移除，点「保存」生效。</span><div class="edit-cloze-bar"><button type="button" class="btn btn-sm btn-primary" data-edit-act="make-cloze" title="将当前选中的文字设为挖空">🕳️ 设为挖空</button><button type="button" class="btn btn-sm" data-edit-act="remove-cloze" title="移除当前选区或光标所在处的挖空（保留文字）">🧹 移除挖空</button><button type="button" class="btn btn-sm" data-edit-act="clear-all-cloze" title="移除本卡片内全部挖空（保留文字）">🗑️ 清空本卡挖空</button>${!isCustom && state.cardEdits[c.id] ? '<button type="button" class="btn btn-sm" data-act="reset-card">↩️ 恢复原版</button>' : ''}<button type="button" class="btn btn-sm" data-act="cancel-edit">取消</button></div></div>` : ''}

            <div class="brief-body">${pointsHtml}</div>
            ${isEdit ? `<div class="add-pt-row"><button type="button" class="btn btn-sm btn-primary" data-pt-add="1">＋ 添加一条要点</button></div>` : ''}

            ${isEdit
              ? `<div class="mnemonic-strip"><strong>💡 助记（可自由修改，留空则隐藏）：</strong><input type="text" class="mnemonic-edit-input" data-edit-mnemonic="1" value="${escHtml(c.mnemonic || '')}" placeholder="输入你的记忆口诀或避坑提示..."></div>`
              : (c.mnemonic ? `<div class="mnemonic-strip"><strong>💡 助记：</strong>${escHtml(c.mnemonic)}</div>` : '')
            }

            <div class="detail-content" ${isEdit ? 'contenteditable="true"' : ''} data-edit-detail="1">
              ${renderMath(c.detail || '<p>暂无补充原文说明。</p>')}
            </div>

            ${renderVisualHtml(c, st)}

            <div class="note-drawer">
              <textarea class="note-textarea" data-note-input="${c.id}" placeholder="个人批注或补充例题（自动保存）...">${escHtml(noteText)}</textarea>
            </div>
          </div>
        </article>
      `;
    }).join('');

    // Mount all visible interactive labs & 3D car viewers directly inside their cards
    $$('.study-card:not(.collapsed) .inline-visual:not(.vis-collapsed) .car3d-mount', list).forEach(mount => {
      mountCar3dViewer(mount, Number(mount.dataset.car3dIdx || 0));
    });
    $$('.study-card:not(.collapsed) .inline-visual:not(.vis-collapsed) .card-lab-mount', list).forEach(mount => {
      mountLabInto(mount, mount.dataset.labMount, 'card-' + mount.dataset.cardId);
    });
    enhanceSvgFrames(list);
  }

  // ===== Selection Highlighter & Cloze DOM Helpers =====
  const CLOZE_SEL = '.u-cloze, .kw, .diff-kw';
  const ALL_MARK_SEL = '.u-hl-y, .u-hl-g, .u-hl-p, .u-hl-u, .u-cloze, .kw, .diff-kw';

  let savedRange = null;
  let savedCardId = null;
  let savedZone = null;
  let savedHlBox = null;

  function nodeToEl(node) {
    return node ? (node.nodeType === 1 ? node : node.parentElement) : null;
  }

  function unwrapEl(el) {
    if (!el || !el.parentNode) return;
    const parent = el.parentNode;
    while (el.firstChild) parent.insertBefore(el.firstChild, el);
    parent.removeChild(el);
  }

  function cleanupEmptyMarks(root) {
    if (!root) return;
    $$(ALL_MARK_SEL, root).forEach(sp => {
      if (!sp.textContent || !sp.textContent.trim()) {
        if (!sp.textContent) sp.remove();
        else unwrapEl(sp);
      }
    });
    root.normalize();
  }

  function rangeStrictlyIntersects(range, node) {
    const nr = document.createRange();
    nr.selectNodeContents(node);
    // Range.START_TO_END compares range.end vs nr.start (<= 0 means range ends at/before nr starts)
    // Range.END_TO_START compares range.start vs nr.end (>= 0 means range starts at/after nr ends)
    if (range.compareBoundaryPoints(Range.START_TO_END, nr) <= 0) return false;
    if (range.compareBoundaryPoints(Range.END_TO_START, nr) >= 0) return false;
    return true;
  }

  function getZoneForRange(range, selector) {
    if (!range) return null;
    const sEl = nodeToEl(range.startContainer);
    const eEl = nodeToEl(range.endContainer);
    const z1 = sEl && sEl.closest(selector);
    const z2 = eEl && eEl.closest(selector);
    return (z1 && z1 === z2) ? z1 : null;
  }

  function wrapRangeWithMark(range, zone, cls) {
    if (!range || range.collapsed || !range.toString().trim() || !zone) {
      return { ok: false, reason: 'empty' };
    }
    const commonEl = nodeToEl(range.commonAncestorContainer);
    if (!commonEl || !zone.contains(commonEl)) return { ok: false, reason: 'outside' };
    const sBlk = nodeToEl(range.startContainer) && nodeToEl(range.startContainer).closest('p, li, td, th, h1, h2, h3, h4, div');
    const eBlk = nodeToEl(range.endContainer) && nodeToEl(range.endContainer).closest('p, li, td, th, h1, h2, h3, h4, div');
    if (sBlk && eBlk && sBlk !== eBlk) return { ok: false, reason: 'cross-block' };

    if (cls === 'u-cloze') {
      const existingUserCloze = commonEl.closest('.u-cloze');
      if (existingUserCloze && zone.contains(existingUserCloze)) {
        return { ok: false, reason: 'already' };
      }
      const existingBuiltin = commonEl.closest('.kw, .diff-kw');
      if (existingBuiltin && zone.contains(existingBuiltin) &&
          existingBuiltin.textContent.trim() === range.toString().trim()) {
        existingBuiltin.classList.remove('kw', 'diff-kw', 'revealed');
        existingBuiltin.classList.add('u-cloze');
        cleanupEmptyMarks(zone);
        return { ok: true, converted: true };
      }
    }

    const span = document.createElement('span');
    span.className = cls;
    const frag = range.extractContents();
    // Avoid nested duplicate marks or nested cloze spans
    const innerSel = cls === 'u-cloze' ? CLOZE_SEL : ('.' + cls);
    $$(innerSel, frag).forEach(unwrapEl);
    span.appendChild(frag);
    range.insertNode(span);

    // If a new user cloze ended up inside an outer built-in cloze, unwrap the outer built-in cloze cleanly
    if (cls === 'u-cloze') {
      let anc = span.parentElement && span.parentElement.closest(CLOZE_SEL);
      while (anc && zone.contains(anc)) {
        unwrapEl(anc);
        anc = span.parentElement && span.parentElement.closest(CLOZE_SEL);
      }
    }
    cleanupEmptyMarks(zone);
    return { ok: true, span };
  }

  function removeMarksInRange(range, zone, selector, allowCaret) {
    if (!range || !zone) return 0;
    const targets = new Set();
    const sEl = nodeToEl(range.startContainer);
    const eEl = nodeToEl(range.endContainer);

    if (range.collapsed) {
      if (!allowCaret) return 0;
      const hit = sEl && sEl.closest(selector);
      if (hit && zone.contains(hit)) targets.add(hit);
    } else {
      [sEl, eEl].forEach(el => {
        const hit = el && el.closest(selector);
        if (hit && zone.contains(hit)) targets.add(hit);
      });
      $$(selector, zone).forEach(sp => {
        if (rangeStrictlyIntersects(range, sp)) targets.add(sp);
      });
    }
    const list = Array.from(targets);
    list.forEach(unwrapEl);
    if (list.length) cleanupEmptyMarks(zone);
    return list.length;
  }

  function sanitizeMarkupHtml(el) {
    if (!el) return '';
    const clone = el.cloneNode(true);
    $$('.revealed', clone).forEach(sp => sp.classList.remove('revealed'));
    cleanupEmptyMarks(clone);
    return clone.innerHTML.trim();
  }

  function checkSelection() {
    const sel = window.getSelection();
    const tb = $('#hlToolbar');
    if (!sel || sel.rangeCount === 0 || sel.isCollapsed || !sel.toString().trim()) { tb.style.display = 'none'; return; }
    const range = sel.getRangeAt(0);
    const zone = getZoneForRange(range, '.pt-text, .detail-content, .osi-detail');
    const inEditable = zone && zone.closest('[contenteditable="true"]');
    if (!zone || inEditable) { tb.style.display = 'none'; return; }
    const cardEl = zone.closest('.study-card');
    if (!cardEl) { tb.style.display = 'none'; return; }
    savedRange = range.cloneRange();
    savedCardId = cardEl.dataset.cardId;
    savedZone = zone;
    savedHlBox = zone.classList.contains('osi-detail') ? zone : null;
    const rect = savedRange.getBoundingClientRect();
    tb.style.display = 'flex';
    tb.style.top = Math.max(8, rect.top - 44) + 'px';
    tb.style.left = Math.min(window.innerWidth - 240, Math.max(8, rect.left + rect.width / 2 - 110)) + 'px';
  }

  function applyHighlight(cls) {
    if (!savedRange || !savedCardId || !savedZone) return;
    const cardEl = $('#card-' + savedCardId);
    if (!cardEl || !cardEl.contains(savedZone)) return;
    let toastMsg = '';
    if (cls === 'clear') {
      const removed = removeMarksInRange(savedRange, savedZone, ALL_MARK_SEL, false);
      toastMsg = removed > 0 ? '已清除高亮与挖空' : '所选区域没有可清除的标记';
    } else {
      const res = wrapRangeWithMark(savedRange, savedZone, cls);
      if (!res.ok) {
        if (res.reason === 'already') showToast('该文字已是挖空');
        else if (res.reason === 'cross-block') showToast('请在同一段落内划选文字');
        window.getSelection().removeAllRanges();
        $('#hlToolbar').style.display = 'none';
        return;
      }
      toastMsg = cls === 'u-cloze' ? '已标记为挖空（开启挖空模式即可隐藏背诵）' : '已标记高亮并自动保存';
    }
    if (savedHlBox && savedHlBox.dataset.hlKey) {
      state.labHighlights[savedHlBox.dataset.hlKey] = sanitizeMarkupHtml(savedHlBox);
      safeSave();
    } else {
      saveCardDomToEdits(savedCardId, cardEl);
    }
    window.getSelection().removeAllRanges();
    $('#hlToolbar').style.display = 'none';
    if (toastMsg) showToast(toastMsg);
  }

  function applyEditClozeAction(action, cardEl) {
    if (!cardEl) return;
    if (action === 'clear-all-cloze') {
      const zones = $$('.pt-text, .detail-content', cardEl);
      let removed = 0;
      zones.forEach(z => {
        const hits = $$(CLOZE_SEL, z);
        hits.forEach(unwrapEl);
        removed += hits.length;
        if (hits.length) cleanupEmptyMarks(z);
      });
      showToast(removed > 0 ? `已移除本卡 ${removed} 处挖空（点「保存」生效）` : '本卡片当前没有挖空标注');
      return;
    }
    const sel = window.getSelection();
    if (!sel || sel.rangeCount === 0) {
      showToast(action === 'make-cloze' ? '请先在要点或详解中划选要设为挖空的文字' : '请先将光标放入挖空处或划选挖空文字');
      return;
    }
    const range = sel.getRangeAt(0);
    const zone = getZoneForRange(range, '.pt-text, .detail-content');
    if (!zone || !cardEl.contains(zone)) {
      showToast('请在当前编辑卡片的同一条要点或详解正文内选择文字');
      return;
    }
    if (action === 'make-cloze') {
      if (range.collapsed || !range.toString().trim()) {
        showToast('请先划选要设为挖空的文字');
        return;
      }
      const res = wrapRangeWithMark(range, zone, 'u-cloze');
      if (res.ok) {
        sel.removeAllRanges();
        showToast('已设为挖空（点「保存」生效）');
      } else if (res.reason === 'already') {
        showToast('所选文字已是挖空');
      } else if (res.reason === 'cross-block') {
        showToast('请在同一段落内划选文字');
      }
    } else if (action === 'remove-cloze') {
      const removed = removeMarksInRange(range, zone, CLOZE_SEL, true);
      if (removed > 0) {
        sel.removeAllRanges();
        showToast(`已移除 ${removed} 处挖空（保留原文，点「保存」生效）`);
      } else {
        showToast('当前光标或选区不在挖空标注内');
      }
    }
  }

  function saveCardDomToEdits(cardId, cardEl) {
    const titleEl = $('[data-edit-title]', cardEl);
    const ptEls = $$('[data-edit-pt]', cardEl);
    const detEl = $('[data-edit-detail]', cardEl);
    const mnEl = $('[data-edit-mnemonic]', cardEl);
    const base = getEffectiveCard(getAllCards().find(x => x.id === cardId) || {});
    if (!base.id) return;
    const updated = {
      title: titleEl ? titleEl.textContent.trim() : base.title,
      points: ptEls.map(el => sanitizeMarkupHtml(el)).filter(Boolean),
      detail: detEl ? sanitizeMarkupHtml(detEl) : base.detail,
      mnemonic: mnEl ? mnEl.value.trim() : (base.mnemonic || ''),
    };
    if (String(cardId).startsWith('custom-')) {
      const idx = state.customCards.findIndex(x => x.id === cardId);
      if (idx >= 0) Object.assign(state.customCards[idx], updated);
    } else {
      state.cardEdits[cardId] = updated;
    }
    safeSave();
  }

  // ===== Interactive Real 3D Sedan CAN Bus Viewer (Zero-CDN Canvas 3D) =====
  const car3dCam = { initialized: false, yaw: -0.62, pitch: 0.38, zoom: 1, view: 'iso', autoSpin: true, quizMode: false };

  function mountCar3dViewer(container, tabIdx) {
    if (!container) return;
    const MODES = [
      { id: 'all',   title: 'P75 整车 3D 总拓扑（三网分速 + 中央网关）', focus: 'all',   yaw: -0.62, pitch: 0.38, tip: '拖动车身 360° 旋转，点击任意节点查看详情；切到下方单系统标签可看该网全部节点全称。红=动力安全、蓝=车身舒适、紫=低速娱乐。' },
      { id: 'body',  title: 'P77 车身系统 3D 实车分布（四门 + 前后灯 + 车顶/仪表/空调/座椅）', focus: 'body',  yaw: -0.78, pitch: 0.44, tip: '记法：外圈「4门+前后灯」，内舱「上车顶、前仪表、中空调、下座椅」——其中仪表/空调/车顶含模拟量，其余为纯开关量！' },
      { id: 'media', title: 'P76 娱乐系统 3D 实车分布（收音机 / 导航 / 车载电话 / 电视）', focus: 'media', yaw: -0.42, pitch: 0.56, tip: '记法：低速娱乐 CAN（≤100kbps）共 4 个节点——收音机、导航、车载电话（开关量）+ 电视（开关量+模拟量），独立接网关防占带宽。' },
      { id: 'power', title: 'P78 动力与安全系统 3D 实车分布（全网高速 + 安全底盘）', focus: 'power', yaw: -0.48, pitch: 0.32, tip: '记法：车头「撞车监测+发动机+变速箱+整车」，前轮「ABS/ASR/牵引力」，座舱「安全气囊」，底盘「悬挂系统」——全走高速 CAN！' },
    ];
    const mode = MODES[tabIdx] || MODES[0];

    const NODES = [
      // Central Gateway
      { id: 'gw',        bus: 'gw',    p75: true,  sig: '数字报文路由（三网隔离）', p: [ 0.08,  0.04,  0.00], name: '中央控制器 ECU', short: '中央网关', loc: '驾驶舱中央通道下方', rate: '三网隔离网关枢纽', role: '互联高速动力、中低速车身与低速娱乐三大 CAN 子网，实现数字报文路由与速率隔离。' },

      // Powertrain & Safety (P78 · 高速 CAN)
      { id: 'crash',     bus: 'power', p75: false, sig: '开关量 + 模拟量（碰撞加速度 → 高速CAN）', p: [-2.08, -0.08,  0.00], name: '撞车监测 ECU', short: '撞车监测', loc: '车头前保险杠防撞梁内', rate: '高速 CAN (500k~1M)', role: '实时检测碰撞冲击加速度，毫秒级触发安全气囊并通知整车断油解锁。' },
      { id: 'engine',    bus: 'power', p75: true,  sig: '模拟量 + 开关量（转速/油温/节气门 → A/D）', p: [-1.52,  0.06,  0.00], name: '发动机 ECU', short: '发动机', loc: '车头引擎舱正中', rate: '高速 CAN (500k~1M)', role: '采集连续模拟物理量经 A/D 转换后实时控制喷油、点火与扭矩输出。' },
      { id: 'vcu',       bus: 'power', p75: false, sig: '模拟量 + 开关量（整车综合调度）', p: [-1.06,  0.20, -0.36], name: '整车控制 ECU', short: '整车控制', loc: '前舱防火墙内侧', rate: '高速 CAN (500k~1M)', role: '综合整车动力传感与控制指令，统筹安全监控与故障诊断。' },
      { id: 'gearbox',   bus: 'power', p75: false, sig: '模拟量 + 开关量（车速/油压/换挡）', p: [-0.82, -0.10,  0.22], name: '变速箱 ECU', short: '变速箱', loc: '前舱后部变速箱位置', rate: '高速 CAN (500k~1M)', role: '采集车速与油门模拟量，实时控制挡位切换并与发动机联动降扭。' },
      { id: 'abs',       bus: 'power', p75: true,  sig: '模拟/脉冲量 + 开关量（轮速/防滑高优ID）', p: [-1.42, -0.26, -0.78], name: 'ABS / ASR / 牵引力 ECU', short: 'ABS/ASR/牵引', loc: '前轮制动与驱动防滑模块', rate: '高速 CAN (最高优ID)', role: '合含防抱死(ABS)、驱动防滑(ASR)与牵引力控制；抱死/打滑时经非破坏仲裁(≤134μs)优先抢占总线。' },
      { id: 'airbag',    bus: 'power', p75: true,  sig: '开关量 + 模拟量（碰撞触发安全保护）', p: [-0.46,  0.34, -0.44], name: '安全气囊 ECU', short: '安全气囊', loc: '驾驶舱方向盘/前排安全区', rate: '高速 CAN (500k~1M)', role: '接收撞车监测高优先级报文，瞬时引爆气囊与预紧安全带。' },
      { id: 'susp',      bus: 'power', p75: false, sig: '模拟量 + 开关量（车身高度/阻尼控制）', p: [ 1.32, -0.24,  0.46], name: '悬挂系统 ECU', short: '悬挂系统', loc: '后桥底盘减震悬挂处', rate: '高速 CAN (500k~1M)', role: '根据车速与路面颠簸模拟量，动态调节悬挂阻尼与车身姿态。' },

      // Body & Comfort (P77 · 中/低速 CAN)
      { id: 'doorFL',    bus: 'body',  p75: true,  sig: '数字开关量（0/1按键与继电器通断）', p: [-0.28,  0.10, -0.92], name: '左前车窗/门锁 ECU', short: '左前门', loc: '主驾左侧前门板内', rate: '中/低速 CAN (125k)', role: '采集主驾中控锁/升窗 0/1 开关量，向其余三门广播数字控制帧。' },
      { id: 'doorFR',    bus: 'body',  p75: false, sig: '数字开关量（0/1驱动与门锁状态反馈）', p: [-0.28,  0.10,  0.92], name: '右前车窗/门锁 ECU', short: '右前门', loc: '副驾右侧前门板内', rate: '中/低速 CAN (125k)', role: '验收滤波接收车门数字报文，驱动车窗电机与门锁继电器。' },
      { id: 'doorRL',    bus: 'body',  p75: false, sig: '数字开关量（0/1驱动与门锁状态反馈）', p: [ 0.66,  0.10, -0.92], name: '左后车窗/门锁 ECU', short: '左后门', loc: '左侧后车门板内', rate: '中/低速 CAN (125k)', role: '响应中控锁/童锁与后窗升降 0/1 指令，并回传数字门锁状态。' },
      { id: 'doorRR',    bus: 'body',  p75: false, sig: '数字开关量（0/1驱动与门锁状态反馈）', p: [ 0.66,  0.10,  0.92], name: '右后车窗/门锁 ECU', short: '右后门', loc: '右侧后车门板内', rate: '中/低速 CAN (125k)', role: '与左后门对称挂载于车身 CAN，驱动门锁/车窗执行器。' },
      { id: 'headlight', bus: 'body',  p75: true,  sig: '数字开关量（0/1拨杆+继电器+隔离反馈）', p: [-2.06,  0.08, -0.62], name: '前灯光 ECU', short: '前灯光', loc: '车头大灯总成内侧', rate: '中/低速 CAN (125k)', role: '接收开关量指令驱动继电器点亮远/近/转向/雾灯，经隔离电路回传数字灯态。' },
      { id: 'taillight', bus: 'body',  p75: false, sig: '数字开关量（0/1继电器+隔离状态反馈）', p: [ 2.06,  0.14,  0.60], name: '后灯光 ECU', short: '后灯光', loc: '车尾尾灯总成内侧', rate: '中/低速 CAN (125k)', role: '控制尾灯、制动灯、倒车灯与后雾灯通断，并回传数字状态信号。' },
      { id: 'dash',      bus: 'body',  p75: true,  sig: '开关量 + 模拟量（车速/转速/告警显示）', p: [-0.82,  0.34, -0.46], name: '组合仪表板 ECU', short: '组合仪表', loc: '主驾方向盘正前方仪表台', rate: '中/低速 CAN (125k)', role: '集中显示车速、油量、水温等模拟量与门锁/ABS/灯光告警状态。' },
      { id: 'ac',        bus: 'body',  p75: false, sig: '开关量 + 模拟量（温度传感器 + 风门控制）', p: [-0.66,  0.06,  0.38], name: '空调控制器 ECU', short: '空调控制', loc: '中控台下方空调区', rate: '中/低速 CAN (125k)', role: '采集车内外温度模拟量与风速按键开关量，自动调节冷暖风。' },
      { id: 'seat',      bus: 'body',  p75: false, sig: '数字开关量（电动座椅位置调节）', p: [ 0.24, -0.14, -0.46], name: '座椅调整 ECU', short: '座椅调整', loc: '主驾座椅下方控制盒', rate: '中/低速 CAN (125k)', role: '采集座椅前后/高低调节开关量，驱动电动座椅电机并记忆位置。' },
      { id: 'roof',      bus: 'body',  p75: true,  sig: '开关量 + 模拟量（天窗/防夹/雨感照明）', p: [ 0.16,  0.74,  0.00], name: '车顶控制 ECU', short: '车顶控制', loc: '驾驶舱顶部天窗与顶灯处', rate: '中/低速 CAN (125k)', role: '控制电动天窗开关与防夹电流检测、车内顶灯与雨量光照传感。' },

      // Entertainment (P76 · 低速 CAN)
      { id: 'radio',     bus: 'media', p75: true,  sig: '数字开关量（面板按键 + 低速数字控制）', p: [-0.52,  0.22,  0.12], name: '收音机 ECU', short: '收音机', loc: '中控台音响面板', rate: '低速 CAN (≤100k)', role: '采集收音机调频与音量按键开关量，走低速娱乐网避免占用动力带宽。' },
      { id: 'navi',      bus: 'media', p75: false, sig: '数字开关量（低速导航数字信息）', p: [-0.24,  0.36, -0.02], name: '导航 ECU', short: '导航', loc: '中控台上方导航屏后', rate: '低速 CAN (≤100k)', role: '处理定位与路线引导信息，经中央网关可联动组合仪表提示。' },
      { id: 'phone',     bus: 'media', p75: true,  sig: '数字开关量（免提拨号与语音通道控制）', p: [ 0.14,  0.20,  0.36], name: '车载电话 ECU', short: '车载电话', loc: '中控扶手箱/通信模块', rate: '低速 CAN (≤100k)', role: '管理车载免提通话与按键控制，接入低速娱乐 CAN。' },
      { id: 'tv',        bus: 'media', p75: false, sig: '开关量 + 模拟量（音视频信号 + 选台按键）', p: [ 0.68,  0.32,  0.02], name: '电视 ECU', short: '电视', loc: '后排/中控后部影音区', rate: '低速 CAN (≤100k)', role: 'PPT P76 标明含「开关量、模拟量」：接收电视音视频模拟信号与选台控制。' },
    ];
    const NODE_MAP = {};
    NODES.forEach(n => { NODE_MAP[n.id] = n; });

    const CABLES = [
      // Powertrain & Safety (Red)
      { bus: 'power', a: 'crash', b: 'engine' }, { bus: 'power', a: 'engine', b: 'vcu' },
      { bus: 'power', a: 'engine', b: 'abs' },   { bus: 'power', a: 'vcu', b: 'gearbox' },
      { bus: 'power', a: 'vcu', b: 'airbag' },   { bus: 'power', a: 'gearbox', b: 'gw' },
      { bus: 'power', a: 'airbag', b: 'gw' },    { bus: 'power', a: 'gw', b: 'susp' },
      // Body & Comfort (Blue)
      { bus: 'body', a: 'headlight', b: 'doorFL' }, { bus: 'body', a: 'doorFL', b: 'doorRL' },
      { bus: 'body', a: 'doorRL', b: 'taillight' }, { bus: 'body', a: 'taillight', b: 'doorRR' },
      { bus: 'body', a: 'doorRR', b: 'doorFR' },    { bus: 'body', a: 'doorFR', b: 'headlight' },
      { bus: 'body', a: 'dash', b: 'gw' },          { bus: 'body', a: 'ac', b: 'gw' },
      { bus: 'body', a: 'seat', b: 'gw' },          { bus: 'body', a: 'roof', b: 'gw' },
      { bus: 'body', a: 'doorFL', b: 'gw' },        { bus: 'body', a: 'doorFR', b: 'gw' },
      // Entertainment (Purple)
      { bus: 'media', a: 'radio', b: 'navi' }, { bus: 'media', a: 'navi', b: 'gw' },
      { bus: 'media', a: 'phone', b: 'gw' },   { bus: 'media', a: 'tv', b: 'gw' },
    ];

    // 3D Sedan Wireframe & Translucent Surfaces (x: front -2.25 -> rear +2.25, y: ground -0.55 -> roof +0.80, z: left -0.95 -> right +0.95)
    const CAR_LINES = [
      // Left side profile (z = -0.92)
      [[-2.20,-0.25,-0.92],[-2.12,0.12,-0.92]], [[-2.12,0.12,-0.92],[-1.15,0.22,-0.88]],
      [[-1.15,0.22,-0.88],[-0.48,0.78,-0.74]], [[-0.48,0.78,-0.74],[0.78,0.78,-0.74]],
      [[0.78,0.78,-0.74],[1.48,0.28,-0.88]], [[1.48,0.28,-0.88],[2.16,0.20,-0.90]],
      [[2.16,0.20,-0.90],[2.20,-0.22,-0.92]], [[-2.20,-0.25,-0.92],[2.20,-0.22,-0.92]],
      // Right side profile (z = +0.92)
      [[-2.20,-0.25,0.92],[-2.12,0.12,0.92]], [[-2.12,0.12,0.92],[-1.15,0.22,0.88]],
      [[-1.15,0.22,0.88],[-0.48,0.78,0.74]], [[-0.48,0.78,0.74],[0.78,0.78,0.74]],
      [[0.78,0.78,0.74],[1.48,0.28,0.88]], [[1.48,0.28,0.88],[2.16,0.20,0.90]],
      [[2.16,0.20,0.90],[2.20,-0.22,0.92]], [[-2.20,-0.25,0.92],[2.20,-0.22,0.92]],
      // Cross-ribs (front bumper, hood, windshield base, roof front, roof rear, trunk, rear bumper)
      [[-2.20,-0.25,-0.92],[-2.20,-0.25,0.92]], [[-2.12,0.12,-0.92],[-2.12,0.12,0.92]],
      [[-1.15,0.22,-0.88],[-1.15,0.22,0.88]], [[-0.48,0.78,-0.74],[-0.48,0.78,0.74]],
      [[0.78,0.78,-0.74],[0.78,0.78,0.74]], [[1.48,0.28,-0.88],[1.48,0.28,0.88]],
      [[2.16,0.20,-0.90],[2.16,0.20,0.90]], [[2.20,-0.22,-0.92],[2.20,-0.22,0.92]],
      // Door B-pillars & door seams
      [[0.16,0.78,-0.74],[0.16,0.22,-0.88]], [[0.16,0.22,-0.88],[0.16,-0.23,-0.92]],
      [[0.16,0.78,0.74],[0.16,0.22,0.88]], [[0.16,0.22,0.88],[0.16,-0.23,0.92]],
      [[-0.86,0.22,-0.88],[-0.86,-0.24,-0.92]], [[-0.86,0.22,0.88],[-0.86,-0.24,0.92]],
      [[1.12,0.25,-0.88],[1.12,-0.22,-0.92]], [[1.12,0.25,0.88],[1.12,-0.22,0.92]],
    ];
    const CAR_PANELS = [
      // Translucent roof, windshield, hood, rear glass
      { pts: [[-0.48,0.78,-0.74],[0.78,0.78,-0.74],[0.78,0.78,0.74],[-0.48,0.78,0.74]], fill: 'rgba(148,163,184,0.14)' },
      { pts: [[-1.15,0.22,-0.88],[-0.48,0.78,-0.74],[-0.48,0.78,0.74],[-1.15,0.22,0.88]], fill: 'rgba(56,189,248,0.14)' },
      { pts: [[0.78,0.78,-0.74],[1.48,0.28,-0.88],[1.48,0.28,0.88],[0.78,0.78,0.74]], fill: 'rgba(56,189,248,0.12)' },
      { pts: [[-2.12,0.12,-0.92],[-1.15,0.22,-0.88],[-1.15,0.22,0.88],[-2.12,0.12,0.92]], fill: 'rgba(148,163,184,0.10)' },
    ];
    const WHEELS = [
      [-1.38, -0.28, -0.94], [-1.38, -0.28, 0.94],
      [ 1.36, -0.28, -0.94], [ 1.36, -0.28, 0.94],
    ];

    container.innerHTML = `
      <div class="car3d-stage">
        <div class="car3d-top">
          <strong style="font-size:13px;color:var(--accent-text);">🚗 ${escHtml(mode.title)}</strong>
          <div style="display:flex;flex-wrap:wrap;gap:5px;">
            <button type="button" class="btn btn-sm ${car3dCam.view === 'iso' ? 'active' : ''}" data-c3d-view="iso">🚗 3D斜视</button>
            <button type="button" class="btn btn-sm ${car3dCam.view === 'top' ? 'active' : ''}" data-c3d-view="top">⬆️ 俯视</button>
            <button type="button" class="btn btn-sm ${car3dCam.view === 'side' ? 'active' : ''}" data-c3d-view="side">⬅️ 侧视</button>
            <button type="button" class="btn btn-sm" data-c3d-zoom="-0.15" title="缩小车身">🔍－</button>
            <button type="button" class="btn btn-sm" data-c3d-zoom="reset" title="重置缩放"><span data-c3d-zpct="1">${Math.round((car3dCam.zoom || 1) * 100)}%</span></button>
            <button type="button" class="btn btn-sm" data-c3d-zoom="0.15" title="放大车身">🔍＋</button>
            <button type="button" class="btn btn-sm ${car3dCam.autoSpin ? 'active' : ''}" data-c3d-auto="1">🔄 自动旋转</button>
            <button type="button" class="btn btn-sm ${car3dCam.quizMode ? 'active' : ''}" data-c3d-quiz="1">🧠 遮罩自测</button>
          </div>
        </div>
        <div class="car3d-canvas-wrap">
          <canvas class="car3d-canvas" width="740" height="310"></canvas>
          <div class="car3d-hint">🖱️ 拖动旋转 · 滚轮/双指缩放 · 点击车内节点高亮详解</div>
        </div>
        <div class="car-legend" style="margin-top:7px;padding:0 2px;">
          <span class="car-legend-item" title="红色连续正弦波：发动机/轮速/油门等模拟量经A/D上高速CAN"><span style="color:#dc2626;font-size:14px;font-weight:900;">〰</span> 模拟量采集→高速CAN</span>
          <span class="car-legend-item" title="蓝色阶跃方波：车门/灯光0-1数字开关量"><span style="color:#2563eb;font-size:13px;font-weight:900;">⎍</span> 数字开关量(0/1)→车身CAN</span>
          <span class="car-legend-item" title="绿色反向空心环：隔离电路数字状态反馈"><span style="color:#059669;font-size:13px;">○</span> 数字状态反馈</span>
          <span class="car-legend-item" title="紫色慢双环：低速娱乐数字数据流"><span style="color:#7c3aed;font-size:13px;">◎</span> 低速数字流→娱乐CAN</span>
        </div>
        <div class="car3d-info">${escHtml(mode.tip)}</div>
      </div>
    `;

    const canvas = $('.car3d-canvas', container);
    const infoEl = $('.car3d-info', container);
    const ctx = canvas.getContext('2d');
    if (!ctx) return;

    if (!car3dCam.initialized) {
      car3dCam.yaw = mode.yaw;
      car3dCam.pitch = mode.pitch;
      car3dCam.initialized = true;
    }
    let yaw = car3dCam.yaw, pitch = car3dCam.pitch, zoom = car3dCam.zoom || 1;
    let autoSpin = car3dCam.autoSpin;
    let quizMode = car3dCam.quizMode;
    const revealedSet = new Set();
    let selectedId = null;
    let dragging = false, dragMoved = false, lastX = 0, lastY = 0, pinchDist = 0;
    const setZoom = z => {
      zoom = Math.max(0.65, Math.min(2.2, Number(z.toFixed(2))));
      car3dCam.zoom = zoom;
      const zp = $('[data-c3d-zpct]', container);
      if (zp) zp.textContent = Math.round(zoom * 100) + '%';
    };
    let projectedNodes = [];
    let animT = 0;
    let rafId = null;

    const busCol = b => b === 'power' ? '#dc2626' : b === 'body' ? '#2563eb' : b === 'media' ? '#7c3aed' : '#d97706';
    const isNodeFocused = n => (mode.focus === 'all' || n.bus === 'gw' || n.bus === mode.focus);

    function project(pt, w, h) {
      const cy = Math.cos(yaw), sy = Math.sin(yaw);
      const cp = Math.cos(pitch), sp = Math.sin(pitch);
      const x1 = pt[0] * cy - pt[2] * sy;
      const z1 = pt[0] * sy + pt[2] * cy;
      const y2 = pt[1] * cp - z1 * sp;
      const z2 = pt[1] * sp + z1 * cp;
      const dist = 6.3;
      const scale = Math.min(w, h * 1.95) * 0.92 * zoom / (dist - z2);
      return { x: w * 0.5 + x1 * scale, y: h * 0.54 - y2 * scale, z: z2, s: scale };
    }

    function updateInfoBox(node) {
      if (!node) {
        if (quizMode) {
          const targets = NODES.filter(isNodeFocused);
          infoEl.innerHTML = `<strong>🧠 3D 实车遮罩自测已开启（已揭晓 ${revealedSet.size} / ${targets.length}）：</strong>直接点击车上带 <strong>?</strong> 的节点，先心里默念名称再核对！`;
        } else {
          infoEl.textContent = mode.tip;
        }
        return;
      }
      const col = busCol(node.bus);
      infoEl.innerHTML = `
        <div style="display:flex;flex-wrap:wrap;align-items:center;gap:6px;margin-bottom:4px;">
          <span style="display:inline-block;width:10px;height:10px;border-radius:50%;background:${col};"></span>
          <strong>${escHtml(node.name)}</strong>
          <span class="badge badge-qtype">${escHtml(node.rate)}</span>
          <span class="badge badge-freq">${escHtml(node.sig)}</span>
          <span class="badge badge-ref">📍 ${escHtml(node.loc)}</span>
        </div>
        <div>${escHtml(node.role)}</div>
        <div style="margin-top:4px;font-size:11.5px;color:var(--text-3);">🧱 考场画图通用节点结构：<code>开关量 ↕ → 输入/输出接口 → ${escHtml(node.name)} → CAN控制器 → 总线</code></div>
      `;
    }

    function draw() {
      const dpr = Math.min(window.devicePixelRatio || 1, 2);
      const rect = canvas.getBoundingClientRect();
      const cssW = Math.max(320, Math.round(rect.width || 740));
      const cssH = 310;
      if (canvas.width !== Math.round(cssW * dpr) || canvas.height !== Math.round(cssH * dpr)) {
        canvas.width = Math.round(cssW * dpr);
        canvas.height = Math.round(cssH * dpr);
      }
      ctx.save();
      ctx.scale(dpr, dpr);
      ctx.clearRect(0, 0, cssW, cssH);

      const isDark = document.documentElement.getAttribute('data-mode') === 'dark';
      const wireStroke = isDark ? 'rgba(203,213,225,0.42)' : 'rgba(51,65,85,0.38)';
      const wheelStroke = isDark ? 'rgba(203,213,225,0.58)' : 'rgba(30,41,59,0.55)';

      // 1. Subtle 3D ground reference grid
      ctx.strokeStyle = isDark ? 'rgba(148,163,184,0.12)' : 'rgba(100,116,139,0.14)';
      ctx.lineWidth = 1;
      for (let gx = -2.4; gx <= 2.41; gx += 0.8) {
        const p1 = project([gx, -0.58, -1.3], cssW, cssH), p2 = project([gx, -0.58, 1.3], cssW, cssH);
        ctx.beginPath(); ctx.moveTo(p1.x, p1.y); ctx.lineTo(p2.x, p2.y); ctx.stroke();
      }
      for (let gz = -1.2; gz <= 1.21; gz += 0.6) {
        const p1 = project([-2.4, -0.58, gz], cssW, cssH), p2 = project([2.4, -0.58, gz], cssW, cssH);
        ctx.beginPath(); ctx.moveTo(p1.x, p1.y); ctx.lineTo(p2.x, p2.y); ctx.stroke();
      }

      // 2. Translucent car roof/windshield/hood panels
      CAR_PANELS.forEach(panel => {
        ctx.beginPath();
        panel.pts.forEach((pt, idx) => {
          const p = project(pt, cssW, cssH);
          if (idx === 0) ctx.moveTo(p.x, p.y); else ctx.lineTo(p.x, p.y);
        });
        ctx.closePath();
        ctx.fillStyle = panel.fill;
        ctx.fill();
      });

      // 3. 3D Wheels (12-segment circles)
      WHEELS.forEach(wc => {
        ctx.beginPath();
        for (let a = 0; a <= 12; a++) {
          const th = (a / 12) * Math.PI * 2;
          const p = project([wc[0] + Math.cos(th) * 0.30, wc[1] + Math.sin(th) * 0.30, wc[2]], cssW, cssH);
          if (a === 0) ctx.moveTo(p.x, p.y); else ctx.lineTo(p.x, p.y);
        }
        ctx.fillStyle = isDark ? 'rgba(15,23,42,0.55)' : 'rgba(51,65,85,0.18)';
        ctx.fill();
        ctx.strokeStyle = wheelStroke;
        ctx.lineWidth = 1.6;
        ctx.stroke();
      });

      // 4. 3D Sedan Wireframe Chassis
      ctx.strokeStyle = wireStroke;
      ctx.lineWidth = 1.4;
      CAR_LINES.forEach(seg => {
        const p1 = project(seg[0], cssW, cssH), p2 = project(seg[1], cssW, cssH);
        ctx.beginPath(); ctx.moveTo(p1.x, p1.y); ctx.lineTo(p2.x, p2.y); ctx.stroke();
      });

      // Front & Rear orientation markers
      const frontTag = project([-2.48, -0.35, 0], cssW, cssH);
      const rearTag = project([2.48, -0.35, 0], cssW, cssH);
      ctx.font = '700 11px sans-serif';
      ctx.fillStyle = isDark ? '#94a3b8' : '#64748b';
      ctx.textAlign = 'center';
      ctx.fillText('车头(前)', frontTag.x, frontTag.y);
      ctx.fillText('车尾(后)', rearTag.x, rearTag.y);

      // 5. 3D CAN Bus Cables + Animated Signal Pulses
      CABLES.forEach((c, idx) => {
        const na = NODE_MAP[c.a], nb = NODE_MAP[c.b];
        const pa = project(na.p, cssW, cssH), pb = project(nb.p, cssW, cssH);
        const active = (mode.focus === 'all' || c.bus === mode.focus);
        const col = busCol(c.bus);
        ctx.save();
        ctx.globalAlpha = active ? 0.92 : 0.16;
        ctx.strokeStyle = col;
        ctx.lineWidth = active ? 2.6 : 1.3;
        ctx.beginPath(); ctx.moveTo(pa.x, pa.y); ctx.lineTo(pb.x, pb.y); ctx.stroke();
        if (active) {
          if (c.bus === 'power') {
            // Fast continuous mini sine-wave (~) badge -> Analog sensor signal (模拟量 → A/D → 高速CAN)
            const u = (animT * 1.05 + idx * 0.23) % 1;
            const px = pa.x + (pb.x - pa.x) * u, py = pa.y + (pb.y - pa.y) * u;
            ctx.fillStyle = '#dc2626'; ctx.strokeStyle = '#ffffff'; ctx.lineWidth = 1.6;
            ctx.beginPath(); ctx.arc(px, py, 7.5, 0, Math.PI * 2); ctx.fill(); ctx.stroke();
            ctx.strokeStyle = '#ffffff'; ctx.lineWidth = 1.7; ctx.lineCap = 'round';
            ctx.beginPath();
            for (let k = -4.5; k <= 4.5; k += 0.9) {
              const wy = py - Math.sin((k / 4.5) * Math.PI) * 3.2;
              if (k === -4.5) ctx.moveTo(px + k, wy); else ctx.lineTo(px + k, wy);
            }
            ctx.stroke();
          } else if (c.bus === 'body') {
            // Medium crisp square-wave step (⎍) badge -> Digital switch signal (数字开关量 0/1)
            const u = (animT * 0.52 + idx * 0.17) % 1;
            const px = pa.x + (pb.x - pa.x) * u, py = pa.y + (pb.y - pa.y) * u;
            ctx.fillStyle = '#2563eb'; ctx.strokeStyle = '#ffffff'; ctx.lineWidth = 1.6;
            ctx.fillRect(px - 7, py - 6.5, 14, 13);
            ctx.strokeRect(px - 7, py - 6.5, 14, 13);
            ctx.strokeStyle = '#ffffff'; ctx.lineWidth = 1.6; ctx.lineJoin = 'miter';
            ctx.beginPath();
            ctx.moveTo(px - 5, py + 2.8); ctx.lineTo(px - 2.4, py + 2.8);
            ctx.lineTo(px - 2.4, py - 2.8); ctx.lineTo(px + 2.4, py - 2.8);
            ctx.lineTo(px + 2.4, py + 2.8); ctx.lineTo(px + 5, py + 2.8);
            ctx.stroke();
            // Reverse green hollow ring (○) on gateway-linked cables -> Status feedback
            if (c.b === 'gw' || idx % 3 === 0) {
              const ur = 1 - ((animT * 0.36 + idx * 0.31) % 1);
              const rx = pa.x + (pb.x - pa.x) * ur, ry = pa.y + (pb.y - pa.y) * ur;
              ctx.beginPath(); ctx.arc(rx, ry, 4.3, 0, Math.PI * 2);
              ctx.fillStyle = '#ffffff'; ctx.fill();
              ctx.strokeStyle = '#059669'; ctx.lineWidth = 2.1; ctx.stroke();
            }
          } else {
            // Slow smooth double-ring wave bead (◎) -> Low-speed infotainment stream
            const u = (animT * 0.26 + idx * 0.33) % 1;
            const px = pa.x + (pb.x - pa.x) * u, py = pa.y + (pb.y - pa.y) * u;
            ctx.beginPath(); ctx.arc(px, py, 5.5, 0, Math.PI * 2);
            ctx.strokeStyle = '#7c3aed'; ctx.lineWidth = 1.6; ctx.stroke();
            ctx.beginPath(); ctx.arc(px, py, 2.6, 0, Math.PI * 2);
            ctx.fillStyle = '#7c3aed'; ctx.fill();
          }
        }
        ctx.restore();
      });

      // 6. Depth-sorted 3D ECU Nodes
      projectedNodes = NODES.map(n => {
        const p = project(n.p, cssW, cssH);
        return { node: n, x: p.x, y: p.y, z: p.z, focused: isNodeFocused(n) };
      }).sort((a, b) => a.z - b.z);

      projectedNodes.forEach(item => {
        const n = item.node;
        const col = busCol(n.bus);
        const isSel = selectedId === n.id;
        const isGw = n.id === 'gw';
        const r = isGw ? 9.5 : (isSel ? 8.5 : 7);
        ctx.save();
        ctx.globalAlpha = item.focused ? 1 : 0.22;

        if (isSel || isGw) {
          ctx.beginPath();
          ctx.arc(item.x, item.y, r + 4.5 + Math.sin(animT * 4) * 1.5, 0, Math.PI * 2);
          ctx.strokeStyle = col;
          ctx.lineWidth = 2;
          ctx.stroke();
        }
        ctx.beginPath();
        ctx.arc(item.x, item.y, r, 0, Math.PI * 2);
        ctx.fillStyle = col;
        ctx.fill();
        ctx.strokeStyle = '#ffffff';
        ctx.lineWidth = 2;
        ctx.stroke();

        // Node label pill (only for focused nodes so the 3D car stays clean!)
        if (item.focused && (mode.focus !== 'all' || n.p75 || isSel || quizMode)) {
          const hidden = quizMode && !revealedSet.has(n.id);
          const label = hidden ? ' ? ' : n.short;
          ctx.font = '800 10.5px sans-serif';
          const tw = ctx.measureText(label).width;
          const bw = tw + 10, bh = 18;
          const bx = item.x - bw / 2, by = item.y - r - bh - 4;
          ctx.fillStyle = isSel ? col : (isDark ? 'rgba(15,23,42,0.88)' : 'rgba(255,255,255,0.92)');
          ctx.strokeStyle = col;
          ctx.lineWidth = isSel ? 1.8 : 1.2;
          ctx.beginPath();
          ctx.roundRect ? ctx.roundRect(bx, by, bw, bh, 5) : ctx.rect(bx, by, bw, bh);
          ctx.fill(); ctx.stroke();
          ctx.fillStyle = isSel ? '#ffffff' : (isDark ? '#f8fafc' : '#0f172a');
          ctx.textAlign = 'center';
          ctx.textBaseline = 'middle';
          ctx.fillText(label, item.x, by + bh / 2);
        }
        ctx.restore();
      });

      ctx.restore();
    }

    function loop() {
      if (!document.body.contains(canvas)) { rafId = null; return; }
      animT += 0.016;
      if (autoSpin && !dragging) { yaw += 0.0045; car3dCam.yaw = yaw; }
      draw();
      rafId = requestAnimationFrame(loop);
    }

    // Pointer drag & node click hit-testing
    function getPos(e) {
      const r = canvas.getBoundingClientRect();
      const pt = e.touches ? e.touches[0] : e;
      return { x: pt.clientX - r.left, y: pt.clientY - r.top };
    }
    const getPinchDist = touches => Math.hypot(touches[0].clientX - touches[1].clientX, touches[0].clientY - touches[1].clientY);
    const onDown = e => {
      if (e.touches && e.touches.length === 2) {
        dragging = false;
        pinchDist = getPinchDist(e.touches);
        return;
      }
      const p = getPos(e);
      dragging = true; dragMoved = false; lastX = p.x; lastY = p.y;
    };
    const onMove = e => {
      if (e.touches && e.touches.length === 2) {
        const d = getPinchDist(e.touches);
        if (pinchDist > 0) setZoom(zoom * (d / pinchDist));
        pinchDist = d;
        return;
      }
      if (!dragging) return;
      const p = getPos(e);
      const dx = p.x - lastX, dy = p.y - lastY;
      if (Math.abs(dx) > 3 || Math.abs(dy) > 3) {
        dragMoved = true;
        autoSpin = false;
        car3dCam.autoSpin = false;
        car3dCam.view = 'custom';
        $$('[data-c3d-view]', container).forEach(b => b.classList.remove('active'));
        const ab = $('[data-c3d-auto]', container);
        if (ab) ab.classList.remove('active');
      }
      yaw -= dx * 0.012;
      pitch = Math.max(-0.25, Math.min(1.25, pitch + dy * 0.009));
      car3dCam.yaw = yaw;
      car3dCam.pitch = pitch;
      lastX = p.x; lastY = p.y;
    };
    const onUp = e => {
      if (!dragging) return;
      dragging = false;
      if (!dragMoved) {
        const p = e.changedTouches ? (() => { const r = canvas.getBoundingClientRect(); return { x: e.changedTouches[0].clientX - r.left, y: e.changedTouches[0].clientY - r.top }; })() : getPos(e);
        // Hit test front-most focused node
        for (let i = projectedNodes.length - 1; i >= 0; i--) {
          const item = projectedNodes[i];
          if (!item.focused) continue;
          const dist = Math.hypot(p.x - item.x, p.y - item.y);
          if (dist <= 20) {
            selectedId = item.node.id;
            if (quizMode) revealedSet.add(item.node.id);
            updateInfoBox(item.node);
            return;
          }
        }
      }
    };
    canvas.addEventListener('mousedown', onDown);
    window.addEventListener('mousemove', onMove);
    window.addEventListener('mouseup', onUp);
    canvas.addEventListener('wheel', e => {
      e.preventDefault();
      setZoom(zoom + (e.deltaY < 0 ? 0.12 : -0.12));
    }, { passive: false });
    canvas.addEventListener('touchstart', onDown, { passive: true });
    canvas.addEventListener('touchmove', onMove, { passive: true });
    canvas.addEventListener('touchend', e => { pinchDist = 0; onUp(e); });

    $$('[data-c3d-zoom]', container).forEach(btn => btn.addEventListener('click', () => {
      const v = btn.dataset.c3dZoom;
      if (v === 'reset') setZoom(1);
      else setZoom(zoom + Number(v));
    }));

    // Preset view buttons, auto-spin, quiz mode (persisted across P75/P77/P76/P78 tab switches!)
    $$('[data-c3d-view]', container).forEach(btn => btn.addEventListener('click', () => {
      $$('[data-c3d-view]', container).forEach(b => b.classList.toggle('active', b === btn));
      const v = btn.dataset.c3dView;
      car3dCam.view = v;
      if (v === 'iso') { yaw = mode.yaw; pitch = mode.pitch; }
      else if (v === 'top') { yaw = 0; pitch = 1.22; autoSpin = false; car3dCam.autoSpin = false; $('[data-c3d-auto]', container).classList.remove('active'); }
      else if (v === 'side') { yaw = 0; pitch = 0.06; autoSpin = false; car3dCam.autoSpin = false; $('[data-c3d-auto]', container).classList.remove('active'); }
      car3dCam.yaw = yaw;
      car3dCam.pitch = pitch;
    }));
    $('[data-c3d-auto]', container).addEventListener('click', e => {
      autoSpin = !autoSpin;
      car3dCam.autoSpin = autoSpin;
      e.currentTarget.classList.toggle('active', autoSpin);
    });
    $('[data-c3d-quiz]', container).addEventListener('click', e => {
      quizMode = !quizMode;
      car3dCam.quizMode = quizMode;
      revealedSet.clear();
      selectedId = null;
      e.currentTarget.classList.toggle('active', quizMode);
      updateInfoBox(null);
    });
    if (quizMode) updateInfoBox(null);

    rafId = requestAnimationFrame(loop);
  }

  // ===== 5 Interactive Labs (Embedded Directly Inside Their Knowledge Points) =====
  function mountLabInto(container, labId, prefix) {
    if (!container) return;
    if (labId === 'lab-wave') {
      container.innerHTML = `
        <div class="lab-controls">
          <label style="font-size:12.5px;font-weight:700;">二进制序列：</label>
          <input type="text" class="lab-input" id="${prefix}-bits" value="01001101" maxlength="12" style="width:130px;">
          <button type="button" class="btn btn-primary btn-sm" id="${prefix}-draw">刷新波形</button>
          <button type="button" class="btn btn-sm" data-preset="10110010">例：10110010</button>
          <button type="button" class="btn btn-sm" data-preset="01001101">例：01001101</button>
        </div>
        <div class="svg-frame"><svg id="${prefix}-svg" viewBox="0 0 760 270" width="740"></svg></div>
      `;
      const draw = () => {
        let bits = ($('#' + prefix + '-bits').value || '').replace(/[^01]/g, '');
        if (!bits) bits = '01001101';
        $('#' + prefix + '-bits').value = bits;
        drawWaveSvg($('#' + prefix + '-svg'), bits);
      };
      $('#' + prefix + '-draw').addEventListener('click', draw);
      $('#' + prefix + '-bits').addEventListener('input', draw);
      $$('[data-preset]', container).forEach(b => b.addEventListener('click', () => {
        $('#' + prefix + '-bits').value = b.dataset.preset; draw();
      }));
      draw();
    } else if (labId === 'lab-crc') {
      container.innerHTML = `
        <div class="lab-controls">
          <button type="button" class="btn btn-sm active" data-crc="101001101|11011">例3-1 (图例)</button>
          <button type="button" class="btn btn-sm" data-crc="1010001101|110101">PPT原题1 (高位补0)</button>
          <button type="button" class="btn btn-sm" data-crc="1101011011|10011">PPT原题2</button>
          <span style="width:1px;height:16px;background:var(--border);"></span>
          <label style="font-size:12px;font-weight:700;">M：</label>
          <input type="text" class="lab-input" id="${prefix}-m" value="101001101" style="width:112px;">
          <label style="font-size:12px;font-weight:700;">G(x)位串：</label>
          <input type="text" class="lab-input" id="${prefix}-p" value="11011" style="width:82px;">
        </div>
        <div class="lab-controls">
          <button type="button" class="btn btn-primary btn-sm" id="${prefix}-play">▶ 自动动画演示</button>
          <button type="button" class="btn btn-sm" id="${prefix}-prev">◀ 上一步</button>
          <button type="button" class="btn btn-sm" id="${prefix}-next">下一步 ▶</button>
          <button type="button" class="btn btn-sm" id="${prefix}-reset">⏮ 重置</button>
          <button type="button" class="btn btn-sm" id="${prefix}-full">⏭ 完整竖式</button>
          <select id="${prefix}-speed" class="select-ctrl" aria-label="动画速度">
            <option value="1300">慢速 (1.3s)</option>
            <option value="850" selected>中速 (0.85s)</option>
            <option value="450">快速 (0.45s)</option>
          </select>
          <button type="button" class="btn btn-sm" id="${prefix}-verify">🔍 接收端验算</button>
        </div>
        <div class="crc-grid">
          <div class="crc-steps-pane" id="${prefix}-steps"></div>
          <div class="crc-board-pane">
            <div style="display:flex;justify-content:space-between;align-items:center;margin-bottom:8px;">
              <strong style="font-size:13px;color:var(--text-2);">✏️ 模 2 除法对齐竖式（相同为0，不同为1）</strong>
              <span class="badge badge-qtype" id="${prefix}-prog">准备就绪</span>
            </div>
            <div class="crc-ld" id="${prefix}-board"></div>
            <div id="${prefix}-vout" style="margin-top:8px;"></div>
          </div>
        </div>
      `;

      let crcData = null;
      let curStage = 0; // 0: 定阶位串, 1: 补零被除数, 2..2+steps.length-1: 各步异或, 2+steps.length: 最终余数结论
      let playTimer = null;
      let verifyTimer = null;

      function clearVerify() {
        if (verifyTimer) { clearTimeout(verifyTimer); verifyTimer = null; }
        const vo = $('#' + prefix + '-vout');
        if (vo) vo.innerHTML = '';
      }

      function stopPlay() {
        if (playTimer) { clearInterval(playTimer); playTimer = null; }
        const btn = $('#' + prefix + '-play');
        if (btn) btn.textContent = '▶ 自动动画演示';
      }

      function polyFromBits(P) {
        const deg = P.length - 1;
        const terms = [];
        for (let i = 0; i < P.length; i++) {
          if (P[i] === '1') {
            const p = deg - i;
            if (p === 0) terms.push('1');
            else if (p === 1) terms.push('x');
            else terms.push('x<sup>' + p + '</sup>');
          }
        }
        return terms.join(' + ') || '0';
      }

      function renderCrcStage() {
        if (!crcData) return;
        const d = crcData;
        const totalStages = d.steps.length + 2; // 0..totalStages
        const st = Math.max(0, Math.min(totalStages, curStage));
        const activeXorIdx = st - 2; // 0-based index into d.steps
        const isDone = st >= totalStages;

        // 1. Left Pane: 规范解题步骤
        const powHeaders = Array.from({ length: d.P.length }, (_, i) => `<span>x<sup>${d.P.length - 1 - i}</sup></span>`).join('');
        const powBits = d.P.split('').map(b => `<span class="${b === '0' ? 'crc-poly-zero' : ''}">${b}</span>`).join('');

        let narrator = '';
        if (st === 0) {
          narrator = `<strong>步骤 ①：</strong>由 G(x) 最高次幂得 <strong>r = ${d.r}</strong>（CRC 占 ${d.r} 位）；按降幂写出位串 <strong>${d.P}</strong>（缺项处补 0）。`;
        } else if (st === 1) {
          narrator = `<strong>步骤 ②：</strong>在信息位 M = ${d.M} 末尾补 <strong>${d.r} 个 0</strong>，得到被除数 x<sup>${d.r}</sup>M(x) = ${d.M}<span class="crc-bit-pad">${'0'.repeat(d.r)}</span>。`;
        } else if (activeXorIdx < d.steps.length) {
          const s = d.steps[activeXorIdx];
          const pullNote = s.pulled ? `，从被除数拉下 <span class="crc-bit-drop">${s.pulled}</span>` : '';
          const skipNote = s.skipped > 0 ? `跳过前导 ${s.skipped} 个 0` : '首位为 1 直接对齐';
          narrator = `<strong>第 ${activeXorIdx + 1}/${d.steps.length} 步模 2 除：</strong>${skipNote}，用 <code>${s.window}</code> ⊕ <code>${d.P}</code>（相同为0，不同为1）= <code>${s.xorRes}</code>${pullNote}。`;
        } else {
          narrator = `<strong>🎉 计算完成！</strong>已拉完所有被除数位，剩下不足 ${d.P.length} 位的 <strong>${d.r} 位余数 R = ${d.R}</strong> 即为 CRC 校验码，拼接得发送码元 <strong>${d.T}</strong>！`;
        }

        $('#' + prefix + '-steps').innerHTML = `
          <div class="crc-step-box ${st === 0 ? 'active-step' : 'done-step'}">
            <div><strong>① 定阶与多项式转位串</strong></div>
            <div style="margin-top:3px;">G(x) = ${polyFromBits(d.P)} ⇒ 最高次幂 <strong>r = ${d.r}</strong>，CRC 为 <strong>${d.r} 位</strong></div>
            <div class="crc-poly-tbl" style="grid-template-columns:repeat(${d.P.length}, auto);">${powHeaders}${powBits}</div>
          </div>
          <div class="crc-step-box ${st === 1 ? 'active-step' : (st > 1 ? 'done-step' : '')}">
            <div><strong>② 信息位左移 r 位（末尾补 ${d.r} 个 0）</strong></div>
            <div style="font-family:var(--font-mono);margin-top:3px;">x<sup>${d.r}</sup>M(x) = ${d.M}<span class="crc-bit-pad">${'0'.repeat(d.r)}</span></div>
          </div>
          <div class="crc-step-box ${st >= 2 && !isDone ? 'active-step' : (isDone ? 'done-step' : '')}">
            <div><strong>③ 模 2 除法求余数 R</strong>（<span style="color:var(--accent-text);font-weight:700;">相同为 0，不同为 1</span>）</div>
            <div style="font-size:12.5px;color:var(--text-2);margin-top:2px;">R = x<sup>${d.r}</sup>M(x) % G(x)，每步跳过前导 0 并拉下新位对齐 G(x)。</div>
          </div>
          <div class="crc-narrator">${narrator}</div>
          ${isDone ? `
            <div class="crc-step-box active-step" style="border-left-color:var(--ok);background:var(--ok-soft);">
              <div><strong>④ 最终结果（考试必写全两行）</strong></div>
              <div style="margin-top:4px;">信息 M 的 CRC 校验码：<strong style="font-family:var(--font-mono);color:var(--accent-text);font-size:15px;">${d.R}</strong></div>
              <div style="margin-top:2px;">带 CRC 校验码的码元：<strong style="font-family:var(--font-mono);color:var(--text);font-size:14.5px;">${d.M}<span class="crc-bit-pad">${d.R}</span></strong></div>
            </div>
          ` : ''}
        `;

        // 2. Right Pane: 对齐竖式长除法动画
        $('#' + prefix + '-prog').textContent = isDone ? `已完成 (${d.steps.length}/${d.steps.length} 步)` : (st < 2 ? `准备阶段 ${st + 1}/2` : `第 ${activeXorIdx + 1}/${d.steps.length} 步`);

        const padLeft = (col) => ' '.repeat(d.P.length + 2 + col);
        const rows = [];
        // Top dividend line
        const topBitsHtml = st >= 1
          ? `${d.M}<span class="crc-bit-pad">${'0'.repeat(d.r)}</span>`
          : `${d.M}<span style="opacity:0.25;">${'0'.repeat(d.r)}</span>`;
        rows.push(`<div class="crc-ld-row"><span class="crc-ld-div">${d.P}</span><span class="crc-ld-top">${topBitsHtml}</span></div>`);

        const showStepsCount = st < 2 ? 0 : Math.min(d.steps.length, activeXorIdx + 1);
        for (let i = 0; i < showStepsCount; i++) {
          const s = d.steps[i];
          const isCur = (i === activeXorIdx && !isDone);
          // For step 0, window is already on top line; for step i>0, show current aligned window (already printed as previous result!)
          // Print divisor P under current window with horizontal bar
          rows.push(
            `<div class="crc-ld-row">` +
            `<span>${padLeft(s.col)}</span>` +
            `<span class="crc-ld-bits crc-ld-xor crc-ld-bar ${isCur ? 'crc-ld-active' : ''}">${d.P}</span>` +
            `</div>`
          );

          // Print result line (skipped leading 0s as dim dots + remaining bits + newly pulled bits)
          if (i < d.steps.length - 1) {
            const nextS = d.steps[i + 1];
            const skipDots = s.leadZeros > 0 ? `<span class="crc-bit-skip">${'·'.repeat(s.leadZeros)}</span>` : '';
            const remKeep = s.afterStrip;
            const pulledHtml = s.pulled ? `<span class="crc-bit-drop">${s.pulled}</span>` : '';
            rows.push(
              `<div class="crc-ld-row">` +
              `<span>${padLeft(s.col)}</span>` +
              `<span class="crc-ld-bits">${skipDots}${remKeep}${pulledHtml}</span>` +
              `</div>`
            );
          } else {
            // Final remainder row aligned at the end!
            const finalCol = d.dividend.length - d.r;
            const skipCount = Math.max(0, finalCol - s.col);
            const skipDots = skipCount > 0 ? `<span class="crc-bit-skip">${'·'.repeat(skipCount)}</span>` : '';
            rows.push(
              `<div class="crc-ld-row" style="margin-top:2px;">` +
              `<span>${padLeft(s.col)}</span>` +
              `<span class="crc-ld-bits">${skipDots}<span class="crc-ld-rem">${d.R}</span></span>` +
              `</div>`
            );
          }
        }
        $('#' + prefix + '-board').innerHTML = rows.join('');
      }

      function rebuildCrc(startStage) {
        stopPlay();
        clearVerify();
        const M = ($('#' + prefix + '-m').value || '').replace(/[^01]/g, '');
        const P = ($('#' + prefix + '-p').value || '').replace(/[^01]/g, '');
        if (M.length < 2 || P.length < 2 || P[0] !== '1') {
          $('#' + prefix + '-steps').innerHTML = '<div class="crc-narrator">请输入有效的二进制信息位 M（≥2位）和以 1 开头的除数位串 P。</div>';
          $('#' + prefix + '-board').innerHTML = '';
          crcData = null;
          return;
        }
        crcData = computeHandwrittenCrc(M, P);
        curStage = startStage !== undefined ? startStage : 0;
        renderCrcStage();
      }

      $('#' + prefix + '-play').addEventListener('click', () => {
        if (!crcData) rebuildCrc(0);
        if (playTimer) { stopPlay(); return; }
        const total = crcData.steps.length + 2;
        if (curStage >= total) curStage = 0;
        renderCrcStage();
        $('#' + prefix + '-play').textContent = '⏸ 暂停演示';
        const ms = Number($('#' + prefix + '-speed').value || 850);
        playTimer = setInterval(() => {
          if (curStage < total) {
            curStage++;
            renderCrcStage();
          } else {
            stopPlay();
          }
        }, ms);
      });
      $('#' + prefix + '-prev').addEventListener('click', () => { stopPlay(); if (!crcData) return; curStage = Math.max(0, curStage - 1); renderCrcStage(); });
      $('#' + prefix + '-next').addEventListener('click', () => { stopPlay(); if (!crcData) return; curStage = Math.min(crcData.steps.length + 2, curStage + 1); renderCrcStage(); });
      $('#' + prefix + '-reset').addEventListener('click', () => { stopPlay(); clearVerify(); if (!crcData) return; curStage = 0; renderCrcStage(); });
      $('#' + prefix + '-full').addEventListener('click', () => { stopPlay(); if (!crcData) return; curStage = crcData.steps.length + 2; renderCrcStage(); });
      $('#' + prefix + '-m').addEventListener('input', () => rebuildCrc());
      $('#' + prefix + '-p').addEventListener('input', () => rebuildCrc());
      $('#' + prefix + '-verify').addEventListener('click', () => {
        if (!crcData) return;
        clearVerify();
        const chk = computeHandwrittenCrc(crcData.T, crcData.P, true);
        const ok = /^0+$/.test(chk.R);
        const vo = $('#' + prefix + '-vout');
        vo.innerHTML = `<div class="crc-narrator" style="display:flex;align-items:flex-start;justify-content:space-between;gap:8px;background:${ok ? 'var(--ok-soft)' : 'var(--err-soft)'};border-color:${ok ? 'var(--ok)' : 'var(--err)'};"><span><strong>${ok ? '✅ 接收端验算通过！' : '❌ 验算异常'}</strong> 用发送码元 <code>${crcData.T}</code> 模 2 除以 <code>${crcData.P}</code>，余数 = <strong>${chk.R}</strong>（全 0 表示无误，3 秒后自动收起）。</span><button type="button" class="btn btn-sm btn-ghost" id="${prefix}-vclose" style="padding:1px 6px;">✕</button></div>`;
        const closeBtn = $('#' + prefix + '-vclose');
        if (closeBtn) closeBtn.addEventListener('click', clearVerify);
        verifyTimer = setTimeout(clearVerify, 3000);
      });
      $$('[data-crc]', container).forEach(b => b.addEventListener('click', () => {
        $$('[data-crc]', container).forEach(x => x.classList.toggle('active', x === b));
        const [m, p] = b.dataset.crc.split('|');
        $('#' + prefix + '-m').value = m;
        $('#' + prefix + '-p').value = p;
        rebuildCrc();
      }));

      rebuildCrc();
    } else if (labId === 'lab-csma') {
      container.innerHTML = `
        <div class="lab-controls">
          <button type="button" class="btn btn-sm active" data-algo="non">不坚持 CSMA</button>
          <button type="button" class="btn btn-sm" data-algo="1p">1-坚持 CSMA</button>
          <button type="button" class="btn btn-sm" data-algo="pp">P-坚持 CSMA (P=0.5)</button>
        </div>
        <div class="lab-controls">
          <button type="button" class="btn btn-primary btn-sm" id="${prefix}-sim">▶ 播放动画</button>
          <button type="button" class="btn btn-sm" id="${prefix}-prev-st">◀ 上一阶段</button>
          <button type="button" class="btn btn-sm" id="${prefix}-next-st">下一阶段 ▶</button>
          <button type="button" class="btn btn-sm" id="${prefix}-reset">⏮ 重置</button>
          <select id="${prefix}-speed" class="select-ctrl" aria-label="播放倍速">
            <option value="0.5">0.5× 超慢精看</option>
            <option value="1" selected>1× 舒适速度</option>
            <option value="1.6">1.6× 快速</option>
          </select>
          <span class="badge badge-qtype" id="${prefix}-time-lbl">时间轴：0.0s / 12.0s</span>
        </div>
        <div class="svg-frame" style="padding:8px;">
          <svg id="${prefix}-svg" viewBox="0 0 760 256" width="740"></svg>
        </div>
        <div style="margin-top:8px;padding:10px 12px;border-radius:10px;background:var(--surface);border:1px solid var(--border);">
          <div style="display:flex;align-items:center;gap:10px;">
            <span style="font-size:12px;font-weight:800;color:var(--text-2);white-space:nowrap;">⏱️ 拖动时间轴</span>
            <input type="range" id="${prefix}-scrub" min="0" max="100" step="0.2" value="0" style="flex:1;accent-color:var(--accent);cursor:pointer;">
            <span style="font-size:12px;font-family:var(--font-mono);font-weight:700;color:var(--accent-text);min-width:40px;text-align:right;" id="${prefix}-pct">0%</span>
          </div>
          <div id="${prefix}-stages" style="display:flex;flex-wrap:wrap;gap:6px;margin-top:8px;"></div>
        </div>
        <div class="crc-narrator" id="${prefix}-csma-out" style="margin-top:8px;"></div>
      `;

      let curAlgo = 'non';
      let prog = 0; // 0 .. 100
      let rafId = null;
      let running = false;
      let lastTs = 0;
      let randA = 0.28, randB = 0.74;

      const ALGO_META = {
        non: {
          title: '不坚持 CSMA（忙则放弃监听，随机退避）',
          summary: '冲突率：极低 ✅ | 信道利用：存在空闲浪费 ⚠️ | 核心：先听忙→随机等→错峰发',
          stages: [
            { at: 12, end: 30, label: '① C占总线·A/B听忙退避', col: '#2563eb' },
            { at: 38, end: 52, label: '② 总线空闲浪费窗口', col: '#d97706' },
            { at: 62, end: 76, label: '③ A醒来错峰发送', col: '#059669' },
            { at: 88, end: 100, label: '④ B醒来错峰完成', col: '#7c3aed' },
          ]
        },
        '1p': {
          title: '1-坚持 CSMA（忙则死盯监听，一空立刻发）',
          summary: '冲突率：重载极高 💥 | 信道利用：无空闲浪费 ⚡ | 核心：边听边讲→撞车即停→退避重发',
          stages: [
            { at: 12, end: 28, label: '① C占总线·A/B死盯', col: '#2563eb' },
            { at: 38, end: 50, label: '② 一空同时抢发冲刺', col: '#ea580c' },
            { at: 58, end: 74, label: '③ 💥 碰撞停发+退避', col: '#dc2626' },
            { at: 88, end: 100, label: '④ A率先重发成功', col: '#059669' },
          ]
        },
        pp: {
          title: 'P-坚持 CSMA（时隙空闲按概率 P=0.5 折中发送）',
          summary: '冲突率：较低 🎯 | 信道利用：较高 🎯 | 核心：空闲时掷骰子，不坚持与1-坚持的折中',
          stages: [
            { at: 12, end: 28, label: '① 时隙1：C发送·监听', col: '#2563eb' },
            { at: 38, end: 50, label: '② 时隙2：掷骰 P=0.5 决策', col: '#0284c7' },
            { at: 62, end: 75, label: '③ 时隙2：A独占无冲突发', col: '#059669' },
            { at: 88, end: 100, label: '④ 时隙3：B顺延发完', col: '#7c3aed' },
          ]
        }
      };

      function stopAnim() {
        running = false;
        if (rafId) { cancelAnimationFrame(rafId); rafId = null; }
        const btn = $('#' + prefix + '-sim');
        if (btn) btn.textContent = prog >= 100 ? '▶ 重新播放' : '▶ 播放动画';
      }

      function getCurrentStageIdx(p) {
        if (p <= 0) return -1;
        const sts = ALGO_META[curAlgo].stages;
        for (let i = 0; i < sts.length; i++) {
          if (p <= sts[i].end) return i;
        }
        return sts.length - 1;
      }

      function renderStageButtons() {
        const wrap = $('#' + prefix + '-stages');
        if (!wrap) return;
        const curIdx = getCurrentStageIdx(prog);
        wrap.innerHTML = ALGO_META[curAlgo].stages.map((s, i) => `
          <button type="button" class="btn btn-sm ${curIdx === i ? 'active' : ''}" data-csma-jump="${s.at}">${s.label}</button>
        `).join('');
      }

      function renderCsmaFrame() {
        const svg = $('#' + prefix + '-svg');
        const out = $('#' + prefix + '-csma-out');
        const scrub = $('#' + prefix + '-scrub');
        const pctEl = $('#' + prefix + '-pct');
        const timeEl = $('#' + prefix + '-time-lbl');
        if (!svg || !out) return;

        const p = prog;
        if (scrub) scrub.value = p.toFixed(1);
        if (pctEl) pctEl.textContent = Math.round(p) + '%';
        if (timeEl) timeEl.textContent = `时间轴：${(p * 0.12).toFixed(1)}s / 12.0s`;
        renderStageButtons();

        const busY = 114;
        const xC = 110, xA = 345, xB = 595;
        let busColor = '#94a3b8', busLabel = '信道空闲 (IDLE)';
        let stC = '待机', stA = '有帧待发', stB = '有帧待发';
        let colC = '#64748b', colA = '#0f766e', colB = '#6d28d9';
        let packets = '', fx = '', narrator = '', slotLines = '';

        if (curAlgo === 'pp') {
          for (let sx = 60; sx <= 700; sx += 80) {
            slotLines += `<line x1="${sx}" y1="34" x2="${sx}" y2="184" stroke="#cbd5e1" stroke-dasharray="4,4" stroke-width="1"/>`;
          }
          slotLines += `<text x="700" y="25" text-anchor="end" font-size="11" font-weight="700" fill="#64748b">时隙信道 (Slotted)</text>`;
        }

        if (p === 0) {
          stC = '准备发送'; stA = '有帧待发'; stB = '有帧待发';
          narrator = `<strong>${ALGO_META[curAlgo].title}</strong>：点击「▶ 播放动画」、「下一阶段 ▶」或直接拖动下方时间轴，慢速观察每个时刻的帧传输与退避变化。<br><span style="color:var(--text-2);">${ALGO_META[curAlgo].summary}</span>`;
        } else if (curAlgo === 'non') {
          if (p <= 30) {
            const t = p / 30;
            const px = xC + t * 520;
            busColor = '#2563eb'; busLabel = '信道忙 (BUSY · 节点 C 正在发送)';
            stC = '发送中 📤'; colC = '#2563eb';
            stA = '听忙→放弃监听·随机退避'; stB = '听忙→放弃监听·随机退避';
            packets += `<rect x="${px - 28}" y="${busY - 12}" width="56" height="24" rx="6" fill="#2563eb"/><text x="${px}" y="${busY + 4}" text-anchor="middle" font-size="11" font-weight="800" fill="#fff">帧 C</text>`;
            fx += `<rect x="${xA - 42}" y="156" width="${Math.max(8, 84*(1 - p/52))}" height="7" rx="3" fill="#f59e0b"/><text x="${xA}" y="176" text-anchor="middle" font-size="10.5" fill="#b45309">A 退避计时中</text>`;
            fx += `<rect x="${xB - 42}" y="156" width="${Math.max(8, 84*(1 - p/76))}" height="7" rx="3" fill="#f59e0b"/><text x="${xB}" y="176" text-anchor="middle" font-size="10.5" fill="#b45309">B 退避计时中</text>`;
            narrator = '<strong>① 先听发现信道忙</strong>：节点 C 占用总线发送帧 C；A、B 监听到信道忙后<strong>不再持续监听</strong>，而是各自等待一个随机时间（A 较短，B 较长）。';
          } else if (p <= 52) {
            busColor = '#d97706'; busLabel = '⚠️ 信道已空闲，但 A/B 仍在退避等待中';
            stC = '发送完成 ✅'; stA = '退避等待中…'; stB = '退避等待中…';
            fx += `<rect x="180" y="${busY - 12}" width="400" height="24" rx="6" fill="#fef3c7" stroke="#f59e0b" stroke-dasharray="4,3"/><text x="380" y="${busY + 4}" text-anchor="middle" font-size="11" font-weight="700" fill="#92400e">空闲窗口被浪费（不坚持 CSMA 的主要代价）</text>`;
            fx += `<rect x="${xA - 42}" y="156" width="${Math.max(4, 84*(1 - p/52))}" height="7" rx="3" fill="#f59e0b"/><text x="${xA}" y="176" text-anchor="middle" font-size="10.5" fill="#b45309">A 即将醒来</text>`;
            fx += `<rect x="${xB - 42}" y="156" width="${Math.max(8, 84*(1 - p/76))}" height="7" rx="3" fill="#f59e0b"/><text x="${xB}" y="176" text-anchor="middle" font-size="10.5" fill="#b45309">B 仍在退避</text>`;
            narrator = '<strong>② 信道空闲浪费</strong>：节点 C 已发完，但因 A 和 B 没持续盯着总线，总线白白闲置了一段，延迟有所增加。';
          } else if (p <= 76) {
            const t = (p - 52) / 24;
            const px = xA + t * 300;
            busColor = '#059669'; busLabel = '信道忙 (A 退避结束，听闲后错峰发送)';
            stC = '完成 ✅'; stA = '听闲→发送 📤'; colA = '#059669'; stB = '退避中…';
            packets += `<rect x="${px - 26}" y="${busY - 12}" width="52" height="24" rx="6" fill="#059669"/><text x="${px}" y="${busY + 4}" text-anchor="middle" font-size="11" font-weight="800" fill="#fff">帧 A</text>`;
            fx += `<rect x="${xB - 42}" y="156" width="${Math.max(4, 84*(1 - p/76))}" height="7" rx="3" fill="#f59e0b"/><text x="${xB}" y="176" text-anchor="middle" font-size="10.5" fill="#b45309">B 即将醒来</text>`;
            narrator = '<strong>③ A 错峰发送（0 冲突）</strong>：A 的随机退避先结束，重新监听发现总线空闲，顺利发送帧 A。';
          } else {
            const t = Math.min(1, (p - 76) / 24);
            const px = xB - t * 470;
            busColor = '#7c3aed'; busLabel = p >= 99 ? '✅ 全部错峰完成，全程 0 冲突！' : '信道忙 (B 退避结束，听闲后错峰发送)';
            stC = '完成 ✅'; stA = '完成 ✅'; stB = p >= 99 ? '完成 ✅' : '听闲→发送 📤'; colB = '#7c3aed';
            if (p < 99) packets += `<rect x="${px - 26}" y="${busY - 12}" width="52" height="24" rx="6" fill="#7c3aed"/><text x="${px}" y="${busY + 4}" text-anchor="middle" font-size="11" font-weight="800" fill="#fff">帧 B</text>`;
            narrator = `<strong>④ B 错峰完成</strong>：不坚持算法把冲突概率降到很低，代价是存在空闲浪费。<br><span style="color:var(--text-2);">${ALGO_META.non.summary}</span>`;
          }
        } else if (curAlgo === '1p') {
          if (p <= 28) {
            const t = p / 28;
            const px = xC + t * 520;
            busColor = '#2563eb'; busLabel = '信道忙 (C 发送中 · A/B 死盯监听不松手)';
            stC = '发送中 📤'; colC = '#2563eb'; stA = '👂 持续死盯监听'; stB = '👂 持续死盯监听';
            packets += `<rect x="${px - 28}" y="${busY - 12}" width="56" height="24" rx="6" fill="#2563eb"/><text x="${px}" y="${busY + 4}" text-anchor="middle" font-size="11" font-weight="800" fill="#fff">帧 C</text>`;
            fx += `<text x="${xA}" y="166" text-anchor="middle" font-size="11" font-weight="700" fill="#b83b4a">概率=1 随时抢发</text>`;
            fx += `<text x="${xB}" y="166" text-anchor="middle" font-size="11" font-weight="700" fill="#b83b4a">概率=1 随时抢发</text>`;
            narrator = '<strong>① 1-坚持持续死盯</strong>：C 占用总线期间，A 和 B 一直紧盯信道，一旦空闲就以概率 1 立刻抢发。';
          } else if (p <= 50) {
            const t = (p - 28) / 22;
            const pA = xA + t * 108;
            const pB = xB - t * 108;
            busColor = '#ea580c'; busLabel = '⚡ C 刚结束！A 与 B 零延迟同时抢发，正相向冲刺！';
            stC = '完成 ✅'; stA = '同时抢发 📤'; stB = '同时抢发 📤';
            packets += `<rect x="${pA - 24}" y="${busY - 12}" width="48" height="24" rx="6" fill="#059669"/><text x="${pA}" y="${busY + 4}" text-anchor="middle" font-size="11" font-weight="800" fill="#fff">帧 A</text>`;
            packets += `<rect x="${pB - 24}" y="${busY - 12}" width="48" height="24" rx="6" fill="#7c3aed"/><text x="${pB}" y="${busY + 4}" text-anchor="middle" font-size="11" font-weight="800" fill="#fff">帧 B</text>`;
            narrator = '<strong>② 同时抢发（零空闲但必撞车）</strong>：总线刚变空的瞬间，A 和 B 同时发出数据帧，两帧在总线中段迎头逼近！';
          } else if (p <= 74) {
            const pulse = 18 + Math.sin((p - 50) * 0.6) * 5;
            const midX = (xA + xB) / 2;
            busColor = '#dc2626'; busLabel = '💥 碰撞发生！边听边讲检测到冲突 → 立即停发 + 退避';
            stC = '完成 ✅'; stA = '冲突即停 🛑'; colA = '#dc2626'; stB = '冲突即停 🛑'; colB = '#dc2626';
            fx += `<circle cx="${midX}" cy="${busY}" r="${pulse}" fill="rgba(220,38,38,0.2)" stroke="#dc2626" stroke-width="2.5"/>`;
            fx += `<text x="${midX}" y="${busY + 4}" text-anchor="middle" font-size="12.5" font-weight="900" fill="#dc2626">💥 碰撞 COLLISION</text>`;
            fx += `<text x="${midX}" y="164" text-anchor="middle" font-size="11" font-weight="700" fill="#dc2626">发 JAM 干扰信号通知全网 → 执行二进制指数随机退避</text>`;
            narrator = '<strong>③ 冲突检测（CD）与随机退避</strong>：A、B 边发边听发现信号叠加畸变，立刻中止发送、广播 JAM，并随机退避错开重发。';
          } else {
            const t = Math.min(1, (p - 74) / 26);
            const px = xA + t * 310;
            busColor = '#059669'; busLabel = p >= 99 ? '✅ 退避后 A 率先重发成功！' : '退避后 A 率先重发中…';
            stC = '完成 ✅'; stA = p >= 99 ? '重发成功 ✅' : '重发中 📤'; colA = '#059669'; stB = '退避等待下轮';
            if (p < 99) packets += `<rect x="${px - 26}" y="${busY - 12}" width="52" height="24" rx="6" fill="#059669"/><text x="${px}" y="${busY + 4}" text-anchor="middle" font-size="11" font-weight="800" fill="#fff">帧 A</text>`;
            narrator = `<strong>④ 退避重发</strong>：1-坚持消除了空闲浪费，但在多节点争用时冲突概率显著升高。<br><span style="color:var(--text-2);">${ALGO_META['1p'].summary}</span>`;
          }
        } else {
          if (p <= 28) {
            const t = p / 28;
            const px = xC + t * 520;
            busColor = '#2563eb'; busLabel = '时隙 1：C 发送中（A/B 持续监听）';
            stC = '发送中 📤'; colC = '#2563eb'; stA = '监听时隙…'; stB = '监听时隙…';
            packets += `<rect x="${px - 28}" y="${busY - 12}" width="56" height="24" rx="6" fill="#2563eb"/><text x="${px}" y="${busY + 4}" text-anchor="middle" font-size="11" font-weight="800" fill="#fff">帧 C</text>`;
            narrator = '<strong>① 时隙 1 监听</strong>：当前时隙被节点 C 占用，A 和 B 等待下一个空闲时隙边界。';
          } else if (p <= 50) {
            busColor = '#0284c7'; busLabel = '时隙 2 空闲：A、B 按概率 P=0.5 各自掷骰决策';
            stC = '完成 ✅'; stA = `🎲 r=${randA.toFixed(2)} < 0.5 → 发!`; colA = '#059669';
            stB = `🎲 r=${randB.toFixed(2)} ≥ 0.5 → 推迟`; colB = '#b45309';
            fx += `<rect x="${xA - 62}" y="152" width="124" height="24" rx="6" fill="#dcfce7" stroke="#059669"/><text x="${xA}" y="168" text-anchor="middle" font-size="11" font-weight="800" fill="#166534">命中 P=0.5 立即发送</text>`;
            fx += `<rect x="${xB - 66}" y="152" width="132" height="24" rx="6" fill="#fef3c7" stroke="#f59e0b"/><text x="${xB}" y="168" text-anchor="middle" font-size="11" font-weight="800" fill="#92400e">推迟到下一时隙再听</text>`;
            narrator = `<strong>② 概率 P=0.5 折中决策</strong>：时隙 2 空闲，A 掷出 ${randA.toFixed(2)} < 0.5 立即发，B 掷出 ${randB.toFixed(2)} ≥ 0.5 主动让出本时隙，成功避开碰撞！`;
          } else if (p <= 75) {
            const t = (p - 50) / 25;
            const px = xA + t * 310;
            busColor = '#059669'; busLabel = '时隙 2：A 独占发送（无冲突）';
            stC = '完成 ✅'; stA = '发送中 📤'; colA = '#059669'; stB = '等待时隙 3…';
            packets += `<rect x="${px - 26}" y="${busY - 12}" width="52" height="24" rx="6" fill="#059669"/><text x="${px}" y="${busY + 4}" text-anchor="middle" font-size="11" font-weight="800" fill="#fff">帧 A</text>`;
            narrator = '<strong>③ A 在时隙 2 无冲突发送</strong>：总线没有空闲浪费，也没有碰撞。';
          } else {
            const t = Math.min(1, (p - 75) / 25);
            const px = xB - t * 470;
            busColor = '#7c3aed'; busLabel = p >= 99 ? '✅ 时隙 3：B 顺延发完，低冲突 + 高利用率！' : '时隙 3：B 监听空闲后发送…';
            stC = '完成 ✅'; stA = '完成 ✅'; stB = p >= 99 ? '完成 ✅' : '发送中 📤'; colB = '#7c3aed';
            if (p < 99) packets += `<rect x="${px - 26}" y="${busY - 12}" width="52" height="24" rx="6" fill="#7c3aed"/><text x="${px}" y="${busY + 4}" text-anchor="middle" font-size="11" font-weight="800" fill="#fff">帧 B</text>`;
            narrator = `<strong>④ 时隙 3 顺延完成</strong>：P-坚持是不坚持与 1-坚持的折中方案。<br><span style="color:var(--text-2);">${ALGO_META.pp.summary}</span>`;
          }
        }

        const drawNode = (x, label, st, col) => `
          <line x1="${x}" y1="70" x2="${x}" y2="${busY}" stroke="${col}" stroke-width="2.2"/>
          <circle cx="${x}" cy="${busY}" r="4.5" fill="${col}"/>
          <rect x="${x - 62}" y="28" width="124" height="42" rx="9" fill="#ffffff" stroke="${col}" stroke-width="2"/>
          <text x="${x}" y="46" text-anchor="middle" font-size="12" font-weight="800" fill="#1e293b">${label}</text>
          <text x="${x}" y="62" text-anchor="middle" font-size="10" font-weight="700" fill="${col}">${st}</text>
        `;

        // Draw bottom visual timeline axis with 4 labeled colored phase bands + playhead needle
        const tlX = 58, tlW = 644, tlY = 204;
        const sts = ALGO_META[curAlgo].stages;
        let prevEnd = 0;
        let tlBands = '';
        sts.forEach((s, idx) => {
          const x1 = tlX + (prevEnd / 100) * tlW;
          const w1 = ((s.end - prevEnd) / 100) * tlW;
          const activeBand = p > prevEnd && p <= s.end;
          tlBands += `<rect x="${x1.toFixed(1)}" y="${tlY}" width="${Math.max(4, w1 - 2).toFixed(1)}" height="18" rx="4" fill="${s.col}" fill-opacity="${activeBand ? '0.92' : '0.24'}"/>`;
          tlBands += `<text x="${(x1 + w1 / 2).toFixed(1)}" y="${tlY + 12.5}" text-anchor="middle" font-size="10" font-weight="700" fill="${activeBand ? '#fff' : '#334155'}">${idx + 1}. ${s.label.replace(/^[①②③④]\s*/, '').slice(0, 9)}</text>`;
          prevEnd = s.end;
        });
        const playX = tlX + (p / 100) * tlW;

        svg.innerHTML = `
          <rect x="0" y="0" width="760" height="256" rx="10" fill="#f8fafc"/>
          ${slotLines}
          <text x="16" y="20" font-size="12" font-weight="800" fill="#1e293b">${ALGO_META[curAlgo].title}</text>
          <rect x="44" y="${busY - 8}" width="14" height="16" rx="3" fill="#475569"/>
          <rect x="702" y="${busY - 8}" width="14" height="16" rx="3" fill="#475569"/>
          <line x1="58" y1="${busY}" x2="702" y2="${busY}" stroke="${busColor}" stroke-width="5" stroke-linecap="round"/>
          <text x="380" y="${busY + 24}" text-anchor="middle" font-size="11.5" font-weight="800" fill="${busColor}">${busLabel}</text>
          ${drawNode(xC, '节点 C', stC, colC)}
          ${drawNode(xA, '节点 A', stA, colA)}
          ${drawNode(xB, '节点 B', stB, colB)}
          ${packets}
          ${fx}
          <!-- Visual Timeline Ruler -->
          <text x="16" y="${tlY + 13}" font-size="10.5" font-weight="800" fill="#64748b">时间轴</text>
          ${tlBands}
          <line x1="${playX.toFixed(1)}" y1="${tlY - 5}" x2="${playX.toFixed(1)}" y2="${tlY + 24}" stroke="#b83b4a" stroke-width="2.5"/>
          <circle cx="${playX.toFixed(1)}" cy="${tlY - 5}" r="4" fill="#b83b4a"/>
          <text x="${tlX}" y="${tlY + 36}" font-size="10" fill="#64748b">0s</text>
          <text x="${tlX + tlW * 0.25}" y="${tlY + 36}" text-anchor="middle" font-size="10" fill="#64748b">3s</text>
          <text x="${tlX + tlW * 0.5}" y="${tlY + 36}" text-anchor="middle" font-size="10" fill="#64748b">6s</text>
          <text x="${tlX + tlW * 0.75}" y="${tlY + 36}" text-anchor="middle" font-size="10" fill="#64748b">9s</text>
          <text x="${tlX + tlW}" y="${tlY + 36}" text-anchor="end" font-size="10" fill="#64748b">12s</text>
        `;
        out.innerHTML = narrator;
      }

      function startAnim() {
        if (running) { stopAnim(); return; }
        if (prog >= 100) {
          prog = 0;
          randA = 0.14 + Math.random() * 0.28;
          randB = 0.56 + Math.random() * 0.36;
        }
        running = true;
        lastTs = performance.now();
        $('#' + prefix + '-sim').textContent = '⏸ 暂停';
        function tick(now) {
          if (!running) return;
          const dt = Math.min(60, now - lastTs);
          lastTs = now;
          const spd = Number(($('#' + prefix + '-speed') || {}).value || 1);
          // 12 seconds full duration at 1x speed (100 / 12000 = 0.00833 per ms)
          prog = Math.min(100, prog + dt * 0.00833 * spd);
          renderCsmaFrame();
          if (prog < 100) rafId = requestAnimationFrame(tick);
          else stopAnim();
        }
        rafId = requestAnimationFrame(tick);
      }

      $$('[data-algo]', container).forEach(b => b.addEventListener('click', () => {
        stopAnim();
        curAlgo = b.dataset.algo;
        prog = 0;
        $$('[data-algo]', container).forEach(x => x.classList.toggle('active', x === b));
        renderCsmaFrame();
      }));
      $('#' + prefix + '-sim').addEventListener('click', startAnim);
      $('#' + prefix + '-reset').addEventListener('click', () => { stopAnim(); prog = 0; renderCsmaFrame(); });
      $('#' + prefix + '-scrub').addEventListener('input', e => {
        stopAnim();
        prog = Number(e.target.value);
        renderCsmaFrame();
      });
      $('#' + prefix + '-prev-st').addEventListener('click', () => {
        stopAnim();
        const sts = ALGO_META[curAlgo].stages;
        const idx = getCurrentStageIdx(prog);
        prog = idx <= 0 ? 0 : sts[idx - 1].at;
        renderCsmaFrame();
      });
      $('#' + prefix + '-next-st').addEventListener('click', () => {
        stopAnim();
        const sts = ALGO_META[curAlgo].stages;
        const idx = getCurrentStageIdx(prog);
        const nextIdx = Math.min(sts.length - 1, idx + 1);
        prog = sts[nextIdx].at;
        renderCsmaFrame();
      });
      $('#' + prefix + '-stages').addEventListener('click', e => {
        const b = e.target.closest('[data-csma-jump]');
        if (!b) return;
        stopAnim();
        prog = Number(b.dataset.csmaJump);
        renderCsmaFrame();
      });
      renderCsmaFrame();
    } else if (labId === 'lab-token-tdm') {
      container.innerHTML = `
        <div class="lab-controls">
          <button type="button" class="btn btn-sm active" data-tt-tab="token">🎫 令牌环 vs 令牌总线（PS/NS逻辑环）</button>
          <button type="button" class="btn btn-sm" data-tt-tab="tdm">⏱️ 时分复用 TDM vs 统计时分复用 STDM</button>
          <button type="button" class="btn btn-primary btn-sm" id="${prefix}-hop">▶ 传一次令牌</button>
        </div>
        <div class="svg-frame" style="padding:8px;">
          <svg id="${prefix}-svg" viewBox="0 0 760 255" width="740"></svg>
        </div>
        <div class="crc-narrator" id="${prefix}-desc" style="margin-top:8px;"></div>
      `;

      let mode = 'token';
      let holder = 0; // 0..3

      function renderTokenTdm() {
        const svg = $('#' + prefix + '-svg');
        const desc = $('#' + prefix + '-desc');
        const hopBtn = $('#' + prefix + '-hop');
        if (!svg || !desc) return;
        if (hopBtn) hopBtn.style.display = mode === 'token' ? 'inline-flex' : 'none';

        if (mode === 'token') {
          const ringPts = [
            { x: 185, y: 56, lb: '站 1' },
            { x: 278, y: 126, lb: '站 2' },
            { x: 185, y: 196, lb: '站 3' },
            { x: 92,  y: 126, lb: '站 4' },
          ];
          const ringNodes = ringPts.map((pt, i) => {
            const act = i === holder;
            return `
              <rect x="${pt.x - 32}" y="${pt.y - 16}" width="64" height="32" rx="8" fill="${act ? '#fef3c7' : '#ffffff'}" stroke="${act ? '#d97706' : '#475569'}" stroke-width="${act ? 2.6 : 1.8}"/>
              <text x="${pt.x}" y="${pt.y + 4}" text-anchor="middle" font-size="12" font-weight="800" fill="${act ? '#92400e' : '#1e293b'}">${pt.lb}${act ? ' 🎫' : ''}</text>
            `;
          }).join('');

          // Token Bus: physical order A(420), B(515), C(610), D(705); logical ring order: A(0) -> C(1) -> B(2) -> D(3) -> A
          const busStations = [
            { x: 428, lb: '站 A', ps: 'D', ns: 'C', order: 0 },
            { x: 518, lb: '站 B', ps: 'C', ns: 'D', order: 2 },
            { x: 608, lb: '站 C', ps: 'A', ns: 'B', order: 1 },
            { x: 698, lb: '站 D', ps: 'B', ns: 'A', order: 3 },
          ];
          const busNodes = busStations.map(st => {
            const act = st.order === holder;
            return `
              <line x1="${st.x}" y1="138" x2="${st.x}" y2="176" stroke="${act ? '#d97706' : '#475569'}" stroke-width="2"/>
              <circle cx="${st.x}" cy="176" r="4" fill="${act ? '#d97706' : '#475569'}"/>
              <rect x="${st.x - 34}" y="96" width="68" height="42" rx="8" fill="${act ? '#fef3c7' : '#ffffff'}" stroke="${act ? '#d97706' : '#475569'}" stroke-width="${act ? 2.6 : 1.8}"/>
              <text x="${st.x}" y="114" text-anchor="middle" font-size="11.5" font-weight="800" fill="${act ? '#92400e' : '#1e293b'}">${st.lb}${act ? '🎫' : ''}</text>
              <text x="${st.x}" y="130" text-anchor="middle" font-size="9.5" font-weight="700" fill="#64748b">PS:${st.ps} NS:${st.ns}</text>
            `;
          }).join('');

          svg.innerHTML = `
            <rect x="0" y="0" width="760" height="255" rx="10" fill="#f8fafc"/>
            <!-- Left Panel: Token Ring -->
            <rect x="14" y="14" width="342" height="227" rx="10" fill="#ffffff" stroke="#e2e8f0"/>
            <text x="185" y="34" text-anchor="middle" font-size="13" font-weight="800" fill="#1d4ed8">① 令牌环（物理闭合单向环）</text>
            <ellipse cx="185" cy="126" rx="92" ry="70" fill="none" stroke="#3b82f6" stroke-width="2.5"/>
            <text x="185" y="122" text-anchor="middle" font-size="11" font-weight="800" fill="#1d4ed8">🎫 令牌顺时针传递</text>
            <text x="185" y="138" text-anchor="middle" font-size="10.5" fill="#64748b">持令牌才可发送·绝不冲突</text>
            ${ringNodes}
            <text x="185" y="232" text-anchor="middle" font-size="10.5" font-weight="700" fill="#475569">当前持令牌：站 ${holder + 1}（发完即传给下一站）</text>

            <!-- Right Panel: Token Bus -->
            <rect x="372" y="14" width="374" height="227" rx="10" fill="#ffffff" stroke="#e2e8f0"/>
            <text x="559" y="34" text-anchor="middle" font-size="13" font-weight="800" fill="#7c3aed">② 令牌传递总线（物理总线 + 逻辑环）</text>
            <!-- Logical ring dashed arcs: A->C, C->B, B->D, D->A -->
            <path d="M428,95 Q518,46 608,95" fill="none" stroke="#7c3aed" stroke-width="1.8" stroke-dasharray="5,3"/>
            <path d="M608,95 Q563,66 518,95" fill="none" stroke="#7c3aed" stroke-width="1.8" stroke-dasharray="5,3"/>
            <path d="M518,95 Q608,48 698,95" fill="none" stroke="#7c3aed" stroke-width="1.8" stroke-dasharray="5,3"/>
            <path d="M698,192 Q563,222 428,192" fill="none" stroke="#7c3aed" stroke-width="1.8" stroke-dasharray="5,3"/>
            <text x="559" y="61" text-anchor="middle" font-size="10.5" font-weight="700" fill="#7c3aed">逻辑环顺序：站 A → 站 C → 站 B → 站 D → 站 A</text>
            <!-- Physical Bus -->
            <line x1="392" y1="176" x2="728" y2="176" stroke="#334155" stroke-width="4.5" stroke-linecap="round"/>
            <text x="559" y="194" text-anchor="middle" font-size="10.5" font-weight="700" fill="#334155">物理公共总线（所有站同挂一条干线）</text>
            ${busNodes}
            <text x="559" y="232" text-anchor="middle" font-size="10.5" font-weight="700" fill="#7c3aed">每站只需记住前驱站 PS 与后继站 NS 即可拼出逻辑环</text>
          `;
          const curBus = busStations.find(s => s.order === holder);
          desc.innerHTML = `<strong>🎫 令牌控制核心：</strong>同一时刻全网只有 1 个令牌，<strong>持有令牌的节点（当前：环上站 ${holder + 1} / 总线上${curBus.lb}）</strong>才有权发数据，发完按顺序交接给后继站（NS），因此<strong>完全无冲突、最坏等待时间可精确计算</strong>（适合重载实时工业控制）。`;
        } else {
          // TDM vs STDM comparison diagram
          svg.innerHTML = `
            <rect x="0" y="0" width="760" height="255" rx="10" fill="#f8fafc"/>
            <!-- Left input users -->
            <text x="72" y="26" text-anchor="middle" font-size="12" font-weight="800" fill="#1e293b">4 个终端数据源</text>
            <rect x="18" y="42" width="108" height="32" rx="7" fill="#dbeafe" stroke="#2563eb" stroke-width="1.6"/>
            <text x="72" y="62" text-anchor="middle" font-size="11.5" font-weight="800" fill="#1e40af">A：有数据 (A1,A2)</text>
            <rect x="18" y="84" width="108" height="32" rx="7" fill="#f1f5f9" stroke="#94a3b8" stroke-dasharray="4,3"/>
            <text x="72" y="104" text-anchor="middle" font-size="11.5" font-weight="700" fill="#64748b">B：空闲无数据</text>
            <rect x="18" y="126" width="108" height="32" rx="7" fill="#dcfce7" stroke="#059669" stroke-width="1.6"/>
            <text x="72" y="146" text-anchor="middle" font-size="11.5" font-weight="800" fill="#166534">C：有数据 (C1,C2)</text>
            <rect x="18" y="168" width="108" height="32" rx="7" fill="#f1f5f9" stroke="#94a3b8" stroke-dasharray="4,3"/>
            <text x="72" y="188" text-anchor="middle" font-size="11.5" font-weight="700" fill="#64748b">D：空闲无数据</text>

            <!-- Top Right: TDM -->
            <rect x="150" y="16" width="594" height="106" rx="10" fill="#ffffff" stroke="#e2e8f0"/>
            <text x="166" y="37" font-size="12.5" font-weight="800" fill="#b45309">① 同步时分复用（TDM · 固定死占坑）</text>
            <text x="730" y="37" text-anchor="end" font-size="11" font-weight="700" fill="#b45309">信道利用率仅 50% ⚠️</text>
            <!-- Frame 1 -->
            <rect x="166" y="48" width="66" height="40" rx="5" fill="#2563eb"/><text x="199" y="72" text-anchor="middle" font-size="12" font-weight="800" fill="#fff">A1</text>
            <rect x="236" y="48" width="66" height="40" rx="5" fill="#f1f5f9" stroke="#cbd5e1" stroke-dasharray="4,3"/><text x="269" y="72" text-anchor="middle" font-size="11" fill="#94a3b8">B 空闲</text>
            <rect x="306" y="48" width="66" height="40" rx="5" fill="#059669"/><text x="339" y="72" text-anchor="middle" font-size="12" font-weight="800" fill="#fff">C1</text>
            <rect x="376" y="48" width="66" height="40" rx="5" fill="#f1f5f9" stroke="#cbd5e1" stroke-dasharray="4,3"/><text x="409" y="72" text-anchor="middle" font-size="11" fill="#94a3b8">D 空闲</text>
            <!-- Frame 2 -->
            <rect x="456" y="48" width="66" height="40" rx="5" fill="#2563eb"/><text x="489" y="72" text-anchor="middle" font-size="12" font-weight="800" fill="#fff">A2</text>
            <rect x="526" y="48" width="66" height="40" rx="5" fill="#f1f5f9" stroke="#cbd5e1" stroke-dasharray="4,3"/><text x="559" y="72" text-anchor="middle" font-size="11" fill="#94a3b8">B 空闲</text>
            <rect x="596" y="48" width="66" height="40" rx="5" fill="#059669"/><text x="629" y="72" text-anchor="middle" font-size="12" font-weight="800" fill="#fff">C2</text>
            <rect x="666" y="48" width="66" height="40" rx="5" fill="#f1f5f9" stroke="#cbd5e1" stroke-dasharray="4,3"/><text x="699" y="72" text-anchor="middle" font-size="11" fill="#94a3b8">D 空闲</text>
            <text x="304" y="108" text-anchor="middle" font-size="10.5" fill="#64748b">← 第 1 帧（A/B/C/D 固定顺序，不需地址）→</text>
            <text x="594" y="108" text-anchor="middle" font-size="10.5" fill="#64748b">← 第 2 帧（B/D 没数据也必须空着）→</text>

            <!-- Bottom Right: STDM -->
            <rect x="150" y="134" width="594" height="106" rx="10" fill="#ffffff" stroke="#e2e8f0"/>
            <text x="166" y="155" font-size="12.5" font-weight="800" fill="#059669">② 统计时分复用（STDM · 按需动态分配）</text>
            <text x="730" y="155" text-anchor="end" font-size="11" font-weight="700" fill="#059669">紧凑无空隙 · 利用率大幅提升 ✅</text>
            <rect x="166" y="166" width="96" height="40" rx="6" fill="#2563eb"/><text x="214" y="184" text-anchor="middle" font-size="11.5" font-weight="800" fill="#fff">A1</text><text x="214" y="199" text-anchor="middle" font-size="9.5" fill="#dbeafe">含地址标记 A</text>
            <rect x="268" y="166" width="96" height="40" rx="6" fill="#059669"/><text x="316" y="184" text-anchor="middle" font-size="11.5" font-weight="800" fill="#fff">C1</text><text x="316" y="199" text-anchor="middle" font-size="9.5" fill="#dcfce7">含地址标记 C</text>
            <rect x="370" y="166" width="96" height="40" rx="6" fill="#2563eb"/><text x="418" y="184" text-anchor="middle" font-size="11.5" font-weight="800" fill="#fff">A2</text><text x="418" y="199" text-anchor="middle" font-size="9.5" fill="#dbeafe">含地址标记 A</text>
            <rect x="472" y="166" width="96" height="40" rx="6" fill="#059669"/><text x="520" y="184" text-anchor="middle" font-size="11.5" font-weight="800" fill="#fff">C2</text><text x="520" y="199" text-anchor="middle" font-size="9.5" fill="#dcfce7">含地址标记 C</text>
            <rect x="578" y="166" width="154" height="40" rx="6" fill="#ecfdf5" stroke="#10b981" stroke-dasharray="4,3"/><text x="655" y="190" text-anchor="middle" font-size="11" font-weight="700" fill="#047857">省出一半时间传新数据!</text>
            <text x="448" y="226" text-anchor="middle" font-size="10.5" fill="#475569">只给有数据的终端分配时隙（跳过空闲 B/D），因位置不再固定，每个时隙必须附加源/目的地址标识</text>
          `;
          desc.innerHTML = '<strong>⏱️ TDM vs STDM 核心对比：</strong><strong>TDM</strong> 按固定位置轮流分配（实现简单、无需地址，但空闲终端会浪费时隙）；<strong>STDM</strong> 谁有数据给谁用（信道利用率极高，但需在数据中附加地址标识并配缓冲器）。';
        }
      }

      $$('[data-tt-tab]', container).forEach(b => b.addEventListener('click', () => {
        mode = b.dataset.ttTab;
        $$('[data-tt-tab]', container).forEach(x => x.classList.toggle('active', x === b));
        renderTokenTdm();
      }));
      $('#' + prefix + '-hop').addEventListener('click', () => {
        holder = (holder + 1) % 4;
        renderTokenTdm();
      });
      renderTokenTdm();

    } else if (labId === 'lab-osi') {
      const layerNums = [7,6,5,4,3,2,1];
      container.innerHTML = `
        <div class="osi-stack">
          <div class="osi-layers">
            ${layerNums.map(n => `<button type="button" class="osi-btn ${n === 2 ? 'active' : ''}" data-osi="${n}"><span>L${n} · ${escHtml(OSI_DATA[n].name.replace(/^第 \d 层：/, ''))}</span><span>▸</span></button>`).join('')}
          </div>
          <div class="osi-detail" id="${prefix}-osi-box"></div>
        </div>
      `;
      const showLayer = (n) => {
        const d = OSI_DATA[n];
        const box = $('#' + prefix + '-osi-box');
        const key = 'osi:' + n;
        box.dataset.hlKey = key;
        if (state.labHighlights && state.labHighlights[key]) {
          box.innerHTML = state.labHighlights[key];
          return;
        }
        box.innerHTML = `
          <div style="font-size:15px;font-weight:800;color:var(--accent-text);margin-bottom:6px;">${escHtml(d.name)}</div>
          <div style="margin-bottom:5px;"><strong>数据单元（PDU）：</strong><span class="kw">${escHtml(d.pdu)}</span></div>
          <div style="margin-bottom:5px;"><strong>归层互联设备：</strong><span class="diff-kw">${escHtml(d.dev)}</span></div>
          <div style="margin-bottom:5px;"><strong>核心功能：</strong>${escHtml(d.func)}</div>
          <div style="font-size:12px;color:var(--text-3);">PPT 定位：${escHtml(d.ppt)}</div>
        `;
      };
      $$('[data-osi]', container).forEach(b => b.addEventListener('click', () => {
        $$('[data-osi]', container).forEach(x => x.classList.toggle('active', x === b));
        showLayer(Number(b.dataset.osi));
      }));
      showLayer(2);
    } else if (labId === 'lab-car') {
      const btns = [
        { k: 'door', lb: '🚪 车门/车窗', bus: 'body', color: '#2563eb' },
        { k: 'light', lb: '💡 前后灯光', bus: 'body', color: '#2563eb' },
        { k: 'abs', lb: '⚡ ABS动力', bus: 'power', color: '#dc2626' },
        { k: 'radio', lb: '🎵 车载影音', bus: 'media', color: '#7c3aed' },
      ];
      // 2D Top-Down Car Node Coordinates (viewBox 0 0 760 330, car front on left, rear on right)
      const NODES = {
        headlight: { x: 88,  y: 95,  label: '前灯光 ECU', sub: '远/近/转向灯', bus: 'body' },
        engine:    { x: 145, y: 175, label: '发动机/整车', sub: '动力控制 ECU', bus: 'power' },
        abs:       { x: 155, y: 252, label: 'ABS ECU', sub: '轮速/制动高优', bus: 'power' },
        dash:      { x: 280, y: 122, label: '组合仪表', sub: '告警/状态显示', bus: 'power' },
        doorFL:    { x: 355, y: 66,  label: '左前门锁 ECU', sub: '主驾按键/门窗', bus: 'body' },
        gw:        { x: 388, y: 175, label: '中央控制器 ECU', sub: '内置网关(隔离三网)', bus: 'gw' },
        media:     { x: 388, y: 255, label: '收音机/导航', sub: '娱乐低速 ECU', bus: 'media' },
        doorOthers:{ x: 525, y: 66,  label: '其余三门 ECU', sub: '右前/左后/右后', bus: 'body' },
        doorRL:    { x: 525, y: 274, label: '右侧/后门电机', sub: '同步锁门/升窗', bus: 'body' },
        taillight: { x: 665, y: 175, label: '后灯光 ECU', sub: '尾灯/制动/雾灯', bus: 'body' },
      };
      const FLOWS = {
        door: {
          bus: 'body', color: '#2563eb', badge: '中/低速车身 CAN',
          hops: [
            { from: 'doorFL', to: 'doorFL', tag: '按键采集', note: '① 主驾按下中控锁/升窗键 → 左前门锁 ECU 采集开关量' },
            { from: 'doorFL', to: 'gw', tag: 'CAN广播帧', note: '② 左前门锁 ECU 经中/低速车身 CAN 总线广播车门控制报文' },
            { from: 'gw', to: 'doorOthers', tag: '验收滤波', note: '③ 中央网关记录状态，其余三门 ECU 验收滤波接收控制指令' },
            { from: 'doorOthers', to: 'doorRL', tag: '电机执行', note: '④ 驱动电路 + 继电器/电机驱动四门同步锁门/升窗' },
            { from: 'doorRL', to: 'gw', tag: '状态回传', color: '#059669', note: '⑤ 各门锁执行完毕后，回传门锁状态至中央网关与仪表' },
          ]
        },
        light: {
          bus: 'body', color: '#2563eb', badge: '中/低速车身 CAN',
          hops: [
            { from: 'dash', to: 'gw', tag: '灯光拨杆', note: '① 驾驶员拨动灯光开关 → 开关量输入中央控制器 ECU' },
            { from: 'gw', to: 'headlight', tag: '前灯指令', note: '② 经中/低速 CAN 发往前灯光 ECU → 驱动继电器点亮远/近/转向灯' },
            { from: 'gw', to: 'taillight', tag: '后灯指令', note: '③ 同步发往后灯光 ECU → 驱动继电器点亮尾灯/雾灯' },
            { from: 'headlight', to: 'gw', tag: '状态反馈', color: '#059669', note: '④ 灯光状态经隔离电路反馈回单片机自检并上报中央 ECU' },
          ]
        },
        abs: {
          bus: 'power', color: '#dc2626', badge: '高速动力 CAN (500k~1Mbps)',
          hops: [
            { from: 'abs', to: 'abs', tag: '轮速检测', note: '① 轮速传感器检测到车轮抱死趋势 → ABS ECU 生成最高优先级 ID 报文' },
            { from: 'abs', to: 'engine', tag: '非破坏仲裁', note: '② 高速动力 CAN 逐位仲裁零延迟胜出(≤134μs)，联动发动机 ECU 同步降扭' },
            { from: 'engine', to: 'gw', tag: '网关汇总', note: '③ 实时工况同步汇总至中央控制器 ECU（网关与低速网隔离，防止阻塞）' },
            { from: 'gw', to: 'dash', tag: '仪表告警', color: '#d97706', note: '④ 组合仪表即时点亮 ABS/防滑告警灯，制动液压执行器高频点刹' },
          ]
        },
        radio: {
          bus: 'media', color: '#7c3aed', badge: '低速娱乐 CAN (≤100kbps)',
          hops: [
            { from: 'media', to: 'media', tag: '面板按键', note: '① 操作中控收音机/导航面板 → 娱乐节点采集开关量' },
            { from: 'media', to: 'gw', tag: '低速CAN帧', note: '② 经独立低速娱乐 CAN 与中央网关通信，完全不占用高速动力 CAN 带宽' },
            { from: 'gw', to: 'dash', tag: '信息联动', color: '#059669', note: '③ 经中央网关转发曲目/导航提示至组合仪表显示' },
          ]
        }
      };

      container.innerHTML = `
        <div class="lab-controls">
          <span style="font-size:12.5px;font-weight:700;color:var(--text-2);">车内信号流模拟：</span>
          ${btns.map((b, i) => `<button type="button" class="btn btn-sm ${i === 0 ? 'active' : ''}" data-car-sc="${b.k}">${b.lb}</button>`).join('')}
          <button type="button" class="btn btn-sm btn-primary" id="${prefix}-car-play">⏸ 暂停</button>
          <button type="button" class="btn btn-sm" id="${prefix}-car-replay">↻ 重播</button>
        </div>
        <div class="car-sim-wrap">
          <div class="car-sim-bar">
            <div class="car-legend">
              <span class="car-legend-item"><span class="car-legend-dot" style="background:#dc2626;"></span>高速动力 CAN</span>
              <span class="car-legend-item"><span class="car-legend-dot" style="background:#2563eb;"></span>中/低速车身 CAN</span>
              <span class="car-legend-item"><span class="car-legend-dot" style="background:#7c3aed;"></span>低速娱乐 CAN</span>
              <span class="car-legend-item"><span class="car-legend-dot" style="background:#059669;"></span>状态反馈</span>
            </div>
            <div id="${prefix}-car-stage" style="font-size:12px;font-weight:700;color:var(--accent-text);"></div>
          </div>
          <div class="svg-frame" style="padding:8px;">
            <svg id="${prefix}-car-svg" viewBox="0 0 760 330" width="740" aria-label="轿车CAN总线平面信号流拓扑图"></svg>
          </div>
          <div id="${prefix}-car-hops" style="display:flex;flex-wrap:wrap;gap:6px;margin-top:8px;"></div>
        </div>
        <div class="osi-detail" id="${prefix}-car-box"></div>
      `;

      const svg = $('#' + prefix + '-car-svg');
      const stageEl = $('#' + prefix + '-car-stage');
      const hopsEl = $('#' + prefix + '-car-hops');
      const playBtn = $('#' + prefix + '-car-play');
      const replayBtn = $('#' + prefix + '-car-replay');

      let curKey = 'door';
      let playing = true;
      let hopIdx = 0;
      let hopT = 0;
      let lastTs = 0;
      let rafId = null;

      function busColor(bus) {
        if (bus === 'power') return '#dc2626';
        if (bus === 'body') return '#2563eb';
        if (bus === 'media') return '#7c3aed';
        return '#d97706';
      }

      function renderCarSvg() {
        const flow = FLOWS[curKey];
        const curHop = flow.hops[hopIdx] || flow.hops[0];
        const pFrom = NODES[curHop.from], pTo = NODES[curHop.to];
        const ease = hopT < 0.5 ? 2 * hopT * hopT : 1 - Math.pow(-2 * hopT + 2, 2) / 2;
        const px = pFrom.x + (pTo.x - pFrom.x) * ease;
        const py = pFrom.y + (pTo.y - pFrom.y) * ease;
        const pktColor = curHop.color || flow.color;

        const isBusActive = b => (flow.bus === b);
        const opPower = isBusActive('power') ? 1 : 0.28;
        const opBody  = isBusActive('body')  ? 1 : 0.28;
        const opMedia = isBusActive('media') ? 1 : 0.28;

        const activeNodes = new Set([curHop.from, curHop.to]);
        const nodeHtml = Object.keys(NODES).map(id => {
          const n = NODES[id];
          const isGw = id === 'gw';
          const act = activeNodes.has(id);
          const col = busColor(n.bus);
          const w = isGw ? 124 : 104, h = isGw ? 46 : 38;
          const x = n.x - w / 2, y = n.y - h / 2;
          const op = (isGw || act || isBusActive(n.bus)) ? 1 : 0.42;
          return `
            <g opacity="${op}">
              ${act ? `<rect x="${x - 4}" y="${y - 4}" width="${w + 8}" height="${h + 8}" rx="12" fill="none" stroke="${pktColor}" stroke-width="2.5" stroke-dasharray="5 3"/>` : ''}
              <rect x="${x}" y="${y}" width="${w}" height="${h}" rx="9" fill="${isGw ? '#fef3c7' : 'var(--surface)'}" stroke="${act ? pktColor : col}" stroke-width="${act || isGw ? 2.4 : 1.5}"/>
              <text x="${n.x}" y="${n.y - 3}" text-anchor="middle" font-size="11.5" font-weight="800" fill="${isGw ? '#92400e' : 'var(--text)'}">${n.label}</text>
              <text x="${n.x}" y="${n.y + 12}" text-anchor="middle" font-size="9.5" font-weight="600" fill="${isGw ? '#b45309' : 'var(--text-3)'}">${n.sub}</text>
            </g>
          `;
        }).join('');

        // Pulse ring when from === to (sensor/button capture)
        const pulseR = curHop.from === curHop.to ? (16 + hopT * 18) : (10 + Math.sin(hopT * Math.PI) * 7);
        const pulseOp = curHop.from === curHop.to ? Math.max(0.15, 0.85 - hopT * 0.7) : 0.45;

        svg.innerHTML = `
          <!-- Top-Down 2D Car Body Silhouette -->
          <g>
            <!-- 4 Wheels -->
            <rect x="125" y="18" width="66" height="16" rx="6" fill="var(--text-3)" opacity="0.55"/>
            <rect x="125" y="296" width="66" height="16" rx="6" fill="var(--text-3)" opacity="0.55"/>
            <rect x="540" y="18" width="66" height="16" rx="6" fill="var(--text-3)" opacity="0.55"/>
            <rect x="540" y="296" width="66" height="16" rx="6" fill="var(--text-3)" opacity="0.55"/>
            <!-- Car Outer Chassis -->
            <path d="M 55 82 Q 32 165 55 248 Q 72 292 140 296 L 620 296 Q 692 292 715 245 Q 730 165 715 85 Q 692 38 620 34 L 140 34 Q 72 38 55 82 Z"
                  fill="var(--bg-subtle)" stroke="var(--border-strong)" stroke-width="2.2"/>
            <!-- Windshield & Rear Window (subtle guides) -->
            <path d="M 225 58 Q 205 165 225 272" fill="none" stroke="var(--border-strong)" stroke-width="1.5" stroke-dasharray="5 4" opacity="0.7"/>
            <path d="M 595 62 Q 612 165 595 268" fill="none" stroke="var(--border-strong)" stroke-width="1.5" stroke-dasharray="5 4" opacity="0.7"/>
            <!-- Headlights & Taillights -->
            <ellipse cx="48" cy="95" rx="7" ry="18" fill="${curKey === 'light' ? '#facc15' : '#fde68a'}" stroke="#d97706" stroke-width="1.4"/>
            <ellipse cx="48" cy="235" rx="7" ry="18" fill="${curKey === 'light' ? '#facc15' : '#fde68a'}" stroke="#d97706" stroke-width="1.4"/>
            <ellipse cx="718" cy="112" rx="6" ry="16" fill="${curKey === 'light' ? '#ef4444' : '#fca5a5'}" stroke="#b91c1c" stroke-width="1.4"/>
            <ellipse cx="718" cy="218" rx="6" ry="16" fill="${curKey === 'light' ? '#ef4444' : '#fca5a5'}" stroke="#b91c1c" stroke-width="1.4"/>
            <text x="82" y="25" font-size="11" font-weight="800" fill="var(--text-3)">← 车头（动力舱）</text>
            <text x="615" y="25" font-size="11" font-weight="800" fill="var(--text-3)">车尾（行李舱）→</text>
          </g>

          <!-- 3 Independent CAN Subnets -->
          <!-- High-Speed Powertrain CAN (Red) -->
          <g stroke="#dc2626" fill="none" stroke-linecap="round" stroke-linejoin="round" opacity="${opPower}">
            <path d="M 145 175 L 388 175" stroke-width="${isBusActive('power') ? 4.2 : 2.5}"/>
            <path d="M 155 252 L 155 175" stroke-width="${isBusActive('power') ? 3.2 : 2}"/>
            <path d="M 280 122 L 280 175" stroke-width="${isBusActive('power') ? 3.2 : 2}"/>
          </g>
          <!-- Mid/Low-Speed Body CAN (Blue) -->
          <g stroke="#2563eb" fill="none" stroke-linecap="round" stroke-linejoin="round" opacity="${opBody}">
            <path d="M 88 95 L 355 66 L 525 66 L 665 175 L 525 274 L 388 175" stroke-width="${isBusActive('body') ? 3.6 : 2}" stroke-dasharray="${isBusActive('body') ? '' : '6 4'}"/>
            <path d="M 355 66 L 388 175" stroke-width="${isBusActive('body') ? 3.6 : 2}"/>
            <path d="M 388 175 L 665 175" stroke-width="${isBusActive('body') ? 3.6 : 2}"/>
            <path d="M 88 95 L 220 155 L 388 175" stroke-width="${isBusActive('body') ? 3.2 : 1.8}"/>
            <path d="M 525 66 L 525 274" stroke-width="${isBusActive('body') ? 3.2 : 1.8}"/>
          </g>
          <!-- Low-Speed Entertainment CAN (Purple) -->
          <g stroke="#7c3aed" fill="none" stroke-linecap="round" stroke-linejoin="round" opacity="${opMedia}">
            <path d="M 388 175 L 388 255" stroke-width="${isBusActive('media') ? 4 : 2.2}"/>
            <path d="M 280 122 L 388 175" stroke-width="${isBusActive('media') ? 3 : 1.5}" stroke-dasharray="4 3"/>
          </g>

          <!-- Active Hop Highlight Line -->
          ${curHop.from !== curHop.to ? `<line x1="${pFrom.x}" y1="${pFrom.y}" x2="${pTo.x}" y2="${pTo.y}" stroke="${pktColor}" stroke-width="5" stroke-linecap="round" opacity="0.32"/>` : ''}

          <!-- ECU Nodes -->
          ${nodeHtml}

          <!-- Animated Signal Packet -->
          <g>
            <circle cx="${px}" cy="${py}" r="${pulseR}" fill="${pktColor}" opacity="${pulseOp}"/>
            <circle cx="${px}" cy="${py}" r="7.5" fill="${pktColor}" stroke="#fff" stroke-width="2.2"/>
            <rect x="${px - 34}" y="${py - 28}" width="68" height="18" rx="9" fill="${pktColor}"/>
            <text x="${px}" y="${py - 16}" text-anchor="middle" font-size="10" font-weight="800" fill="#fff">${curHop.tag}</text>
          </g>

          <!-- Bottom Subnet Pill -->
          <rect x="235" y="302" width="290" height="22" rx="11" fill="var(--surface)" stroke="${flow.color}" stroke-width="1.4"/>
          <text x="380" y="317" text-anchor="middle" font-size="11" font-weight="800" fill="${flow.color}">当前激活子网：${flow.badge}</text>
        `;
        stageEl.textContent = curHop.note;
        $$('.car-step-chip', hopsEl).forEach((el, idx) => el.classList.toggle('active', idx === hopIdx));
      }

      function renderHopChips() {
        const flow = FLOWS[curKey];
        hopsEl.innerHTML = flow.hops.map((h, i) => `
          <button type="button" class="car-step-chip ${i === hopIdx ? 'active' : ''}" data-car-hop="${i}">
            <span>${i + 1}.</span><span>${escHtml(h.tag)}</span>
          </button>
        `).join('');
        $$('[data-car-hop]', hopsEl).forEach(btn => btn.addEventListener('click', () => {
          hopIdx = Number(btn.dataset.carHop);
          hopT = 0.05;
          renderCarSvg();
        }));
      }

      function tick(ts) {
        if (!document.body.contains(svg)) { rafId = null; return; }
        if (playing) {
          if (!lastTs) lastTs = ts;
          const dt = Math.min(80, ts - lastTs);
          lastTs = ts;
          hopT += dt / 1650; // ~1.65s per hop so every step is easy to follow
          if (hopT >= 1) {
            hopT = 0;
            const total = FLOWS[curKey].hops.length;
            hopIdx = (hopIdx + 1) % total;
          }
          renderCarSvg();
        } else {
          lastTs = 0;
        }
        rafId = requestAnimationFrame(tick);
      }

      const showSc = (k) => {
        const s = CAR_SCENARIOS[k];
        if (!s) return;
        curKey = k;
        hopIdx = 0;
        hopT = 0;
        lastTs = 0;
        renderHopChips();
        renderCarSvg();
        const box = $('#' + prefix + '-car-box');
        const key = 'car:' + k;
        box.dataset.hlKey = key;
        if (state.labHighlights && state.labHighlights[key]) {
          box.innerHTML = state.labHighlights[key];
          return;
        }
        box.innerHTML = `
          <p style="margin:0 0 8px;font-weight:700;">${escHtml(s.desc)}</p>
          <div style="display:flex;flex-wrap:wrap;align-items:center;gap:5px;">
            ${s.steps.map((st, idx) => `<span class="badge badge-qtype">${idx+1}. ${escHtml(st)}</span>${idx < s.steps.length - 1 ? '<span style="color:var(--text-3);">→</span>' : ''}`).join('')}
          </div>
        `;
      };

      playBtn.addEventListener('click', () => {
        playing = !playing;
        playBtn.textContent = playing ? '⏸ 暂停' : '▶ 播放';
        if (playing) lastTs = 0;
      });
      replayBtn.addEventListener('click', () => {
        hopIdx = 0; hopT = 0; lastTs = 0; playing = true;
        playBtn.textContent = '⏸ 暂停';
        renderCarSvg();
      });
      $$('[data-car-sc]', container).forEach(b => b.addEventListener('click', () => {
        $$('[data-car-sc]', container).forEach(x => x.classList.toggle('active', x === b));
        showSc(b.dataset.carSc);
      }));
      showSc('door');
      if (!rafId) rafId = requestAnimationFrame(tick);
    }
  }

  function drawWaveSvg(svg, bits) {
    const n = bits.length, x0 = 105, w = 630, bw = w / n;
    const rows = [
      { name: 'NRZ 不归零', y: 46, color: '#2563eb' },
      { name: 'RZ 归零码', y: 102, color: '#059669' },
      { name: '曼彻斯特', y: 158, color: '#b83b4a' },
      { name: '差分曼彻斯特', y: 214, color: '#7c3aed' },
    ];
    let out = '';
    for (let i = 0; i <= n; i++) {
      const x = x0 + i * bw;
      out += `<line x1="${x}" y1="22" x2="${x}" y2="252" stroke="#cbd5e1" stroke-dasharray="3,3" stroke-width="1"/>`;
      if (i < n) out += `<text x="${x + bw/2}" y="16" text-anchor="middle" font-size="13" font-weight="800" fill="#1e293b">${bits[i]}</text>`;
    }
    const buildPath = (pts) => pts.map((p, i) => (i === 0 ? 'M' : 'L') + p[0].toFixed(1) + ',' + p[1].toFixed(1)).join(' ');
    let p1 = [], p2 = [], p3 = [], p4 = [], curHigh = true;
    for (let i = 0; i < n; i++) {
      const y1 = bits[i] === '1' ? 32 : 60;
      p1.push([x0 + i*bw, y1], [x0 + (i+1)*bw, y1]);
      const y2 = bits[i] === '1' ? 88 : 116;
      p2.push([x0 + i*bw, y2], [x0 + (i+0.5)*bw, y2], [x0 + (i+0.5)*bw, 102], [x0 + (i+1)*bw, 102]);
      const y3A = bits[i] === '1' ? 144 : 172, y3B = bits[i] === '1' ? 172 : 144;
      p3.push([x0 + i*bw, y3A], [x0 + (i+0.5)*bw, y3A], [x0 + (i+0.5)*bw, y3B], [x0 + (i+1)*bw, y3B]);
      if (bits[i] === '0') curHigh = !curHigh;
      const y4A = curHigh ? 200 : 228;
      curHigh = !curHigh;
      const y4B = curHigh ? 200 : 228;
      p4.push([x0 + i*bw, y4A], [x0 + (i+0.5)*bw, y4A], [x0 + (i+0.5)*bw, y4B], [x0 + (i+1)*bw, y4B]);
    }
    [p1, p2, p3, p4].forEach((pts, idx) => {
      const r = rows[idx];
      out += `<text x="10" y="${r.y + 4}" font-size="12" font-weight="800" fill="${r.color}">${r.name}</text>`;
      out += `<line x1="${x0}" y1="${r.y}" x2="${x0+w}" y2="${r.y}" stroke="#e2e8f0" stroke-width="1"/>`;
      out += `<path d="${buildPath(pts)}" fill="none" stroke="${r.color}" stroke-width="2.5" stroke-linejoin="round"/>`;
    });
    svg.innerHTML = out;
  }

  function computeHandwrittenCrc(M, P, isVerify) {
    const r = P.length - 1;
    const dividend = isVerify ? M : (M + '0'.repeat(r));
    const arr = dividend.split('');
    const steps = [];
    let col = 0;

    // Skip any leading zeros before first division
    while (col <= arr.length - P.length && arr[col] === '0') col++;

    while (col <= arr.length - P.length) {
      const windowStr = arr.slice(col, col + P.length).join('');
      let xorRes = '';
      for (let j = 0; j < P.length; j++) {
        const bit = (arr[col + j] === P[j]) ? '0' : '1';
        arr[col + j] = bit;
        xorRes += bit;
      }
      // Find how many leading zeros to skip after XOR
      let nextCol = col;
      while (nextCol < arr.length && arr[nextCol] === '0') nextCol++;
      const leadZeros = Math.min(P.length, nextCol - col);

      let afterStrip = '';
      let pulled = '';
      if (nextCol <= arr.length - P.length) {
        const endOfCur = col + P.length;
        const endOfNext = nextCol + P.length;
        afterStrip = arr.slice(nextCol, Math.min(endOfCur, endOfNext)).join('');
        pulled = arr.slice(Math.max(nextCol, endOfCur), endOfNext).join('');
      }
      steps.push({
        col,
        window: windowStr,
        xorRes,
        leadZeros,
        skipped: nextCol - col,
        afterStrip,
        pulled,
      });
      col = nextCol;
    }
    const R = arr.slice(arr.length - r).join('').padStart(r, '0');
    return { M, P, r, dividend, steps, R, T: M + R };
  }

  // ===== Quiz & Wrong-Question Notebook =====
  const FULL_QUIZ = QUIZ_BANK.map((q, idx) => {
    let ch = q.ch || 'ch2';
    if (!q.ch) {
      const txt = q.q + ' ' + q.exp;
      if (/CH1|现场总线|4~20mA|ERP|MES/i.test(txt)) ch = 'ch1';
      else if (/CH3|CSMA|令牌|拓扑|OSI|中继器|网桥|路由器|网关/i.test(txt)) ch = 'ch3';
      else if (/CH4|CAN|120Ω|显性|隐性|轿车|LIN/i.test(txt)) ch = 'ch4';
      else if (/CH5|DCS|三层|信息层|控制层/i.test(txt)) ch = 'ch5';
    }
    return Object.assign({ id: 'q-' + idx, ch }, q);
  });

  function selectQuizMode(mode) {
    activeQuizMode = mode;
    quizUserAns = {};
    if (mode === 'all') activeQuizList = FULL_QUIZ.slice();
    else if (mode === 'random10') activeQuizList = FULL_QUIZ.slice().sort(() => Math.random() - 0.5).slice(0, 10);
    else if (mode === 'wrong') activeQuizList = FULL_QUIZ.filter(q => state.wrongQuizIds[q.id]);
    else activeQuizList = FULL_QUIZ.filter(q => q.ch === mode);
    renderQuizView();
  }

  function renderQuizView() {
    const wrongCount = Object.keys(state.wrongQuizIds).filter(k => state.wrongQuizIds[k]).length;
    const modes = [
      { id: 'all', lb: `全部 (${FULL_QUIZ.length})` },
      { id: 'ch1', lb: 'CH1' }, { id: 'ch2', lb: 'CH2' }, { id: 'ch3', lb: 'CH3' }, { id: 'ch4', lb: 'CH4' }, { id: 'ch5', lb: 'CH5' },
      { id: 'random10', lb: '🎲 随机10题' },
      { id: 'wrong', lb: `📕 错题本 (${wrongCount})` },
    ];
    $('#quizModeBar').innerHTML = modes.map(m => `<button type="button" class="chip ${activeQuizMode === m.id ? 'active' : ''}" data-qmode="${m.id}">${m.lb}</button>`).join('');
    if (!activeQuizList.length && activeQuizMode === 'all') activeQuizList = FULL_QUIZ.slice();

    const listEl = $('#quizList');
    if (!activeQuizList.length) {
      listEl.innerHTML = `<div class="quiz-card" style="text-align:center;color:var(--text-3);padding:32px;">${activeQuizMode === 'wrong' ? '🎉 错题本目前为空！' : '该分类暂无题目。'}</div>`;
      $('#quizScoreSummary').textContent = '';
      return;
    }

    let answered = 0, correct = 0;
    activeQuizList.forEach(q => { if (quizUserAns[q.id] !== undefined) { answered++; if (quizUserAns[q.id] === q.ans) correct++; } });
    $('#quizScoreSummary').textContent = `已答 ${answered}/${activeQuizList.length} · 正确 ${correct} 题`;

    listEl.innerHTML = activeQuizList.map((q, idx) => {
      const chosen = quizUserAns[q.id], isDone = chosen !== undefined;
      return `
        <div class="quiz-card">
          <div style="display:flex;justify-content:space-between;align-items:center;gap:6px;margin-bottom:6px;flex-wrap:wrap;">
            <span class="badge badge-qtype">${q.ch.toUpperCase()} · 第 ${idx + 1} 题</span>
            <div style="display:flex;align-items:center;gap:6px;">
              ${isDone ? `<button type="button" class="btn btn-sm btn-ghost" data-reset-one="${q.id}">↺ 重做此题</button>` : ''}
              ${state.wrongQuizIds[q.id] ? `<button type="button" class="btn btn-sm btn-ghost" data-remove-wrong="${q.id}">移出错题本 ✓</button>` : ''}
            </div>
          </div>
          <div class="quiz-q-text">${escHtml(q.q.replace(/^\d+\.\s*/, ''))}</div>
          <div class="quiz-opts">
            ${q.opts.map((opt, oi) => {
              let cls = isDone ? (oi === q.ans ? 'correct' : (oi === chosen ? 'wrong' : '')) : '';
              return `<button type="button" class="quiz-opt ${cls}" data-qid="${q.id}" data-oi="${oi}" ${isDone ? 'disabled' : ''}>${String.fromCharCode(65 + oi)}. ${escHtml(opt)}</button>`;
            }).join('')}
          </div>
          ${isDone ? `<div class="quiz-exp"><strong>${chosen === q.ans ? '✅ 正确' : '❌ 有误（已记入错题本）'}</strong> · ${escHtml(q.exp)}</div>` : ''}
        </div>
      `;
    }).join('');
  }

  // ===== 3D Flashcards =====
  function renderFlashcard() {
    const cats = ['all', 'CH1', 'CH2', 'CH3', 'CH4', 'CH5'];
    $('#fcFilterBar').innerHTML = cats.map(c => `<button type="button" class="chip ${fcFilter === c ? 'active' : ''}" data-fc-cat="${c}">${c === 'all' ? '全部 (' + FLASHCARDS.length + ')' : c}</button>`).join('');
    if (!fcList.length) { $('#fcCounter').textContent = '0 / 0'; return; }
    if (fcIdx >= fcList.length) fcIdx = 0;
    const item = fcList[fcIdx];
    $('#fcCounter').textContent = `${fcIdx + 1} / ${fcList.length} · ${item.cat}`;
    $('#fcFrontQ').innerHTML = item.q;
    $('#fcBackA').innerHTML = item.a;
    $('#fcWrap').classList.remove('flipped');
  }

  // ===== 4x100 Mock Exam Papers =====
  function formatClock(sec) {
    return String(Math.floor(sec / 60)).padStart(2, '0') + ':' + String(sec % 60).padStart(2, '0');
  }
  function renderPaperView() {
    const pIdx = state.activePaper || 0, paper = MOCK_PAPERS[pIdx] || MOCK_PAPERS[0];
    $('#paperTabs').innerHTML = MOCK_PAPERS.map((p, i) => `<button type="button" class="chip ${i === pIdx ? 'active' : ''}" data-paper="${i}">${escHtml(p.title)}</button>`).join('');

    let totalGot = 0, totalMax = 0;
    paper.groups.forEach((g, gi) => g.items.forEach((it, ii) => {
      totalMax += it.pts;
      totalGot += Number(state.paperScores[`${pIdx}-${gi}-${ii}`] || 0);
    }));

    $('#paperMeta').innerHTML = `
      <div>
        <div style="font-size:15.5px;font-weight:800;">${escHtml(paper.title)}</div>
        <div style="font-size:12.5px;color:var(--text-2);">${escHtml(paper.subtitle || '')}</div>
      </div>
      <div style="display:flex;flex-wrap:wrap;align-items:center;gap:7px;">
        <span class="progress-pill">自评：${totalGot} / ${totalMax} 分</span>
        <span class="badge" id="paperClock">⏱️ ${formatClock(paperSecLeft)}</span>
        <button type="button" class="btn btn-sm" id="paperTimerBtn">${paperTimerRunning ? '⏸ 暂停' : '▶ 120分计时'}</button>
        <button type="button" class="btn btn-sm" id="paperToggleAllAns">展开/收起答案</button>
        <button type="button" class="btn btn-sm" id="paperResetBtn">清空本卷</button>
      </div>
    `;

    $('#paperBody').innerHTML = paper.groups.map((g, gi) => `
      <div style="margin:16px 0 8px;">
        <h3 style="margin:0;font-size:15.5px;font-weight:800;color:var(--accent-text);">${escHtml(g.title)}</h3>
        <div style="font-size:12.5px;color:var(--text-3);">${escHtml(g.hint || '')}</div>
      </div>
      ${g.items.map((it, ii) => {
        const key = `${pIdx}-${gi}-${ii}`;
        const draft = state.paperDrafts[key] || '';
        const sc = state.paperScores[key] !== undefined ? state.paperScores[key] : '';
        return `
          <div class="paper-q" id="pq-${key}">
            <div class="paper-q-head">
              <div class="paper-q-title">${it.q} <span class="badge badge-freq">${it.pts}分</span></div>
              <div style="display:flex;align-items:center;gap:6px;flex-shrink:0;">
                <input type="number" min="0" max="${it.pts}" step="0.5" class="lab-input" style="width:64px;padding:4px 6px;" placeholder="得分" value="${sc}" data-pscore="${key}" data-pmax="${it.pts}">
                <button type="button" class="btn btn-sm" data-pans="${key}">答案</button>
              </div>
            </div>
            <textarea class="note-textarea" style="min-height:58px;" data-pdraft="${key}" placeholder="在此默写要点或演算步骤...">${escHtml(draft)}</textarea>
            <div class="paper-ans"><strong>参考答案与采分点：</strong><br>${it.ans}</div>
          </div>
        `;
      }).join('')}
    `).join('');
  }

  // ===== Import / Merge Old Notes (.html or .json) & Export =====
  function mergeImportedState(imp) {
    if (!imp || typeof imp !== 'object') return false;
    const mergeMap = (dst, src) => { if (src && typeof src === 'object') Object.assign(dst, src); };
    mergeMap(state.mastered, imp.mastered);
    mergeMap(state.starred, imp.starred);
    mergeMap(state.notes, imp.notes);
    mergeMap(state.labHighlights, imp.labHighlights);
    if (imp.cardEdits && typeof imp.cardEdits === 'object') {
      Object.keys(imp.cardEdits).forEach(cid => {
        const srcEd = imp.cardEdits[cid];
        if (!srcEd || typeof srcEd !== 'object') return;
        const cleanEd = {};
        if (srcEd.title !== undefined) cleanEd.title = srcEd.title;
        if (Array.isArray(srcEd.points)) cleanEd.points = srcEd.points;
        if (srcEd.detail !== undefined) cleanEd.detail = srcEd.detail;
        if (srcEd.mnemonic !== undefined) cleanEd.mnemonic = srcEd.mnemonic;
        state.cardEdits[cid] = Object.assign({}, state.cardEdits[cid] || {}, cleanEd);
      });
    }
    mergeMap(state.wrongQuizIds, imp.wrongQuizIds);
    mergeMap(state.paperDrafts, imp.paperDrafts);
    mergeMap(state.paperScores, imp.paperScores);
    if (Array.isArray(imp.customCards)) {
      const existIds = new Set((state.customCards || []).map(c => c.id));
      imp.customCards.forEach(c => { if (c && c.id && !existIds.has(c.id)) state.customCards.push(c); });
    }
    if (imp.theme) state.theme = imp.theme;
    if (imp.fontScale) state.fontScale = imp.fontScale;
    if (typeof imp.builtinClozeEnabled === 'boolean') state.builtinClozeEnabled = imp.builtinClozeEnabled;
    if (typeof imp.ambientBg === 'boolean') state.ambientBg = imp.ambientBg;
    safeSave();
    applyThemeAndFont();
    applyTopbarCompact();
    applySettingsUi();
    updateMasteryPill();
    renderChapterRow();
    renderStudyContent();
    if (state.activeTab === 'practice') renderPracticeTab();
    if (state.activeTab === 'papers') renderPaperView();
    return true;
  }

  function handleImportFile(file) {
    if (!file) return;
    const reader = new FileReader();
    reader.onload = () => {
      try {
        const text = String(reader.result || '');
        let parsed = null;
        if (file.name.toLowerCase().endsWith('.json')) {
          parsed = JSON.parse(text);
        } else {
          const m = text.match(/window\.__EXPORTED_STATE__\s*=\s*(\{[\s\S]*?\});/);
          if (m) parsed = JSON.parse(m[1]);
        }
        if (!parsed) {
          showToast('未在所选文件中找到可迁移的笔记数据，请确认选择的是「导出笔记版 HTML」或「.json 备份」。');
          return;
        }
        mergeImportedState(parsed);
        const editCnt = Object.keys(parsed.cardEdits || {}).length;
        const noteCnt = Object.keys(parsed.notes || {}).filter(k => (parsed.notes[k] || '').trim()).length;
        const mastCnt = Object.keys(parsed.mastered || {}).filter(k => parsed.mastered[k]).length;
        $('#syncModal').classList.remove('open');
        showToast(`✅ 导入成功！已恢复 ${editCnt} 处卡片修改/高亮、${noteCnt} 条批注、${mastCnt} 项掌握记录`);
      } catch (err) {
        showToast('解析文件失败，请确认文件完整未损坏。');
      }
    };
    reader.readAsText(file, 'utf-8');
  }

  function exportJsonBackup() {
    const payload = {
      exportedAt: new Date().toISOString(),
      theme: state.theme, fontScale: state.fontScale,
      builtinClozeEnabled: state.builtinClozeEnabled !== false,
      mastered: state.mastered, starred: state.starred,
      notes: state.notes, cardEdits: state.cardEdits, labHighlights: state.labHighlights,
      customCards: state.customCards, wrongQuizIds: state.wrongQuizIds,
      paperDrafts: state.paperDrafts, paperScores: state.paperScores,
    };
    const blob = new Blob([JSON.stringify(payload, null, 2)], { type: 'application/json;charset=utf-8' });
    const url = URL.createObjectURL(blob);
    const a = document.createElement('a');
    a.href = url; a.download = '工业控制网络_个人笔记备份.json';
    document.body.appendChild(a); a.click(); a.remove();
    setTimeout(() => URL.revokeObjectURL(url), 1500);
    showToast('已导出个人笔记 JSON 备份！');
  }

  // ===== Export Standalone Offline HTML (With Notes / Clean Shareable Original) =====
  function exportOfflineHtml() {
    const clone = document.documentElement.cloneNode(true);
    const old = clone.querySelector('#exported-state-script');
    if (old) old.remove();
    const sc = document.createElement('script');
    sc.id = 'exported-state-script';
    sc.textContent = 'window.__EXPORTED_STATE__ = ' + JSON.stringify(state).replace(/</g, '\\u003c') + ';';
    const head = clone.querySelector('head');
    if (head) head.insertBefore(sc, head.firstChild);
    const blob = new Blob(['<!DOCTYPE html>\n' + clone.outerHTML], { type: 'text/html;charset=utf-8' });
    const url = URL.createObjectURL(blob);
    const a = document.createElement('a');
    a.href = url; a.download = '工业控制网络期末复习指南_个人笔记版.html';
    document.body.appendChild(a); a.click(); a.remove();
    setTimeout(() => URL.revokeObjectURL(url), 1500);
    showToast('已导出含个人笔记与修改的离线 HTML！');
  }

  function exportCleanHtml() {
    const clone = document.documentElement.cloneNode(true);
    const old = clone.querySelector('#exported-state-script');
    if (old) old.remove();
    // Clear rendered user-specific DOM content so the shared file carries zero personal notes/highlights
    const cardsListEl = clone.querySelector('#cardsList');
    if (cardsListEl) cardsListEl.innerHTML = '';
    const quizListEl = clone.querySelector('#quizList');
    if (quizListEl) quizListEl.innerHTML = '';
    const paperBodyEl = clone.querySelector('#paperBody');
    if (paperBodyEl) paperBodyEl.innerHTML = '';
    const syncModalEl = clone.querySelector('#syncModal');
    if (syncModalEl) syncModalEl.classList.remove('open');
    const settingsModalEl = clone.querySelector('#settingsModal');
    if (settingsModalEl) settingsModalEl.classList.remove('open');
    clone.classList.remove('builtin-cloze-off');
    const toastEl = clone.querySelector('#appToast');
    if (toastEl) toastEl.classList.remove('show');
    const topbarEl = clone.querySelector('#appTopbar');
    if (topbarEl) topbarEl.classList.remove('is-compact');
    clone.setAttribute('data-theme', 'crimson');
    clone.setAttribute('data-mode', 'light');
    clone.classList.remove('ambient-off');
    clone.style.setProperty('--font-scale', '1');
    const blob = new Blob(['<!DOCTYPE html>\n' + clone.outerHTML], { type: 'text/html;charset=utf-8' });
    const url = URL.createObjectURL(blob);
    const a = document.createElement('a');
    a.href = url; a.download = '工业控制网络期末复习指南_纯净原版.html';
    document.body.appendChild(a); a.click(); a.remove();
    setTimeout(() => URL.revokeObjectURL(url), 1500);
    showToast('已导出无个人笔记的原版纯净 HTML，可直接分享！');
  }

  // ===== Event Binding =====
  function bindEvents() {
    $('#themeSelect').addEventListener('change', e => { state.theme = e.target.value; applyThemeAndFont(); safeSave(); });
    $('#dayNightBtn').addEventListener('click', () => {
      const isDark = DARK_THEMES.has(state.theme);
      state.theme = isDark ? (state.lastLightTheme || 'crimson') : (state.lastDarkTheme || 'tokyo-night');
      applyThemeAndFont();
      safeSave();
      showToast(DARK_THEMES.has(state.theme) ? '🌙 已切换至夜间护眼模式' : '☀️ 已切换至日间护眼模式');
    });
    $('#settingAmbientBg').addEventListener('change', e => {
      state.ambientBg = !!e.target.checked;
      applyThemeAndFont();
      safeSave();
      showToast(state.ambientBg ? '已开启柔和动态渐变背景' : '已关闭动态背景（纯色护眼模式）');
    });
    $('#fontDecBtn').addEventListener('click', () => { state.fontScale = Math.max(0.85, Number(((state.fontScale || 1) - 0.08).toFixed(2))); applyThemeAndFont(); safeSave(); });
    $('#fontResetBtn').addEventListener('click', () => { state.fontScale = 1; applyThemeAndFont(); safeSave(); });
    $('#fontIncBtn').addEventListener('click', () => { state.fontScale = Math.min(1.32, Number(((state.fontScale || 1) + 0.08).toFixed(2))); applyThemeAndFont(); safeSave(); });

    $('#globalDetailBtn').addEventListener('click', () => {
      state.globalDetail = !state.globalDetail;
      Object.keys(localCardState).forEach(k => delete localCardState[k].detail);
      $('#globalDetailBtn').classList.toggle('active', state.globalDetail);
      $('#globalDetailBtn').textContent = state.globalDetail ? '📖 原文' : '⚡ 速背';
      safeSave(); renderStudyContent();
    });
    $('#globalClozeBtn').addEventListener('click', () => {
      state.globalCloze = !state.globalCloze;
      Object.keys(localCardState).forEach(k => delete localCardState[k].cloze);
      $('#globalClozeBtn').classList.toggle('active', state.globalCloze);
      safeSave(); renderStudyContent();
    });
    $('#globalBlindBtn').addEventListener('click', () => {
      state.globalBlind = !state.globalBlind;
      Object.keys(localCardState).forEach(k => delete localCardState[k].blind);
      $('#globalBlindBtn').classList.toggle('active', state.globalBlind);
      safeSave(); renderStudyContent();
    });
    $('#openSettingsBtn').addEventListener('click', () => { applySettingsUi(); $('#settingsModal').classList.add('open'); });
    $('#closeSettingsBtn').addEventListener('click', () => $('#settingsModal').classList.remove('open'));
    $('#settingsModal').addEventListener('click', e => { if (e.target.id === 'settingsModal') $('#settingsModal').classList.remove('open'); });
    $('#settingBuiltinCloze').addEventListener('change', e => {
      state.builtinClozeEnabled = !!e.target.checked;
      safeSave();
      applySettingsUi();
      showToast(state.builtinClozeEnabled ? '已启用自带挖空标注' : '已关闭自带挖空标注（仅保留你的自定义挖空）');
    });
    $('#settingTopbarCompact').addEventListener('change', e => {
      state.topbarCompact = !!e.target.checked;
      safeSave();
      applyTopbarCompact();
    });
    $('#settingSidebarOpen').addEventListener('change', e => {
      state.sidebarOpen = !!e.target.checked;
      safeSave();
      renderDrawers();
    });
    $('#settingsOpenSyncBtn').addEventListener('click', () => {
      $('#settingsModal').classList.remove('open');
      $('#syncModal').classList.add('open');
    });
    $('#openSyncBtn').addEventListener('click', () => $('#syncModal').classList.add('open'));
    $('#closeSyncBtn').addEventListener('click', () => $('#syncModal').classList.remove('open'));
    $('#pickImportFileBtn').addEventListener('click', () => $('#importFileInput').click());
    $('#importFileInput').addEventListener('change', e => { handleImportFile(e.target.files[0]); e.target.value = ''; });
    $('#exportJsonBtn').addEventListener('click', exportJsonBackup);
    $('#exportHtmlBtn').addEventListener('click', exportOfflineHtml);
    $('#exportCleanHtmlBtn').addEventListener('click', exportCleanHtml);
    $('#topbarToggleBtn').addEventListener('click', () => {
      state.topbarCompact = !state.topbarCompact;
      safeSave();
      applyTopbarCompact();
    });

    // Main 3 Tabs
    $$('.nav-tab').forEach(btn => btn.addEventListener('click', () => switchMainTab(btn.dataset.tab)));

    // Practice sub-switch
    $('#subQuizBtn').addEventListener('click', () => { state.practiceSub = 'quiz'; safeSave(); renderPracticeTab(); });
    $('#subFcBtn').addEventListener('click', () => { state.practiceSub = 'flashcards'; safeSave(); renderPracticeTab(); });

    // Collapsible Drawers (Master Dock & Mind Map)
    $('#toggleDockBtn').addEventListener('click', () => { state.dockOpen = !state.dockOpen; safeSave(); renderDrawers(); });
    $('#closeDockBtn').addEventListener('click', () => { state.dockOpen = false; safeSave(); renderDrawers(); });
    $('#masterDock').addEventListener('click', e => {
      const tb = e.target.closest('.dock-tab');
      if (tb) { state.dockTab = tb.dataset.dock; safeSave(); renderDrawers(); }
    });
    $('#toggleMmBtn').addEventListener('click', () => { state.mmOpen = !state.mmOpen; safeSave(); renderDrawers(); });
    $('#closeMmBtn').addEventListener('click', () => { state.mmOpen = false; safeSave(); renderDrawers(); });
    $('#toggleSidebarBtn').addEventListener('click', () => { state.sidebarOpen = state.sidebarOpen === false ? true : false; safeSave(); renderDrawers(); });
    $('#hideSidebarBtn').addEventListener('click', () => { state.sidebarOpen = false; safeSave(); renderDrawers(); });

    $('#structTree').addEventListener('click', e => {
      const chBtn = e.target.closest('[data-tree-toggle]');
      if (chBtn) {
        const chId = chBtn.dataset.treeToggle;
        if (state.activeChapter === chId) {
          state.structOpenChs[chId] = !state.structOpenChs[chId];
        } else {
          state.activeChapter = chId;
          state.structOpenChs[chId] = true;
        }
        safeSave(); renderChapterRow(); renderStudyContent();
        return;
      }
      const itemBtn = e.target.closest('[data-tree-jump]');
      if (itemBtn) {
        const cid = itemBtn.dataset.treeJump;
        const chId = itemBtn.dataset.treeCh;
        if (state.activeChapter !== 'all' && state.activeChapter !== chId) {
          state.activeChapter = chId;
          state.structOpenChs[chId] = true;
          renderChapterRow();
        }
        delete state.collapsedCards[cid];
        activeSpyCardId = cid;
        safeSave(); renderStudyContent();
        const target = $('#card-' + cid);
        if (target) {
          target.scrollIntoView({ behavior: 'smooth', block: 'center' });
          target.classList.remove('flash-highlight'); void target.offsetWidth; target.classList.add('flash-highlight');
        }
      }
    });

    // Silky Back-to-Top button + scroll progress ring + scroll spy
    const backBtn = $('#backTopBtn');
    const ringEl = $('#backTopProgress');
    const ringLen = 128.8;
    let scrollTick = false;
    window.addEventListener('scroll', () => {
      if (scrollTick) return;
      scrollTick = true;
      requestAnimationFrame(() => {
        scrollTick = false;
        const y = window.scrollY || document.documentElement.scrollTop || 0;
        const maxY = Math.max(1, document.documentElement.scrollHeight - window.innerHeight);
        const ratio = Math.min(1, Math.max(0, y / maxY));
        if (backBtn) backBtn.classList.toggle('visible', y > 240);
        if (ringEl) ringEl.style.strokeDashoffset = (ringLen * (1 - ratio)).toFixed(1);

        // Lightweight scroll-spy for active card in left structure tree
        if (state.activeTab === 'study' && state.sidebarOpen !== false) {
          const cards = $$('.study-card', $('#cardsList'));
          let curId = null;
          for (const el of cards) {
            const r = el.getBoundingClientRect();
            if (r.top <= 160) curId = el.dataset.cardId;
            else break;
          }
          if (curId && curId !== activeSpyCardId) {
            activeSpyCardId = curId;
            $$('.struct-item', $('#structTree')).forEach(btn => {
              btn.classList.toggle('active', btn.dataset.treeJump === curId);
            });
          }
        }
      });
    }, { passive: true });
    if (backBtn) backBtn.addEventListener('click', smoothScrollToTop);

    // Expand / Collapse all visible cards
    $('#toggleAllCardsBtn').addEventListener('click', () => {
      const cards = getFilteredCards();
      const allCollapsed = cards.every(c => state.collapsedCards[c.id]);
      cards.forEach(c => {
        if (allCollapsed) delete state.collapsedCards[c.id];
        else state.collapsedCards[c.id] = true;
      });
      safeSave(); renderStudyContent();
    });

    $('#openAddCardBtn').addEventListener('click', () => $('#addCardModal').classList.add('open'));
    $('#cardSearchInput').addEventListener('input', e => { state.search = e.target.value; renderStudyContent(); });

    // Chapters & Filters
    $('#chapterRow').addEventListener('click', e => {
      const pill = e.target.closest('.ch-pill');
      if (!pill) return;
      state.activeChapter = pill.dataset.ch;
      safeSave(); renderChapterRow(); renderStudyContent();
    });
    $('#qtypeFilterRow').addEventListener('click', e => {
      const q = e.target.closest('[data-qtype]');
      if (q) {
        const qt = q.dataset.qtype;
        if (qt === 'all') state.selectedQtypes = [];
        else {
          const idx = state.selectedQtypes.indexOf(qt);
          if (idx >= 0) state.selectedQtypes.splice(idx, 1);
          else state.selectedQtypes.push(qt);
        }
        safeSave(); renderFilterChips(); renderStudyContent();
        return;
      }
      const s = e.target.closest('[data-src]');
      if (s) { state.sourceFilter = s.dataset.src; safeSave(); renderFilterChips(); renderStudyContent(); }
    });

    // Mind Map delegation
    $('#mindmapDrawer').addEventListener('click', e => {
      if (e.target.id === 'mmExpandAll') { getFilteredCards().forEach(c => { state.mmExpandedNodes[c.id] = true; }); renderMindMap(getFilteredCards()); return; }
      if (e.target.id === 'mmCollapseAll') { state.mmExpandedNodes = {}; renderMindMap(getFilteredCards()); return; }
      const grp = e.target.closest('[data-mm-group]');
      if (grp) { const k = grp.dataset.mmGroup; state.mmExpandedGroups[k] = state.mmExpandedGroups[k] === false ? true : false; renderMindMap(getFilteredCards()); return; }
      const nd = e.target.closest('[data-mm-node]');
      if (nd) { state.mmExpandedNodes[nd.dataset.mmNode] = !state.mmExpandedNodes[nd.dataset.mmNode]; renderMindMap(getFilteredCards()); return; }
      const jmp = e.target.closest('[data-jump]');
      if (jmp) {
        const cid = jmp.dataset.jump;
        delete state.collapsedCards[cid];
        safeSave(); renderStudyContent();
        const target = $('#card-' + cid);
        if (target) {
          target.scrollIntoView({ behavior: 'smooth', block: 'center' });
          target.classList.remove('flash-highlight'); void target.offsetWidth; target.classList.add('flash-highlight');
        }
      }
    });

    // Preserve text selection/caret when clicking edit-mode cloze toolbar buttons
    $('#cardsList').addEventListener('mousedown', e => {
      if (e.target.closest('[data-edit-act]')) e.preventDefault();
    });

    // Study Cards delegation
    $('#cardsList').addEventListener('click', e => {
      if (e.target.closest('#clearSearchBtn')) {
        state.search = '';
        const si = $('#cardSearchInput'); if (si) si.value = '';
        renderStudyContent();
        return;
      }
      const cardEl = e.target.closest('.study-card');
      if (!cardEl) return;
      const cid = cardEl.dataset.cardId;
      if (!localCardState[cid]) localCardState[cid] = {};
      const st = localCardState[cid];

      // Action buttons (check before header accordion toggle!)
      const actBtn = e.target.closest('[data-act]');
      if (actBtn) {
        e.stopPropagation();
        const act = actBtn.dataset.act;
        if (act === 'detail') { st.detail = !(st.detail !== undefined ? st.detail : state.globalDetail); renderStudyContent(); }
        else if (act === 'cloze') { st.cloze = !(st.cloze !== undefined ? st.cloze : state.globalCloze); renderStudyContent(); }
        else if (act === 'blind') { st.blind = !(st.blind !== undefined ? st.blind : state.globalBlind); renderStudyContent(); }
        else if (act === 'note') { st.note = !st.note; renderStudyContent(); }
        else if (act === 'star') { state.starred[cid] = !state.starred[cid]; safeSave(); renderStudyContent(); }
        else if (act === 'master') { state.mastered[cid] = !state.mastered[cid]; safeSave(); updateMasteryPill(); renderStudyContent(); }
        else if (act === 'edit') {
          if (st.edit) { saveCardDomToEdits(cid, cardEl); st.edit = false; showToast('卡片修改已保存'); }
          else { st.edit = true; st.detail = true; st.blind = false; st.cloze = false; delete state.collapsedCards[cid]; }
          renderStudyContent();
        } else if (act === 'cancel-edit') { st.edit = false; renderStudyContent(); }
        else if (act === 'reset-card') {
          openConfirm('恢复原版内容', '确定放弃这张卡片的自定义修改并恢复为 PPT 原版吗？', () => {
            delete state.cardEdits[cid];
            st.edit = false;
            safeSave(); renderStudyContent();
            showToast('已恢复原版卡片内容');
          });
        }
        else if (act === 'del') {
          openConfirm('删除自定义卡片', '确定要删除这张自定义卡片吗？', () => {
            state.customCards = state.customCards.filter(x => x.id !== cid);
            safeSave(); updateMasteryPill(); renderChapterRow(); renderStudyContent();
            showToast('已删除自定义卡片');
          });
        }
        return;
      }

      // Edit-mode cloze operations (Add / Remove / Clear All)
      const editActBtn = e.target.closest('[data-edit-act]');
      if (editActBtn && st.edit) {
        e.stopPropagation();
        applyEditClozeAction(editActBtn.dataset.editAct, cardEl);
        return;
      }

      // Edit-mode point operations: Add / Delete / Move Up-Down
      const addPtBtn = e.target.closest('[data-pt-add]');
      if (addPtBtn && st.edit) {
        saveCardDomToEdits(cid, cardEl);
        const curCard = getEffectiveCard(getAllCards().find(x => x.id === cid));
        const nextPts = (curCard.points || []).concat(['新要点内容（点击直接修改）']);
        if (String(cid).startsWith('custom-')) {
          const ci = state.customCards.findIndex(x => x.id === cid);
          if (ci >= 0) state.customCards[ci].points = nextPts;
        } else {
          state.cardEdits[cid] = Object.assign({}, state.cardEdits[cid] || {}, { points: nextPts });
        }
        safeSave(); renderStudyContent();
        const newEl = $(`#card-${cid} [data-edit-pt="${nextPts.length - 1}"]`);
        if (newEl) newEl.focus();
        return;
      }
      const delPtBtn = e.target.closest('[data-pt-del]');
      if (delPtBtn && st.edit) {
        saveCardDomToEdits(cid, cardEl);
        const pIdx = Number(delPtBtn.dataset.ptDel);
        const curCard = getEffectiveCard(getAllCards().find(x => x.id === cid));
        const nextPts = (curCard.points || []).slice();
        if (nextPts.length <= 1) { showToast('至少保留 1 条要点'); return; }
        nextPts.splice(pIdx, 1);
        if (String(cid).startsWith('custom-')) {
          const ci = state.customCards.findIndex(x => x.id === cid);
          if (ci >= 0) state.customCards[ci].points = nextPts;
        } else {
          state.cardEdits[cid] = Object.assign({}, state.cardEdits[cid] || {}, { points: nextPts });
        }
        safeSave(); renderStudyContent();
        return;
      }
      const movePtBtn = e.target.closest('[data-pt-move]');
      if (movePtBtn && st.edit) {
        saveCardDomToEdits(cid, cardEl);
        const [iStr, dStr] = movePtBtn.dataset.ptMove.split(':');
        const pIdx = Number(iStr), dir = Number(dStr);
        const curCard = getEffectiveCard(getAllCards().find(x => x.id === cid));
        const nextPts = (curCard.points || []).slice();
        const targetIdx = pIdx + dir;
        if (targetIdx < 0 || targetIdx >= nextPts.length) return;
        const tmp = nextPts[pIdx]; nextPts[pIdx] = nextPts[targetIdx]; nextPts[targetIdx] = tmp;
        if (String(cid).startsWith('custom-')) {
          const ci = state.customCards.findIndex(x => x.id === cid);
          if (ci >= 0) state.customCards[ci].points = nextPts;
        } else {
          state.cardEdits[cid] = Object.assign({}, state.cardEdits[cid] || {}, { points: nextPts });
        }
        safeSave(); renderStudyContent();
        return;
      }

      // Header click: expand/collapse whole knowledge point
      const head = e.target.closest('[data-toggle-card]');
      if (head && !st.edit) {
        if (state.collapsedCards[cid]) delete state.collapsedCards[cid];
        else state.collapsedCards[cid] = true;
        safeSave(); renderStudyContent();
        return;
      }

      // Inline visual sub-block collapse/expand
      const visHead = e.target.closest('[data-toggle-vis]');
      if (visHead) {
        if (state.collapsedVisuals[cid]) delete state.collapsedVisuals[cid];
        else state.collapsedVisuals[cid] = true;
        safeSave(); renderStudyContent();
        return;
      }

      // Car gallery tabs
      const carBtn = e.target.closest('[data-car-svg]');
      if (carBtn) { st.carIdx = Number(carBtn.dataset.carSvg.split(':')[1]); renderStudyContent(); return; }

      // Cloze reveal (always allow user .u-cloze; built-in .kw/.diff-kw only when enabled)
      const kwEl = e.target.closest('.u-cloze, .kw, .diff-kw');
      if (kwEl && cardEl.classList.contains('cloze-on') && !st.edit) {
        const isBuiltin = kwEl.classList.contains('kw') || kwEl.classList.contains('diff-kw');
        if (!isBuiltin || state.builtinClozeEnabled !== false) {
          kwEl.classList.toggle('revealed');
          return;
        }
      }

      // ①② Blind-mode single-row toggle
      const ptRow = e.target.closest('.pt-row');
      if (ptRow && cardEl.classList.contains('blind-on') && !st.edit && !e.target.closest('button')) {
        ptRow.classList.toggle('pt-revealed');
      }
    });

    $('#cardsList').addEventListener('input', e => {
      const ta = e.target.closest('[data-note-input]');
      if (ta) { state.notes[ta.dataset.noteInput] = ta.value; safeSave(); }
    });

    document.addEventListener('mouseup', () => setTimeout(checkSelection, 10));
    $('#hlToolbar').addEventListener('mousedown', e => e.preventDefault());
    $('#hlToolbar').addEventListener('click', e => { const b = e.target.closest('[data-hl]'); if (b) applyHighlight(b.dataset.hl); });

    // Add Custom Card
    $('#closeAddCardBtn').addEventListener('click', () => $('#addCardModal').classList.remove('open'));
    $('#addCardForm').addEventListener('submit', e => {
      e.preventDefault();
      const title = $('#newCardTitle').value.trim(), ptsRaw = $('#newCardPoints').value.trim();
      if (!title || !ptsRaw) { showToast('请填写标题和至少一条要点'); return; }
      const fmtClozeSyntax = raw => escHtml(raw).replace(/\{\{([^{}]+)\}\}/g, '<span class="u-cloze">$1</span>');
      const pts = ptsRaw.split('\n').map(s => s.trim()).filter(Boolean).map(fmtClozeSyntax);
      const rawDet = $('#newCardDetail').value.trim() || '自定义补充考点';
      state.customCards.push({
        id: 'custom-' + Date.now(), ch: $('#newCardCh').value, qtype: $('#newCardQtype').value,
        source: $('#newCardSource').value, freq: '自定义', title, ref: '个人补充卡片',
        mindChips: ptsRaw.split('\n').map(s => s.replace(/\{\{|\}\}/g, '').trim()).filter(Boolean).slice(0, 3).map(s => s.slice(0, 12)),
        points: pts,
        detail: '<p>' + fmtClozeSyntax(rawDet).replace(/\n/g, '<br>') + '</p>',
        mnemonic: $('#newCardMnemonic').value.trim(),
      });
      safeSave(); $('#addCardForm').reset(); $('#addCardModal').classList.remove('open');
      updateMasteryPill(); renderChapterRow(); renderStudyContent();
      showToast('已新增自定义卡片！');
    });

    $('#confirmCancelBtn').addEventListener('click', closeConfirm);
    // Full-Screen HD Image / SVG Lightbox Viewer (Tap image, Zoom, Pinch, Double-Tap, Rotate)
    const svgLbModal = $('#svgLightboxModal');
    const svgLbStage = $('#svgLightboxStage');
    const svgLbCanvas = $('#svgLbCanvas');
    const lbZoomResetBtn = $('#lbZoomResetBtn');
    const lbRotateBtn = $('#lbRotateBtn');
    const lbState = { scale: 1, rotated: false, baseW: 760, baseH: 300, activeEl: null, lastTap: 0, pinchDist: 0, pinchStartScale: 1 };

    function applyLbTransform() {
      if (!lbState.activeEl || !svgLbCanvas) return;
      const w = Math.round(lbState.baseW * lbState.scale);
      const h = Math.round(lbState.baseH * lbState.scale);
      lbState.activeEl.style.width = w + 'px';
      lbState.activeEl.style.height = h + 'px';
      if (lbState.rotated) {
        svgLbCanvas.style.width = h + 'px';
        svgLbCanvas.style.height = w + 'px';
        lbState.activeEl.style.transform = 'rotate(90deg)';
      } else {
        svgLbCanvas.style.width = w + 'px';
        svgLbCanvas.style.height = h + 'px';
        lbState.activeEl.style.transform = '';
      }
      if (lbZoomResetBtn) lbZoomResetBtn.textContent = Math.round(lbState.scale * 100) + '%';
      if (lbRotateBtn) lbRotateBtn.classList.toggle('active', lbState.rotated);
    }

    function openMediaLightbox(mediaEl) {
      if (!mediaEl || !svgLbModal || !svgLbCanvas || !svgLbStage) return;
      const isSvg = mediaEl.tagName.toLowerCase() === 'svg';
      const clone = mediaEl.cloneNode(true);
      clone.removeAttribute('id');
      clone.querySelectorAll('[id]').forEach(el => el.removeAttribute('id'));
      let natW = 760, natH = 300;
      if (isSvg) {
        const vb = (mediaEl.getAttribute('viewBox') || '').trim().split(/[\s,]+/).map(Number);
        if (vb.length === 4 && vb[2] > 0 && vb[3] > 0) { natW = vb[2]; natH = vb[3]; }
        else {
          const rect = mediaEl.getBoundingClientRect();
          natW = Math.max(rect.width || 720, 320);
          natH = Math.max(rect.height || 300, 180);
        }
        clone.removeAttribute('width');
        clone.removeAttribute('height');
      } else {
        natW = mediaEl.naturalWidth || mediaEl.getBoundingClientRect().width || 720;
        natH = mediaEl.naturalHeight || mediaEl.getBoundingClientRect().height || 420;
      }
      const isMobile = window.innerWidth <= 720;
      const aspect = natW / Math.max(natH, 1);
      // On mobile, start at a crisp readable base size (and auto-suggest generous scale for wide diagrams)
      lbState.baseW = isMobile ? Math.max(Math.min(natW, 820), window.innerWidth - 36) : Math.min(natW, 1020);
      lbState.baseH = lbState.baseW / aspect;
      lbState.scale = 1;
      lbState.rotated = false;
      lbState.activeEl = clone;

      svgLbCanvas.innerHTML = '';
      svgLbCanvas.appendChild(clone);
      svgLbModal.classList.add('open');
      applyLbTransform();
      svgLbStage.scrollLeft = 0;
      svgLbStage.scrollTop = 0;
    }

    const closeSvgLb = () => {
      if (svgLbModal) svgLbModal.classList.remove('open');
      if (svgLbCanvas) svgLbCanvas.innerHTML = '';
      lbState.activeEl = null;
    };

    if ($('#closeSvgLightboxBtn')) $('#closeSvgLightboxBtn').addEventListener('click', closeSvgLb);
    if (svgLbModal) svgLbModal.addEventListener('click', e => { if (e.target === svgLbModal) closeSvgLb(); });
    if ($('#lbZoomInBtn')) $('#lbZoomInBtn').addEventListener('click', () => { lbState.scale = Math.min(3.5, +(lbState.scale + 0.35).toFixed(2)); applyLbTransform(); });
    if ($('#lbZoomOutBtn')) $('#lbZoomOutBtn').addEventListener('click', () => { lbState.scale = Math.max(0.6, +(lbState.scale - 0.35).toFixed(2)); applyLbTransform(); });
    if (lbZoomResetBtn) lbZoomResetBtn.addEventListener('click', () => { lbState.scale = 1; applyLbTransform(); if (svgLbStage) { svgLbStage.scrollLeft = 0; svgLbStage.scrollTop = 0; } });
    if (lbRotateBtn) lbRotateBtn.addEventListener('click', () => { lbState.rotated = !lbState.rotated; applyLbTransform(); if (svgLbStage) { svgLbStage.scrollLeft = 0; svgLbStage.scrollTop = 0; } });
    document.addEventListener('keydown', e => { if (e.key === 'Escape' && svgLbModal && svgLbModal.classList.contains('open')) closeSvgLb(); });

    // Pinch-to-zoom & double-tap inside lightbox stage
    if (svgLbStage) {
      svgLbStage.addEventListener('touchstart', e => {
        if (e.touches.length === 2) {
          const dx = e.touches[0].clientX - e.touches[1].clientX;
          const dy = e.touches[0].clientY - e.touches[1].clientY;
          lbState.pinchDist = Math.hypot(dx, dy);
          lbState.pinchStartScale = lbState.scale;
        }
      }, { passive: true });
      svgLbStage.addEventListener('touchmove', e => {
        if (e.touches.length === 2 && lbState.pinchDist > 0) {
          e.preventDefault();
          const dx = e.touches[0].clientX - e.touches[1].clientX;
          const dy = e.touches[0].clientY - e.touches[1].clientY;
          const dist = Math.hypot(dx, dy);
          lbState.scale = Math.max(0.6, Math.min(3.5, +(lbState.pinchStartScale * (dist / lbState.pinchDist)).toFixed(2)));
          applyLbTransform();
        }
      }, { passive: false });
      svgLbStage.addEventListener('touchend', e => {
        if (e.touches.length < 2) lbState.pinchDist = 0;
        if (e.changedTouches.length === 1 && e.touches.length === 0) {
          const now = Date.now();
          if (now - lbState.lastTap < 280) {
            lbState.scale = lbState.scale > 1.3 ? 1 : 2;
            applyLbTransform();
            lbState.lastTap = 0;
          } else {
            lbState.lastTap = now;
          }
        }
      }, { passive: true });
      svgLbStage.addEventListener('dblclick', () => {
        lbState.scale = lbState.scale > 1.3 ? 1 : 2;
        applyLbTransform();
      });
    }

    // Track pointer travel so horizontal swipe never accidentally triggers tap-to-zoom
    let svgPtrStart = null;
    document.addEventListener('pointerdown', e => {
      svgPtrStart = { x: e.clientX, y: e.clientY };
    }, { passive: true });

    document.addEventListener('click', e => {
      // 1. Explicit zoom button
      const zb = e.target.closest('[data-svg-zoom]');
      if (zb) {
        const frame = zb.closest('.svg-frame');
        const svg = frame ? $('svg', frame) : null;
        if (svg) openMediaLightbox(svg);
        return;
      }
      // 2. Direct tap on any diagram SVG inside .svg-frame or any content <img>
      if (svgLbModal && svgLbModal.classList.contains('open')) return;
      if (svgPtrStart && Math.hypot(e.clientX - svgPtrStart.x, e.clientY - svgPtrStart.y) > 12) return;
      if (e.target.closest('button, a, input, select, [data-node], [data-layer], [data-osi]')) return;
      const tappedSvg = e.target.closest('.svg-frame svg');
      if (tappedSvg) {
        openMediaLightbox(tappedSvg);
        return;
      }
      const tappedImg = e.target.closest('.card-body img, .paper-card img, .dock-body img');
      if (tappedImg) {
        openMediaLightbox(tappedImg);
      }
    });
    $('#confirmOkBtn').addEventListener('click', () => { const fn = confirmCallback; closeConfirm(); if (fn) fn(); });

    // Quiz
    $('#quizModeBar').addEventListener('click', e => { const b = e.target.closest('[data-qmode]'); if (b) selectQuizMode(b.dataset.qmode); });
    const quizResetBtn = $('#quizResetBtn');
    if (quizResetBtn) {
      quizResetBtn.addEventListener('click', () => {
        activeQuizList.forEach(q => { delete quizUserAns[q.id]; });
        renderQuizView();
        showToast('已清空作答记录，可重新刷题');
      });
    }
    $('#quizList').addEventListener('click', e => {
      const rst = e.target.closest('[data-reset-one]');
      if (rst) { delete quizUserAns[rst.dataset.resetOne]; renderQuizView(); return; }
      const rm = e.target.closest('[data-remove-wrong]');
      if (rm) { delete state.wrongQuizIds[rm.dataset.removeWrong]; safeSave(); if (activeQuizMode === 'wrong') selectQuizMode('wrong'); else renderQuizView(); showToast('已移出错题本'); return; }
      const opt = e.target.closest('[data-qid]');
      if (!opt) return;
      const qid = opt.dataset.qid, oi = Number(opt.dataset.oi), qObj = FULL_QUIZ.find(x => x.id === qid);
      if (!qObj) return;
      quizUserAns[qid] = oi;
      if (oi !== qObj.ans) { state.wrongQuizIds[qid] = true; safeSave(); }
      renderQuizView();
    });

    // Flashcards
    $('#fcFilterBar').addEventListener('click', e => {
      const b = e.target.closest('[data-fc-cat]');
      if (!b) return;
      fcFilter = b.dataset.fcCat;
      fcList = fcFilter === 'all' ? FLASHCARDS.slice() : FLASHCARDS.filter(f => f.cat.startsWith(fcFilter));
      fcIdx = 0; renderFlashcard();
    });
    $('#fcWrap').addEventListener('click', () => $('#fcWrap').classList.toggle('flipped'));
    $('#fcPrevBtn').addEventListener('click', () => { fcIdx = (fcIdx - 1 + fcList.length) % fcList.length; renderFlashcard(); });
    $('#fcNextBtn').addEventListener('click', () => { fcIdx = (fcIdx + 1) % fcList.length; renderFlashcard(); });
    $('#fcShuffleBtn').addEventListener('click', () => { fcList.sort(() => Math.random() - 0.5); fcIdx = 0; renderFlashcard(); showToast('闪卡已洗牌'); });
    document.addEventListener('keydown', e => {
      if (state.activeTab !== 'practice' || state.practiceSub !== 'flashcards') return;
      if (e.target.tagName === 'INPUT' || e.target.tagName === 'TEXTAREA') return;
      if (e.code === 'Space') { e.preventDefault(); $('#fcWrap').classList.toggle('flipped'); }
      else if (e.code === 'ArrowRight') { fcIdx = (fcIdx + 1) % fcList.length; renderFlashcard(); }
      else if (e.code === 'ArrowLeft') { fcIdx = (fcIdx - 1 + fcList.length) % fcList.length; renderFlashcard(); }
    });

    // Papers
    $('#paperTabs').addEventListener('click', e => { const b = e.target.closest('[data-paper]'); if (b) { state.activePaper = Number(b.dataset.paper); safeSave(); renderPaperView(); } });
    $('#paperMeta').addEventListener('click', e => {
      if (e.target.id === 'paperTimerBtn') {
        if (paperTimerRunning) { clearInterval(paperTimerId); paperTimerRunning = false; }
        else {
          paperTimerRunning = true; clearInterval(paperTimerId);
          paperTimerId = setInterval(() => {
            if (paperSecLeft > 0) { paperSecLeft--; const el = $('#paperClock'); if (el) el.textContent = '⏱️ ' + formatClock(paperSecLeft); }
            else { clearInterval(paperTimerId); paperTimerRunning = false; showToast('⏰ 120 分钟时间到！请对照答案自评。'); renderPaperView(); }
          }, 1000);
        }
        renderPaperView();
      } else if (e.target.id === 'paperToggleAllAns') {
        const qs = $$('.paper-q', $('#paperBody'));
        const anyHidden = qs.some(q => !q.classList.contains('show-ans'));
        qs.forEach(q => q.classList.toggle('show-ans', anyHidden));
      } else if (e.target.id === 'paperResetBtn') {
        openConfirm('清空本套模拟卷', '确定清空当前试卷的作答草稿与自评分数吗？', () => {
          const pIdx = state.activePaper || 0;
          Object.keys(state.paperDrafts).forEach(k => { if (k.startsWith(pIdx + '-')) delete state.paperDrafts[k]; });
          Object.keys(state.paperScores).forEach(k => { if (k.startsWith(pIdx + '-')) delete state.paperScores[k]; });
          paperSecLeft = 120 * 60; clearInterval(paperTimerId); paperTimerRunning = false;
          safeSave(); renderPaperView(); showToast('本套模拟卷已重置');
        });
      }
    });
    $('#paperBody').addEventListener('click', e => { const b = e.target.closest('[data-pans]'); if (b) $('#pq-' + b.dataset.pans).classList.toggle('show-ans'); });
    $('#paperBody').addEventListener('input', e => {
      const dr = e.target.closest('[data-pdraft]');
      if (dr) { state.paperDrafts[dr.dataset.pdraft] = dr.value; safeSave(); return; }
      const sc = e.target.closest('[data-pscore]');
      if (sc) {
        const max = Number(sc.dataset.pmax);
        let val = Number(sc.value); if (isNaN(val) || val < 0) val = 0; if (val > max) val = max;
        state.paperScores[sc.dataset.pscore] = val; safeSave();
        const pIdx = state.activePaper || 0, paper = MOCK_PAPERS[pIdx];
        let got = 0, mx = 0;
        paper.groups.forEach((g, gi) => g.items.forEach((it, ii) => { mx += it.pts; got += Number(state.paperScores[`${pIdx}-${gi}-${ii}`] || 0); }));
        const pill = $('#paperMeta .progress-pill'); if (pill) pill.textContent = `自评：${got} / ${mx} 分`;
      }
    });
  }

  function init() {
    applyThemeAndFont();
    applyTopbarCompact();
    applySettingsUi();
    $('#globalDetailBtn').classList.toggle('active', state.globalDetail);
    $('#globalDetailBtn').textContent = state.globalDetail ? '📖 原文' : '⚡ 速背';
    $('#globalClozeBtn').classList.toggle('active', state.globalCloze);
    $('#globalBlindBtn').classList.toggle('active', state.globalBlind);
    renderDrawers();
    updateMasteryPill();
    renderChapterRow();
    renderFilterChips();
    renderStudyContent();
    bindEvents();
    switchMainTab(state.activeTab || 'study');
    const updateClock = () => {
      const hEl = $('#clkH'), mEl = $('#clkM'), sEl = $('#clkS'), dEl = $('#clkDate');
      if (!hEl) return;
      const now = new Date();
      const pad = n => String(n).padStart(2, '0');
      const weeks = ['日','一','二','三','四','五','六'];
      hEl.textContent = pad(now.getHours());
      mEl.textContent = pad(now.getMinutes());
      if (sEl) sEl.textContent = pad(now.getSeconds());
      if (dEl) dEl.textContent = `${now.getMonth()+1}月${now.getDate()}日 · 周${weeks[now.getDay()]}`;
    };
    updateClock();
    setInterval(updateClock, 1000);
  }

  if (document.readyState === 'loading') document.addEventListener('DOMContentLoaded', init);
  else init();
})();
"""
