---
name: interactive-study-web-guide
description: Build or update single-file offline interactive HTML exam review web apps from textbooks, PPTs, syllabi, or notes. Use whenever the user asks to create, revise, or merge study materials into an interactive review webpage, exam prep guide, flashcards/quiz HTML app, or mentions 复习网页, 互动复习, 考前总复习, 刷题闪卡, or updating an existing review HTML file.
---

# 互动考前复习网页制作指南与 Skill 规范

> 适用于将课程教材、PPT、考纲、纯考点文档与手写笔记，整理为**零外部依赖、单文件离线可用、桌面与手机双端自适应**的交互式期末复习网页（HTML）。

---

## 一、适用场景

- 用户上传课程教材、PPT、考纲或复习笔记，要求制作单文件离线互动复习网页。
- 用户需要将第二份资料（如手写笔记、同学整理版、补充讲义）增量合并到现有复习网页中，避免重复并突出差异。
- 用户需要对已有复习网页进行视觉升级、3D/2D 互动图解改造、模糊搜索、自定义挖空、题库扩展、移动端深度适配或打包 Git 工程上传 GitHub。

---

## 二、工程架构与构建工作流

1. **模块化源码 + 单文件离线成品**
   - 复杂复习网页应拆分为模块化构建目录，避免直接手工编辑数千行巨型 HTML：
     - `src/build.py`：纯 Python 3 标准库一键打包脚本
     - `src/styles.py`：主题配色、流动背景、响应式布局与交互样式
     - `src/app_js.py`：核心状态管理、模糊搜索、挖空标注、3D/2D 互动实验、全屏灯箱、刷题与闪卡
     - `src/data_cards.py`：各章考点卡片、易混对比表、速记口诀、公式与题型结构
     - `src/extracted_data.js`：题库、3D 闪卡与百分模拟卷数据
     - `src/extracted_svgs.json`：课程矢量原理图 SVG 集合
   - 成品必须满足：**单文件完全离线可用、零外部 CDN、零 `alert`/`confirm`/`prompt`、所有 `localStorage` 读写包裹在 `try/catch` 中**。
   - 每次修改前先将上一版成品备份为 `.prev`，改完后通过 Node `vm.Script` 校验 JS 语法及关键 DOM/CSS 断言。

2. **GitHub 仓库导出与 Pages 部署规范**
   - 导出 Git 压缩包时，将 `src/build.py` 的路径改为基于 `os.path.dirname(os.path.abspath(__file__))` 的相对路径，运行 `python3 src/build.py` 时同步输出：
     - `dist/<课程名期末复习指南>.html`（离线收藏与分享用）
     - `index.html`（仓库根目录入口，开启 GitHub Pages 后即可直接在线访问）
   - 仓库内附带 `.gitignore`、`README.md`（含本地构建与推送命令）和 `CHANGELOG.md`（记录完整迭代里程碑），并初始化干净的 `main` 分支。

---

## 三、内容梳理与多源资料合并规范

1. **严格忠于原资料**：所有定义、关键词、数字参数、公式与例题必须逐字源于上传的 PPT/教材/考纲，严禁编造考点或题目。
2. **题型与来源结构化**：按课程真实考纲题型（如选择、概念、简答、论述、计算、设计、分析）分类，支持多选题型筛选、来源筛选、收藏/批注筛选。
3. **多条要点逐行排版**：凡含带圈数字 `①②③` 或分号并列要点的内容，必须严格「一条一行」（左对齐序号徽章 + 缩进正文），绝不挤成一大段（括号内页码注释中的带圈号除外）。
4. **增量合并手写/补充笔记**：
   - 不重复堆砌已有原题；原卡新增的高亮关键词直接并入原卡片。
   - 真正新增、有差异或勘误的内容归入独立来源标签（如 `✍️ 补充/差异版`），用柔和顶部分割线 + 细左色条区分，避免沉重虚线框破坏极简风格。

---

## 四、视觉设计、顶栏结构与流动渐变背景

### 1. 桌面三列对称 + 手机双层不重叠顶栏
- **桌面端（`> 900px`）**：`.topbar-row-top` 使用 `grid-template-columns: 1fr auto 1fr` 与 `grid-template-areas: "brand nav right"`：
  - 左侧：品牌徽章与标题；
  - 中间：三个主导航标签（`📚 考点与图解` / `⚡ 刷题与闪卡` / `📝 百分模拟卷`），无论展开还是精简模式都严格居中；
  - 右侧：无圆底框的极简排版日期实时时钟（`HH:MM ss` + `M月D日 · 周X`，使用 `tabular-nums` 等宽数字防抖动）+ 纯图标折叠箭头按钮（不写“工具”二字，保持左右对称）。
- **手机/平板端（`<= 900px`）**：切换为双层网格 `grid-template-areas: "brand right" "nav nav"`：
  - 第一行：左品牌 + 右日期时间与折叠箭头，互不挤压；
  - 第二行：主导航独占整行，采用 `grid-template-columns: repeat(3, minmax(0, 1fr))` 三等分原生分段条；
  - 展开工具栏（`.toolbar-right`）：改为单行横向顺滑拖动（`flex-wrap: nowrap; overflow-x: auto;`），避免在手机上折成三四行挡住半屏。

### 2. 8 套 GitHub 柔和极简配色 + 一键日夜切换
- **4 套浅色柔和**：绯红纸墨（默认）、Flexoki 暖宣纸、Vitesse 极简青雾、极光晴岚。
- **4 套深色柔和**：Tokyo Night 东京夜色（默认暗色）、Kanagawa 浮世夜浪、Rosé Pine 月夜玫瑰、Flexoki 墨夜暖纸。
- 顶栏提供一键日夜切换按钮（`🌙` / `☀️`），分别记忆 `lastLightTheme` 与 `lastDarkTheme`，切换自然无割裂。

### 3. 双层柔和流动渐变背景（跨浏览器稳定方案）
- 采用「**底层大画幅流动线性渐变（`background-size: 320% 320%`，10s 慢速平移）+ 3 个真实 `<div>` 柔光球（`filter: blur(46px)`，`8s / 10s / 12s`，`±26vw` 大幅度柔和漂移）**」双层结构，既柔和简约又能清晰感受到流动。
- **层级规范（防遮挡）**：
  - `html { background: var(--bg); }`
  - `body { background: transparent; position: relative; overflow-x: clip; }`
  - `.ambient-bg { position: fixed; inset: 0; z-index: 0; pointer-events: none; overflow: hidden; }`
  - `main.container { position: relative; z-index: 1; }`
- **开关控制**：在 `⚙️ 设置` 中提供独立的 `启用柔和动态渐变背景` 开关（切换 `html.ambient-off`），**不要**用 `@media (prefers-reduced-motion: reduce)` 强制静默动画，否则 Windows / Edge 开启省电模式或关闭系统动画效果时背景会直接冻住。

### 4. 低疲劳信息层级与导航辅助
- 顶部 `考前速查总舱`（易混对比表、速记口诀、公式/时间线）与 4 级思维导图默认折叠，首屏直达考点卡片。
- 左侧固定 `全书整体结构图` 侧边栏，支持桌面折叠/展开、实时章节掌握数统计（`done/total`）与滚动高亮（scroll-spy）。
- 右下角返回顶部按钮集成 SVG 实时阅读进度环，点击采用 ~175ms 指数缓出快速回顶。

---

## 五、核心交互：模糊搜索、分离式挖空、互动图解与刷题

### 1. 全书智能模糊搜索（`scoreCardMatch`）
- 取代死板的 `.includes()`，实现：
  - 跨章节自动搜索（无需先切回“全部”）；
  - 多关键词拆分匹配（空格分隔）；
  - 中文非连续子序列匹配（如输入「总控」可命中「现场总线控制系统」）；
  - 英文/缩写 Levenshtein 拼写容错与课程同义词权重映射；
  - 按相关度排序展示，顶部显示搜索状态条与一键「清空搜索」。

### 2. 背诵模式、分离式自定义挖空与划词标注
- **背诵模式**：关键词挖空遮罩（点击/悬停显露）+ 精简文案的 `🙈 盲背`（全行隐藏、逐条点击自测）。
- **自定义挖空与自带挖空解耦**：
  - 用户自定义挖空使用独立类名 `.u-cloze`，与内置 `.kw` / `.diff-kw` 分离；
  - `⚙️ 设置` 中可单独开关「启用自带的挖空标注」（`html.builtin-cloze-off`），互不干扰。
- **划词浮层工具条（绝不拖拽即自动染色）**：
  - 选中文本后在选区上方弹出浮层，支持黄/绿/粉高亮、波浪下划线、`🕳️ 挖空` 与 `✕ 清除`；
  - 覆盖范围不仅包括考点卡片正文，也扩展到互动实验的右侧文字解析区（如 OSI 详情面板）；
  - 编辑模式下提供专用挖空工具栏（`设为挖空` / `移除挖空` / `清空本卡挖空`），在 `mousedown` 阶段锁存选区、禁止嵌套与跨段破坏 DOM，新增自定义卡片支持 `{{关键词}}` 快捷语法，并保留原始快照供 `↺ 恢复原版` 与 `Ctrl+Z` 多步撤销。

### 3. 3D / 2D 互动图解与全站点击图片全屏看大图
- **零 CDN 原生 Canvas 3D 拓扑模型**（适用于轿车总线、工业网络分层等空间结构）：
  - 保证左右拖拽方向符合直觉（`yaw -= dx * 0.012`）；
  - 跨子标签切换时持久化相机视角与状态（`yaw`、`pitch`、`zoom`、`view`、`autoSpin`、`quizMode`），避免切页后重置回自动旋转；
  - 支持鼠标滚轮、双指捏合与按钮缩放（`65%–220%`）以及 `🧠 遮罩自测`；
  - 用纯图形符号编码信号属性（如红正弦波=模拟量、蓝方波=数字开关量、绿空心环=状态反馈、紫双环=低速娱乐流），不堆砌文字标签保持画面整洁。
- **宽图手机端横滑 + 全站点击图片全屏高清灯箱**：
  - 自动检测宽图 SVG（`viewBox` 宽度 ≥ 620 或宽高比 ≥ 2.25），手机端保持 `min-width: 580px` 清晰可读宽度并允许单指顺滑左右滑动，不再强行压扁成 4px 锯齿字；
  - **直接点击任意 SVG 或图片**（配合 `pointerdown → click` 位移 `≤ 12px` 防误触判定，横滑看图不会误开弹窗）即可打开真全屏（手机 `100vw × 100dvh`）矢量高清灯箱；
  - 灯箱内置 `－ / 100% / ＋`（`60%–350%` 矢量无损缩放）、**双指捏合缩放**、**双击 `1x ↔ 2x` 快速放大**，以及针对宽图的**一键 `↻ 横屏` 90° 旋转查看**。

### 4. 30 题可重刷题库、3D 闪卡、模拟卷与无损同步
- **刷题模块**：默认内置约 **30 道**高频教材原考点选择题，每题显式标注 `ch` 章节字段（避免纯正则误判）；支持全部 / 分章 / 随机 10 题 / 错题本模式，顶部配备 **「🔄 清空重刷」**，每道已作答题卡片右上角配备 **「↺ 重做此题」**。
- **3D 记忆闪卡与百分模拟卷**：支持键盘翻卡与切题；模拟卷贴合真实分值与评分标准，计算题可附交互步骤白板。
- **无损备份与迁移**：支持导出 `.json` 备份、导出自带完整状态的单文件 `.html`（内嵌 `<script id="embedded-user-state" type="application/json">`），以及从 `.json` 或旧版 `.html` 无损合并导入。

---

## 六、关键避坑清单（实战总结）

| 常见坑点 | 现象 / 根因 | 标准修复方案 |
| :--- | :--- | :--- |
| **手机端收起顶栏后屏幕中间残留横条** | `body { overflow-x: hidden }` + `.topbar { position: sticky; backdrop-filter: blur(...) }` 在动态 `display: none` 改变高度时，移动端 GPU 合成层残影不回收；且桌面端 `.is-compact ~ .container .struct-sidebar` 意外覆盖手机端目录高度 | `body` 改用 `overflow-x: clip`；手机端（`<= 900px`）顶栏用实底 `var(--surface-solid)` 并关闭 `backdrop-filter`；收起时重置 `.toolbar-right.scrollLeft = 0` 并 `void tb.offsetHeight` 强制重绘；侧边栏 `.is-compact` 规则限定在 `@media (min-width: 961px)` |
| **Edge / 浏览器看不到动态渐变背景** | `body` 残留不透明 `background: var(--bg)` 盖住了 `z-index: -1` 的 `.ambient-bg`；或 Windows 关掉系统动画触发 `prefers-reduced-motion` | `body` 设为透明、`.ambient-bg` 置 `z-index: 0`、`main.container` 置 `z-index: 1`；移除 `prefers-reduced-motion` 强制静默，统一由设置页开关控制 |
| **手机端宽图小到看不清** | 多子图并排 SVG（如 `820×175`）套用 `max-width: 100%` 被压成 320px 宽 | 自动识别宽图，手机端保留 `min-width: 580px` 单指横滑 + 全站点击图片打开全屏矢量缩放与 `↻ 横屏` 灯箱 |
| **手机端交互细节割裂** | 搜索框字号 `< 16px` 触发手机自动放大；筛选标签折成多行占满首屏；选项按钮太矮难按 | 手机端 `.search-input` 固定 `16px`；`.filter-row` 单行横滑；`.quiz-opt` 保持 `min-height: 44px`；`.mini-grid`/`.osi-stack`/`.crc-grid` 自动切单列；弹窗加 `max-height: 86vh; overflow-y: auto` |
| **误触划词染色 / 编辑无法撤销** | 拖拽选中即染色易误染；直接覆盖卡片文本导致无法还原 | 坚持选区浮层触发；初始化前先保存每张卡片的纯净快照，确保 `↺ 恢复原版` 与 `Ctrl+Z` 永远可靠 |
