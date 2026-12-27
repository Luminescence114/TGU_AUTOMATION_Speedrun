# TGU_AUTOMATION速通焚诀

面向天津工业大学自动化相关课程的**单文件离线互动复习网页合集**。采用「**一分支一课程**」管理模式：`main` 分支存放总体说明、课程导航构建脚本与复习网页制作 Skill，各课程分支独立维护源码与完整 Git 迭代历史，并通过 GitHub Actions 自动聚合发布到统一的 GitHub Pages 入口。

## 在线入口（GitHub Pages）

- **总导航首页**：<https://luminescence114.github.io/TGU_AUTOMATION_Speedrun/>
- **习近平新时代中国特色社会主义思想概论（`xigai`）**：<https://luminescence114.github.io/TGU_AUTOMATION_Speedrun/xigai/>
- **智能控制技术（`ict`）**：<https://luminescence114.github.io/TGU_AUTOMATION_Speedrun/ict/>
- **独立管理员与预发测试工作室（需口令）**：<https://luminescence114.github.io/TGU_AUTOMATION_Speedrun/admin/>

> 未上架课程（如当前处于缓冲库中的 `icn` 《工业控制网络》）仅存于**私有缓冲库** `Luminescence114/TGU_AUTOMATION_Vault`（Private），不在公开仓库或 GitHub Pages 上暴露任何文件。

> 提示：以上课程链接均为公开页面，**无需登录 GitHub 即可直接打开**，长期有效。如果在国内部分网络下访问较慢，也可以切到对应分支下载单文件 `index.html`，双击即可离线打开。

## 总导航首页特性（TGU 自动化 · 科学抱佛脚 · 双场景可拖拽工作台）

- **默认封面 · 可拖拽考前书桌（极简画面感）**：顶栏精简为品牌、搜索与备份三项；阳光桦木桌面 + 折叠米白亚麻桌布上陈列 3D 螺旋环/布面硬壳笔记本、多场自动展开的黄铜环倒计时台历（`⊟ 收合 / ⊞ +N场`）、桦木纹总进度圆杯垫、**手工雕木日夜天空拨盘开关**（晨曦云朵/金日 ↔ 星空/弯月）、**离线电子木鱼**（纯 SVG + Web Audio API 合成木鱼音效、金波纹、`功德 +1` 飘字、静音与自动敲击）与可编辑和纸便利贴；右上提供低存在感 `↺ 整理桌面`。
- **固定建筑感木门 + 双向拖拽取书/还书**：右侧固定一扇带磨砂窗格与黄铜把手的拱形橡木门（**「藏书书房」**）——点击推门进入多层 3D 书架，**按住桌上任意书本拖到门上即可放回书架**；书房内配有匹配的**「回到考前书桌」**回门，**拖拽立体书本到回门即可放到桌上**，且书架原位保留虚线 `在桌上` 槽位（支持 `↩ 收回`）。折页预览内也内置 `📚 放回藏书书房 / 🛋️ 拿到考前书桌` 按钮。
- **丝滑 3D 书本开合过渡（FLIP + 封面折页）**：点击书桌或书架上的任意书本，原位淡隐并经 FLIP 轨迹飞至屏幕中央，硬壳封面绕书脊真实翻开展开双页折页预览；关闭时封面合拢并飞回原位。
- **流光水彩阳光背景**：`canvas` 实时绘制 3 条随鼠标位置柔和弯曲起伏的暖色半透明流光带 + 54 颗响应鼠标旋流与提亮的暖金微尘 + 鼠标拖尾星芒，并叠加视差窗影与光标光束（遵循 `prefers-reduced-motion` 并自动适配夜间模式）。
- **独立密码门禁管理与预发测试工作室（`/admin/`）+ 双仓库架构（Private Vault ↔ Public Pages）**：
  - 公开首页**不展示任何管理员按钮，也不再内嵌管理面板代码**；通过**连续点击左上角品牌 5 次**、`Ctrl+Shift+A` / `Ctrl+Shift+D` 或访问 `?admin=1` 跳转至独立 `/admin/` 页面（`noindex,nofollow,noarchive`），**全屏 `PBKDF2-SHA256`（`admin_auth.json`）口令验证**后方可进入。
  - **七大工作室模块**：① 总览与 Actions 实时动态；② 书目上下架与嵌入式沙盒内测（对比 Public 与 Vault 分支 SHA、同步更新、在线编辑 `vault_courses.json`）；③ **资料与文件库**（基于私有库 `assets` 分支的文件夹树系统，支持按课程分类上传/预览/下载/移动/删除 PDF、DOCX、PPTX、XLSX、PNG/JPG、Markdown、ZIP 等资料，单文件上限 25 MB）；④ **门户界面内部测试沙盒**（预览私有库 `portal-staging` 分支的 `staging_index.html`，支持桌面/平板/手机多尺寸切换，通过 `promote-ui.yml` 一键发布或回滚正式站界面）；⑤ 全站 HTTP 诊断与本地缓存导出；⑥ 管理员口令管理（仅生成并同步随机盐哈希摘要，永不上传明文）；⑦ 私有库连接与 Token 管理。
  - **工作流**：新课程先推至私有库分支并登记 `vault_courses.json`，界面更新先推至私有库 `portal-staging` 分支；全部在 `/admin/` 沙盒内测通过后，再一键发布至正式对外网站。
- **完整保留全站能力**：同域名 `localStorage` 实时进度汇总、`Ctrl+K` / `/` 跨课知识点搜索（公开索引随当前 `courses.json` 自动生成，`preview`/密文课程自动跳过明文索引）、全站打包备份/恢复（含书桌布局、木鱼功德、便签与书架摆放）与分类筛选/置顶。

## 仓库分支结构

| 分支 | 对应内容 | 版本 / 标签 | 备注 |
| :--- | :--- | :--- | :--- |
| `main` | 总体说明、`skills/` 目录、课程配置与 Pages 聚合发布脚本 | — | 默认分支 |
| `xigai` | 《习概》全书总复习网页（导论–第十七章） | `xigai-v1.0.0` ~ `xigai-v2.10.2` | 已上架公开（同时归档于私有缓冲库） |
| `ict` | 《智能控制技术》期末复习指南（CH1–CH5） | `v2.0.0` | 已上架公开（同时归档于私有缓冲库） |

> 未上架课程（如 `icn`）与门户预发测试分支 **`portal-staging`** 均存放在私有缓冲仓库 **`Luminescence114/TGU_AUTOMATION_Vault`**（Private）中，通过 `shelf-manage.yml` / `promote-ui.yml` 按需推入或撤回公开仓库。

### `main` 分支目录结构

```text
TGU_AUTOMATION_Speedrun/
├── README.md                          # 仓库总说明文档
├── courses.json                       # 课程分支清单（驱动首页导航与聚合发布）
├── admin_auth.json                    # 管理员口令加盐 PBKDF2-SHA256 校验摘要（不含明文）
├── skills/
│   ├── README.md                      # Skills 目录索引
│   └── interactive-study-web-guide/
│       └── SKILL.md                   # 互动考前复习网页制作指南与 Skill 规范（v2.3）
├── scripts/
│   ├── build_portal.py                # 零依赖 Python 3 导航页与站点聚合脚本
│   ├── render_admin.py                # 独立 /admin/ 管理与预发测试工作室生成器
│   ├── init_admin_auth.mjs            # 生成 admin_auth.json 加盐校验摘要
│   ├── encrypt_preview.mjs            # 纯 Node.js 本地 AES-256-GCM 预览锁打包脚本
│   └── publish_preview.ps1            # 一键加密并强推 orphan 密文分支（PowerShell 5.1）
├── .github/
│   └── workflows/
│       ├── deploy-pages.yml           # GitHub Actions 多分支聚合发布工作流
│       ├── shelf-manage.yml           # 私有缓冲库 <-> 公开仓库一键上架/下架工作流
│       └── promote-ui.yml             # portal-staging -> main 界面发布与回滚工作流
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
