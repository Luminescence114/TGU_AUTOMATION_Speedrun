---
name: interactive-study-web-guide
description: Build or update single-file offline interactive HTML exam review web apps from textbooks, PPTs, syllabi, or notes (including flashcards, 3-tab quiz & batch exam paper, memory hub, mindmaps, multi-branch GitHub Pages publishing, and incremental source merging). Use whenever the user asks to create, revise, or merge study materials into an interactive review webpage, exam prep guide, flashcards/quiz HTML app, or mentions 复习网页, 互动复习, 考前总复习, 刷题闪卡, 组卷模考, or updating an existing review HTML file.
---

# 互动考前复习网页制作指南与 Skill 规范（v2.3）

> 适用于将课程教材、PPT、考纲、题库文档（`.doc`/`.docx`）与手写笔记，整理为**单文件离线可用、桌面与手机双端自适应、支持多分支 GitHub Pages 聚合发布**的交互式期末复习网页（HTML）。
>
> 本规范整合了理工图解型课程（如 `icn` v1.4.0）与记忆背诵型课程（如 `xigai` v2.0.0–v2.10.0）的全部实战成果。新开对话只需加载本 Skill 并提供课程资料，即可**零返工直接交付成熟形态**。

---

## 一、快速开局默认基线（减少前期提示词）

### 零提示词默认即交付清单

除非用户明确要求简化或关闭，**新建或重构复习网页时应在 v1 即默认内置以下能力**，不必等用户多轮追问：

| 模块 | 默认交付标准 |
| :--- | :--- |
| **工程与离线** | 模块化 `src/` + 纯 Python 3 标准库一键构建，同步输出 `index.html` 与 `dist/<课程名>.html`；按课程隔离 `localStorage` 键名；零 `alert`/`confirm`/`prompt`；默认零外部依赖离线可用（开源字体支持联网增强 + 静默离线回退）。 |
| **顶栏与搜索** | 桌面三列对称（左品牌、中三主标签、右日期实时时钟、**全屏切换 `#fullscreen-btn`**、日夜、设置与折叠箭头），非考点视图自动收起第二行；第二行清晰分组为 **`速背/原文(#read-mode-btn) + 背诵(#recite-mode-btn)` \| `助记 + 导图` \| `⭐ 收藏夹(N)` \| `新增/撤回/备份`**；宽屏（`>= 1200px`）再集成**字体选择 + 字号缩放 + 可展开搜索小横条**（`112px -> 256px`）并隐藏下方重复搜索栏；全站搜索（主复习页、闪卡总览、题库目录）统一遵循**直接匹配优先并按匹配度降序排**；手机端（`<= 900px`）采用实底双层不重叠顶栏。 |
| **侧边栏目录** | 右边缘拖拽调宽（`190–460px`，双击复位）；宽屏左侧透明渐变羽化融合背景；支持展开每章**具体考点/题目树**（`▸` 逐章展开 + 一键展开/收起题目）；悬停显示完整标题气泡；底部/顶部实时定位胶囊 + 滚动跟随（`1.4s` 手动冷却不抢滚动）；切到刷题/闪卡时自动收回，回到考点自动恢复原状。 |
| **Hero 引导框** | 支持折叠并持久化；**收起态仅保留第一行标题与按钮**（隐藏副标题小字）；展开态内置 **8 张柔和交互/动效微示例卡**（挖空与荧光/波浪线叠加、原地盲背、侧栏树/调宽、3D 拖拽翻卡与快捷键、收藏与错题、迷你时间轴与设置提示、直接匹配优先+跳字模糊搜索演示与一键填入、组卷模考迷你答题卡判分演示）。 |
| **章节与导图** | 强章节边界（加大章间距、顶分割线、渐变强调色左条 `.ch-head` 与大号章标题）；每章思维导图**独立展开/收起**（禁止全局锁死），顶栏按钮仅作批量全开/全收；导图折叠态隐藏 `.mm-expand-all-btn`。 |
| **阅读、编辑与字体** | 速背/原文双向切换（`.force-open` / `.force-close`）；1:1 零位移原地盲背（`.blind-unit`）；多行安全 `TreeWalker` 划词标注（高亮 / 挖空 / 字体 / 8 套日夜自适应语义色 + 自定义取色器）；5 套开源中文字体（默认开启联网加载，离线静默回退）；原始快照保障 `↺ 恢复原版` 与 `Ctrl+Z`。 |
| **考前速查总舱** | 默认折叠；含**定位词/易混对比表**（可编辑 + `{{挖空}}` + 遮罩自测；**操作列与管理控件默认隐藏**，点击 `⚙️ 编辑条目` 才显现）与**交互式时间轴/公式轴**（宽屏横轴滚轮拖拽、手机竖轴左轨、时代筛选、遮罩自测与节点增删改）。 |
| **三标签刷题系统** | ① `✏️ 刷题练习`（分组范围、随机 10/20/30、收藏/错题/模拟卷/分章、**选项打乱**、手动收藏与错题、单题重做）；② `📄 组卷模考`（默认 10 题、答题卡跳转、未答二次确认提交、一次性判卷、计时、错题自动入错题本）；③ `📋 题库与错题本`（全题检索、收藏/错题筛选、手动增删、展开答案、一键去做此题）。 |
| **3D 记忆闪卡** | **统一固定物理高度**（桌面 `clamp(390px, 50vh, 470px)` / 手机 `clamp(340px, 56dvh, 460px)`，长答案于卡内 `.fc-back-scroll` 滚动防跳动）；点击卡片或 `Space` 翻转（不放冗余翻转按钮）；仅在增强动效下开启**横向按住拖拽 3D 翻卡**与**双层并行「抽走顶卡」上下张切换**；掌握总览保留 SVG 环形进度、统计徽章、可点击热力条、`▶ 下张未熟` 与可折叠可搜索双列卡片总览抽屉（**不放冗余线性进度条**）。 |
| **动效与滚轮** | 设置页提供统一的 **`动效与性能模式`**（`enhanced` 增强灵动 / `default` 普通简约）：普通模式保持 100% 原生滚轮与零额外开销；增强模式启用 **真 60/120/144Hz 浮点平滑滚轮**（`TAU = 68ms`）、弹性展开、顶栏滑块与 3D 动效；Scroll-Spy 强制 `100ms` 节流 + `120ms` 尾部校准防滚动掉帧。 |
| **理工图解扩展** | 含空间结构/原理图的课程额外启用零 CDN Canvas 3D 拓扑模型 + 宽图 SVG 手机横滑 + 全站点击图片全屏矢量缩放/横屏灯箱（见第五节 7）。 |

> 极简开局提示词模板已放在文末 [第七节](#七极简开局提示词模板)，可直接复制使用。

---

## 二、工程架构、多分支 Pages 聚合与自动化验证

### 1. 模块化源码 + 单文件离线成品

复杂复习网页拆分为模块化目录，避免直接手工编辑数千行巨型 HTML：

- `src/build.py`：纯 Python 3 标准库一键打包脚本，路径基于 `os.path.dirname(os.path.abspath(__file__))`
- `src/styles.py`：主题配色、流动背景、响应式布局、3D 与动效样式
- `src/app_js.py`：状态管理、模糊搜索、多行安全标注、总舱、三标签刷题、3D 闪卡、WAAPI FLIP 动效引擎与（可选）Canvas 3D / 全屏灯箱
- `src/content_hub.html`（或 `src/data_cards.py`）：考前速查总舱、易混定位表、速记口诀、时间轴/公式数据
- `src/content_chapters.html`：各章考点卡片与思维导图结构
- `src/extracted_quizzes.js`：题库、3D 闪卡与模拟卷数据
- `src/sidebar_nav.json`：侧栏目录索引与章内卡片/题目清单
- `src/extracted_svgs.json`：（可选）课程矢量原理图 SVG 集合

运行 `python3 src/build.py` 时同步输出完全一致的两份成品：
- `index.html`（仓库根目录入口，GitHub Pages 直接访问）
- `dist/<课程名期末复习指南>.html`（离线收藏与本地分享）

**强制底线**：
- 零 `alert` / `confirm` / `prompt`（所有确认均使用界面内二次点击或自定义浮层）。
- 所有 `localStorage` 读写包裹在 `try/catch` 中，且**每门课程使用独立键名**（如 `<slug>_review_state`、`xigai_review_v2_state`、`icn_review_state`），防止同一 GitHub Pages 域名下多门课程互相覆盖状态。

### 2. 多分支 GitHub Pages 聚合规范

推荐采用「**一分支一课程**」仓库布局：
- `main` 分支：总说明 `README.md`、`courses.json`、聚合构建脚本 `scripts/build_portal.py`、`.github/workflows/deploy-pages.yml` 与本 `skills/` 目录。
- `<course-branch>` 分支：独立维护该课程源码、成品 `index.html` 与完整 `git log`。
- **版本标签加课程前缀**（如 `icn-v1.4.0`、`xigai-v2.8.0`），避免多课程标签冲突。
- 课程更新后推送课程分支并同步更新 `main` 的 `courses.json` 版本号（或手动触发 **Actions → Deploy Pages**），确保聚合首页与子路径 `/<slug>/` 一致。

### 3. 发布前自动化验证流水线

每次修改或发布前执行：
1. **备份上一版**：修改前备份成品为 `.prev`，便于快速回滚与 diff。
2. **语法与结构校验**：使用 Node `vm.Script` 校验生成 HTML 内全部 `<script>` 语法；校验 CSS 花括号 `{` / `}` 配平；断言零 `alert(` / `confirm(` / `prompt(`。
3. **纯函数单元测试（Node）**：抽取并验证核心逻辑函数，至少覆盖：
   - `scoreTextMatch`（直接完整词匹配严格高于模糊子序列与拼写容错、多词全直接高于混模糊、降序分值层级）
   - `gradeQuizPaper`（模考判卷、正确率、自动入错题本）
   - `computeDragFlipOutcome`（3D 拖拽翻卡阈值与角度）
   - `buildFcDeckTransition`（双层并行抽卡切换：`dir=1` 顶卡左抽底层抬升、`dir=-1` 前卡放回原卡沉底、默认模式关闭幽灵层）
   - `computeFlashcardStats`（环形进度与热力计数）
   - `classifyTimelineEra`（时间轴分期归类）
   - `favQs` / `wrongQs` 去重与增删
4. **线上实测核对**：Pages 部署成功后核对 `/`、`/icn/` 及当前课程 `/<slug>/` 返回 HTTP `200`，并对本地与线上 HTML 做 **LF 换行归一化后比对 SHA-256**（避免 Windows CRLF 误报差异）。若本地无浏览器自动化驱动（如离线环境下 Selenium 不可达），如实说明已完成的验证层级与未覆盖项，绝不虚报结果。

---

## 三、内容梳理、多源题库清洗与合并规范

1. **严格忠于原资料**：所有定义、关键词、数字参数、公式与例题必须逐字源于上传的教材/PPT/考纲/题库，严禁编造考点或题目。
2. **题型与来源结构化**：按课程真实考纲题型（选择、判断、概念、简答、论述、计算、设计、分析）分类，每道题显式标注 `ch` 章节字段（避免靠正则猜章号）。
3. **多条要点逐行排版**：凡含带圈数字 `①②③` 或分号并列要点的内容，必须严格「一条一行」（左对齐序号徽章 + 缩进正文），括号内页码注释中的带圈号除外。
4. **增量合并手写/补充笔记**：
   - 不重复堆砌已有原题；原卡新增的高亮关键词直接并入原卡片。
   - 真正新增、有差异或勘误的内容归入独立来源标签（如 `✍️ 补充/差异版`），用柔和顶部分割线 + 细左色条区分。
5. **`.doc` / `.docx` 题库清洗与合并流水线**：
   - **Windows `.doc` 提取**：若 `npx` 等脚本受策略限制，直接使用 PowerShell 调用 `Word.Application` COM 读取 `$doc.Content.Text` 提取纯文本。
   - **字符标准化**：统一归一化康熙部首（Kangxi radicals）与全角/半角标点，防止检索与去重失效。
   - **垃圾与错位过滤**：剥离水印、非本课程推广彩蛋与页脚噪声；主动检测并跳过**重名重复文件**、**无答案错位章节范围**。
   - **去重与零泄题断言**：按归一化题干去重（保留答案/解析更全的版本），并脚本断言选项文本中**不存在答案泄露**（如选项末尾残留 `（A）` 或 `答案：B`）。

---

## 四、视觉设计、顶栏、侧栏、Hero 与性能规范

### 1. 桌面三列对称 + 宽屏集成搜索 + 手机双层不重叠顶栏

- **桌面端（`> 900px`）**：`.topbar-row-top` 使用 `grid-template-columns: 1fr auto 1fr` 与 `grid-template-areas: "brand nav right"`：
  - 左：品牌徽章与标题；
  - 中：三个主导航标签（如 `考点复习 / 章节刷题 / 3D 闪卡`，或 `考点与图解 / 刷题与闪卡 / 百分模拟卷`），严格居中；
  - 右：无圆底框实时时钟（`HH:MM ss` + `M月D日 · 周X`，`tabular-nums` 防抖动）、日夜切换、设置与纯图标折叠箭头。
- **第二行工具栏策略**：
  - 切换到刷题 / 闪卡等**非考点视图时自动收起**第二行（`.topbar.view-non-study`），减少视觉干扰。
  - **宽横屏（`>= 1200px`）**：第二行直接集成**字体下拉选择器 + `A- / 100% / A+` 字号控制 + 可展开搜索胶囊 `#tb-search-box`**（默认 `112px` 小横条，点击或按 `/` 平滑展开至 `256px`），同时隐藏主区重复的 `.control-deck .search-row`。
- **手机/平板端（`<= 900px`）**：
  - 切换为双层网格 `grid-template-areas: "brand right" "nav nav"`，第二行三等分分段条；
  - 顶栏使用**实底背景 `var(--surface-solid)` 并关闭 `backdrop-filter`**，防止移动端 GPU 合成层残影；
  - 展开工具栏 `.toolbar-right` 单行横向滑动（`flex-wrap: nowrap; overflow-x: auto;`），绝不折成多行挡屏。

### 2. 8 套 GitHub 柔和配色 + 双层流动渐变背景

- **4 套浅色柔和**：绯红纸墨（默认）、Flexoki 暖宣纸、Vitesse 极简青雾、极光晴岚。
- **4 套深色柔和**：Tokyo Night 东京夜色（默认暗色）、Kanagawa 浮世夜浪、Rosé Pine 月夜玫瑰、Flexoki 墨夜暖纸。
- 分别记忆 `lastLightTheme` 与 `lastDarkTheme`，一键日夜切换自然无割裂。
- **双层流动背景**：大画幅线性渐变（`background-size: 320% 320%`）+ 3 个柔光球（`filter: blur(36px)`，大尺度慢速漂移）：
  - `html { background: var(--bg); }`
  - `body { background: transparent; position: relative; overflow-x: clip; }`
  - `.ambient-bg { position: fixed; inset: 0; z-index: 0; pointer-events: none; overflow: hidden; contain: strict; }`
  - 仅由设置页开关（`html.ambient-off`）控制，**不要**用 `@media (prefers-reduced-motion: reduce)` 强制冻住动画。

### 3. 可调宽、边缘羽化、可展开题目的智能侧边栏

- **拖拽调宽**：右边缘支持鼠标/指针拖拽（`190–460px`，双击复位默认宽度）；拖拽时给 `body` 加 `.is-resizing` 禁用过渡动画保证跟手。
- **宽屏透明渐变羽化**：桌面端给侧栏增加左边缘透明过渡（`.sidebar::before` + 水平渐变背景 + 上下滚动 `mask-image` 渐隐），避免宽屏下侧栏左侧出现生硬白边切线。
- **展开具体题目树（非标题换行）**：每章提供 `▸` 展开按钮（`.nav-exp-btn`），顶栏/侧栏提供 `#sidebar-expand-cards-btn`（`展开题目 / 收起题目`），展开后 `.nav-sub-list` 列出该章**具体考点卡/题目条目**；收起态鼠标悬停通过 `#nav-tooltip` 显示完整标题。
- **精细滚动定位与自动跟随**：
  - 实时显示当前位置胶囊 `#sidebar-loc-pill`（章 + 当前具体卡/题）；
  - 详细 scroll-spy 同步高亮章节与具体子条目，侧栏自动滚到可见区；
  - 监听用户手动滚动侧栏，触发 **`1.4s` 冷却期**，避免自动跟随与用户手滚打架。
- **非考点视图自动收起与还原**：切换到刷题 / 闪卡页时通过 `body.sidebar-auto-hidden` 自动收回侧栏并记录切换前状态；返回考点页时精准恢复原展开/收起状态。

### 4. 可收缩 Hero 引导框与强章节边界导图

- **Hero 引导框**（状态持久化为 `heroCollapsed`）：
  - **收起态**：仅保留**第一行主标题 + 展开按钮**，隐藏副标题小字 `.hero-sub`，释放首屏空间。
  - **展开态**：内置 **8 张柔和微示例交互卡**（① 点击挖空与荧光+波浪线正交叠加、② 1:1 原地盲背、③ 侧栏题目树与拖拽调宽示意、④ 3D 拖拽翻卡与快捷键、⑤ 收藏夹与错题本标签、⑥ 3 节点迷你时间轴与动效设置提示、⑦ 直接匹配优先+跳字模糊搜索演示及「填入真搜索」、⑧ 组卷模考迷你答题卡与模拟交卷判分）。
- **章节视觉边界**：增大 `.chapter` 顶部间距、分割线与内边距；`.ch-head` 采用渐变强调色左边框卡片并加大章节标题字号，让长文浏览一眼分章。
- **独立思维导图**：每章 `.mindmap-box` 独立展开/收起（**禁止**用 `body.hide-mindmaps` 全局锁死单章操作）；顶栏导图按钮只执行批量展开/收起全部并同步文案；`.mindmap-box.collapsed .mm-expand-all-btn { display: none; }` 杜绝折叠态出现无响应按钮。

### 5. 百卡级长页面渲染性能规范

针对 100+ 考点卡的长文档，从 CSS 与 JS 双向根除字体切换、缩放与滚动卡顿：
- `.chapter { content-visibility: auto; contain-intrinsic-size: auto 1100px; }`
- `.card { contain: layout style; }`
- `.ambient-bg { contain: strict; }`（并将光球模糊半径控制在 `blur(36px)`）
- 字体切换与字号缩放通过 `requestAnimationFrame` 写入 CSS 变量，避免同步连环回流；
- `localStorage` 写入统一防抖（`250ms`）。

---

## 五、核心交互规范

### 1. 全站统一「直接匹配优先」分层相关性搜索（`scoreTextMatch`）

主复习页搜索框、闪卡总览搜索（`#fc-ov-search`）与题库目录搜索（`#qdir-search`）共用同一套纯函数打分引擎 `scoreTextMatch(query, fields)`：

- **严格分层加权**：
  1. **连续完整短语直接命中（`exact`）**：`title === qRaw`（+120000）> `title.startsWith(qRaw)`（+70000）> `title.includes(qRaw)`（+45000+位置加权）> `meta.includes(qRaw)`（+30000）> `brief.includes(qRaw)`（+20000）> `full.includes(qRaw)`（+12000）；
  2. **全部关键词直接字面命中（`direct`）**：额外奖励 +5000，且单字词标题 > 元数据 > 速背 > 正文（含词频加成）；
  3. **模糊回退（`fuzzy`）**：中文非连续子序列（`isSubsequence`，仅 35–120 分）与英文/缩写 Levenshtein 容错（`<= 1`，50 分）**严格低于任何字面直接命中**，绝不让跳字标题压过正文直接命中。
- **跨章全局降序重排与无损归位**：
  - 主搜索命中后隐藏 `#chapters-root`，显示 `#search-results-list`，按 `(b.score - a.score) || (a.origIdx - b.origIdx)` 移入真实卡片 DOM（在原位置插入 Comment 锚点并存入 `WeakMap`），并在 `.card-tags` 注入章节 + `直接匹配 / 模糊相关` 徽章；
  - 清空搜索、点击侧栏章节或**导出自包含 HTML（`cloneNode`）前**必须调用 `restoreSearchOrder()` 将卡片无损归位；
  - 闪卡总览 `#fc-ov-search` 与题库目录 `#qdir-search` 同步使用 `scoreTextMatch` 并降序重排（闪卡总览可附 `直接 / 相关` 微标）；
  - **搜索关键词无损高亮**：主搜索（`applySearchHighlights`）、闪卡总览与题库目录（`highlightMatchHtml`）均将直接命中词包入 `mark.search-hl`（**带实线描边的天青蓝胶囊**，避开黄/绿/粉用户标注色），无直接命中时将中文跳字包入 `mark.search-hl.is-fuzzy`（**靛紫虚线框**）；必须在 `restoreSearchOrder`、`saveCardEdits`、`cleanRichHtml`、`pushUndoSnapshot`、编辑弹窗及导出 HTML 前调用 `stripSearchHighlights` 剥离临时标签，且用户荧光分组排除 `:not(.search-hl)`；
  - **搜索前位置快照与最近搜索浮层**：进入搜索前快照 `scrollY` + 顶部可见卡片锚点（`capturePreSearchAnchor`），清空/关闭搜索或 `Esc` 后立即还原并经 `rAF` 二次校准 `content-visibility: auto` 高度差（主动点侧栏跳章/跳卡传 `{ restoreScroll: false }`）；**点击搜索结果卡片顶部标题栏（`#search-results-list .card-top`）**可留在该卡片当前视口位置并平滑退出搜索（伴随章节淡入与卡片轻落高亮）；展开搜索条或聚焦输入框时在 `<body>` 级弹出 `#search-recent-pop`（最多 8 条去重 MRU，`mousedown` `preventDefault()` 防失焦，支持回填/单条删/清空并持久化）。
- **宽屏与状态反馈**：跨章节自动搜索、显示命中总数（细分直接匹配与模糊相关条数）与一键「清空搜索」；桌面宽屏与顶栏胶囊 `#tb-search-box` 双向联动；新建闪卡集 `buildFlashcards` 时按 `dataset.origIdx` 排序，避免受当前主搜索顺序影响。

### 2. 双向速背/原文、原地盲背、多行安全标注与开源字体

- **双态阅读模式单按钮（`#read-mode-btn`）与独立状态记忆**：合并「速背 / 原文」为单按钮 **`⚡ 速背 ↔ 📖 原文`**（配两点胶囊指示器与增强模式弹性缩放/文字滑入）；卡片内「展开原文 / 收起原文」仍通过 `.force-open` / `.force-close` 双向覆盖全局模式；全局切换时各自记忆辅助状态——`📖 原文` 记住已打开的 `💡 助记` 与全章/单章 `🧠 思维导图`（`fullPrefs`），切回 `⚡ 速背` 默认收起并恢复记忆的背诵遮罩（`briefReciteMode`）；
- **三态合一背诵按钮（`#recite-mode-btn`）**：合并「挖空」与「盲背」为单按钮循环 **`👀 关 → 🙈 挖空 → 👁 盲背`**（配三点胶囊指示器；增强动效模式下附加 WAAPI 弹性缩放、文字微滑与柔化遮罩过渡）；
- **1:1 零位移原地盲背**：直接给原段落/列表项节点附加 `.blind-unit` 类实现遮罩与点击显露，**不要**用独立 `.blind-box` 替换原 DOM，确保字号、行高、位置与原文像素级对齐。
- **自定义挖空与自带挖空解耦（仅点击显现，禁止悬浮透题）**：用户挖空使用 `.u-cloze`，内置高亮/关键词使用 `.kw` / `.diff-kw`；设置页支持单独开关 `html.builtin-cloze-off`。挖空遮罩模式下 **禁止**用 `:hover` 提前显露答案（仅允许轻微边框/明度提示），必须点击切换 `.revealed`；且仅在开启 `mask-user-hl` 时拦截用户标注点击作为挖空。
- **多行安全划词浮层工具条（绝不拖拽即染色）**：
  - 使用 `TreeWalker` 实现 `formatRangeByTextNodes`，逐个安全拆分文本节点，跨多行/跨 `<p>`/`<li>`/`①②③` 标注绝不破坏排版结构；
  - **荧光高亮与波浪线必须正交不冲突**：荧光底色使用 `mark.u-hl.hl-*`（替换分组 `mark.u-hl:not(.hl-line), mark:not(.hl-line)`），波浪线使用独立通道 `span.u-wave.hl-line`（分组 `span.u-wave, mark.hl-line` 兼容旧版存档）；`splitTextOutOfAncestors` 剥离目标外层祖先时**必须暂存并按原层级重包非匹配的中间内联包裹标签**；波浪线 CSS **禁止**写 `background: transparent !important`；点击已有标注同样走 `formatRangeByTextNodes`（再次点 `〰️ 波浪线` 执行 `clear-wave` 保留荧光底色）；
  - `mousedown` 阶段锁存选区，禁止嵌套标签；初始化前保存每张卡纯净快照，确保 `↺ 恢复原版` 与 `Ctrl+Z` 多步撤销；
  - 新增自定义卡片支持 `{{关键词}}` 快捷挖空语法。
- **5 套开源中文字体（默认联网开启 + 离线静默回退）**：
  - 默认选项 `onlineFonts: true`（设置页可关），断网时自动静默回退系统字体不报错；
  - 已验证的 zeoseven 稳定 CSS 地址：
    - 霞鹜文楷 LXGW WenKai：`https://fontsapi.zeoseven.com/292/main/result.css`
    - 思源宋体 Noto Serif CJK：`https://fontsapi.zeoseven.com/285/main/result.css`
    - 京华老宋体 KingHwaOldSong：`https://fontsapi.zeoseven.com/309/main/result.css`
    - Maple Mono NF CN：`https://fontsapi.zeoseven.com/442/main/result.css`
    - 第 5 套为系统无衬线默认栈（零加载开销）。
- **8 套自适应语义文字色 + 自定义取色器**：预设琥珀、绯红、靛蓝、翠绿、紫韵、茶褐、青灰、墨黑等在浅/深主题下均保持高可读度的语义色，并附 `<input type="color">` 自由取色。

### 3. 考前速查总舱（定位表 + 交互时间轴）

- **全书定位词/易混对比表（`#pane-pos`）**：
  - 支持行内编辑、`{{挖空}}`、划词高亮与独立遮罩自测；
  - **平时保持极简只读视图**：操作列（`操作`）及新增/重置按钮默认隐藏，仅在用户点击 `⚙️ 编辑条目`（`#pos-manage-btn` 切换 `.pos-manage-on`）时才显现。
- **交互式时间轴（`#pane-time`）**：
  - 渲染真实可视轴线：桌面宽屏（`> 900px`）默认横向轴（支持滚轮、拖拽、左右按钮），手机端（`<= 900px`）自动切换竖向左侧轨，并提供 `自动 / 横轴 / 竖轴` 手动切换；
  - 配备时代/阶段筛选胶囊、遮罩自测、聚焦详情卡与节点行内增删改（CRUD）。

### 4. 三标签刷题系统（练习 / 组卷模考 / 题库与错题本）

1. **`✏️ 刷题练习`**：
   - 分组范围下拉：随机 10 / 20 / 30、⭐ 收藏夹、❌ 错题本、套卷模拟（简答题支持自检对答案）、按章节；
   - 支持题型/来源筛选；
   - **选项智能打乱**（`buildOptionOrder`）：将「以上都对 / 上述均正确 / 全选」等归纳项固定在末尾，判断题保持 `✓ / ✕` 顺序不变；
   - 每题支持手动收藏（`favQs`）、手动移入/移出错题本（`wrongQs`）与 `↺ 重做此题`。
2. **`📄 组卷模考`（`#quiz-paper-pane`）**：
   - 默认一次 **10 道题**（可选 `10 / 15 / 20 / 30 / 全部`），支持范围与题型组合抽卷；
   - 顶/侧配备答题卡题号快速跳转（区分已答/未答/当前）；
   - 配备计时器与**未答二次点击确认提交**（零 `confirm()`）；
   - 一次性调用 `gradeQuizPaper()` 判卷，错题与未答题自动加入 `wrongQs`；判卷后提供 `仅看错题 / 重做本卷 / 重组新卷`。
3. **`📋 题库与错题本`（`#quiz-dir-pane`）**：
   - 全题库可搜索、可筛选列表（`全部 / 仅收藏夹 / 仅错题本`）；
   - 支持在列表中直接手动添加或移除 `favQs` 与 `wrongQs`；
   - 可展开查看参考答案与解析，并提供一键 `去做此题` 直达练习。

### 5. 3D 记忆闪卡与掌握总览

- **统一固定物理高度叠卡（零上下跳动）**：`.fc-card` 与 `.fc-ghost-layer` 统一使用固定物理高度（桌面 `clamp(390px, 50vh, 470px)` / 手机 `clamp(340px, 56dvh, 460px)`），背面内容置于 `.fc-back-scroll` 内独立滚动（`flex: 1; min-height: 0; overflow-y: auto;`），切换短/长卡片时下方按钮与页面布局纹丝不动；直接**点击卡片或按 `Space` 翻转**，取消独立「翻转」按钮。
- **横向按住拖拽 3D 翻卡（仅增强动效）**：
  - 设置 `touch-action: pan-y` 保留页面纵向滚动，横向拖动实时更新角度与反光高光 `--fc-sheen`；
  - 松手收尾时加 `.is-settling { transition: none !important; }`，WAAPI 动画使用 `fill: "forwards"`，结束后同步切换 `.is-flipped`、调用 `anim.cancel()` 并 `void el.offsetWidth` 强制刷帧，彻底消除松手闪烁与回弹二次旋转；
  - 卡片 `:hover` 仅使用纯 `box-shadow` 变化，禁止叠加 `transform` 倾斜干扰 3D 状态。
- **双层并行「抽走顶卡」切卡动效（`.fc-ghost-layer` + `buildFcDeckTransition`）**：
  - 参考 `nolimits4web/swiper` Cards Effect，摒弃生硬的单节点先淡出再淡入串行过渡，改用真实双层并行动画：
    - **下一张（`dir >= 0`）**：先将当前可见面（正或背）快照写入顶层 `.fc-ghost-card`（`z-index: 6`）并向左上轻抬抽离（`-112%`、`rotateZ(-13deg)`），同时底层真实 `#fc-card` 立即渲染新卡并同步从 `scale(0.955)` 抬升到位；
    - **上一张（`dir < 0`）**：将原卡置于底层沉退（`.fc-ghost-layer.is-under`，`z-index: 1`），真实新卡（`.is-returning`，`z-index: 5`）从左侧平滑放回牌堆顶部；
  - 增强/默认模式双轨支持（默认模式使用轻柔位移淡入，无幽灵层）；使用递增 `fcNavToken` 与 `cancelFcNavAnim()` 彻底防快速连点竞态与幽灵残留。
- **精简掌握总览区（`#fc-mastery-bar` + `#fc-overview-drawer`）**：
  - 仅保留 SVG 环形进度条、`本组 / 已标熟 / 剩余` 胶囊、可点击 `#fc-heatmap` 定位条与 `▶ 下张未熟` 快捷跳转（**移除冗余线性进度条 `.fc-prog-track`**，界面更利落）；
  - 可折叠双列卡片总览抽屉 `#fc-overview-drawer`，支持按状态筛选、`scoreTextMatch` 直接匹配优先检索与直接切换已熟/未熟（不打乱当前正反面翻转状态）。

### 6. 零依赖 WAAPI FLIP 动效引擎（`enhanced` vs `default`）

- 设置页提供动效模式开关：`motionMode: "enhanced" | "default"`（默认模式干净克制；增强模式启用弹性展开、顶栏滑块、方向感知切页、3D 拖拽翻卡与叠卡切换）。
- 零外部依赖、完全离线：封装 `animateContainerToggle` 与 `animateHiddenToggle`：
  - 使用 `WeakMap` 记录活跃动画 token，快速连点时先取消旧动画；
  - **`onfinish` 与 `oncancel` 均必须清理内联 `height` / `overflow` / `transform` 样式**；
  - **仅在 `onfinish` 中设置 `el.hidden = true`**，绝不在 `oncancel` 中误隐藏；
  - 批量操作（如「展开全部要点 / 全部导图」）主动绕过 FLIP 以保持 60fps。
- 顶栏滑动胶囊 `.nav-pill-ink` 在 `document.fonts.ready` 与窗口尺寸变化后重新校准位置。
- **全屏模式与短尾阻尼鼠标滚轮（`smoothWheel`）**：
  - 顶栏右上角提供 `#fullscreen-btn`（兼容标准及 `webkit` Fullscreen API，监听 `fullscreenchange` 同步 `body.is-fullscreen` 并拓宽阅读容器至 `1120px`，不支持时自动隐藏）；
  - **收归「动效与性能模式」（仅 `enhanced` 启用，`default` 原生零开销）**：用 `TAU = 68ms` 帧率无关指数衰减驱动 `rAF` 滚动（60Hz 首帧 ~21.7%、120Hz 首帧 ~11.5%、150ms > 88%）：仅接管离散鼠标滚轮（`deltaMode !== 0 || (|deltaY| >= 36 && |deltaX| < 1)`），放行高精度触控板、修饰键缩放、弹窗及内部可滚动容器；内部维护浮点 `wheelCurY` 不做 `scrollTo` 后立即回读 `scrollY`，首帧 `wheelLastTime = 0` 规避 `rAF now < performance.now()` 死帧，外部滚动漂移阈值设 `16px` 兼容 DPI 缩放；
  - **Scroll-Spy 节流防掉帧**：快路径 `onScrollUpdate()` 只读取 `scrollY` 与更新返回顶部进度环（缓存 `cachedMaxScroll`）；重型 `runScrollSpy()`（`getBoundingClientRect`）做 **`100ms` 节流 + `120ms` 尾部校准**，并用 `prevActiveNavLink` / `prevActiveSubBtn` 引用做 `O(1)` 高亮切换。
- **考点卡片独立收藏夹筛选**：在顶栏第二行 `.toolbar-right` 放置 **`⭐ 收藏夹 (N)`**（`#starred-filter-btn`），阅读任意章节都能吸顶一键筛选 `state.starred`（开启时若页面已向下滚动则自动平滑回顶），同时作用于全书视图与排序搜索视图，并在空收藏夹时给出专属引导文案。
- **开源动效参考致谢**：[formkit/auto-animate](https://github.com/formkit/auto-animate)、[okikio/spring-easing](https://github.com/okikio/spring-easing)、[nolimits4web/swiper](https://github.com/nolimits4web/swiper)（均提炼思想后以零依赖原生 WAAPI 实现）。

### 7. 理工图解扩展（Canvas 3D + 全站矢量灯箱）与无损备份

- **零 CDN 原生 Canvas 3D 拓扑模型**（适用于总线、网络分层等空间结构）：拖拽方向符合直觉（`yaw -= dx * 0.012`）；跨子标签持久化相机视角（`yaw` / `pitch` / `zoom` / `view` / `autoSpin` / `quizMode`）；支持滚轮、捏合与按钮缩放（`65%–220%`）及遮罩自测；用纯图形符号编码信号属性避免文字拥挤。
- **宽图手机横滑 + 全站点击图片全屏灯箱**：自动检测宽图 SVG（`viewBox` 宽度 ≥ 620 或宽高比 ≥ 2.25），手机保留 `min-width: 580px` 单指横滑；配合 `pointerdown → click` 位移 `≤ 12px` 防误触判定，点击打开全屏（`100vw × 100dvh`）矢量无损灯箱，支持 `60%–350%` 缩放、双指捏合、双击 `1x ↔ 2x` 及一键 `↻ 横屏` 90° 旋转查看。
- **无损备份与迁移**：支持导出 `.json` 备份、导出内嵌完整状态的单文件 `.html`（`<script id="embedded-user-state" type="application/json">`），以及从 `.json` 或旧版 `.html` 无损合并导入。

---

## 六、关键避坑清单（完整实战总结）

| 常见坑点 | 现象 / 根因 | 标准修复方案 |
| :--- | :--- | :--- |
| **手机端收起顶栏后屏幕中间残留横条** | `body { overflow-x: hidden }` + sticky 顶栏 `backdrop-filter` 在高度变化时产生移动端 GPU 合成层残影；桌面端 `.is-compact` 规则误伤手机侧栏 | `body` 改用 `overflow-x: clip`；手机端顶栏实底 `var(--surface-solid)` 并关闭 `backdrop-filter`；收起时重置 `scrollLeft = 0` 并 `void tb.offsetHeight` 强制重绘；桌面侧栏规则限定 `@media (min-width: 961px)` |
| **手机端点开侧栏后整屏变暗且无法点选章节** | 外层 `.shell { z-index: 1 }` 将 `.sidebar` 锁在低层叠上下文，低于遮罩 `.sidebar-overlay`（`z-index: 75`） | 移除 `.shell` 上的 `z-index`，仅给 `.main` 设 `z-index: 1`，并令手机端 `.sidebar` 的 `z-index: 85` 高于遮罩 `75` |
| **看不到动态渐变背景** | `body` 残留不透明背景遮挡 `.ambient-bg`；或系统关闭动画触发 `prefers-reduced-motion` | `body` 透明、`.ambient-bg` 置 `z-index: 0`、`main` 置 `z-index: 1`；改由设置页开关 `html.ambient-off` 控制 |
| **百卡页面切字体或调字号明显卡顿** | 100+ 卡片全量布局重排 + 大半径 `blur` 重绘 + 频繁同步写 `localStorage` | `.chapter` 加 `content-visibility: auto; contain-intrinsic-size: auto 1100px`；`.card` 加 `contain: layout style`；`.ambient-bg` 加 `contain: strict`（`blur(36px)`）；`rAF` 更新变量并 `250ms` 防抖存储 |
| **导图全局关闭后单章打不开 / 折叠态残留死按钮** | 使用了 `body.hide-mindmaps` 全局 CSS 强制覆盖；折叠态仍渲染 `展开全部要点` | 移除全局锁定改为批量操作；CSS 添加 `.mindmap-box.collapsed .mm-expand-all-btn { display: none; }` |
| **3D 拖拽翻卡松手时闪烁、瞬移或二次旋转** | 移除 `.is-dragging` 重新激活 CSS `transition`；WAAPI 缺 `fill: "forwards"`；`:hover` 附加了 `transform` | 收尾全程挂 `.is-settling { transition: none !important; }`，WAAPI 用 `fill: "forwards"`，完成后切换 `.is-flipped`、`cancel()` 并同步 `void offsetWidth`；`:hover` 改为纯 `box-shadow` |
| **3D 叠卡上下张切换在背面时飞出方向反了 / 串行停顿不丝滑** | 把 `rotateY(180deg)` 写在 `translate3d()` 前面导致局部 X 轴镜像反转；或单节点先淡出再淡入存在空白停顿 | 改用双层并行 `.fc-ghost-layer` 抽卡（`buildFcDeckTransition`）：将当前可见面快照渲染到无 `rotateY` 的独立幽灵层抽离，同时底层真卡并行抬升到位 |
| **模糊子序列压过直接字面匹配 / 搜索结果未按匹配度重排** | 标题跳字分高于正文直接词命中；仅做显示/隐藏过滤未重排 DOM 节点 | 统一使用 `scoreTextMatch` 分层加权（连续完整短语 > 全词直接 > 模糊回退）；主搜索通过 `#search-results-list` + `WeakMap` 注释锚点实时排序 |
| **导出 HTML 时把搜索结果页里的卡片写歪位置** | 主搜索期间真实 `.card` 被临时移入 `#search-results-list`，直接 `cloneNode` 会固化错位 DOM | 导出按钮内先调用 `restoreSearchOrder()`，完成 `cloneNode` 后再重新 `applyFilters()` |
| **闪卡切换时下方按钮与页面上下跳动** | 卡片高度纯随内容撑开，短题和长答案高度差异巨大 | 给 `.fc-card` 与 `.fc-ghost-layer` 设定统一固定高度（桌面 `clamp(390px, 50vh, 470px)` / 手机 `clamp(340px, 56dvh, 460px)`），背面内容置于 `.fc-back-scroll` 内滚动 |
| **WAAPI 折叠动画快速连点后卡死高度或误隐藏** | 上一个动画未取消就启动新动画；在 `oncancel` 里误执行了 `el.hidden = true` | 用 `WeakMap` 追踪活跃动画 token；`onfinish` 与 `oncancel` 都清理内联样式；`el.hidden = true` **仅在 `onfinish`** 中执行 |
| **手机端宽图小到看不清** | 多子图 SVG 套用 `max-width: 100%` 被压到 320px 宽 | 自动识别宽图保留 `min-width: 580px` 单指横滑 + 全站点击图片打开全屏缩放与 `↻ 横屏` 灯箱 |
| **手机端搜索放大 / 按钮太矮难按** | `.search-input` 字号 `< 16px` 触发系统放大；筛选标签折多行；选项太矮 | 手机端 `.search-input` 固定 `16px`；`.filter-row` 单行横滑；`.quiz-opt` 保持 `min-height: 44px`；弹窗加 `max-height: 86vh; overflow-y: auto` |
| **误触划词染色 / 编辑无法撤销** | 拖拽选中即染色易误染；直接覆盖文本无快照 | 坚持选区浮层触发 + `TreeWalker` 安全拆分文本节点；初始化保存纯净快照保障 `↺ 恢复原版` 与 `Ctrl+Z` |
| **荧光高亮与波浪线互相覆盖/冲突** | 两者共用 `mark.u-hl` 替换分组、`splitTextOutOfAncestors` 丢弃中间非目标标签、`mark.hl-line` 含 `background: transparent !important`，以及点击已有标注粗暴覆盖 `className` | 将波浪线拆为正交 `span.u-wave.hl-line`（荧光分组排除 `.hl-line`）；`splitTextOutOfAncestors` 保留并重包非目标中间标签；点击已有标注统一走 `formatRangeByTextNodes` 并移除 `background: transparent !important` |
| **平滑滚轮掉帧 (~30fps) / 首帧停顿 / 与 `scroll-behavior: smooth` 打架** | 每帧 `onScrollUpdate()` 读取 `scrollHeight`/`offsetHeight`/数十次 `getBoundingClientRect()` 触发布局抖动；`wheel` 内用 `performance.now()` 初始化导致首帧 `rAF now < wheelLastTime`；`scrollTo` 后回读 `scrollY` 量化取整；每帧被 CSS `scroll-behavior: smooth` 重启过渡 | 重型 `runScrollSpy()` 改 `100ms` 节流 + `120ms` 尾部校准与 `O(1)` 引用切换；浮点 `wheelCurY` + `wheelLastTime = 0` 首帧保护；滚轮期挂 `html.is-wheel-scrolling { scroll-behavior: auto !important; }`；仅在 `enhanced` 增强模式启用 |
| **搜索胶囊下拉被裁剪 / 关闭搜索回不到原位置** | `#tb-search-box` 设了 `overflow: hidden` 会截断子级历史下拉；`content-visibility: auto` 在恢复 `scrollY` 时出现高度估算漂移 | `#search-recent-pop` 挂载在 `<body>` 用 `position: fixed` 定位；关闭搜索还原 `savedY` 后再在 `rAF` 里按锚点卡片 `top` 差值执行 `window.scrollBy` 校准 |
| **浅底色激活态按钮鼠标悬浮变成白字看不清** | 全局 `.ctrl-btn.active:hover { color: #fff }` 权重覆盖了浅色柔底激活态按钮（如挖空/盲背/收藏夹/速背原文） | 对使用柔和浅底的激活态按钮显式编写更高权重 `:hover`（如 `.ctrl-btn.recite-cycle-btn.active[data-recite="blind"]:hover`），加深底色并保留高对比深色文字与 `filter: none` |
| **搜索排序结果容器与聚焦高亮** | 搜索重排若把卡片移出 `#chapters-root`，委托监听会失效；`display: flex` 标题插入 `<mark>` 会变竖排；父级 `opacity` 会一起冲淡高亮；散字跳字与 UI 工具栏易产生假命中 | 将 `#search-results-list` 与 `#chapters-root` 包进公共委托容器 **`#study-cards-stage`**，先处理 `[data-search-toggle]` / `[data-action]` 再处理「点击卡片任意非交互区原地退出搜索」；`.card-title` 改用 **`display: block` + 绝对定位箭头**；`mark.search-hl` 写 `display: inline; box-decoration-break: clone`；按**语义字段分层（标题 > 速背 > 原文 > 助记/图解/批注 > 章节/页码）**排除 `.edit-toolbar` 并用同句紧窗子序列（章号/页码查询禁用模糊）；命中段用纯文字色暗化（禁父级 `opacity`）突出高亮，标题命中默认收起，附单卡与全局展开切换 |
| **速背/原文全局切换硬切丢位置或切换瞬间卡顿** | `mode-brief` / `mode-full` 瞬间改变所有卡片高度导致阅读位置飞走；且切换后遍历全量卡片调用 `getBoundingClientRect()` 会强迫浏览器同步解除屏幕外 `content-visibility: auto` 章节的跳过渲染，触发 100+ 卡同步回流 | 切换前用**按 `.chapter` 剪枝的 `getVisibleViewportCards()`** 锁定当前视口可见卡片（`full -> brief` 时将负 `rectTop` 钳制至吸顶栏下沿防飞出）；切换后以 `scrollBehavior = "auto"` + **双帧 `rAF` 校准**锁回原位，首帧 `rAF` 仅同步可见卡片并启动动画（**禁用** `offsetParent` / `void offsetWidth` 与全量同步写 `localStorage`），其余卡片按钮同步与持久化延后 `90ms` |
| **Windows 下 Git 代理 TLS 报错 / SHA-256 不一致** | 代理下 HTTP/2 易触发 `TLS connect error`；CRLF 换行与线上 LF 哈希不同 | Git 加 `-c http.proxy=... -c http.version=HTTP/1.1`；比对本地与线上 SHA-256 前先将 `\r\n` 归一化为 `\n` |

---

## 七、极简开局提示词模板

新开对话制作复习网页时，用户只需粘贴以下 3 行即可触发本 Skill 全套默认基线：

### 模板 A：新建一门课程复习网页

```text
请按 interactive-study-web-guide（v2.3）默认基线，把上传的《<课程名>》资料做成单文件离线互动复习网页。
仓库分支：<course-slug>（本地存储键名：<course-slug>_review_state），保留原有全部考点与题库不编造。
特殊要求：<可选：例如“含电路/拓扑图需加 Canvas 3D 与全屏灯箱”，或写“无”>
```

### 模板 B：合并新资料或迭代现有复习网页

```text
请按 interactive-study-web-guide（v2.3），将新上传的<笔记/题库文件>增量合并到现有《<课程名>》网页并升级版本号。
请先完成去重清洗、零泄题检查与 Node 语法/单测校验，通过后推送对应分支并同步更新 main 聚合页。
本次额外改动：<可选，或写“无”>
```
