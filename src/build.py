#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Portable single-file builder for Xigai Review Guide v2.10.0.

Pure Python 3 standard library. Uses paths relative to this script so it runs
anywhere. Outputs both:
  - ../index.html (GitHub Pages entry)
  - ../dist/习概期末复习指南.html (offline standalone copy)
"""

from __future__ import annotations

import html
import json
import os
import re
import sys

SRC_DIR = os.path.dirname(os.path.abspath(__file__))
ROOT_DIR = os.path.dirname(SRC_DIR)
DIST_DIR = os.path.join(ROOT_DIR, "dist")
sys.path.insert(0, SRC_DIR)

from styles import CSS_CONTENT  # noqa: E402
from app_js import JS_CONTENT  # noqa: E402


def read_text(name: str) -> str:
    with open(os.path.join(SRC_DIR, name), "r", encoding="utf-8") as f:
        return f.read()


def build_sidebar_links(nav_data: list[dict]) -> str:
    items = [
        '<li class="nav-hub-item"><a class="nav-link" href="#memory-hub" data-full-title="考前速查总舱 · 定位表 / 口诀 / 时间轴 / 笔记索引" title="考前速查总舱 · 定位表 / 口诀 / 时间轴 / 笔记索引">'
        '<span class="nav-num">总舱</span><span class="nav-title">定位表·口诀·时间轴</span></a></li>'
    ]
    for i, ch in enumerate(nav_data):
        cid = html.escape(ch["id"])
        num = html.escape(ch["num"])
        title = html.escape(ch["title"])
        full = f"{num} · {title}"
        cls = "nav-link active" if i == 0 else "nav-link"
        items.append(
            f'<li class="nav-ch-item" data-nav-ch="{cid}">'
            f'<div class="nav-ch-row">'
            f'<button type="button" class="nav-exp-btn" data-nav-exp="{cid}" aria-expanded="false" aria-label="展开或收起本章题目列表" title="展开本章具体题目">▸</button>'
            f'<a class="{cls}" href="#{cid}" data-ch="{cid}" data-full-title="{full}" title="{full}（0/{ch["total"]}）">'
            f'<span class="nav-num">{num}</span><span class="nav-title">{title}</span>'
            f'<span class="nav-cnt" data-ch-cnt="{cid}">0/{ch["total"]}</span></a>'
            f'</div>'
            f'<ul class="nav-sub-list" data-nav-sub="{cid}" hidden></ul>'
            f'</li>'
        )
    return "\n".join(items)


def build_chapter_options(nav_data: list[dict], include_counts: bool = False) -> str:
    opts = []
    for ch in nav_data:
        cid = html.escape(ch["id"])
        num = html.escape(ch["num"])
        title = html.escape(ch["title"])
        opts.append(f'<option value="{cid}">{num} · {title}</option>')
    return "\n".join(opts)


def compute_quiz_stats(quizzes_js: str) -> tuple[dict, dict, int, int, int]:
    """Return (chapter_quizzes, mock_exams, ch_total, unique_total, mock_sa_total)."""
    m_ch = re.search(r"const CHAPTER_QUIZZES = (\{.*\});", quizzes_js)
    m_mk = re.search(r"const MOCK_EXAMS = (\{.*\});", quizzes_js)
    ch_qz = json.loads(m_ch.group(1)) if m_ch else {}
    mock_ex = json.loads(m_mk.group(1)) if m_mk else {}

    def key(s: str) -> str:
        s = re.sub(r"【多选】|\[多选\]", "", s.lower())
        return re.sub(r"[（）()\[\]【】\s.,，。、；;：:？?！!\"'“”‘’_—\-·…]+", "", s)

    seen = set()
    ch_total = 0
    for arr in ch_qz.values():
        ch_total += len(arr)
        for q in arr:
            seen.add(key(q["q"]))
    mock_sa = 0
    for ex in mock_ex.values():
        mock_sa += len(ex.get("shortAnswers", []))
        for q in ex.get("questions", []):
            seen.add(key(q["q"]))
    return ch_qz, mock_ex, ch_total, len(seen), mock_sa


def build_quiz_scope_options(nav_data: list[dict], ch_qz: dict, mock_ex: dict) -> str:
    mock_opts = []
    for mid, ex in mock_ex.items():
        qn = len(ex.get("questions", []))
        san = len(ex.get("shortAnswers", []))
        mock_opts.append(
            f'<option value="{html.escape(mid)}">📄 {html.escape(ex["title"])}（{qn}客观 + {san}简答）</option>'
        )
    ch_opts = []
    for ch in nav_data:
        cid = html.escape(ch["id"])
        num = html.escape(ch["num"])
        title = html.escape(ch["title"])
        cnt = len(ch_qz.get(ch["id"], []))
        ch_opts.append(f'<option value="{cid}">{num} · {title}（{cnt}题）</option>')
    return (
        '<optgroup label="随机抽测、收藏夹与错题本">\n'
        '<option value="random10">🎲 全书随机抽测（10题）</option>\n'
        '<option value="random20">🎲 全书随机抽测（20题）</option>\n'
        '<option value="random30">🎲 全书随机抽测（30题）</option>\n'
        '<option value="fav">⭐ 收藏夹专刷</option>\n'
        '<option value="wrong">❌ 错题本重刷</option>\n'
        '</optgroup>\n'
        '<optgroup label="2023期末自测卷（含客观题 + 简答核对）">\n'
        + "\n".join(mock_opts)
        + '\n</optgroup>\n'
        '<optgroup label="分章题库（导论—第十七章）">\n'
        + "\n".join(ch_opts)
        + "\n</optgroup>"
    )


def build_paper_scope_options(nav_data: list[dict], ch_qz: dict, mock_ex: dict) -> str:
    mock_opts = []
    for mid, ex in mock_ex.items():
        qn = len(ex.get("questions", []))
        mock_opts.append(f'<option value="{html.escape(mid)}">📄 {html.escape(ex["title"])}（{qn}题）</option>')
    ch_opts = []
    for ch in nav_data:
        cid = html.escape(ch["id"])
        num = html.escape(ch["num"])
        title = html.escape(ch["title"])
        cnt = len(ch_qz.get(ch["id"], []))
        ch_opts.append(f'<option value="{cid}">{num} · {title}（{cnt}题）</option>')
    return (
        '<option value="all">🎲 全书随机抽题</option>\n'
        '<option value="fav">⭐ 收藏夹</option>\n'
        '<option value="wrong">❌ 错题本</option>\n'
        '<optgroup label="2023期末自测卷">\n'
        + "\n".join(mock_opts)
        + '\n</optgroup>\n'
        '<optgroup label="分章题库">\n'
        + "\n".join(ch_opts)
        + '\n</optgroup>'
    )


def build_html() -> str:
    nav_data = json.loads(read_text("sidebar_nav.json"))
    hub_html = read_text("content_hub.html")
    chapters_html = read_text("content_chapters.html")
    quizzes_js = read_text("extracted_quizzes.js")
    ch_qz, mock_ex, ch_total, unique_total, mock_sa = compute_quiz_stats(quizzes_js)
    mock_count = len(mock_ex)

    # Replace legacy blind button text with concise label for consistency
    chapters_html = chapters_html.replace('>①② 盲背</button>', '>🙈 盲背</button>')

    sidebar_links = build_sidebar_links(nav_data)
    ch_options = build_chapter_options(nav_data)
    quiz_scope_options = build_quiz_scope_options(nav_data, ch_qz, mock_ex)
    paper_scope_options = build_paper_scope_options(nav_data, ch_qz, mock_ex)

    return f"""<!DOCTYPE html>
<html lang="zh-CN" data-theme="crimson" data-mode="light" data-motion="enhanced" style="--font-scale: 1; --sidebar-w: 268px;">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<title>习概全书总复习 · 互动背诵版 v2.10.0（导论—第十七章）</title>
<style>
{CSS_CONTENT}
</style>
</head>
<body class="mode-brief">

<!-- Double-layer Animated Ambient Gradient Background -->
<div class="ambient-bg" aria-hidden="true">
  <div class="ambient-orb ambient-orb-1"></div>
  <div class="ambient-orb ambient-orb-2"></div>
  <div class="ambient-orb ambient-orb-3"></div>
</div>

<!-- Sticky Unified Topbar (Desktop 3-col symmetric + Mobile 2-tier zero-overlap) -->
<header class="topbar" id="topbar">
  <div class="topbar-inner">
    <div class="topbar-row-top">
      <div class="topbar-brand-wrap">
        <button class="icon-btn" id="sidebar-toggle-btn" type="button" title="展开/收起左侧全书结构目录" aria-label="展开或收起目录">☰</button>
        <div class="brand-badge" aria-hidden="true">习</div>
        <div class="brand-title-block">
          <div class="brand-title">习概全书总复习</div>
          <div class="brand-sub-mini">2023版教材 · 18章119卡 · {unique_total}题</div>
        </div>
      </div>

      <nav class="nav-pills" id="nav-pills" role="tablist" aria-label="主功能切换">
        <span class="nav-pill-ink" id="nav-pill-ink" aria-hidden="true"></span>
        <button class="nav-tab active" type="button" data-view="study">📚 考点复习</button>
        <button class="nav-tab" type="button" data-view="quiz">📝 章节刷题</button>
        <button class="nav-tab" type="button" data-view="flashcard">🃏 3D 闪卡</button>
      </nav>

      <div class="topbar-row-right">
        <div class="live-clock" aria-hidden="true">
          <div class="clk-time"><span id="clk-hm">--:--</span><span class="clk-sec" id="clk-sec">--</span></div>
          <div class="clk-date" id="clk-date">--月--日</div>
        </div>
        <button class="icon-btn" id="theme-mode-btn" type="button" title="切换到深色主题" aria-label="日夜主题切换">🌙</button>
        <button class="icon-btn" id="fullscreen-btn" type="button" title="进入全屏模式" aria-label="切换全屏模式" aria-pressed="false">
          <svg class="fs-icon-enter" width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.1" stroke-linecap="round" stroke-linejoin="round"><polyline points="15 3 21 3 21 9"></polyline><polyline points="9 21 3 21 3 15"></polyline><line x1="21" y1="3" x2="14" y2="10"></line><line x1="3" y1="21" x2="10" y2="14"></line></svg>
          <svg class="fs-icon-exit" width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.1" stroke-linecap="round" stroke-linejoin="round" hidden><polyline points="4 14 10 14 10 20"></polyline><polyline points="20 10 14 10 14 4"></polyline><line x1="14" y1="10" x2="21" y2="3"></line><line x1="3" y1="21" x2="10" y2="14"></line></svg>
        </button>
        <button class="icon-btn" id="settings-btn" type="button" title="主题、字体与显示设置" aria-label="打开设置">⚙️</button>
        <button class="icon-btn topbar-toggle-btn" id="topbar-collapse-btn" type="button" title="展开/收起学习工具栏" aria-label="折叠工具栏">
          <svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.4" stroke-linecap="round" stroke-linejoin="round"><polyline points="18 15 12 9 6 15"></polyline></svg>
        </button>
      </div>
    </div>

    <div class="toolbar-right" role="toolbar" aria-label="快捷学习工具">
      <button class="ctrl-btn read-mode-btn" id="read-mode-btn" type="button" data-read="brief" aria-label="当前：速背模式（点击切换原文模式）" title="点击切换阅读模式：⚡ 速背 ↔ 📖 原文（各自自动记忆导图/助记与挖空/盲背）">
        <span class="rm-icon" id="rm-icon" aria-hidden="true">⚡</span>
        <span class="rm-label" id="rm-label">速背</span>
        <span class="rc-dots" aria-hidden="true">
          <i class="rc-dot active" data-rdot="brief"></i>
          <i class="rc-dot" data-rdot="full"></i>
        </span>
      </button>
      <button class="ctrl-btn recite-cycle-btn" id="recite-mode-btn" type="button" data-recite="off" aria-label="背诵遮罩：关闭（点击切换挖空/盲背）" title="点击循环切换背诵遮罩：关闭 → 挖空 → 盲背（速背模式自动记忆）">
        <span class="rc-icon" id="rc-icon" aria-hidden="true">👀</span>
        <span class="rc-label" id="rc-label">背诵：关</span>
        <span class="rc-dots" aria-hidden="true">
          <i class="rc-dot active" data-dot="off"></i>
          <i class="rc-dot" data-dot="mask"></i>
          <i class="rc-dot" data-dot="blind"></i>
        </span>
      </button>
      <span class="tb-divider" aria-hidden="true"></span>
      <button class="ctrl-btn" id="summary-toggle-btn" type="button" title="统一展开或收起底部助记与总结">💡 助记</button>
      <button class="ctrl-btn" id="mindmap-toggle-btn" type="button" title="一键展开全部章节思维导图">🧠 展开导图</button>
      <span class="tb-divider" aria-hidden="true"></span>
      <button class="ctrl-btn tb-star-btn" id="starred-filter-btn" type="button" aria-pressed="false" title="只显示已收藏的考点卡片">⭐ 收藏夹 <span class="pill-cnt" id="starred-filter-cnt">0</span></button>
      <span class="tb-divider" aria-hidden="true"></span>
      <button class="ctrl-btn" id="add-card-btn" type="button" title="新增自定义考点卡片">＋ 新增</button>
      <button class="ctrl-btn" id="undo-btn" type="button" disabled title="暂无可撤回的标注或修改 (Ctrl+Z)">↩ 撤回</button>
      <button class="ctrl-btn" id="backup-btn" type="button" title="导出 JSON / 独立 HTML 或无损合并导入">📦 备份</button>
      <span class="tb-divider tb-desktop-only" aria-hidden="true"></span>
      <select class="tb-font-select tb-desktop-only" id="tb-font-select" title="快速切换全局阅读字体" aria-label="快速切换字体">
        <option value="default">Aa 默认黑体</option>
        <option value="wenkai">Aa 霞鹜文楷</option>
        <option value="serif">Aa 思源宋体</option>
        <option value="fangsong">Aa 京华老宋</option>
        <option value="mono">Aa Maple 等宽</option>
      </select>
      <div class="font-group tb-font-group tb-desktop-only" title="快速缩放字号（点击百分比重置 100%）">
        <button class="font-btn" id="tb-font-dec" type="button" aria-label="缩小字号">A-</button>
        <button class="font-pct" id="tb-font-reset" type="button" title="点击重置 100%">100%</button>
        <button class="font-btn" id="tb-font-inc" type="button" aria-label="放大字号">A+</button>
      </div>
      <span class="tb-divider tb-wide-only" aria-hidden="true"></span>
      <div class="tb-search-box tb-wide-only" id="tb-search-box" title="点击展开搜索（/）">
        <button class="tb-search-trigger" id="tb-search-trigger" type="button" aria-label="展开搜索">🔍</button>
        <input class="tb-search-input" id="tb-search-input" type="text" placeholder="搜索考点 / 页码..." aria-label="顶栏搜索">
        <span class="tb-search-cnt" id="tb-match-count">119/119</span>
        <button class="tb-search-clear" id="tb-search-clear" type="button" aria-label="清空搜索" hidden>×</button>
      </div>
    </div>
  </div>
</header>

<div class="sidebar-overlay" id="sidebar-overlay"></div>

<div class="shell">
  <!-- Resizable Left Chapter Sidebar -->
  <aside class="sidebar" id="sidebar" aria-label="全书章节导航">
    <div class="sidebar-scroll">
      <div class="sidebar-head-row">
        <div class="sidebar-head-main">
          <div class="sidebar-head-title">全书整体结构图</div>
          <div class="sidebar-head-sub">拖右缘调宽 · 点 ▸ 看题目</div>
        </div>
        <div class="sidebar-head-actions">
          <button class="sidebar-mini-btn" id="sidebar-expand-cards-btn" type="button" title="一键展开或收起各章具体题目目录">展开题目</button>
          <button class="sidebar-mini-btn" id="sidebar-hide-btn" type="button" title="收起侧边栏">« 收起</button>
        </div>
      </div>

      <div class="prog-card">
        <div class="prog-row">
          <span>掌握进度</span>
          <strong id="prog-text">0 / 119</strong>
        </div>
        <div class="prog-track"><div class="prog-bar" id="prog-bar"></div></div>
        <div class="prog-foot">
          <span id="prog-pct">0%</span>
          <button class="text-btn" id="reset-prog-btn" type="button">重置进度</button>
        </div>
      </div>

      <div class="legend-box">
        <div class="legend-row"><span class="kw">中心词</span> 内置考点（可单独开关）</div>
        <div class="legend-row"><span class="u-cloze">自挖空</span> 自定义独立挖空</div>
        <div class="legend-row"><span class="tb-hl">教材划线</span> 原书重点标注</div>
        <div class="legend-row"><mark class="u-hl hl-yellow">自划重点</mark> 划词多行安全标注</div>
        <div class="legend-row"><span class="diff-hl">手写差异</span> 补充/差异要点</div>
      </div>

      <nav class="nav-section" aria-label="章节快速跳转">
        <div class="nav-group-title">快速跳转</div>
        <button type="button" class="sidebar-loc-pill" id="sidebar-loc-pill" hidden title="点击定位到当前浏览题目">
          <span class="loc-pin" aria-hidden="true">📍</span>
          <span class="loc-txt" id="sidebar-loc-txt">导论</span>
        </button>
        <ul class="nav-list">
          {sidebar_links}
        </ul>
      </nav>
    </div>
    <div class="sidebar-resizer" id="sidebar-resizer" role="separator" aria-orientation="vertical" tabindex="0" title="拖动调整侧边栏宽度（双击恢复默认）"></div>
  </aside>

  <main class="main">
    <div class="content">

      <!-- View 1: Study Cards & Hub -->
      <section class="view-pane active" id="view-study">
        <section class="control-deck" aria-label="搜索与筛选">
          <div class="search-row">
            <div class="search-wrap">
              <input class="search-input" id="search-input" type="text" placeholder="智能模糊搜索：支持空格多词、中文跳字（如“共同富裕 原则”）、页码...">
              <button class="search-clear" id="search-clear" type="button" aria-label="清空搜索">×</button>
            </div>
            <span class="match-count" id="match-count">显示 119 / 119 条</span>
          </div>
          <div class="search-status-bar" id="search-status-bar">
            <span id="search-status-text"></span>
            <div class="search-status-actions">
              <button class="mini-btn" id="search-expand-all-btn" type="button">展开全部结果</button>
              <button class="mini-btn" id="search-status-clear" type="button">清空搜索</button>
            </div>
          </div>
          <div class="filter-row">
            <span class="filter-label">题型:</span>
            <div class="pill-group" id="type-pills">
              <button class="pill active" data-type="all" type="button">全部</button>
              <button class="pill" data-type="choice" type="button"><span class="pill-check">✓</span>选择</button>
              <button class="pill" data-type="short" type="button"><span class="pill-check">✓</span>简答</button>
              <button class="pill" data-type="essay" type="button"><span class="pill-check">✓</span>论述</button>
            </div>
            <span class="filter-label">来源:</span>
            <div class="pill-group" id="source-pills">
              <button class="pill active" data-source-filter="all" type="button">全部</button>
              <button class="pill" data-source-filter="textbook" type="button">📘 教材版</button>
              <button class="pill" data-source-filter="handwritten" type="button">✍️ 手写版</button>
            </div>
            <div class="pill-group" id="attr-pills">
              <button class="pill" data-attr="note" type="button" title="只看教材划线/笔记重点">★ 笔记</button>
              <button class="pill" data-attr="mine" type="button" title="只看我标注、挖空、收藏或批注的卡片">🖍️ 标记</button>
            </div>
            <span class="filter-spacer"></span>
            <button class="ctrl-btn btn-sm" id="collapse-all-btn" type="button" title="一键折叠或展开全部卡片">▾ 收起全部</button>
          </div>
        </section>

        <section class="hero" id="hero-guide">
          <div class="hero-head">
            <div class="hero-head-main">
              <h2>《习新思想概论》交互式总复习 · v2.10.0</h2>
              <p class="hero-sub">覆盖 2023 版教材导论—第十七章（18 章 / 119 张考点卡片 / {unique_total} 道去重客观题 + {mock_count} 套自测卷（含 {mock_sa} 道简答核对） / 19 幅逻辑图解）。</p>
            </div>
            <button class="hero-toggle-btn" id="hero-toggle-btn" type="button" aria-expanded="true" title="展开或收起使用指南">收起指南 ▲</button>
          </div>
          <div class="hero-body" id="hero-body">
            <div class="hero-badges">
              <span class="h-badge">📍 侧栏实时题号跟随 &amp; 柔边融合</span>
              <span class="h-badge">⭐ 题库总览、收藏夹 &amp; 错题本</span>
              <span class="h-badge">🃏 3D 闪卡支持按住左右滑动翻面</span>
              <span class="h-badge">✨ 可选增强灵动动效 &amp; 开源字体</span>
            </div>
            <div class="guide-grid" aria-label="交互式操作指南与动画演示">
              <div class="guide-card">
                <div class="guide-card-head">
                  <span class="guide-step">1</span>
                  <strong>划词标注 &amp; 点击挖空</strong>
                  <button type="button" class="guide-mini-btn" id="demo-cloze-toggle">切换挖空演示</button>
                </div>
                <p class="guide-desc">在卡片正文或总舱定位表划选文字，可自由叠加荧光与波浪线或设挖空；顶栏点击背诵按钮可在「关 → 挖空 → 盲背」间切换并自动记忆。</p>
                <div class="guide-demo guide-demo-cloze" id="demo-cloze-box">
                  <span>“两个结合”是取得成功的</span>
                  <button type="button" class="demo-cloze-chip" title="点击揭晓/遮盖">最大法宝</button>
                  <span>，</span>
                  <span class="demo-hl-sweep demo-wave-sample">高质量发展</span>
                  <span>是首要任务。</span>
                </div>
              </div>
              <div class="guide-card">
                <div class="guide-card-head">
                  <span class="guide-step">2</span>
                  <strong>原位 1:1 盲背（零跳动）</strong>
                  <span class="guide-demo-count" id="demo-blind-status">0 / 2</span>
                </div>
                <p class="guide-desc">整行遮盖位置与原文完全一致，点一行核对一行，不会打乱排版。</p>
                <div class="guide-demo guide-demo-blind" id="demo-blind-box">
                  <button type="button" class="demo-blind-line" title="点击原位核对/遮盖">① 人民性是马克思主义的本质属性</button>
                  <button type="button" class="demo-blind-line" title="点击原位核对/遮盖">② 群众路线是党的生命线和根本工作路线</button>
                </div>
              </div>
              <div class="guide-card">
                <div class="guide-card-head">
                  <span class="guide-step">3</span>
                  <strong>目录跟随、展开题目 &amp; 调宽</strong>
                </div>
                <p class="guide-desc">滚动正文时目录自动跟随高亮并显示当前所在题目；点 <code>▸</code> 展开本章题目，拖右缘调宽。</p>
                <div class="guide-demo guide-demo-sb" aria-hidden="true">
                  <div class="demo-sb-panel">
                    <div class="demo-sb-ch"><span class="demo-sb-caret">▸</span><span>导论 · 概论</span></div>
                    <div class="demo-sb-subs">
                      <div class="demo-sb-item"><span class="demo-dot done"></span><span>两个结合</span></div>
                      <div class="demo-sb-item"><span class="demo-dot"></span><span>科学体系</span></div>
                    </div>
                    <div class="demo-sb-handle"></div>
                  </div>
                  <div class="demo-sb-canvas">
                    <span class="demo-bar w-80"></span>
                    <span class="demo-bar w-60"></span>
                    <span class="demo-bar w-72"></span>
                  </div>
                </div>
              </div>
              <div class="guide-card">
                <div class="guide-card-head">
                  <span class="guide-step">4</span>
                  <strong>3D 闪卡拖拽翻面 &amp; 快捷键</strong>
                </div>
                <p class="guide-desc">直接点击或按住卡片左右滑动即可 3D 翻面；顶栏「备份」可导出带修改的离线单文件。</p>
                <div class="guide-demo guide-demo-fc-row">
                  <button type="button" class="demo-mini-fc" id="demo-mini-fc" aria-label="点击体验 3D 闪卡翻转">
                    <span class="demo-fc-inner">
                      <span class="demo-fc-face demo-fc-front">正 · 点击翻转</span>
                      <span class="demo-fc-face demo-fc-back">背 · 左右可滑</span>
                    </span>
                  </button>
                  <div class="guide-kbd-list">
                    <span><kbd>Space</kbd> 翻面</span>
                    <span><kbd>←</kbd> <kbd>→</kbd> 切卡</span>
                    <span><kbd>Ctrl+Z</kbd> 撤回</span>
                    <span><kbd>Esc</kbd> 关闭弹窗</span>
                  </div>
                </div>
              </div>
              <div class="guide-card">
                <div class="guide-card-head">
                  <span class="guide-step">5</span>
                  <strong>题库总览、收藏夹 &amp; 错题本</strong>
                </div>
                <p class="guide-desc">切到「章节刷题 → 题库与错题本」可检索全部 {unique_total} 题，手动把重点题加入收藏夹或错题本专刷。</p>
                <div class="guide-demo guide-demo-quiz" id="demo-quiz-box">
                  <button type="button" class="demo-pill-btn is-fav" data-demo-toggle="fav">★ 已收藏示例</button>
                  <button type="button" class="demo-pill-btn" data-demo-toggle="wrong">＋ 加入错题本</button>
                  <span class="demo-quiz-tip" id="demo-quiz-tip">点按钮试试标记状态</span>
                </div>
              </div>
              <div class="guide-card">
                <div class="guide-card-head">
                  <span class="guide-step">6</span>
                  <strong>总舱时间轴 &amp; 灵动动效设置</strong>
                </div>
                <p class="guide-desc">总舱防混表支持自定义挖空，时间轴支持横/竖切换；在 <code>⚙️ 设置</code> 可切「增强灵动 / 默认简约」动效。</p>
                <div class="guide-demo guide-demo-tl" id="demo-tl-box">
                  <div class="demo-tl-rail">
                    <span class="demo-tl-line" aria-hidden="true"></span>
                    <button type="button" class="demo-tl-dot active" data-demo-tl="2012.11：首次提出“中国梦”">2012</button>
                    <button type="button" class="demo-tl-dot" data-demo-tl="2021.7.1：全面建成小康社会">2021</button>
                    <button type="button" class="demo-tl-dot" data-demo-tl="2035：基本实现社会主义现代化">2035</button>
                  </div>
                  <div class="demo-tl-caption" id="demo-tl-caption">2012.11：首次提出“中国梦”</div>
                </div>
              </div>
              <div class="guide-card">
                <div class="guide-card-head">
                  <span class="guide-step">7</span>
                  <strong>智能搜索（直接匹配优先 + 跳字）</strong>
                  <button type="button" class="guide-mini-btn" id="demo-search-try">填入真搜索 ↗</button>
                </div>
                <p class="guide-desc">按 <code>/</code> 快捷展开搜索；完整词直接命中优先置顶，也支持空格多词、中文跳字与页码检索。</p>
                <div class="guide-demo guide-demo-search" id="demo-search-box">
                  <div class="demo-search-chips">
                    <button type="button" class="demo-q-chip active" data-demo-q="共同富裕">共同富裕</button>
                    <button type="button" class="demo-q-chip" data-demo-q="两个结合 原则">两个结合 原则</button>
                    <button type="button" class="demo-q-chip" data-demo-q="共富">共富（跳字）</button>
                  </div>
                  <div class="demo-search-preview" id="demo-search-preview">
                    <div class="demo-s-row"><span class="demo-s-tag is-direct">直接匹配</span><span>扎实推动共同富裕</span></div>
                    <div class="demo-s-row"><span class="demo-s-tag is-fuzzy">模糊相关</span><span>共建共享同心圆…</span></div>
                  </div>
                </div>
              </div>
              <div class="guide-card">
                <div class="guide-card-head">
                  <span class="guide-step">8</span>
                  <strong>组卷模考（10 题整卷判分）</strong>
                  <button type="button" class="guide-mini-btn" id="demo-paper-grade">模拟交卷</button>
                </div>
                <p class="guide-desc">切到「章节刷题 → 组卷模考」默认抽 10 题，支持答题卡跳题、整卷一次判分与错题自动入本。</p>
                <div class="guide-demo guide-demo-paper" id="demo-paper-box">
                  <div class="demo-sheet-row" role="group" aria-label="迷你答题卡示例">
                    <button type="button" class="demo-sheet-cell is-ans" data-demo-qnum="1">1</button>
                    <button type="button" class="demo-sheet-cell is-ans" data-demo-qnum="2">2</button>
                    <button type="button" class="demo-sheet-cell is-ans" data-demo-qnum="3">3</button>
                    <button type="button" class="demo-sheet-cell" data-demo-qnum="4">4</button>
                    <button type="button" class="demo-sheet-cell is-ans" data-demo-qnum="5">5</button>
                  </div>
                  <div class="demo-paper-status" id="demo-paper-status">已答 4/5 · 点题号切换，点「模拟交卷」看判分</div>
                </div>
              </div>
            </div>
          </div>
        </section>

        {hub_html}

        <div id="study-cards-stage">
          <div class="search-results-list" id="search-results-list" hidden></div>
          <div id="chapters-root">
            {chapters_html}
          </div>
        </div>

        <div class="empty-state" id="empty-state">
          <p id="empty-state-msg" style="margin:0 0 10px;">没有找到符合当前筛选或搜索条件的考点卡片。</p>
          <button class="btn-secondary" id="empty-reset-btn" type="button">清空全部筛选与搜索</button>
        </div>
      </section>

      <!-- View 2: Inline Chapter Quiz, Mock Exams & Directory / Wrong-Book Manager -->
      <section class="view-pane" id="view-quiz">
        <div class="panel-card">
          <div class="panel-head">
            <h2>📝 章节小测、自测卷与错题本</h2>
            <span class="match-count" id="quiz-bank-badge">共 {unique_total} 道客观题 + {mock_count} 套自测卷</span>
          </div>
          <div class="quiz-subtabs" role="tablist" aria-label="刷题视图切换">
            <button class="quiz-subtab active" type="button" data-qview="practice">✏️ 刷题练习</button>
            <button class="quiz-subtab" type="button" data-qview="paper">📄 组卷模考</button>
            <button class="quiz-subtab" type="button" data-qview="directory">📋 题库与错题本 <span class="qdir-wrong-badge" id="qdir-wrong-badge">0</span></button>
          </div>
          <div id="quiz-practice-pane">
            <div class="quiz-controls">
              <select class="quiz-select" id="quiz-ch-select" aria-label="选择测试范围">
                {quiz_scope_options}
              </select>
              <button class="btn-secondary" id="quiz-restart-btn" type="button">🔄 清空重刷</button>
            </div>
            <div class="quiz-filter-bar" aria-label="题目筛选">
              <div class="quiz-filter-group" id="quiz-type-filter">
                <span class="filter-label">题型:</span>
                <button class="pill active" type="button" data-qtype="all">全部</button>
                <button class="pill" type="button" data-qtype="single">单选</button>
                <button class="pill" type="button" data-qtype="multi">多选</button>
                <button class="pill" type="button" data-qtype="tf">判断</button>
              </div>
              <div class="quiz-filter-group" id="quiz-src-filter">
                <span class="filter-label">来源:</span>
                <button class="pill active" type="button" data-qsrc="all">全部</button>
                <button class="pill" type="button" data-qsrc="教材精编">教材精编</button>
                <button class="pill" type="button" data-qsrc="分章练习题">分章练习题</button>
                <button class="pill" type="button" data-qsrc="2023期末自测">期末自测</button>
              </div>
            </div>
            <div class="quiz-status">
              <span id="quiz-progress-text">第 1 / 10 题</span>
              <span id="quiz-score-live">答对：0</span>
            </div>
            <div id="quiz-stage"></div>
            <div class="quiz-foot">
              <button class="btn-secondary" id="quiz-prev-btn" type="button">← 上一题</button>
              <button class="btn-primary" id="quiz-submit-btn" type="button">提交本题</button>
              <button class="btn-primary" id="quiz-next-btn" type="button" style="display:none;">下一题 →</button>
            </div>
            <div class="mock-short-box" id="mock-short-box" hidden></div>
          </div>
          <div id="quiz-paper-pane" hidden>
            <div class="paper-config-bar">
              <select class="quiz-select paper-sel" id="paper-scope-select" aria-label="选择组卷范围">
                {paper_scope_options}
              </select>
              <select class="quiz-select paper-sel-sm" id="paper-count-select" aria-label="选择题目数量">
                <option value="10" selected>10 题</option>
                <option value="15">15 题</option>
                <option value="20">20 题</option>
                <option value="30">30 题</option>
                <option value="all">全部</option>
              </select>
              <select class="quiz-select paper-sel-sm" id="paper-type-select" aria-label="筛选题型">
                <option value="all">全部题型</option>
                <option value="single">仅单选</option>
                <option value="multi">仅多选</option>
                <option value="tf">仅判断</option>
              </select>
              <button class="btn-primary btn-sm" id="paper-generate-btn" type="button">🎲 生成新卷</button>
              <span class="match-count" id="paper-status-text">已答 0 / 0 题</span>
            </div>
            <div id="paper-result-box" hidden></div>
            <div class="paper-sheet-nav" id="paper-sheet-nav" aria-label="答题卡快速跳转"></div>
            <div class="paper-questions" id="paper-questions"></div>
            <div class="paper-foot" id="paper-foot" hidden>
              <span class="paper-submit-warn" id="paper-submit-warn" hidden></span>
              <button class="btn-primary" id="paper-submit-btn" type="button">✅ 提交整卷判分</button>
            </div>
          </div>
          <div id="quiz-dir-pane" hidden>
            <div class="qdir-toolbar">
              <div class="qdir-row">
                <div class="pill-group" id="qdir-mode-pills">
                  <button class="pill active" type="button" data-qdir-mode="all">📚 全部题目</button>
                  <button class="pill" type="button" data-qdir-mode="fav">⭐ 仅看收藏夹 <span class="qdir-pill-cnt is-fav" id="qdir-fav-badge">0</span></button>
                  <button class="pill" type="button" data-qdir-mode="wrong">❌ 仅看错题本 <span class="qdir-pill-cnt is-wrong" id="qdir-wrong-pill-badge">0</span></button>
                </div>
                <select class="quiz-select qdir-sel" id="qdir-scope-select" aria-label="按章节或自测卷筛选">
                  <option value="all">全部章节与自测卷</option>
                  {ch_options}
                  <option value="mock_all">📄 2023期末自测卷（全部）</option>
                </select>
                <select class="quiz-select qdir-sel-sm" id="qdir-type-select" aria-label="按题型筛选">
                  <option value="all">全部题型</option>
                  <option value="single">单选</option>
                  <option value="multi">多选</option>
                  <option value="tf">判断</option>
                </select>
              </div>
              <div class="qdir-row">
                <input class="search-input qdir-search" id="qdir-search" type="text" placeholder="搜索题干关键词、来源或选项...">
                <span class="match-count" id="qdir-count">0 题</span>
                <button class="btn-secondary btn-sm" id="qdir-start-fav-btn" type="button">⭐ 去刷收藏夹</button>
                <button class="btn-danger btn-sm" id="qdir-clear-fav-btn" type="button">清空收藏夹</button>
                <button class="btn-primary btn-sm" id="qdir-start-wrong-btn" type="button">🚀 去刷错题本</button>
                <button class="btn-danger btn-sm" id="qdir-clear-wrong-btn" type="button">清空错题本</button>
              </div>
            </div>
            <div class="qdir-list" id="qdir-list"></div>
          </div>
        </div>
      </section>

      <!-- View 3: Inline 3D Flip Flashcards -->
      <section class="view-pane" id="view-flashcard">
        <div class="panel-card">
          <div class="panel-head">
            <h2>🃏 3D 记忆闪卡</h2>
            <span class="match-count" id="fc-counter">0 / 0</span>
          </div>
          <div class="fc-controls-top">
            <select class="quiz-select" id="fc-scope-select" aria-label="选择闪卡范围">
              <option value="all">📚 全书全部考点</option>
              <option value="undone">⏳ 仅看未掌握考点</option>
              <option value="starred">⭐ 仅看已收藏考点</option>
              {ch_options}
            </select>
            <button class="btn-secondary" id="fc-shuffle-btn" type="button">🔀 打乱顺序</button>
          </div>
          <div class="fc-mastery-bar" id="fc-mastery-bar">
            <div class="fc-ring-wrap" aria-hidden="true">
              <svg class="fc-ring-svg" viewBox="0 0 56 56">
                <circle class="fc-ring-bg" cx="28" cy="28" r="24"></circle>
                <circle class="fc-ring-fg" id="fc-ring-fg" cx="28" cy="28" r="24" stroke-dasharray="150.8" stroke-dashoffset="150.8"></circle>
              </svg>
              <span class="fc-ring-pct" id="fc-ring-pct">0%</span>
            </div>
            <div class="fc-stats-col">
              <div class="fc-stat-pills">
                <span class="fc-stat-pill" id="fc-stat-total">本组 0 张</span>
                <span class="fc-stat-pill is-done" id="fc-stat-done">✅ 已标熟 0</span>
                <span class="fc-stat-pill is-left" id="fc-stat-left">⏳ 剩余 0</span>
              </div>
              <div class="fc-heatmap" id="fc-heatmap" aria-label="闪卡掌握分布（点击格子直达卡片）"></div>
            </div>
            <div class="fc-mastery-acts">
              <button class="btn-secondary btn-sm" id="fc-next-undone-btn" type="button">▶ 下张未熟</button>
              <button class="btn-secondary btn-sm" id="fc-overview-toggle-btn" type="button" aria-expanded="false">📊 卡片总览 ▼</button>
            </div>
          </div>
          <div class="fc-scene" id="fc-scene">
            <div class="fc-ghost-layer" id="fc-ghost-layer" aria-hidden="true"></div>
            <div class="fc-card" id="fc-card" tabindex="0" role="button" aria-label="点击翻转闪卡">
              <div class="fc-face fc-face-front" id="fc-front"></div>
              <div class="fc-face fc-face-back" id="fc-back"></div>
            </div>
          </div>
          <div class="fc-nav-row">
            <button class="btn-secondary" id="fc-prev-btn" type="button">← 上一张</button>
            <button class="btn-secondary" id="fc-master-btn" type="button">☑ 标为已掌握</button>
            <button class="btn-primary" id="fc-next-btn" type="button">下一张 →</button>
          </div>
          <div class="fc-overview-drawer" id="fc-overview-drawer" hidden>
            <div class="fc-ov-head">
              <div class="pill-group" id="fc-ov-filter">
                <button class="pill active" type="button" data-fc-ov="all">全部</button>
                <button class="pill" type="button" data-fc-ov="undone">⏳ 剩余未熟</button>
                <button class="pill" type="button" data-fc-ov="done">✅ 已标熟</button>
              </div>
              <input class="search-input fc-ov-search" id="fc-ov-search" type="text" placeholder="搜索闪卡（直接匹配优先，支持跳字/正文）...">
              <span class="match-count" id="fc-ov-count">0 / 0</span>
            </div>
            <div class="fc-ov-list" id="fc-ov-list"></div>
          </div>
        </div>
      </section>

    </div>
  </main>
</div>

<!-- Sidebar Full-Title Hover Tooltip -->
<div class="nav-tooltip" id="nav-tooltip" role="tooltip" hidden></div>

<!-- Recent Searches Popover (body-level so overflow:hidden capsules never clip it) -->
<div class="search-recent-pop" id="search-recent-pop" role="region" aria-label="最近搜索" hidden></div>

<!-- Floating Selection Popover (Multi-Line Safe) -->
<div class="sel-popover" id="sel-popover" role="toolbar" aria-label="划重点工具条">
  <button class="sel-pop-btn" data-pop="hl-yellow" type="button">🟡 黄标</button>
  <button class="sel-pop-btn" data-pop="hl-green" type="button">🟢 绿标</button>
  <button class="sel-pop-btn" data-pop="hl-red" type="button">🩷 粉标</button>
  <button class="sel-pop-btn" data-pop="hl-line" type="button">〰️ 波浪线</button>
  <button class="sel-pop-btn" data-pop="kw" type="button">✨ 中心词</button>
  <button class="sel-pop-btn" data-pop="u-cloze" type="button">🕳️ 挖空</button>
  <button class="sel-pop-btn" data-pop="eraser" type="button">✕ 清除</button>
</div>

<!-- Settings Modal -->
<div class="modal-backdrop" id="settings-modal">
  <div class="modal" role="dialog" aria-modal="true" aria-labelledby="settings-modal-title">
    <div class="modal-head">
      <h3 id="settings-modal-title">⚙️ 外观、字体与复习设置</h3>
      <button class="modal-close" type="button" data-close-modal="settings-modal">×</button>
    </div>

    <div class="settings-group">
      <div class="settings-group-title">主题与背景</div>
      <div class="setting-row">
        <div class="setting-info">
          <div class="setting-label">柔和极简配色（4 浅 + 4 深）</div>
          <div class="setting-desc">与 ICN 复习指南同源，顶栏 🌙 / ☀️ 可一键切换日夜</div>
        </div>
        <select class="setting-select" id="theme-select" aria-label="选择配色主题">
          <optgroup label="浅色柔和">
            <option value="crimson">绯红纸墨（默认）</option>
            <option value="flexoki-light">Flexoki 暖宣纸</option>
            <option value="vitesse-light">Vitesse 极简青雾</option>
            <option value="aurora-mist">极光晴岚</option>
          </optgroup>
          <optgroup label="深色柔和">
            <option value="tokyo-night">Tokyo Night 东京夜色</option>
            <option value="kanagawa">Kanagawa 浮世夜浪</option>
            <option value="rosepine-moon">Rosé Pine 月夜玫瑰</option>
            <option value="flexoki-dark">Flexoki 墨夜暖纸</option>
          </optgroup>
        </select>
      </div>
      <div class="setting-row">
        <div class="setting-info">
          <div class="setting-label">启用柔和动态渐变背景</div>
          <div class="setting-desc">双层流动光影氛围，关闭后回到纯色背景更省电</div>
        </div>
        <label class="switch"><input id="ambient-toggle" type="checkbox" checked><span class="switch-slider"></span></label>
      </div>
      <div class="setting-row">
        <div class="setting-info">
          <div class="setting-label">动效与性能模式</div>
          <div class="setting-desc">普通模式保持原生滚轮与零额外动效更省性能；增强模式开启高刷丝滑滚轮、弹性展开与 3D 动效</div>
        </div>
        <select class="setting-select" id="motion-mode-select" aria-label="选择动效与性能模式">
          <option value="enhanced">✨ 增强灵动（高刷丝滑滚轮 + 弹性与 3D 动效）</option>
          <option value="default">⚡ 普通简约（原生滚轮，零额外性能开销）</option>
        </select>
      </div>
      <div class="font-credits">
        动效灵感致谢：
        <a href="https://github.com/formkit/auto-animate" target="_blank" rel="noopener">formkit/auto-animate</a> ·
        <a href="https://github.com/okikio/spring-easing" target="_blank" rel="noopener">okikio/spring-easing</a> ·
        <a href="https://github.com/nolimits4web/swiper" target="_blank" rel="noopener">nolimits4web/swiper</a>（叠卡切换参考）
      </div>
    </div>

    <div class="settings-group">
      <div class="settings-group-title">排版与 GitHub 开源字体</div>
      <div class="setting-row">
        <div class="setting-info">
          <div class="setting-label">全局阅读字体</div>
          <div class="setting-desc">卡片编辑内还支持对任意选中文字单独设字体与颜色</div>
        </div>
        <select class="setting-select" id="global-font-select" aria-label="选择全局阅读字体">
          <option value="default">默认黑体（霞鹜新晰黑 / 苹方 / 微软雅黑）</option>
          <option value="wenkai">温润楷体（霞鹜文楷 LXGW WenKai）</option>
          <option value="serif">典雅宋体（思源宋体 Noto Serif CJK）</option>
          <option value="fangsong">古韵仿宋（京华老宋 / 仿宋）</option>
          <option value="mono">等宽清爽（Maple Mono NF CN）</option>
        </select>
      </div>
      <div class="setting-row">
        <div class="setting-info">
          <div class="setting-label">正文字号缩放</div>
          <div class="setting-desc">点击百分比一键复位 100%</div>
        </div>
        <div class="font-group">
          <button class="font-btn" id="font-dec-btn" type="button">A-</button>
          <button class="font-pct" id="font-reset-btn" type="button">100%</button>
          <button class="font-btn" id="font-inc-btn" type="button">A+</button>
        </div>
      </div>
      <div class="setting-row">
        <div class="setting-info">
          <div class="setting-label">联网加载 GitHub 开源字体分片</div>
          <div class="setting-desc" id="online-font-status">默认开启，按需分片加载，离线自动无感回退到系统/本地字体。</div>
        </div>
        <label class="switch"><input id="online-font-toggle" type="checkbox" checked><span class="switch-slider"></span></label>
      </div>
      <div class="font-credits">
        开源字体来源：
        <a href="https://github.com/lxgw/LxgwWenKai" target="_blank" rel="noopener">LXGW WenKai</a> ·
        <a href="https://github.com/adobe-fonts/source-han-serif" target="_blank" rel="noopener">Source Han Serif</a> ·
        <a href="https://github.com/subframe7536/maple-font" target="_blank" rel="noopener">Maple Mono</a> ·
        <a href="https://github.com/KonghaYao/chinese-free-web-font-storage" target="_blank" rel="noopener">中文网字计划</a>
      </div>
    </div>

    <div class="settings-group">
      <div class="settings-group-title">挖空与背诵偏好</div>
      <div class="setting-row">
        <div class="setting-info">
          <div class="setting-label">启用自带的挖空标注（中心词）</div>
          <div class="setting-desc">关闭后仅保留你自己的「自挖空」标注，互不干扰</div>
        </div>
        <label class="switch"><input id="builtin-cloze-toggle" type="checkbox" checked><span class="switch-slider"></span></label>
      </div>
      <div class="setting-row">
        <div class="setting-info">
          <div class="setting-label">挖空时同时遮盖我的自定义划重点</div>
          <div class="setting-desc">开启「🙈 挖空」模式时一并隐藏黄/绿/粉标重点</div>
        </div>
        <label class="switch"><input id="mask-hl-toggle" type="checkbox"><span class="switch-slider"></span></label>
      </div>
    </div>

    <div class="modal-foot" style="justify-content:space-between;">
      <button class="btn-secondary" id="settings-open-backup-btn" type="button">📦 导入/导出与恢复</button>
      <button class="btn-primary" type="button" data-close-modal="settings-modal">完成</button>
    </div>
  </div>
</div>

<!-- Structured WYSIWYG Card Edit Modal (Multi-Line Safe + Font & Adaptive Color) -->
<div class="modal-backdrop" id="edit-card-modal">
  <div class="modal" role="dialog" aria-modal="true" aria-labelledby="edit-card-modal-title">
    <div class="modal-head">
      <h3 id="edit-card-modal-title">✏️ 编辑考点卡片</h3>
      <button class="modal-close" type="button" data-close-modal="edit-card-modal">×</button>
    </div>
    <form id="edit-card-form">
      <div class="ec-fmt-bar" id="ec-fmt-bar" role="toolbar" aria-label="文字格式工具栏">
        <div class="ec-fmt-row">
          <button class="ec-fmt-btn fmt-kw" type="button" data-ec-fmt="kw" title="标为核心中心词">✨ 中心词</button>
          <button class="ec-fmt-btn fmt-cloze" type="button" data-ec-fmt="u-cloze" title="设为自定义独立挖空">🕳️ 自挖空</button>
          <button class="ec-fmt-btn" type="button" data-ec-fmt="tbhl" title="教材划线">🖍 划线</button>
          <button class="ec-fmt-btn" type="button" data-ec-fmt="bold" title="加粗"><strong>B</strong> 加粗</button>
          <button class="ec-fmt-btn" type="button" data-ec-fmt="hl-yellow" title="黄色荧光标">🟡</button>
          <button class="ec-fmt-btn" type="button" data-ec-fmt="hl-green" title="绿色荧光标">🟢</button>
          <button class="ec-fmt-btn" type="button" data-ec-fmt="hl-red" title="粉色荧光标">🩷</button>
          <button class="ec-fmt-btn" type="button" data-ec-fmt="hl-line" title="波浪下划线">〰️</button>
          <button class="ec-fmt-btn fmt-clear" type="button" data-ec-fmt="clear" title="清除选中范围的格式、字体与颜色（保留多行结构）">🧹 清除格式</button>
        </div>
        <div class="ec-fmt-row">
          <select class="ec-font-select" id="ec-font-select" aria-label="设置选中文字字体">
            <option value="">Aa 字体...</option>
            <option value="default">恢复默认字体</option>
            <option value="wenkai">霞鹜文楷（温润）</option>
            <option value="serif">思源宋体（典雅）</option>
            <option value="fangsong">京华老宋（仿宋）</option>
            <option value="mono">Maple 等宽</option>
          </select>
          <div class="ec-color-dots" aria-label="快捷语义文字颜色">
            <button class="ec-color-dot" type="button" data-ec-color="red" style="background:#c4283b;" title="绯红（深色自动提亮）"></button>
            <button class="ec-color-dot" type="button" data-ec-color="blue" style="background:#1d4ed8;" title="深海蓝（深色自动提亮）"></button>
            <button class="ec-color-dot" type="button" data-ec-color="green" style="background:#157a4f;" title="松针绿（深色自动提亮）"></button>
            <button class="ec-color-dot" type="button" data-ec-color="amber" style="background:#b45309;" title="琥珀棕（深色自动提亮）"></button>
            <button class="ec-color-dot" type="button" data-ec-color="purple" style="background:#6d28d9;" title="紫罗兰（深色自动提亮）"></button>
            <button class="ec-color-dot" type="button" data-ec-color="teal" style="background:#0f766e;" title="青碧（深色自动提亮）"></button>
            <button class="ec-color-dot" type="button" data-ec-color="orange" style="background:#c2410c;" title="赤橙（深色自动提亮）"></button>
            <button class="ec-color-dot" type="button" data-ec-color="gray" style="background:#64748b;" title="柔灰（深色自动提亮）"></button>
          </div>
          <input class="ec-color-picker" id="ec-color-picker" type="color" value="#b83b4a" title="自定义文字颜色">
          <button class="ec-fmt-btn" type="button" data-ec-color="clear" title="恢复默认文字颜色">默认色</button>
        </div>
        <span class="ec-fmt-tip">💡 支持跨多行选中批量标注/清除，自动保留原有段落与 ①②③ 排版结构。</span>
      </div>

      <div class="form-row">
        <label for="ec-title">题目标题</label>
        <input id="ec-title" type="text" required>
      </div>
      <div class="form-row">
        <label>要点引导句（选填）</label>
        <div id="ec-lead" class="ec-rich-input" contenteditable="true" data-placeholder="选填，例如：三大重大时代课题："></div>
      </div>
      <div class="form-row">
        <label>速背要点（支持增删与 ↑↓ 重排，保存自动重排 ①②③）</label>
        <div class="ec-pt-list" id="ec-points-list"></div>
        <button class="btn-secondary" id="ec-add-pt-btn" type="button" style="padding:4px 10px;font-size:12.5px;">＋ 新增一条要点</button>
      </div>
      <div class="form-row">
        <label>💡 助记与总结（选填）</label>
        <div id="ec-summary" class="ec-rich-input ec-rich-multi" contenteditable="true" data-placeholder="输入记忆口诀、定位词对比或个人总结..."></div>
      </div>
      <div class="form-row">
        <label>📖 完整原文（支持跨多行选区标注字体、颜色与高亮）</label>
        <div id="ec-detail" class="ec-rich-input ec-rich-tall" contenteditable="true" data-placeholder="输入完整教材原文或补充内容..."></div>
      </div>
      <div class="modal-foot" style="justify-content:space-between;">
        <button class="btn-secondary" id="ec-restore-btn" type="button">↺ 恢复原版</button>
        <div style="display:flex;gap:8px;">
          <button class="btn-secondary" type="button" data-close-modal="edit-card-modal">取消</button>
          <button class="btn-primary" type="submit">💾 保存修改</button>
        </div>
      </div>
    </form>
  </div>
</div>

<!-- Add Custom Card Modal -->
<div class="modal-backdrop" id="add-modal">
  <div class="modal" role="dialog" aria-modal="true" aria-labelledby="add-modal-title">
    <div class="modal-head">
      <h3 id="add-modal-title">＋ 新增自定义考点卡片</h3>
      <button class="modal-close" type="button" data-close-modal="add-modal">×</button>
    </div>
    <form id="add-card-form">
      <div class="form-grid-2">
        <div class="form-row">
          <label for="new-ch">所属章节</label>
          <select id="new-ch">{ch_options}</select>
        </div>
        <div class="form-row">
          <label for="new-type">题型分类</label>
          <select id="new-type">
            <option value="choice">选择</option>
            <option value="short" selected>简答</option>
            <option value="essay">论述</option>
          </select>
        </div>
      </div>
      <div class="form-grid-2">
        <div class="form-row">
          <label for="new-title">考点标题 *</label>
          <input id="new-title" type="text" required placeholder="例如：老师课堂补充的重点问题">
        </div>
        <div class="form-row">
          <label for="new-pages">对应页码（可选）</label>
          <input id="new-pages" type="text" placeholder="例如：P88 或 课堂补充">
        </div>
      </div>
      <div class="form-row">
        <label for="new-brief">速背要点 *（支持用 {{{{关键词}}}} 自动生成独立挖空）</label>
        <textarea id="new-brief" required placeholder="输入该考点的核心要点，可用 {{{{挖空词}}}} 快捷标记..."></textarea>
      </div>
      <div class="form-row">
        <label for="new-detail">完整原文与详细展开（可选）</label>
        <textarea id="new-detail" placeholder="输入完整教材段落、课堂笔记或答题要点..."></textarea>
      </div>
      <div class="form-row">
        <label for="new-summary">助记口诀或总结（可选）</label>
        <input id="new-summary" type="text" placeholder="例如：口诀或防混提示">
      </div>
      <div class="modal-foot">
        <button class="btn-secondary" type="button" data-close-modal="add-modal">取消</button>
        <button class="btn-primary" type="submit">添加到复习页</button>
      </div>
    </form>
  </div>
</div>

<!-- Backup & Management Modal -->
<div class="modal-backdrop" id="backup-modal">
  <div class="modal" role="dialog" aria-modal="true" aria-labelledby="backup-modal-title">
    <div class="modal-head">
      <h3 id="backup-modal-title">📦 备份、无损合并与数据管理</h3>
      <button class="modal-close" type="button" data-close-modal="backup-modal">×</button>
    </div>
    <div class="backup-box">
      <h4>1. 下载含我修改的独立单文件 HTML（推荐）</h4>
      <p>将全部划重点、字体颜色标注、挖空、批注、自定义卡片、刷题记录与设置直接内嵌为单个离线 HTML。</p>
      <div class="backup-actions">
        <button class="btn-primary" id="export-html-btn" type="button">📥 下载定制版 HTML</button>
      </div>
    </div>
    <div class="backup-box">
      <h4>2. JSON 备份与跨版本无损导入</h4>
      <p>支持导入旧版 v1.x 或新版导出的 <strong>.json / .html</strong> 文件，按字段自动合并，不覆盖已有笔记。</p>
      <div class="backup-actions">
        <button class="btn-secondary" id="export-json-btn" type="button">导出 JSON 备份</button>
        <label class="btn-secondary" style="display:inline-flex;align-items:center;cursor:pointer;">
          📂 导入 .html / .json
          <input id="import-json-input" type="file" accept=".json,.html,application/json,text/html" style="display:none;">
        </label>
      </div>
    </div>
    <div class="backup-box">
      <h4>3. 卡片管理与重置</h4>
      <p id="hidden-cards-info">当前没有隐藏的内置卡片。</p>
      <div class="backup-actions">
        <button class="btn-secondary" id="restore-hidden-btn" type="button">恢复所有已隐藏卡片</button>
        <button class="btn-danger" id="confirm-reset-all-btn" type="button">清空全部自定义修改</button>
      </div>
      <div id="reset-confirm-bar" style="display:none;margin-top:8px;padding-top:8px;border-top:1px dashed var(--border-strong);font-size:12.5px;">
        <span style="color:var(--err);font-weight:700;">确定要清空全部标注、编辑、批注、小测记录和自定义卡片吗？</span>
        <div style="margin-top:6px;display:flex;gap:8px;">
          <button class="btn-danger" id="do-reset-all-btn" type="button">确认重置</button>
          <button class="btn-secondary" id="cancel-reset-all-btn" type="button">取消</button>
        </div>
      </div>
    </div>
    <div class="modal-foot">
      <button class="btn-secondary" type="button" data-close-modal="backup-modal">关闭</button>
    </div>
  </div>
</div>

<!-- Back-to-Top with SVG Progress Ring -->
<button class="back-to-top" id="back-to-top" type="button" aria-label="回到顶部" title="回到顶部">
  <svg class="btt-ring" viewBox="0 0 46 46" aria-hidden="true">
    <circle class="btt-ring-bg" cx="23" cy="23" r="20"></circle>
    <circle class="btt-ring-fg" id="btt-ring-fg" cx="23" cy="23" r="20" stroke-dasharray="125.66" stroke-dashoffset="125.66"></circle>
  </svg>
  <span class="btt-arrow">↑</span>
</button>

<!-- Toast -->
<div class="toast" id="toast" role="status" aria-live="polite">
  <span id="toast-msg"></span>
  <button class="toast-undo" id="toast-undo" type="button" style="display:none;">撤销</button>
</div>

<script id="embedded-user-state" type="application/json">null</script>
<script>
{quizzes_js}
{JS_CONTENT}
</script>
</body>
</html>
"""


def main() -> int:
    os.makedirs(DIST_DIR, exist_ok=True)
    html_out = build_html()
    index_path = os.path.join(ROOT_DIR, "index.html")
    dist_path = os.path.join(DIST_DIR, "习概期末复习指南.html")
    for p in (index_path, dist_path):
        with open(p, "w", encoding="utf-8", newline="\n") as f:
            f.write(html_out)
    print(f"Built {index_path} ({len(html_out.encode('utf-8'))} bytes)")
    print(f"Built {dist_path} ({len(html_out.encode('utf-8'))} bytes)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
