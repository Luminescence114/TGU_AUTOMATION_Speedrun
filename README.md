# 工业控制网络期末复习指南（单文件离线互动网页）

一套面向《工业控制网络》（CH1–CH6）的零外部依赖单文件离线互动复习工具，支持电脑端与手机端自适应阅读、3D 实车 CAN 总线交互拓扑、CRC 模 2 除法动态演示、全书模糊搜索、自定义划词高亮与挖空、30 道可重刷高频题库、22 张 3D 记忆闪卡以及 4 套百分模拟卷。

## 目录结构

```text
icn-review-guide/
├── index.html                           # GitHub Pages 入口（与 dist 中成品完全一致）
├── dist/
│   └── 工业控制网络期末复习指南.html      # 单文件离线版，双击即可在浏览器打开
├── src/
│   ├── build.py                         # 一键打包脚本（纯 Python 3 标准库）
│   ├── styles.py                        # 8 套日/夜柔和主题、流动渐变背景与响应式样式
│   ├── app_js.py                        # 核心交互逻辑（3D 车模、模糊搜索、挖空、灯箱、刷题）
│   ├── data_cards.py                    # CH1–CH6 考点卡片、口诀、易混对比表与公式数据
│   ├── extracted_data.js                # 30 道选择题库、22 张闪卡与 4 套模拟卷数据
│   └── extracted_svgs.json              # 19 张高清晰课程原理矢量 SVG 图解
├── CHANGELOG.md                         # 完整功能迭代里程碑记录
└── README.md
```

## 本地构建

无需安装任何第三方依赖，直接运行：

```bash
python3 src/build.py
```

脚本会自动重新生成 `dist/工业控制网络期末复习指南.html` 并同步更新根目录的 `index.html`。

## 上传到 GitHub 并开启 GitHub Pages

解压后在 `icn-review-guide` 目录打开终端执行：

```bash
git remote add origin https://github.com/<你的用户名>/<你的仓库名>.git
git push -u origin main
```

推送完成后，在 GitHub 仓库的 **Settings → Pages → Build and deployment** 中选择 **Deploy from a branch** → 分支选 `main`、目录选 `/ (root)`，保存后即可直接通过网页链接在手机和电脑随时在线打开复习。
