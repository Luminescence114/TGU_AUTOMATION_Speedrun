# -*- coding: utf-8 -*-
"""Build cohesive single-file offline HTML review guide for Industrial Control Networks."""

import html
import json
import os
import re

from data_cards import CHAPTERS, QTYPES, CARDS, CONFUSION_TABLE, MNEMONICS, FORMULAS, EXAM_STRUCTURE
from styles import CSS_CONTENT
from app_js import APP_JS

SRC_DIR = os.path.dirname(os.path.abspath(__file__))
REPO_ROOT = os.path.dirname(SRC_DIR)
INTERMEDIATE = SRC_DIR
OUTPUT_HTML = os.path.join(REPO_ROOT, "dist", "工业控制网络期末复习指南.html")
INDEX_HTML = os.path.join(REPO_ROOT, "index.html")


def fmt_math_static(s: str) -> str:
    def repl(m):
        expr = m.group(1)
        expr = re.sub(r"\\text\{([^}]+)\}", r"\1", expr)
        expr = expr.replace("\\log_2", "log<sub>2</sub>").replace("\\ge", "≥").replace("\\le", "≤")
        expr = expr.replace("\\to", "→").replace("\\infty", "∞").replace("\\;", " ")
        expr = re.sub(r"([A-Za-z0-9])\^\{([^}]+)\}", r"\1<sup>\2</sup>", expr)
        expr = re.sub(r"([A-Za-z0-9])\^([A-Za-z0-9\-]+)", r"\1<sup>\2</sup>", expr)
        expr = re.sub(r"([A-Za-z0-9])_\{([^}]+)\}", r"\1<sub>\2</sub>", expr)
        expr = re.sub(r"([A-Za-z0-9])_([A-Za-z0-9]+)", r"\1<sub>\2</sub>", expr)
        return expr
    return re.sub(r"\$([^$]+)\$", repl, s)


def build():
    os.makedirs(os.path.dirname(OUTPUT_HTML), exist_ok=True)

    with open(os.path.join(INTERMEDIATE, "extracted_svgs.json"), "r", encoding="utf-8") as f:
        svgs_raw = json.load(f)
    svg_bank = {item["index"]: item["svg"] for item in svgs_raw}

    with open(os.path.join(INTERMEDIATE, "extracted_data.js"), "r", encoding="utf-8") as f:
        extracted_js = f.read()

    confusion_rows = "\n".join(
        f"<tr><td><strong>{html.escape(a)}</strong></td><td>{html.escape(b)}</td><td>{html.escape(c)}</td></tr>"
        for a, b, c in CONFUSION_TABLE
    )
    mnem_cards = "\n".join(
        f'<div class="mini-card"><span class="mini-tag">{html.escape(m["tag"])}</span>'
        f'<h4>{html.escape(m["title"])}</h4><p>{html.escape(m["body"])}</p></div>'
        for m in MNEMONICS
    )
    formula_cards = "\n".join(
        f'<div class="mini-card"><h4>{html.escape(fm["name"])}</h4>'
        f'<div class="formula-expr">{fmt_math_static(fm["expr"])}</div>'
        f'<p>{html.escape(fm["note"])}</p></div>'
        for fm in FORMULAS
    )
    exam_rows = "\n".join(
        f"<tr><td><strong>{html.escape(e['type'])}</strong></td><td>{html.escape(e['count'])}</td>"
        f"<td><strong>{e['pts']}分</strong></td><td>{html.escape(e['tip'])}</td></tr>"
        for e in EXAM_STRUCTURE
    )

    safe_json = lambda obj: json.dumps(obj, ensure_ascii=False).replace("</", "<\\/")

    html_doc = f"""<!DOCTYPE html>
<html lang="zh-CN" data-theme="crimson">
<head>
  <meta charset="UTF-8">
  <meta name="viewport" content="width=device-width, initial-scale=1.0">
  <title>工业控制网络期末复习指南 · 一体化精背版</title>
  <style>
{CSS_CONTENT}
  </style>
  <script id="embedded-user-state" type="application/json">null</script>
</head>
<body>
  <div class="ambient-bg" aria-hidden="true"><div class="ambient-orb ambient-orb-1"></div><div class="ambient-orb ambient-orb-2"></div><div class="ambient-orb ambient-orb-3"></div></div>
  <!-- Compact Collapsible Sticky Header (Desktop 3-col + Wide Search/Font + Mobile 2-tier) -->
  <header class="topbar" id="appTopbar">
    <div class="topbar-inner">
      <div class="topbar-row-top">
        <div class="brand">
          <button type="button" class="topbar-toggle-btn mobile-sidebar-btn" id="mobileSidebarBtn" title="展开课程目录" aria-label="展开课程目录">☰</button>
          <div class="brand-badge">ICN</div>
          <div class="brand-title">工业控制网络期末复习</div>
        </div>

        <nav class="nav-pills" id="navPills" aria-label="主导航">
          <span class="nav-pill-ink" id="navPillInk" aria-hidden="true"></span>
          <button type="button" class="nav-tab active" data-tab="study">📚 考点与图解</button>
          <button type="button" class="nav-tab" data-tab="practice">⚡ 刷题与闪卡</button>
          <button type="button" class="nav-tab" data-tab="papers">📝 百分模拟卷</button>
        </nav>

        <div class="topbar-row-right">
          <div class="live-clock" id="liveClock" aria-label="当前日期与时间">
            <span class="clk-time"><span id="clkH">--</span><span class="clk-colon">:</span><span id="clkM">--</span><span class="clk-sec" id="clkS">--</span></span>
            <span class="clk-date" id="clkDate">--月--日 · 周-</span>
          </div>
          <button type="button" class="topbar-icon-btn" id="fullscreenBtn" title="全屏阅读" aria-label="全屏阅读">⛶</button>
          <button type="button" class="topbar-icon-btn" id="dayNightBtn" title="一键切换白天 / 黑夜模式" aria-label="切换白天或黑夜模式">🌙</button>
          <button type="button" class="topbar-icon-btn" id="openSettingsBtn" title="复习偏好与动效字体设置" aria-label="打开设置">⚙️</button>
          <button type="button" class="topbar-toggle-btn" id="topbarToggleBtn" title="收起/展开工具栏" aria-label="收起或展开工具栏">
            <svg width="15" height="15" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.4" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M18 15l-6-6-6 6"/></svg>
          </button>
        </div>
      </div>

      <div class="toolbar-right" id="topbarToolbarRow">
        <div class="tb-group">
          <button type="button" class="btn mode-cycle-btn" id="readModeBtn" data-read="brief" title="切换速背要点 / 完整原文（自动锚定当前阅读位置并记忆各自状态）">
            <span class="mode-btn-lbl" id="readModeLbl">⚡ 速背</span>
            <span class="mode-dots" aria-hidden="true"><i></i><i></i></span>
          </button>
          <button type="button" class="btn recite-cycle-btn" id="reciteModeBtn" data-recite="off" title="循环切换：关闭 → 挖空 → 盲背">
            <span class="mode-btn-lbl" id="reciteModeLbl">👀 背诵关</span>
            <span class="mode-dots dots-3" aria-hidden="true"><i></i><i></i><i></i></span>
          </button>
        </div>

        <span class="tb-sep" aria-hidden="true"></span>

        <div class="tb-group">
          <button type="button" class="btn" id="toggleDockBtn" title="展开/收起考前速查总舱（防混/口诀/公式轴/考情）">🧭 总舱</button>
          <button type="button" class="btn" id="toggleMmBtn" title="展开/收起 4 级思维导图">🗺️ 导图</button>
          <button type="button" class="btn" id="toggleSidebarBtn" title="显示/隐藏左侧课程结构图">🌲 结构</button>
        </div>

        <span class="tb-sep" aria-hidden="true"></span>

        <button type="button" class="btn starred-filter-btn" id="starredFilterBtn" title="只看已收藏的考点卡片">⭐ 收藏夹 (<span id="starredCountNum">0</span>)</button>

        <span class="tb-sep" aria-hidden="true"></span>

        <div class="tb-group">
          <button type="button" class="btn btn-primary" id="openAddCardBtn" title="新增自定义考点卡片">＋ 新增</button>
          <button type="button" class="btn" id="undoBtn" disabled title="撤销上一步标注或编辑 (Ctrl+Z)">↩ 撤回</button>
          <button type="button" class="btn" id="openSyncBtn" title="导入/导出备份或分享纯净版">📦 备份</button>
          <span class="progress-pill" id="masteryPill">✅ 0/36</span>
        </div>

        <div class="tb-wide-group">
          <span class="tb-sep" aria-hidden="true"></span>
          <select id="tbFontSelect" class="select-ctrl" aria-label="阅读字体" title="切换阅读字体（支持离线自动回退）">
            <option value="default">系统默认</option>
            <option value="wenkai">霞鹜文楷</option>
            <option value="serif">思源宋体</option>
            <option value="fangsong">京华老宋体</option>
            <option value="mono">Maple Mono</option>
          </select>
          <div class="tb-font-scale">
            <button type="button" class="btn btn-icon" id="fontDecBtn" title="缩小字号">A-</button>
            <button type="button" class="btn btn-icon" id="fontResetBtn" title="重置字号"><span id="fontScaleLabel">100%</span></button>
            <button type="button" class="btn btn-icon" id="fontIncBtn" title="放大字号">A+</button>
          </div>
          <div class="tb-search-box" id="tbSearchBox">
            <button type="button" class="tb-search-icon" id="tbSearchTrigger" title="全书搜索 (快捷键 /)" aria-label="展开搜索">🔍</button>
            <input type="search" id="tbSearchInput" class="tb-search-input" placeholder="搜索考点 / 缩写 / 页码..." autocomplete="off">
            <button type="button" class="tb-search-clear" id="tbSearchClear" title="清空搜索" aria-label="清空搜索" hidden>✕</button>
          </div>
        </div>
      </div>
    </div>
  </header>

  <div class="sidebar-overlay" id="sidebarOverlay"></div>
  <div class="nav-tooltip" id="navTooltip" role="tooltip"></div>
  <div class="search-recent-pop" id="searchRecentPop" role="listbox" aria-label="最近搜索"></div>

  <main class="container">
    <!-- TAB 1: Unified Study Cards (Points + Inline SVGs + Inline Interactive Labs) -->
    <section class="view-pane active" id="pane-study">
      <div class="study-layout" id="studyLayout">
        <aside class="struct-sidebar" id="structSidebar" aria-label="全书整体结构图">
          <div class="struct-head">
            <span class="struct-head-title">🌲 全书结构图</span>
            <div class="struct-head-actions">
              <button type="button" class="btn btn-sm btn-ghost" id="sidebarExpandCardsBtn" title="展开或收起全部章节的考点题目树">展开题目</button>
              <button type="button" class="btn btn-sm btn-ghost" id="hideSidebarBtn" title="收起左侧结构图">✕</button>
            </div>
          </div>
          <div class="sidebar-loc-pill" id="sidebarLocPill">📍 CH1 · 就绪</div>
          <div id="structTree"></div>
          <div class="sidebar-resize-handle" id="sidebarResizeHandle" title="拖拽调节侧栏宽度，双击复位"></div>
        </aside>
        <div class="study-main">
      <!-- Collapsible Interactive Hero Guide Box -->
      <section class="hero-guide" id="heroGuide">
        <div class="hero-head">
          <h1 class="hero-title">《工业控制网络》交互式复习指南 · v2.0</h1>
          <button type="button" class="btn btn-sm" id="heroToggleBtn" aria-expanded="true">收起指南 ▴</button>
        </div>
        <p class="hero-sub">覆盖 CH1–CH6（36 张考点卡片 · 19 张高清矢量 SVG · 3D 轿车 CAN 总线 · 6 组交互实验 · 30 道可重刷题库 · 22 张 3D 闪卡 · 4 套百分模拟卷），单文件离线可用。</p>
        <div class="hero-demo-grid">
          <div class="hero-demo-card">
            <div class="hero-demo-title">① 挖空 + 荧光/波浪正交叠加</div>
            <div class="hero-demo-body">点击体验：<span class="hero-mini-cloze" data-hero-cloze="1">双向串行多节点</span> · <mark class="u-hl hl-y"><span class="u-wave hl-line">荧光波浪共存</span></mark></div>
          </div>
          <div class="hero-demo-card">
            <div class="hero-demo-title">② 1:1 原地零位移盲背</div>
            <div class="hero-demo-body">点击遮罩：<span class="hero-mini-blind" data-hero-blind="1">显性位 0 覆盖隐性位 1</span></div>
          </div>
          <div class="hero-demo-card">
            <div class="hero-demo-title">③ 侧栏题目树 &amp; 拖拽调宽</div>
            <div class="hero-demo-body">拖动左侧目录右边缘调宽（双击复位），点 <code>展开题目</code> 查看章内全部考点并实时跟随定位。</div>
          </div>
          <div class="hero-demo-card">
            <div class="hero-demo-title">④ 3D 实车 CAN &amp; 高清灯箱</div>
            <div class="hero-demo-body">点击任意原理图全屏缩放/横屏查看。<button type="button" class="hero-mini-btn" data-hero-jump="ch4-4">直达 3D 轿车 CAN ↵</button></div>
          </div>
          <div class="hero-demo-card">
            <div class="hero-demo-title">⑤ 3D 拖拽翻卡 &amp; 快捷键</div>
            <div class="hero-demo-body">
              <div class="hero-mini-flip" id="heroMiniFlip" title="点击翻转演示">
                <div class="hero-mini-flip-inner">
                  <span class="hero-mf-face hero-mf-front">点我翻转 · Space / ← / →</span>
                  <span class="hero-mf-face hero-mf-back">支持横向拖拽与双层抽卡 ✨</span>
                </div>
              </div>
            </div>
          </div>
          <div class="hero-demo-card">
            <div class="hero-demo-title">⑥ 组卷小测 &amp; 答题卡判分</div>
            <div class="hero-demo-body hero-mini-quiz">
              <span>点选判分：</span>
              <button type="button" class="hero-mq-btn" data-hero-mq="0">1.对</button>
              <button type="button" class="hero-mq-btn" data-hero-mq="1">2.错</button>
              <span class="hero-mq-res" id="heroMqRes">0/2</span>
            </div>
          </div>
          <div class="hero-demo-card">
            <div class="hero-demo-title">⑦ 直接匹配优先 + 同义搜索</div>
            <div class="hero-demo-body">一键填入真搜索：
              <button type="button" class="hero-mini-btn" data-hero-search="CAN 仲裁">CAN 仲裁</button>
              <button type="button" class="hero-mini-btn" data-hero-search="CRC">CRC</button>
              <button type="button" class="hero-mini-btn" data-hero-search="485">485</button>
            </div>
          </div>
          <div class="hero-demo-card">
            <div class="hero-demo-title">⑧ 收藏夹 · 错题本 · 平滑滚轮</div>
            <div class="hero-demo-body">增强模式内置 60/120/144Hz 浮点平滑滚轮与弹性动效。<button type="button" class="hero-mini-btn" id="heroOpenSettingsBtn">打开设置</button></div>
          </div>
        </div>
      </section>

      <div class="control-deck">
        <div class="chapter-row" id="chapterRow"></div>
        <div class="filter-row" id="qtypeFilterRow"></div>
        <div class="filter-row search-row">
          <div class="deck-search-wrap" id="deckSearchWrap">
            <input type="search" id="cardSearchInput" class="search-input" placeholder="🔍 全书智能搜索（支持多词/跳字/同义词，如 CAN 仲裁、485、CH4）...">
          </div>
          <button type="button" class="btn btn-sm" id="toggleAllCardsBtn">收起全部考点</button>
        </div>
      </div>

      <!-- Collapsible Master Dock Drawer -->
      <section class="drawer-panel" id="masterDock">
        <div class="drawer-panel-head">
          <strong style="font-size:14.5px;">🧭 考前冲刺速查总舱</strong>
          <button type="button" class="btn btn-sm" id="closeDockBtn">收起 ✕</button>
        </div>
        <div class="dock-tabs">
          <button type="button" class="dock-tab active" data-dock="confusion">⚖️ 易混防混表</button>
          <button type="button" class="dock-tab" data-dock="mnemonics">🎵 考前口诀墙</button>
          <button type="button" class="dock-tab" data-dock="formulas">📐 公式与关键数字轴</button>
          <button type="button" class="dock-tab" data-dock="exam">📋 100分考情与勘误</button>
        </div>
        <div class="dock-subpanel active" data-dock-panel="confusion">
          <div class="dock-sub-toolbar">
            <button type="button" class="btn btn-sm" id="posMaskBtn">🙈 遮罩自测</button>
            <button type="button" class="btn btn-sm" id="posManageBtn">⚙️ 编辑条目</button>
            <button type="button" class="btn btn-sm btn-primary pos-manage-only" id="posAddBtn">＋ 新增条目</button>
            <button type="button" class="btn btn-sm pos-manage-only" id="posResetBtn">↺ 恢复默认</button>
          </div>
          <div class="table-wrap">
            <table class="clean-table" id="confusionTable">
              <thead><tr><th style="width:22%;">易混组</th><th style="width:34%;">概念 A</th><th style="width:34%;">概念 B</th><th class="pos-manage-only" style="width:10%;">操作</th></tr></thead>
              <tbody id="confusionTbody"></tbody>
            </table>
          </div>
        </div>
        <div class="dock-subpanel" data-dock-panel="mnemonics"><div class="mini-grid">{mnem_cards}</div></div>
        <div class="dock-subpanel" data-dock-panel="formulas">
          <div class="dock-sub-toolbar">
            <div class="formula-axis-switch" role="group" aria-label="轴线方向">
              <button type="button" class="chip active" data-axis-layout="auto">自动</button>
              <button type="button" class="chip" data-axis-layout="horizontal">横轴</button>
              <button type="button" class="chip" data-axis-layout="vertical">竖轴</button>
            </div>
            <div class="formula-cat-bar" id="formulaCatBar"></div>
            <button type="button" class="btn btn-sm" id="formulaMaskBtn">🙈 遮罩自测</button>
            <button type="button" class="btn btn-sm" id="formulaManageBtn">⚙️ 编辑节点</button>
            <button type="button" class="btn btn-sm btn-primary formula-manage-only" id="formulaAddBtn">＋ 新增节点</button>
            <button type="button" class="btn btn-sm formula-manage-only" id="formulaResetBtn">↺ 恢复默认</button>
          </div>
          <div id="formulaAxisWrap"></div>
          <div class="formula-focus-card" id="formulaFocusCard"></div>
        </div>
        <div class="dock-subpanel" data-dock-panel="exam">
          <div class="table-wrap">
            <table class="clean-table">
              <thead><tr><th>题型</th><th>题量</th><th>分值</th><th>高分策略</th></tr></thead>
              <tbody>{exam_rows}</tbody>
            </table>
          </div>
        </div>
      </section>

      <!-- Collapsible 4-Level Mind Map Drawer -->
      <section class="drawer-panel" id="mindmapDrawer">
        <div class="drawer-panel-head">
          <strong style="font-size:14.5px;">🗺️ 4级可展开思维导图 <span style="font-size:12px;font-weight:600;color:var(--text-3);">点击题目直接跳转并展开卡片</span></strong>
          <div style="display:flex;gap:6px;">
            <button type="button" class="btn btn-sm" id="mmExpandAll">展开芯片</button>
            <button type="button" class="btn btn-sm" id="mmCollapseAll">仅留标题</button>
            <button type="button" class="btn btn-sm" id="closeMmBtn">收起 ✕</button>
          </div>
        </div>
        <div id="mindmapBody"></div>
      </section>

      <!-- Unified Study Cards Stage (Delegates both normal list and sorted search results) -->
      <div id="studyCardsStage">
        <div id="searchBannerHost"></div>
        <div class="cards-list" id="searchResultsList" hidden></div>
        <div class="cards-list" id="cardsList"></div>
      </div>
        </div>
      </div>
    </section>

    <!-- TAB 2: 3-Tab Quiz System + Upgraded 3D Flashcards -->
    <section class="view-pane" id="pane-practice">
      <div class="sub-switch">
        <button type="button" class="btn btn-sm active" id="subQuizBtn">✏️ 刷题练习</button>
        <button type="button" class="btn btn-sm" id="subPaperBtn">📄 组卷小测</button>
        <button type="button" class="btn btn-sm" id="subDirBtn">📋 题库与错题本</button>
        <button type="button" class="btn btn-sm" id="subFcBtn">🃏 3D 记忆闪卡 (22)</button>
      </div>

      <div id="practiceQuizWrap">
        <div class="control-deck">
          <div class="filter-row" id="quizModeBar"></div>
          <div style="display:flex;align-items:center;justify-content:space-between;gap:10px;flex-wrap:wrap;width:100%;">
            <div id="quizScoreSummary" style="font-size:13px;font-weight:700;color:var(--accent-text);"></div>
            <button type="button" class="btn btn-sm btn-ghost" id="quizResetBtn">🔄 清空重刷</button>
          </div>
        </div>
        <div id="quizList"></div>
      </div>

      <div id="practicePaperWrap" style="display:none;">
        <div class="control-deck">
          <div class="filter-row">
            <label style="font-size:12.5px;font-weight:700;">抽卷范围：
              <select id="qpScopeSelect" class="select-ctrl">
                <option value="all">全书题库 (30)</option>
                <option value="ch1">CH1 现场总线</option>
                <option value="ch2">CH2 数据通信</option>
                <option value="ch3">CH3 控制网络</option>
                <option value="ch4">CH4 CAN总线</option>
                <option value="ch5">CH5–6 分布式网络</option>
                <option value="fav">⭐ 收藏夹题目</option>
                <option value="wrong">📕 错题本题目</option>
              </select>
            </label>
            <label style="font-size:12.5px;font-weight:700;">题量：
              <select id="qpCountSelect" class="select-ctrl">
                <option value="10" selected>10 题</option>
                <option value="15">15 题</option>
                <option value="20">20 题</option>
                <option value="30">全部</option>
              </select>
            </label>
            <button type="button" class="btn btn-primary btn-sm" id="qpGenerateBtn">🎲 生成新试卷</button>
            <span class="badge" id="qpTimerBadge">⏱️ 00:00</span>
          </div>
          <div class="qp-sheet-wrap" id="qpSheetWrap">
            <div class="qp-sheet-grid" id="qpSheetGrid"></div>
            <div class="qp-submit-bar" id="qpSubmitBar"></div>
          </div>
        </div>
        <div id="qpResultSummary"></div>
        <div id="qpList"></div>
      </div>

      <div id="practiceDirWrap" style="display:none;">
        <div class="control-deck">
          <div class="filter-row">
            <input type="search" id="qdirSearch" class="search-input" placeholder="🔍 搜索题干、选项或解析（直接匹配优先）...">
            <select id="qdirChSelect" class="select-ctrl" aria-label="按章节筛选">
              <option value="all">全部章节</option>
              <option value="ch1">CH1</option>
              <option value="ch2">CH2</option>
              <option value="ch3">CH3</option>
              <option value="ch4">CH4</option>
              <option value="ch5">CH5–6</option>
            </select>
          </div>
          <div class="filter-row" id="qdirFilterBar"></div>
        </div>
        <div id="qdirList"></div>
      </div>

      <div id="practiceFcWrap" style="display:none;">
        <div class="fc-stage">
          <div class="filter-row" id="fcFilterBar" style="justify-content:center;margin-bottom:10px;"></div>
          <div class="fc-mastery-bar" id="fcMasteryBar">
            <div class="fc-ring-wrap">
              <svg class="fc-ring-svg" viewBox="0 0 42 42" aria-hidden="true">
                <circle class="fc-ring-bg" cx="21" cy="21" r="17"></circle>
                <circle class="fc-ring-fg" id="fcRingFg" cx="21" cy="21" r="17" stroke-dasharray="106.8" stroke-dashoffset="106.8"></circle>
              </svg>
              <span class="fc-ring-txt" id="fcRingPct">0%</span>
            </div>
            <div class="fc-mastery-stats">
              <span class="badge" id="fcStatGroup">本组 22</span>
              <span class="badge badge-ok" id="fcStatDone">已熟 0</span>
              <span class="badge badge-warn" id="fcStatLeft">剩余 22</span>
            </div>
            <div class="fc-heatmap" id="fcHeatmap" title="点击任意格子直达该闪卡"></div>
            <div class="fc-mastery-actions">
              <button type="button" class="btn btn-sm" id="fcNextUnmasteredBtn">▶ 下张未熟</button>
              <button type="button" class="btn btn-sm" id="fcOverviewToggleBtn">📋 总览</button>
            </div>
          </div>

          <div class="fc-overview-drawer" id="fcOverviewDrawer" hidden>
            <div class="fc-ov-toolbar">
              <div class="filter-row" id="fcOvFilterBar">
                <button type="button" class="chip active" data-fc-ov="all">全部</button>
                <button type="button" class="chip" data-fc-ov="left">未熟</button>
                <button type="button" class="chip" data-fc-ov="done">已熟</button>
              </div>
              <input type="search" id="fcOvSearch" class="search-input" placeholder="🔍 搜索闪卡标题或答案..." style="min-width:160px;">
            </div>
            <div class="fc-ov-grid" id="fcOvGrid"></div>
          </div>

          <div style="text-align:center;font-size:13px;font-weight:700;color:var(--text-3);margin-top:8px;" id="fcCounter">1 / 22</div>
          <div class="fc-deck-stage">
            <div class="fc-ghost-layer" id="fcGhostLayer" aria-hidden="true">
              <div class="fc-ghost-card" id="fcGhostCard"></div>
            </div>
            <div class="fc-card-wrap" id="fcWrap" title="点击卡片或按空格键翻转（增强模式下支持左右滑动翻卡）">
              <div class="fc-inner" id="fcInner">
                <div class="fc-face fc-front">
                  <div class="fc-sheen" aria-hidden="true"></div>
                  <div class="fc-face-kicker" id="fcFrontCat">CH1</div>
                  <div class="fc-q" id="fcFrontQ"></div>
                  <div class="fc-face-hint">点击卡片或按 Space 翻转 · 增强模式可左右拖翻</div>
                </div>
                <div class="fc-face fc-back">
                  <div class="fc-sheen" aria-hidden="true"></div>
                  <div class="fc-back-head">参考答案</div>
                  <div class="fc-back-scroll">
                    <div class="fc-a" id="fcBackA"></div>
                  </div>
                </div>
              </div>
            </div>
          </div>
          <div class="fc-bottom-controls">
            <button type="button" class="btn" id="fcPrevBtn">← 上一张</button>
            <button type="button" class="btn" id="fcMasterBtn">✓ 标为已熟</button>
            <button type="button" class="btn btn-primary" id="fcShuffleBtn">🔀 随机洗牌</button>
            <button type="button" class="btn" id="fcNextBtn">下一张 →</button>
          </div>
        </div>
      </div>
    </section>

    <!-- TAB 3: 4x100 Full Mock Exam Papers -->
    <section class="view-pane" id="pane-papers">
      <div class="filter-row" id="paperTabs" style="margin-bottom:12px;"></div>
      <div class="paper-bar" id="paperMeta"></div>
      <div id="paperBody"></div>
    </section>
  </main>

  <!-- Floating Selection Highlighter Toolbar (Orthogonal Highlight + Wave + Cloze + 8 Text Colors + Picker) -->
  <div class="hl-toolbar" id="hlToolbar" role="toolbar" aria-label="划重点工具条">
    <button type="button" class="hl-dot" style="background:#fef08a;color:#1c1917;" data-hl="hl-y" title="黄色荧光高亮">黄</button>
    <button type="button" class="hl-dot" style="background:#bbf7d0;color:#14532d;" data-hl="hl-g" title="绿色荧光高亮">绿</button>
    <button type="button" class="hl-dot" style="background:#fbcfe8;color:#831843;" data-hl="hl-p" title="粉色荧光高亮">粉</button>
    <button type="button" class="hl-dot" style="background:var(--surface-2);color:var(--text);text-decoration:underline wavy var(--accent);" data-hl="hl-wave" title="波浪下划线（与荧光底色可叠加，再点移除）">〰️</button>
    <button type="button" class="hl-dot hl-cloze" data-hl="u-cloze" title="标记为挖空（开启挖空模式后隐藏）">🕳️ 挖空</button>
    <span class="hl-sep" aria-hidden="true"></span>
    <button type="button" class="hl-tc-dot" style="background:#dc2626;" data-tc="red" title="绯红文字"></button>
    <button type="button" class="hl-tc-dot" style="background:#2563eb;" data-tc="blue" title="钴蓝文字"></button>
    <button type="button" class="hl-tc-dot" style="background:#16a34a;" data-tc="green" title="翠绿文字"></button>
    <button type="button" class="hl-tc-dot" style="background:#b45309;" data-tc="amber" title="琥珀文字"></button>
    <button type="button" class="hl-tc-dot" style="background:#7c3aed;" data-tc="purple" title="紫韵文字"></button>
    <button type="button" class="hl-tc-dot" style="background:#0d9488;" data-tc="teal" title="青碧文字"></button>
    <button type="button" class="hl-tc-dot" style="background:#ea580c;" data-tc="orange" title="赤橙文字"></button>
    <button type="button" class="hl-tc-dot" style="background:#64748b;" data-tc="gray" title="青灰文字"></button>
    <input type="color" id="hlColorPicker" class="hl-color-picker" value="#b83b4a" title="自定义文字颜色">
    <button type="button" class="hl-dot" style="background:var(--surface-2);color:var(--err);" data-hl="clear" title="清除高亮、波浪、文字色与挖空">✕</button>
  </div>

  <!-- Add Custom Card Modal -->
  <div class="modal-backdrop" id="addCardModal">
    <div class="modal-box">
      <h3>＋ 新增自定义知识点</h3>
      <form id="addCardForm">
        <div class="form-group">
          <label>所属章节</label>
          <select id="newCardCh">
            <option value="ch1">CH1 现场总线控制网络</option>
            <option value="ch2">CH2 数据通信系统基础</option>
            <option value="ch3">CH3 控制网络基础</option>
            <option value="ch4">CH4 CAN总线与典型网络</option>
            <option value="ch5">CH5–6 分布式网络与实施</option>
          </select>
        </div>
        <div style="display:grid;grid-template-columns:1fr 1fr;gap:8px;">
          <div class="form-group">
            <label>题型</label>
            <select id="newCardQtype">
              <option value="concept">概念题</option>
              <option value="short">简述题</option>
              <option value="essay">综述题</option>
              <option value="calc">计算题</option>
              <option value="design">设计题</option>
              <option value="analysis">分析题</option>
            </select>
          </div>
          <div class="form-group">
            <label>来源标记</label>
            <select id="newCardSource">
              <option value="note">✍️ 补充/差异</option>
              <option value="ppt">PPT 考点</option>
            </select>
          </div>
        </div>
        <div class="form-group">
          <label>标题</label>
          <input type="text" id="newCardTitle" required placeholder="输入知识点标题">
        </div>
        <div class="form-group">
          <label>速背要点（每行一条，自动生成 ①②③；用 {{关键词}} 可直接设挖空）</label>
          <textarea id="newCardPoints" rows="4" required placeholder="要点一：例如 {{现场总线}} 是数字串行双向通信&#10;要点二&#10;要点三"></textarea>
        </div>
        <div class="form-group">
          <label>完整原文 / 补充说明（选填）</label>
          <textarea id="newCardDetail" rows="2"></textarea>
        </div>
        <div class="form-group">
          <label>💡 助记口诀（选填）</label>
          <input type="text" id="newCardMnemonic">
        </div>
        <div style="display:flex;justify-content:flex-end;gap:8px;margin-top:14px;">
          <button type="button" class="btn" id="closeAddCardBtn">取消</button>
          <button type="submit" class="btn btn-primary">保存</button>
        </div>
      </form>
    </div>
  </div>


  <!-- Settings Modal -->
  <div class="modal-backdrop" id="settingsModal">
    <div class="modal-box" style="max-width:500px;">
      <h3>⚙️ 复习偏好、字体与性能设置</h3>
      <div style="display:flex;flex-direction:column;gap:10px;margin-top:10px;">
        <div class="setting-row">
          <div class="setting-info">
            <div class="setting-title">护眼配色方案</div>
            <div class="setting-desc">4 套浅色柔和 + 4 套深色柔和 GitHub 风格主题。</div>
          </div>
          <select id="themeSelect" class="select-ctrl" aria-label="护眼配色">
            <optgroup label="浅色柔和（日间）">
              <option value="crimson">绯红纸墨</option>
              <option value="flexoki-light">Flexoki 暖宣纸</option>
              <option value="vitesse-light">Vitesse 青雾</option>
              <option value="aurora-mist">极光晴岚</option>
            </optgroup>
            <optgroup label="深色柔和（夜间）">
              <option value="tokyo-night">Tokyo Night 夜色</option>
              <option value="kanagawa">Kanagawa 浮世浪</option>
              <option value="rosepine-moon">Rosé Pine 月夜</option>
              <option value="flexoki-dark">Flexoki 墨夜</option>
            </optgroup>
          </select>
        </div>
        <div class="setting-row">
          <div class="setting-info">
            <div class="setting-title">阅读字体</div>
            <div class="setting-desc">切换开源中文字体（离线或断网时自动静默回退系统字体）。</div>
          </div>
          <select id="settingFontFamily" class="select-ctrl" aria-label="阅读字体">
            <option value="default">系统默认</option>
            <option value="wenkai">霞鹜文楷</option>
            <option value="serif">思源宋体</option>
            <option value="fangsong">京华老宋体</option>
            <option value="mono">Maple Mono</option>
          </select>
        </div>
        <div class="setting-row">
          <div class="setting-info">
            <div class="setting-title">联网加载开源字体</div>
            <div class="setting-desc">默认开启，联网自动加载 zeoseven 开源字体；纯离线环境可关闭避免网络请求。</div>
          </div>
          <label class="toggle-switch" aria-label="联网加载开源字体">
            <input type="checkbox" id="settingOnlineFonts" checked>
            <span class="toggle-slider"></span>
          </label>
        </div>
        <div class="setting-row">
          <div class="setting-info">
            <div class="setting-title">动效与性能模式</div>
            <div class="setting-desc">增强模式启用弹性展开、顶栏滑块、3D 拖拽翻卡与双层抽卡及 60/120/144Hz 浮点平滑滚轮；普通模式零额外开销。</div>
          </div>
          <select id="settingMotionMode" class="select-ctrl" aria-label="动效与性能模式">
            <option value="enhanced">增强灵动</option>
            <option value="default">普通简约</option>
          </select>
        </div>
        <div class="setting-row">
          <div class="setting-info">
            <div class="setting-title">启用自带的挖空标注</div>
            <div class="setting-desc">开启时，原版高频关键词会高亮显示并在「挖空」模式下隐藏；关闭后仅保留你自己标记的挖空。</div>
          </div>
          <label class="toggle-switch" aria-label="启用自带的挖空标注">
            <input type="checkbox" id="settingBuiltinCloze" checked>
            <span class="toggle-slider"></span>
          </label>
        </div>
        <div class="setting-row">
          <div class="setting-info">
            <div class="setting-title">挖空同时遮挡自划高亮</div>
            <div class="setting-desc">开启后，在「挖空」模式下自己标记的荧光高亮与波浪线也会一并遮挡，点击显现。</div>
          </div>
          <label class="toggle-switch" aria-label="挖空同时遮挡自划高亮">
            <input type="checkbox" id="settingMaskUserHl">
            <span class="toggle-slider"></span>
          </label>
        </div>
        <div class="setting-row">
          <div class="setting-info">
            <div class="setting-title">精简顶栏为单行</div>
            <div class="setting-desc">收起顶栏第二行工具条，手机或小屏阅读时视野更宽敞。</div>
          </div>
          <label class="toggle-switch" aria-label="精简顶栏为单行">
            <input type="checkbox" id="settingTopbarCompact">
            <span class="toggle-slider"></span>
          </label>
        </div>
        <div class="setting-row">
          <div class="setting-info">
            <div class="setting-title">启用柔和动态渐变背景</div>
            <div class="setting-desc">开启低饱和度极光柔雾慢速流动背景；关闭后恢复纯色护眼纸面。</div>
          </div>
          <label class="toggle-switch" aria-label="启用柔和动态渐变背景">
            <input type="checkbox" id="settingAmbientBg" checked>
            <span class="toggle-slider"></span>
          </label>
        </div>
        <div class="setting-row">
          <div class="setting-info">
            <div class="setting-title">显示左侧全书整体结构图</div>
            <div class="setting-desc">大屏下在左侧常驻章节目录与掌握度进度树。</div>
          </div>
          <label class="toggle-switch" aria-label="显示左侧全书整体结构图">
            <input type="checkbox" id="settingSidebarOpen" checked>
            <span class="toggle-slider"></span>
          </label>
        </div>
      </div>
      <div style="display:flex;justify-content:space-between;align-items:center;gap:8px;margin-top:16px;">
        <button type="button" class="btn btn-sm" id="settingsOpenSyncBtn">📦 打开导入/导出备份</button>
        <button type="button" class="btn btn-primary" id="closeSettingsBtn">完成</button>
      </div>
    </div>
  </div>

  <!-- Sync / Migrate Notes Modal -->
  <div class="modal-backdrop" id="syncModal">
    <div class="modal-box" style="max-width:480px;">
      <h3>📦 笔记备份与旧版迁移</h3>
      <p style="margin:0 0 12px;font-size:13.5px;color:var(--text-2);line-height:1.6;">
        升级新版复习指南时，可将旧版导出的 <strong>.html（含笔记版）</strong> 或 <strong>.json 备份</strong> 直接导入，你的划重点、卡片修改、批注、自定义卡片、收藏、掌握进度、错题本和模拟卷作答会全部保留！
      </p>
      <div style="display:flex;flex-direction:column;gap:10px;">
        <div style="padding:12px;border-radius:10px;background:var(--surface-2);border:1px solid var(--border);">
          <div style="font-size:13.5px;font-weight:800;margin-bottom:6px;">📥 从旧版导入（保留标记与修改）</div>
          <input type="file" id="importFileInput" accept=".html,.htm,.json" style="display:none;">
          <button type="button" class="btn btn-primary" id="pickImportFileBtn">选择旧版 .html 或 .json 文件导入</button>
        </div>
        <div style="padding:12px;border-radius:10px;background:var(--surface-2);border:1px solid var(--border);">
          <div style="font-size:13.5px;font-weight:800;margin-bottom:6px;">💾 导出备份</div>
          <div style="display:flex;flex-wrap:wrap;gap:8px;">
            <button type="button" class="btn" id="exportJsonBtn">📄 导出纯笔记备份 (.json)</button>
            <button type="button" class="btn btn-primary" id="exportHtmlBtn">💾 导出完整离线 HTML（含笔记）</button>
            <button type="button" class="btn" id="exportCleanHtmlBtn">🌱 导出原版纯净 HTML（分享用/无笔记）</button>
          </div>
        </div>
      </div>
      <div style="display:flex;justify-content:flex-end;margin-top:14px;">
        <button type="button" class="btn" id="closeSyncBtn">关闭</button>
      </div>
    </div>
  </div>

  <!-- In-Page Confirm Modal -->
  <div class="modal-backdrop" id="confirmModal">
    <div class="modal-box" style="max-width:400px;">
      <h3 id="confirmTitle">确认操作</h3>
      <p id="confirmBody" style="margin:0 0 16px;font-size:14px;color:var(--text-2);"></p>
      <div style="display:flex;justify-content:flex-end;gap:8px;">
        <button type="button" class="btn" id="confirmCancelBtn">取消</button>
        <button type="button" class="btn btn-primary" id="confirmOkBtn">确认</button>
      </div>
    </div>
  </div>

  <!-- Full-Screen HD Image / SVG Lightbox Viewer -->
  <div class="modal-backdrop svg-lb-backdrop" id="svgLightboxModal" role="dialog" aria-modal="true" aria-label="高清大图查看器">
    <div class="svg-lightbox-box">
      <div class="svg-lightbox-head">
        <div class="svg-lb-controls">
          <button type="button" class="btn btn-sm" id="lbZoomOutBtn" title="缩小">－</button>
          <button type="button" class="btn btn-sm" id="lbZoomResetBtn" title="重置为适合宽度">100%</button>
          <button type="button" class="btn btn-sm" id="lbZoomInBtn" title="放大">＋</button>
          <button type="button" class="btn btn-sm" id="lbRotateBtn" title="旋转90°横屏看宽图">↻ 横屏</button>
        </div>
        <button type="button" class="btn btn-sm btn-primary" id="closeSvgLightboxBtn">✕ 关闭</button>
      </div>
      <div class="svg-lightbox-stage" id="svgLightboxStage">
        <div class="svg-lb-canvas" id="svgLbCanvas"></div>
      </div>
      <div class="svg-lb-tip">👆 双指捏合或点 ＋/－ 缩放 · 双击快速放大 · 单指自由拖动查看</div>
    </div>
  </div>

  <!-- Silky Back-to-Top Floating Button -->
  <button type="button" class="back-top-btn" id="backTopBtn" title="回到顶部" aria-label="一键回到顶部">
    <svg class="back-top-ring" viewBox="0 0 46 46">
      <circle id="backTopProgress" cx="23" cy="23" r="20.5" stroke-dasharray="128.8" stroke-dashoffset="128.8"></circle>
    </svg>
    <svg width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.6" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">
      <path d="M12 19V5"></path><path d="M5 12l7-7 7 7"></path>
    </svg>
  </button>

  <div class="toast" id="appToast" role="status" aria-live="polite"></div>

  <script>
const CHAPTERS = {safe_json(CHAPTERS)};
const QTYPES = {safe_json(QTYPES)};
const CARDS_DATA = {safe_json(CARDS)};
const SVG_BANK = {safe_json(svg_bank)};
const CONFUSION_DATA = {safe_json(CONFUSION_TABLE)};
const FORMULAS_DATA = {safe_json(FORMULAS)};
{extracted_js}
{APP_JS}
  </script>
</body>
</html>
"""
    with open(OUTPUT_HTML, "w", encoding="utf-8") as f:
        f.write(html_doc)
    with open(INDEX_HTML, "w", encoding="utf-8") as f:
        f.write(html_doc)
    print(f"Built {OUTPUT_HTML} and {INDEX_HTML} ({len(html_doc):,} chars)")


if __name__ == "__main__":
    build()
