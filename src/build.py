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
</head>
<body>
  <div class="ambient-bg" aria-hidden="true"><div class="ambient-orb ambient-orb-1"></div><div class="ambient-orb ambient-orb-2"></div><div class="ambient-orb ambient-orb-3"></div></div>
  <!-- Compact Single-Row Sticky Header -->
  <header class="topbar" id="appTopbar">
    <div class="topbar-inner">
      <div class="topbar-row-top">
        <div class="brand">
          <div class="brand-badge">ICN</div>
          <div class="brand-title">工业控制网络期末复习</div>
        </div>

        <nav class="nav-pills" aria-label="主导航">
          <button type="button" class="nav-tab active" data-tab="study">📚 考点与图解</button>
          <button type="button" class="nav-tab" data-tab="practice">⚡ 刷题与闪卡</button>
          <button type="button" class="nav-tab" data-tab="papers">📝 百分模拟卷</button>
        </nav>

        <div class="topbar-row-right">
          <div class="live-clock" id="liveClock" aria-label="当前日期与时间">
            <span class="clk-time"><span id="clkH">--</span><span class="clk-colon">:</span><span id="clkM">--</span><span class="clk-sec" id="clkS">--</span></span>
            <span class="clk-date" id="clkDate">--月--日 · 周-</span>
          </div>
          <button type="button" class="topbar-toggle-btn" id="topbarToggleBtn" title="收起/展开工具栏" aria-label="收起或展开工具栏">
            <svg width="15" height="15" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.4" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M18 15l-6-6-6 6"/></svg>
          </button>
        </div>
      </div>

      <div class="toolbar-right">
        <button type="button" class="btn btn-icon" id="dayNightBtn" title="一键切换白天 / 黑夜模式">🌙</button>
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

        <div style="display:inline-flex;align-items:center;gap:2px;">
          <button type="button" class="btn btn-icon" id="fontDecBtn" title="缩小字号">A-</button>
          <button type="button" class="btn btn-icon" id="fontResetBtn" title="重置字号"><span id="fontScaleLabel">100%</span></button>
          <button type="button" class="btn btn-icon" id="fontIncBtn" title="放大字号">A+</button>
        </div>

        <button type="button" class="btn" id="globalDetailBtn">⚡ 速背</button>
        <button type="button" class="btn" id="globalClozeBtn">🔍 挖空</button>
        <button type="button" class="btn" id="globalBlindBtn">🙈 盲背</button>
        <span class="progress-pill" id="masteryPill">✅ 0/27</span>
        <button type="button" class="btn" id="openSettingsBtn" title="复习偏好与挖空标注设置">⚙️ 设置</button>
        <button type="button" class="btn btn-primary" id="openSyncBtn">📦 导入/导出</button>
      </div>
    </div>
  </header>

  <main class="container">
    <!-- TAB 1: Unified Study Cards (Points + Inline SVGs + Inline Interactive Labs) -->
    <section class="view-pane active" id="pane-study">
      <div class="study-layout" id="studyLayout">
        <aside class="struct-sidebar" id="structSidebar" aria-label="全书整体结构图">
          <div class="struct-head">
            <span>🌲 全书整体结构图</span>
            <button type="button" class="btn btn-sm btn-ghost" id="hideSidebarBtn" title="收起左侧结构图">✕</button>
          </div>
          <div id="structTree"></div>
        </aside>
        <div class="study-main">
      <div class="control-deck">
        <div class="chapter-row" id="chapterRow"></div>
        <div class="filter-row" id="qtypeFilterRow"></div>
        <div class="filter-row">
          <input type="search" id="cardSearchInput" class="search-input" placeholder="🔍 全书模糊搜索（支持错字/缩写/多词，如 can 仲裁、485、曼特）...">
          <button type="button" class="btn btn-sm" id="toggleDockBtn">🧭 速查总舱（防混/口诀/公式）</button>
          <button type="button" class="btn btn-sm" id="toggleSidebarBtn">🌲 结构图</button>
          <button type="button" class="btn btn-sm" id="toggleMmBtn">🗺️ 思维导图</button>
          <button type="button" class="btn btn-sm" id="toggleAllCardsBtn">收起全部考点</button>
          <button type="button" class="btn btn-primary btn-sm" id="openAddCardBtn">＋ 新增卡片</button>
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
          <button type="button" class="dock-tab" data-dock="formulas">📐 核心公式与数字</button>
          <button type="button" class="dock-tab" data-dock="exam">📋 100分考情与勘误</button>
        </div>
        <div class="dock-subpanel active" data-dock-panel="confusion">
          <div class="table-wrap">
            <table class="clean-table">
              <thead><tr><th style="width:22%;">易混组</th><th style="width:39%;">概念 A</th><th style="width:39%;">概念 B</th></tr></thead>
              <tbody>{confusion_rows}</tbody>
            </table>
          </div>
        </div>
        <div class="dock-subpanel" data-dock-panel="mnemonics"><div class="mini-grid">{mnem_cards}</div></div>
        <div class="dock-subpanel" data-dock-panel="formulas"><div class="mini-grid">{formula_cards}</div></div>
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

      <!-- Unified Expandable Knowledge Cards -->
      <div class="cards-list" id="cardsList"></div>
        </div>
      </div>
    </section>

    <!-- TAB 2: Quiz + Wrong-Question Notebook + 3D Flashcards -->
    <section class="view-pane" id="pane-practice">
      <div class="sub-switch">
        <button type="button" class="btn btn-sm active" id="subQuizBtn">⚡ 章节小测与错题本</button>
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

      <div id="practiceFcWrap" style="display:none;">
        <div class="fc-stage">
          <div class="filter-row" id="fcFilterBar" style="justify-content:center;margin-bottom:10px;"></div>
          <div style="text-align:center;font-size:13px;font-weight:700;color:var(--text-3);" id="fcCounter">1 / 22</div>
          <div class="fc-card-wrap" id="fcWrap" title="点击或按空格键翻转">
            <div class="fc-inner">
              <div class="fc-face fc-front">
                <div style="font-size:12px;color:var(--text-3);margin-bottom:10px;">点击卡片或按 Space 键查看答案</div>
                <div class="fc-q" id="fcFrontQ"></div>
              </div>
              <div class="fc-face fc-back">
                <div style="font-size:12px;font-weight:800;color:var(--accent-text);margin-bottom:8px;">参考答案</div>
                <div class="fc-a" id="fcBackA"></div>
              </div>
            </div>
          </div>
          <div style="display:flex;justify-content:center;gap:10px;">
            <button type="button" class="btn" id="fcPrevBtn">← 上一张</button>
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

  <!-- Floating Selection Highlighter Toolbar -->
  <div class="hl-toolbar" id="hlToolbar" role="toolbar" aria-label="划重点工具条">
    <button type="button" class="hl-dot" style="background:#fef08a;color:#1c1917;" data-hl="u-hl-y" title="黄色高亮">黄</button>
    <button type="button" class="hl-dot" style="background:#bbf7d0;color:#14532d;" data-hl="u-hl-g" title="绿色高亮">绿</button>
    <button type="button" class="hl-dot" style="background:#fbcfe8;color:#831843;" data-hl="u-hl-p" title="粉色高亮">粉</button>
    <button type="button" class="hl-dot" style="background:var(--surface-2);color:var(--text);text-decoration:underline;" data-hl="u-hl-u" title="波浪下划线">U</button>
    <button type="button" class="hl-dot hl-cloze" data-hl="u-cloze" title="标记为挖空（开启挖空模式后隐藏）">🕳️ 挖空</button>
    <button type="button" class="hl-dot" style="background:var(--surface-2);color:var(--err);" data-hl="clear" title="清除高亮与挖空">✕</button>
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
    <div class="modal-box" style="max-width:480px;">
      <h3>⚙️ 复习偏好设置</h3>
      <div style="display:flex;flex-direction:column;gap:10px;margin-top:10px;">
        <div class="setting-row">
          <div class="setting-info">
            <div class="setting-title">启用自带的挖空标注</div>
            <div class="setting-desc">开启时，原版高频关键词会高亮显示并在「挖空」模式下隐藏；关闭后不再显示或遮挡自带挖空，仅保留你自己标记的挖空。</div>
          </div>
          <label class="toggle-switch" aria-label="启用自带的挖空标注">
            <input type="checkbox" id="settingBuiltinCloze" checked>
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
