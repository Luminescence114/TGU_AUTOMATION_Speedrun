#!/usr/bin/env python3
"""Build unified GitHub Pages portal for TGU_AUTOMATION_Speedrun.

Pure Python 3 standard library. Reads courses.json, copies each checked-out
course branch's index.html into site/<slug>/index.html, writes site/.nojekyll,
and generates a responsive landing page at site/index.html.
"""

from __future__ import annotations

import argparse
import html
import json
import pathlib
import shutil
import subprocess
import sys


REPO_URL = "https://github.com/Luminescence114/TGU_AUTOMATION_Speedrun"


def git_meta(course_dir: pathlib.Path) -> tuple[str, str]:
    """Return (short_sha, YYYY-MM-DD) for the HEAD commit in course_dir."""
    try:
        out = subprocess.check_output(
            ["git", "log", "-1", "--format=%h|%cs"],
            cwd=course_dir,
            text=True,
            stderr=subprocess.DEVNULL,
        ).strip()
        if "|" in out:
            sha, date = out.split("|", 1)
            return sha, date
    except (subprocess.SubprocessError, FileNotFoundError):
        pass
    return "", ""


def format_size(num_bytes: int) -> str:
    if num_bytes >= 1024 * 1024:
        return f"{num_bytes / (1024 * 1024):.2f} MB"
    return f"{num_bytes / 1024:.0f} KB"


def render_portal(courses: list[dict]) -> str:
    cards_html = []
    for c in courses:
        slug = html.escape(c["slug"])
        branch = html.escape(c["branch"])
        title = html.escape(c["title"])
        subtitle = html.escape(c["subtitle"])
        version = html.escape(c.get("version", ""))
        tag = html.escape(c.get("tag", "课程"))
        accent = html.escape(c.get("accent", "#2563eb"))
        sha = html.escape(c.get("_sha", ""))
        date = html.escape(c.get("_date", ""))
        size = html.escape(c.get("_size", ""))

        meta_parts = []
        if version:
            meta_parts.append(f'<span class="pill pill-version">{version}</span>')
        if date:
            meta_parts.append(f"<span>更新于 {date}</span>")
        if sha:
            meta_parts.append(f"<code>{sha}</code>")
        if size:
            meta_parts.append(f"<span>{size}</span>")
        meta_row = " · ".join(meta_parts)

        cards_html.append(
            f"""      <article class="card" style="--card-accent: {accent};">
        <div class="card-top">
          <span class="tag">{tag}</span>
          <span class="branch">branch: <code>{branch}</code></span>
        </div>
        <h2>{title}</h2>
        <p class="subtitle">{subtitle}</p>
        <div class="meta">{meta_row}</div>
        <div class="actions">
          <a class="btn btn-primary" href="./{slug}/">打开在线网页</a>
          <a class="btn btn-ghost" href="{REPO_URL}/tree/{branch}" target="_blank" rel="noopener">查看分支</a>
        </div>
      </article>"""
        )

    cards_joined = "\n".join(cards_html)
    count = len(courses)

    return f"""<!DOCTYPE html>
<html lang="zh-CN">
<head>
  <meta charset="UTF-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1.0" />
  <title>TGU_AUTOMATION速通焚诀 · 课程导航</title>
  <style>
    :root {{
      --bg: #f6f8fa;
      --bg-grad-a: rgba(37, 99, 235, 0.08);
      --bg-grad-b: rgba(220, 38, 38, 0.06);
      --surface: #ffffff;
      --surface-subtle: #f1f5f9;
      --text: #1f2328;
      --text-muted: #59636e;
      --border: #d8dee4;
      --shadow: 0 6px 24px rgba(31, 35, 40, 0.06);
      --radius: 16px;
    }}
    @media (prefers-color-scheme: dark) {{
      :root {{
        --bg: #0d1117;
        --bg-grad-a: rgba(56, 139, 253, 0.14);
        --bg-grad-b: rgba(248, 81, 73, 0.10);
        --surface: #161b22;
        --surface-subtle: #21262d;
        --text: #e6edf3;
        --text-muted: #8b949e;
        --border: #30363d;
        --shadow: 0 10px 28px rgba(0, 0, 0, 0.35);
      }}
    }}
    * {{ box-sizing: border-box; }}
    body {{
      margin: 0;
      min-height: 100vh;
      font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", "PingFang SC", "Hiragino Sans GB", "Microsoft YaHei", sans-serif;
      color: var(--text);
      background:
        radial-gradient(circle at 12% 10%, var(--bg-grad-a), transparent 42%),
        radial-gradient(circle at 88% 8%, var(--bg-grad-b), transparent 38%),
        var(--bg);
      line-height: 1.6;
    }}
    .wrap {{
      max-width: 960px;
      margin: 0 auto;
      padding: 48px 20px 64px;
    }}
    header {{
      margin-bottom: 36px;
    }}
    .badge {{
      display: inline-block;
      padding: 4px 12px;
      border-radius: 999px;
      background: var(--surface);
      border: 1px solid var(--border);
      color: var(--text-muted);
      font-size: 13px;
      margin-bottom: 14px;
    }}
    h1 {{
      margin: 0 0 10px;
      font-size: clamp(28px, 4.5vw, 40px);
      letter-spacing: -0.02em;
      line-height: 1.2;
    }}
    .lead {{
      margin: 0;
      color: var(--text-muted);
      font-size: 16px;
      max-width: 680px;
    }}
    .grid {{
      display: grid;
      grid-template-columns: repeat(auto-fit, minmax(300px, 1fr));
      gap: 20px;
      margin-bottom: 36px;
    }}
    .card {{
      background: var(--surface);
      border: 1px solid var(--border);
      border-top: 4px solid var(--card-accent, #2563eb);
      border-radius: var(--radius);
      padding: 22px 22px 20px;
      box-shadow: var(--shadow);
      display: flex;
      flex-direction: column;
      gap: 12px;
      transition: transform 0.16s ease, box-shadow 0.16s ease;
    }}
    .card:hover {{
      transform: translateY(-2px);
    }}
    .card-top {{
      display: flex;
      align-items: center;
      justify-content: space-between;
      gap: 8px;
      flex-wrap: wrap;
      font-size: 12px;
      color: var(--text-muted);
    }}
    .tag {{
      background: color-mix(in srgb, var(--card-accent, #2563eb) 14%, transparent);
      color: var(--card-accent, #2563eb);
      padding: 2px 10px;
      border-radius: 999px;
      font-weight: 600;
    }}
    .branch code {{
      background: var(--surface-subtle);
      padding: 2px 6px;
      border-radius: 6px;
      font-size: 12px;
    }}
    .card h2 {{
      margin: 0;
      font-size: 20px;
      line-height: 1.35;
    }}
    .subtitle {{
      margin: 0;
      color: var(--text-muted);
      font-size: 14px;
      flex: 1;
    }}
    .meta {{
      font-size: 12.5px;
      color: var(--text-muted);
      display: flex;
      align-items: center;
      flex-wrap: wrap;
      gap: 6px;
    }}
    .meta code {{
      font-size: 12px;
      background: var(--surface-subtle);
      padding: 1px 5px;
      border-radius: 4px;
    }}
    .pill-version {{
      background: var(--surface-subtle);
      color: var(--text);
      padding: 1px 7px;
      border-radius: 6px;
      font-weight: 600;
    }}
    .actions {{
      display: flex;
      gap: 10px;
      flex-wrap: wrap;
      margin-top: 4px;
    }}
    .btn {{
      display: inline-flex;
      align-items: center;
      justify-content: center;
      padding: 9px 16px;
      border-radius: 10px;
      text-decoration: none;
      font-size: 14px;
      font-weight: 600;
      transition: opacity 0.15s ease, background 0.15s ease;
    }}
    .btn-primary {{
      background: var(--card-accent, #2563eb);
      color: #ffffff;
    }}
    .btn-primary:hover {{ opacity: 0.9; }}
    .btn-ghost {{
      border: 1px solid var(--border);
      color: var(--text);
      background: transparent;
    }}
    .btn-ghost:hover {{ background: var(--surface-subtle); }}
    footer {{
      border-top: 1px solid var(--border);
      padding-top: 20px;
      color: var(--text-muted);
      font-size: 13px;
      display: flex;
      flex-direction: column;
      gap: 8px;
    }}
    footer a {{
      color: inherit;
      text-decoration: underline;
      text-underline-offset: 2px;
    }}
  </style>
</head>
<body>
  <main class="wrap">
    <header>
      <div class="badge">一分支一课程 · 零依赖离线单文件 · 共 {count} 门课程</div>
      <h1>TGU_AUTOMATION速通焚诀</h1>
      <p class="lead">天津工业大学自动化相关课程互动复习网页合集。所有页面均可免登录直接访问，也支持从对应分支下载单文件 HTML 离线使用。</p>
    </header>

    <section class="grid">
{cards_joined}
    </section>

    <footer>
      <div>📦 仓库地址：<a href="{REPO_URL}" target="_blank" rel="noopener">{REPO_URL}</a>（<code>main</code> 分支维护总体说明、Skill 目录与聚合发布配置）</div>
      <div>💡 微信 / QQ 内打开时建议切换「在浏览器中打开」，避免内置 WebView 清理缓存导致本地刷题进度与笔记丢失。</div>
    </footer>
  </main>
</body>
</html>
"""


def main() -> int:
    parser = argparse.ArgumentParser(description="Build multi-branch GitHub Pages portal.")
    parser.add_argument("--config", default="courses.json", help="Path to courses.json")
    parser.add_argument("--courses-dir", required=True, help="Directory holding checked-out course branch folders")
    parser.add_argument("--out", required=True, help="Output directory for GitHub Pages artifact")
    args = parser.parse_args()

    config_path = pathlib.Path(args.config)
    courses_dir = pathlib.Path(args.courses_dir)
    out_dir = pathlib.Path(args.out)

    courses = json.loads(config_path.read_text(encoding="utf-8"))
    if out_dir.exists():
        shutil.rmtree(out_dir)
    out_dir.mkdir(parents=True, exist_ok=True)
    (out_dir / ".nojekyll").write_text("", encoding="utf-8")

    for course in courses:
        slug = course["slug"]
        branch = course["branch"]
        src_dir = courses_dir / slug
        src_html = src_dir / "index.html"
        if not src_html.is_file():
            print(f"ERROR: missing index.html for course '{slug}' (branch '{branch}') at {src_html}", file=sys.stderr)
            return 1

        dest_dir = out_dir / slug
        dest_dir.mkdir(parents=True, exist_ok=True)
        shutil.copy2(src_html, dest_dir / "index.html")

        sha, date = git_meta(src_dir)
        course["_sha"] = sha
        course["_date"] = date
        course["_size"] = format_size(src_html.stat().st_size)
        print(f"Packed {slug} (branch={branch}, sha={sha}, date={date}, size={course['_size']})")

    (out_dir / "index.html").write_text(render_portal(courses), encoding="utf-8")
    print(f"Portal written to {out_dir / 'index.html'}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
