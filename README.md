# TGU_AUTOMATION速通焚诀

面向天津工业大学自动化相关课程的**单文件离线互动复习网页合集**。采用「**一分支一课程**」管理模式：`main` 分支存放总体说明、课程导航构建脚本与复习网页制作 Skill，各课程分支独立维护源码与完整 Git 迭代历史，并通过 GitHub Actions 自动聚合发布到统一的 GitHub Pages 入口。

## 在线入口（GitHub Pages）

- **总导航首页**：<https://luminescence114.github.io/TGU_AUTOMATION_Speedrun/>
- **工业控制网络（`icn`）**：<https://luminescence114.github.io/TGU_AUTOMATION_Speedrun/icn/>
- **习近平新时代中国特色社会主义思想概论（`xigai`）**：<https://luminescence114.github.io/TGU_AUTOMATION_Speedrun/xigai/>
- **智能控制技术（`ict` · 🧪 测试预览中）**：<https://luminescence114.github.io/TGU_AUTOMATION_Speedrun/ict/>（首页默认隐藏，管理员开启预览或访问 `?preview=1` 可见）

> 提示：以上链接均为公开页面，**无需登录 GitHub 即可直接打开**，长期有效。如果在国内部分网络下访问较慢，也可以切到对应分支下载单文件 `index.html`（或 `dist/` 下的中文文件名版本），双击即可离线打开。

## 总导航首页特性（TGU 自动化 · 科学抱佛脚 · 双场景可拖拽工作台）

- **默认封面 · 可拖拽考前书桌（融合方案 3）**：阳光桦木桌面搭配米白亚麻桌布，陈列 3D 螺旋环/布面硬壳复习笔记本（和纸标签、书签缎带、纸页厚度与封面掌握度条）、黄铜环翻页考试倒计时台历（**多场考试自动拆出最多 3 张可独立拖拽的彩色迷你倒计时台历**，支持右上角 `⊟ 收合 / ⊞ +N场` 一键切换）、桦木纹总进度圆杯垫、热气咖啡杯（点击续杯打气）、**离线电子木鱼**（参考开源 `huhao121/cyber-muyu` 与 `TongY1n/ui-muyu` 架构，纯 SVG + Web Audio API 合成木鱼音效、木槌敲击回弹、金波纹、`功德 +1 / 稳过 +1` 飘字、静音与自动敲击开关及 `localStorage` 计数）、可编辑和纸便利贴与 `＋ 放入新笔记` 虚线空白手账。**所有书本与桌面小物均可按住自由拖拽摆放并自动保存**，右上提供 `↺ 整理桌面` 一键复位。
- **丝滑 3D 书本开合过渡（FLIP + 封面折页）**：点击书桌或书架上的任意书本，书本从原位置平滑飞至屏幕中央并**真实翻开硬壳封面**展开方案 5 双页折页预览；关闭时封面合拢并平滑落回原位，同时支持原位淡隐与无闪烁动画。
- **鼠标灵动阳光背景**：背景叠加 GPU 视差窗影、柔和光标光束与 `canvas` 漂浮暖金微尘（遵循 `prefers-reduced-motion` 并随夜间模式自动切换琥珀萤光），移动鼠标时微尘产生轻柔空气扰动与微光。
- **第二场景 · 立体可拖拽藏书书房（融合方案 1）**：点击顶栏 `📚 藏书书房` 切换至多层 3D 橡木浮架。每本书均具有**圆润布面书脊 + 侧立纸页厚度与硬壳包边 + 顶部书页切口 + 落地阴影**多面立体质感；**所有书本与装饰摆件（空闲笔记 `随手记/摘抄册`、平放备用叠 `公式小抄/历年真题`、小多肉、可翻转 25 分钟提示沙漏、可开关日夜模式的小台灯）均支持跨层拖拽自定义摆放**，并提供 `↺ 重置书架` 与高密度 `☰ 清单` 视图。
- **完整保留全站能力**：同域名 `localStorage` 实时进度汇总、`Ctrl+K` / `/` 跨课知识点搜索（仅索引公开课程，`ICN` 与 `习概` 共 `178` 条；`preview` 课程自动跳过明文索引）、全站打包备份/恢复（**同步备份书桌布局、便签内容与书架摆放**）、分类筛选与置顶（`📌`）、日间暖光 / 夜间胡桃木模式，以及 **公开 / 管理员测试预览模式**（`?preview=1` 或 `Ctrl+Shift+D`，`preview` 课程默认对普通访客隐藏）。
- **公开 / 管理员测试预览双模式（`visibility` + 本地密码 AES-256-GCM）**：在 `courses.json` 为任意课程设置 `"visibility": "preview"`，首页卡片、统计、备份与 `SEARCH_INDEX` 明文索引均自动跳过该课程；配合本地加密脚本，可让远程分支**仅托管密文单文件**，口令永远留在本地，永不上传至 GitHub。

## 仓库分支结构

| 分支 | 对应内容 | 版本 / 标签 | 备注 |
| :--- | :--- | :--- | :--- |
| `main` | 总体说明、`skills/` 目录、课程配置与 Pages 聚合发布脚本 | — | 默认分支 |
| `icn` | 《工业控制网络》期末复习指南（CH1–CH6） | `icn-v2.1.0` | v2.1.0 默认全章与习概同款章节大标题、防混表划词标注、公式卡片网格、左上目录开关与无卡顿切换 |
| `xigai` | 《习概》全书总复习网页（导论–第十七章） | `xigai-v1.0.0` ~ `xigai-v2.10.2` | v2.10.2 挖空改为仅点击显现（移除悬浮偷看）、章级剪枝优化速背→原文切换 |
| `ict` | 《智能控制技术》期末复习指南（CH1–CH5） | `ict-v2.0.0` | 🧪 测试预览（`visibility: "preview"`）：完整对齐 Skill v2.3，含 13 例计算推演与随机变式 |

### `main` 分支目录结构

```text
TGU_AUTOMATION_Speedrun/
├── README.md                          # 仓库总说明文档
├── courses.json                       # 课程分支清单（驱动首页导航与聚合发布）
├── skills/
│   ├── README.md                      # Skills 目录索引
│   └── interactive-study-web-guide/
│       └── SKILL.md                   # 互动考前复习网页制作指南与 Skill 规范（v2.3）
├── scripts/
│   ├── build_portal.py                # 零依赖 Python 3 导航页与站点聚合脚本
│   ├── encrypt_preview.mjs            # 纯 Node.js 本地 AES-256-GCM 预览锁打包脚本
│   └── publish_preview.ps1            # 一键加密并强推 orphan 密文分支（PowerShell 5.1）
├── .github/
│   └── workflows/
│       └── deploy-pages.yml           # GitHub Actions 多分支聚合发布工作流
└── .gitignore
```

## 新增一门课程的流程

1. **推送课程分支**（保留该课程自己的完整 `git log`）：
   ```bash
   git remote add origin https://github.com/Luminescence114/TGU_AUTOMATION_Speedrun.git
   git push origin main:refs/heads/<course-branch>
   ```
   确保该分支根目录包含单文件网页入口 `index.html`。如有版本标签，建议加上课程前缀（例如 `xigai-v1.3.1`、`icn-v1.4.0`），避免多课程标签重名。

2. **在 `main` 分支登记课程或专题**：编辑 [`courses.json`](courses.json)，新增一项（`category`、`semester`、`icon`、`keywords`、`stats`、`storage`、`downloadName` 均为可选增强字段；若为外链专题可省略 `branch` 并改填 `url`）：
   ```json
   {
     "slug": "course-slug",
     "branch": "course-branch",
     "title": "课程名称",
     "subtitle": "覆盖范围 / 核心特性一句话介绍",
     "version": "v1.0.0",
     "tag": "专业课",
     "category": "专业课",
     "semester": "专业核心",
     "icon": "缩写",
     "accent": "#2563eb",
     "keywords": ["关键词1", "关键词2"],
     "stats": { "chapters": 6, "cards": 30, "quizzes": 50, "flashcards": 20 }
   }
   ```

3. **触发聚合发布**：
   - 修改 `main` 并推送后，GitHub Actions 会自动拉取 `courses.json` 中列出的所有课程分支，重新生成总导航页与各子路径并部署到 GitHub Pages。
   - 如果只是更新了某个课程分支的内容（未改动 `main`），请在仓库的 **Actions → Deploy Pages → Run workflow** 手动触发一次重新聚合部署。

## 预览课程本地加密工作流（密码不上云）

对于暂不想公开源码或正文的课程（如 `ict`），推荐采用「本地明文开发 + 远程 orphan 密文分支」模式：

1. **保存本地口令**（已被 `.gitignore` 忽略，切勿提交）：在 `C:\Users\Luminescence\.gemini\antigravity\scratch\.preview-pass`（或仓库根目录 `.preview-pass`）写入一行口令；若不创建文件，运行脚本时也会通过隐藏输入交互式提示。
2. **一键加密并发布密文分支**：
   ```powershell
   powershell -ExecutionPolicy Bypass -File .\scripts\publish_preview.ps1
   ```
   脚本会调用 `scripts/encrypt_preview.mjs`（PBKDF2-SHA256 200,000 次迭代 + AES-256-GCM）将本地 `index.html` 打包成带暖光密码锁的单文件，在临时目录初始化孤立（orphan）分支仅提交加密后的 `index.html` 与最小 `README.md` 后强推至 `origin/ict`，可选删除远程明文标签（本地课程源码与提交历史完全保留），并触发 `Deploy Pages` 重新部署。
3. **浏览器解锁**：打开 `?preview=1` 或直接访问 `/ict/`，输入本地口令即可在浏览器端用 Web Crypto API 本地解密渲染（保留同源 `localStorage` 进度与笔记，支持仅当前标签页会话记住）。
4. **正式公开**：将本地明文源码推回对应分支，把 `courses.json` 中该课程的 `"visibility"` 改为 `"public"` 并推送 `main` 即可。

## 本地预览导航页

`scripts/build_portal.py` 仅使用 Python 3 标准库，无任何第三方依赖。假设已将各课程分支检出到同级 `_courses/<slug>/`：

```bash
python3 scripts/build_portal.py --courses-dir _courses --out site
```

## 使用小贴士

- **进度保存**：各课程网页均使用浏览器 `localStorage` 本地自动保存刷题记录、笔记与高亮，不同课程部署在各自独立子路径，但同域名下建议使用页面内置的 **JSON / 自包含 HTML 导出** 定期备份。
- **手机端打开**：若通过微信/QQ 收到链接，建议点击右上角「在浏览器中打开」，避免内置 WebView 清理缓存导致本地笔记丢失。
- **Skill 协作**：制作这类单文件互动复习网页的通用 Skill 后续将统一存放在 [`skills/`](skills/) 目录中。
