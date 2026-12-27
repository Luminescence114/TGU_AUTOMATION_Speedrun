# TGU_AUTOMATION速通焚诀

面向天津工业大学自动化相关课程的**单文件离线互动复习网页合集**。采用「**一分支一课程**」管理模式：`main` 分支存放总体说明、课程导航构建脚本与复习网页制作 Skill，各课程分支独立维护源码与完整 Git 迭代历史，并通过 GitHub Actions 自动聚合发布到统一的 GitHub Pages 入口。

## 在线入口（GitHub Pages）

- **总导航首页**：<https://luminescence114.github.io/TGU_AUTOMATION_Speedrun/>
- **工业控制网络（`icn`）**：<https://luminescence114.github.io/TGU_AUTOMATION_Speedrun/icn/>
- **习近平新时代中国特色社会主义思想概论（`xigai`）**：<https://luminescence114.github.io/TGU_AUTOMATION_Speedrun/xigai/>

> 提示：以上链接均为公开页面，**无需登录 GitHub 即可直接打开**，长期有效。如果在国内部分网络下访问较慢，也可以切到对应分支下载单文件 `index.html`（或 `dist/` 下的中文文件名版本），双击即可离线打开。

## 仓库分支结构

| 分支 | 对应内容 | 版本 / 标签 | 备注 |
| :--- | :--- | :--- | :--- |
| `main` | 总体说明、`skills/` 目录、课程配置与 Pages 聚合发布脚本 | — | 默认分支 |
| `icn` | 《工业控制网络》期末复习指南（CH1–CH6） | `icn-v2.0.0` | v2.0.0 对齐 Skill v2.3 与习概体验：聚焦搜索、锚定切换、组卷小测、公式轴与双层 3D 闪卡 |
| `xigai` | 《习概》全书总复习网页（导论–第十七章） | `xigai-v1.0.0` ~ `xigai-v2.10.2` | v2.10.2 挖空改为仅点击显现（移除悬浮偷看）、章级剪枝优化速背→原文切换 |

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
│   └── build_portal.py                # 零依赖 Python 3 导航页与站点聚合脚本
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

2. **在 `main` 分支登记课程**：编辑 [`courses.json`](courses.json)，新增一项：
   ```json
   {
     "slug": "course-slug",
     "branch": "course-branch",
     "title": "课程名称",
     "subtitle": "覆盖范围 / 核心特性一句话介绍",
     "version": "v1.0.0",
     "tag": "专业必修 / 公共必修",
     "accent": "#2563eb"
   }
   ```

3. **触发聚合发布**：
   - 修改 `main` 并推送后，GitHub Actions 会自动拉取 `courses.json` 中列出的所有课程分支，重新生成总导航页与各子路径并部署到 GitHub Pages。
   - 如果只是更新了某个课程分支的内容（未改动 `main`），请在仓库的 **Actions → Deploy Pages → Run workflow** 手动触发一次重新聚合部署。

## 本地预览导航页

`scripts/build_portal.py` 仅使用 Python 3 标准库，无任何第三方依赖。假设已将各课程分支检出到同级 `_courses/<slug>/`：

```bash
python3 scripts/build_portal.py --courses-dir _courses --out site
```

## 使用小贴士

- **进度保存**：各课程网页均使用浏览器 `localStorage` 本地自动保存刷题记录、笔记与高亮，不同课程部署在各自独立子路径，但同域名下建议使用页面内置的 **JSON / 自包含 HTML 导出** 定期备份。
- **手机端打开**：若通过微信/QQ 收到链接，建议点击右上角「在浏览器中打开」，避免内置 WebView 清理缓存导致本地笔记丢失。
- **Skill 协作**：制作这类单文件互动复习网页的通用 Skill 后续将统一存放在 [`skills/`](skills/) 目录中。
