#!/usr/bin/env python3
"""Render standalone password-gated Admin & Staging Studio (site/admin/index.html).

Pure Python 3 standard library. Zero external CDN dependencies.
Shares localStorage / sessionStorage keys with the public portal (/) so
authentication, password overrides, and GitHub tokens work seamlessly on the
same origin.
"""

from __future__ import annotations

import json


def _safe_json_for_script(obj) -> str:
    return json.dumps(obj, ensure_ascii=False).replace("</", "<\\/")


def render_admin_studio(
    courses: list[dict],
    admin_auth: dict,
    repo_url: str,
    skill_url: str,
) -> str:
    courses_json = _safe_json_for_script(courses)
    auth_json = _safe_json_for_script(admin_auth or {})
    repo_url_json = _safe_json_for_script(repo_url)
    skill_url_json = _safe_json_for_script(skill_url)

    return f"""<!DOCTYPE html>
<html lang="zh-CN" data-mode="light">
<head>
  <meta charset="UTF-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1.0" />
  <meta name="robots" content="noindex,nofollow,noarchive" />
  <title>管理员测试与发布工作室 · TGU 自动化 · 科学抱佛脚</title>
  <style>
    :root {{
      --font-sans: -apple-system, BlinkMacSystemFont, "Segoe UI", "PingFang SC", "Hiragino Sans GB", "Microsoft YaHei", sans-serif;
      --font-serif: "Noto Serif SC", "Songti SC", "STSong", "PMingLiU", Georgia, serif;
      --font-mono: ui-monospace, SFMono-Regular, Menlo, Monaco, Consolas, monospace;

      --bg: #f5efe4;
      --bg-grad: radial-gradient(circle at 12% 8%, rgba(255, 250, 238, 0.85), transparent 48%), radial-gradient(circle at 90% 12%, rgba(222, 198, 164, 0.25), transparent 46%);
      --surface: #fffcf6;
      --surface-2: #f3ece0;
      --surface-3: #eae0cf;
      --border: #dfd3c0;
      --border-strong: #c7b49b;
      --ink: #2c231c;
      --ink-2: #5e4f42;
      --ink-3: #8c7b6c;
      --accent: #3d5a80;
      --accent-soft: #e7eef6;
      --warm: #b5654d;
      --warm-soft: #f7eae4;
      --ok: #2f7a57;
      --ok-soft: #e3f3eb;
      --warn: #a05a17;
      --warn-soft: #fbf1df;
      --err: #b8423f;
      --err-soft: #fae8e7;
      --shadow-sm: 0 2px 8px rgba(56, 40, 24, 0.07);
      --shadow-md: 0 12px 28px rgba(52, 36, 20, 0.12);
      --shadow-lg: 0 26px 60px rgba(42, 28, 16, 0.20);
      --topbar-bg: rgba(252, 248, 241, 0.88);
    }}

    [data-mode="dark"] {{
      --bg: #181411;
      --bg-grad: radial-gradient(circle at 14% 10%, rgba(255, 210, 140, 0.06), transparent 46%), radial-gradient(circle at 86% 14%, rgba(164, 118, 86, 0.08), transparent 48%);
      --surface: #26201c;
      --surface-2: #302823;
      --surface-3: #3b312a;
      --border: #43372f;
      --border-strong: #5e4f42;
      --ink: #f0e8dd;
      --ink-2: #c9baaa;
      --ink-3: #998878;
      --accent: #82a4cf;
      --accent-soft: rgba(130, 164, 207, 0.18);
      --warm: #e0987e;
      --warm-soft: rgba(224, 152, 126, 0.18);
      --ok: #7dc09d;
      --ok-soft: rgba(125, 192, 157, 0.16);
      --warn: #f0c078;
      --warn-soft: rgba(240, 192, 120, 0.16);
      --err: #e88985;
      --err-soft: rgba(232, 137, 133, 0.16);
      --shadow-sm: 0 2px 10px rgba(0, 0, 0, 0.34);
      --shadow-md: 0 12px 28px rgba(0, 0, 0, 0.45);
      --shadow-lg: 0 28px 66px rgba(0, 0, 0, 0.65);
      --topbar-bg: rgba(28, 24, 20, 0.88);
    }}

    * {{ box-sizing: border-box; }}
    html, body {{ margin: 0; min-height: 100vh; background-color: var(--bg); background-image: var(--bg-grad); color: var(--ink); font-family: var(--font-sans); line-height: 1.54; -webkit-font-smoothing: antialiased; }}
    code, .mono {{ font-family: var(--font-mono); font-size: 0.92em; }}
    a {{ color: var(--accent); }}

    /* ===== Buttons & Badges ===== */
    .btn {{
      appearance: none; border: 1px solid var(--border-strong); background: var(--surface); color: var(--ink);
      font-family: inherit; font-size: 12.6px; font-weight: 700; padding: 7px 13px;
      border-radius: 10px; cursor: pointer; text-decoration: none;
      display: inline-flex; align-items: center; justify-content: center; gap: 6px;
      white-space: nowrap; transition: all 0.15s ease; box-shadow: 0 1px 2px rgba(0,0,0,0.03);
    }}
    .btn:hover:not(:disabled) {{ border-color: var(--ink); background: var(--surface-2); }}
    .btn:disabled {{ opacity: 0.55; cursor: not-allowed; }}
    .btn-primary {{ background: var(--ink); color: var(--surface); border-color: var(--ink); }}
    .btn-primary:hover:not(:disabled) {{ opacity: 0.9; background: var(--ink); color: var(--surface); }}
    .btn-warm {{ background: var(--warm); color: #fff; border-color: var(--warm); }}
    .btn-warm:hover:not(:disabled) {{ filter: brightness(1.06); background: var(--warm); color: #fff; }}
    .btn-ok {{ background: var(--ok); color: #fff; border-color: var(--ok); }}
    .btn-ok:hover:not(:disabled) {{ filter: brightness(1.07); background: var(--ok); color: #fff; }}
    .btn-danger {{ color: var(--err); border-color: color-mix(in srgb, var(--err) 45%, var(--border-strong)); }}
    .btn-danger:hover:not(:disabled) {{ background: var(--err-soft); border-color: var(--err); }}
    .btn-ghost {{ background: transparent; border-color: transparent; box-shadow: none; color: var(--ink-2); }}
    .btn-ghost:hover:not(:disabled) {{ background: var(--surface-2); border-color: var(--border); color: var(--ink); }}
    .btn-sm {{ padding: 5px 10px; font-size: 12px; border-radius: 8px; }}
    .btn-xs {{ padding: 3px 8px; font-size: 11.4px; border-radius: 7px; }}

    .pill {{
      display: inline-flex; align-items: center; gap: 5px;
      padding: 3px 9px; border-radius: 999px; font-size: 11.4px; font-weight: 800;
      border: 1px solid var(--border); background: var(--surface-2); color: var(--ink-2);
      white-space: nowrap;
    }}
    .pill-ok {{ background: var(--ok-soft); color: var(--ok); border-color: color-mix(in srgb, var(--ok) 30%, transparent); }}
    .pill-warn {{ background: var(--warn-soft); color: var(--warn); border-color: color-mix(in srgb, var(--warn) 35%, transparent); }}
    .pill-err {{ background: var(--err-soft); color: var(--err); border-color: color-mix(in srgb, var(--err) 35%, transparent); }}
    .pill-accent {{ background: var(--accent-soft); color: var(--accent); border-color: color-mix(in srgb, var(--accent) 30%, transparent); }}

    .code-tag {{
      font-family: var(--font-mono); font-size: 11.2px; font-weight: 700;
      padding: 2px 6px; border-radius: 6px; background: var(--surface-2);
      border: 1px solid var(--border); color: var(--ink-2);
    }}

    /* ===== Full-Screen Auth Gate ===== */
    .auth-screen {{
      min-height: 100vh; display: flex; align-items: center; justify-content: center;
      padding: 28px 16px;
    }}
    .auth-card {{
      width: 100%; max-width: 468px;
      background: var(--surface); border: 1px solid var(--border-strong);
      border-radius: 22px; padding: 30px 28px 24px;
      box-shadow: var(--shadow-lg);
    }}
    .auth-emblem {{
      width: 48px; height: 48px; border-radius: 14px;
      background: var(--surface-2); border: 1px solid var(--border-strong);
      display: grid; place-items: center; font-size: 22px; margin-bottom: 14px;
    }}
    .auth-card h1 {{ margin: 6px 0 6px; font-family: var(--font-serif); font-size: 23px; font-weight: 900; }}
    .auth-desc {{ margin: 0 0 18px; font-size: 13.2px; color: var(--ink-2); line-height: 1.6; }}
    .pw-wrap {{
      display: flex; border: 1.5px solid var(--border-strong); border-radius: 11px;
      background: var(--surface-2); overflow: hidden; transition: border-color 0.15s;
    }}
    .pw-wrap:focus-within {{ border-color: var(--accent); box-shadow: 0 0 0 3px var(--accent-soft); }}
    .pw-wrap input {{
      flex: 1; min-width: 0; border: 0; outline: 0; background: transparent;
      color: var(--ink); font-size: 14.8px; padding: 11px 13px; font-family: inherit;
    }}
    .pw-toggle {{
      border: 0; background: transparent; color: var(--ink-2); font-size: 12.2px;
      font-weight: 700; padding: 0 13px; cursor: pointer;
    }}
    .auth-foot {{
      margin-top: 18px; padding-top: 14px; border-top: 1px dashed var(--border);
      display: flex; align-items: center; justify-content: space-between; font-size: 12px; color: var(--ink-3);
    }}
    .auth-foot a {{ text-decoration: none; font-weight: 700; }}

    /* ===== Authenticated Studio Shell ===== */
    .studio-shell {{ display: none; min-height: 100vh; flex-direction: column; }}
    .studio-shell.is-open {{ display: flex; }}

    .studio-topbar {{
      position: sticky; top: 0; z-index: 40;
      background: var(--topbar-bg);
      backdrop-filter: blur(12px); -webkit-backdrop-filter: blur(12px);
      border-bottom: 1px solid var(--border);
    }}
    .studio-topbar-inner {{
      max-width: 1420px; margin: 0 auto; padding: 10px 20px;
      display: flex; align-items: center; justify-content: space-between; gap: 12px; flex-wrap: wrap;
    }}
    .tb-brand {{ display: flex; align-items: center; gap: 10px; min-width: 0; }}
    .tb-icon {{
      width: 34px; height: 34px; border-radius: 10px;
      background: var(--ink); color: var(--surface);
      display: grid; place-items: center; font-size: 16px; flex-shrink: 0;
    }}
    .tb-title {{ font-family: var(--font-serif); font-size: 16.5px; font-weight: 900; line-height: 1.2; white-space: nowrap; }}
    .tb-sub {{ font-size: 10.5px; font-family: var(--font-mono); color: var(--ink-3); font-weight: 700; }}
    .tb-actions {{ display: flex; align-items: center; gap: 8px; flex-wrap: wrap; }}

    .studio-body {{
      max-width: 1420px; width: 100%; margin: 0 auto; padding: 18px 20px 44px;
      display: grid; grid-template-columns: 224px minmax(0, 1fr); gap: 20px; align-items: start;
      flex: 1;
    }}

    .studio-nav {{
      position: sticky; top: 68px;
      background: var(--surface); border: 1px solid var(--border);
      border-radius: 16px; padding: 10px; box-shadow: var(--shadow-sm);
      display: flex; flex-direction: column; gap: 4px;
    }}
    .nav-btn {{
      appearance: none; border: 1px solid transparent; background: transparent;
      color: var(--ink-2); font-family: inherit; font-size: 13px; font-weight: 700;
      padding: 9px 11px; border-radius: 10px; cursor: pointer; text-align: left;
      display: flex; align-items: center; gap: 9px; transition: all 0.14s ease;
    }}
    .nav-btn:hover {{ background: var(--surface-2); color: var(--ink); }}
    .nav-btn.active {{ background: var(--ink); color: var(--surface); }}
    .nav-sep {{ border: 0; border-top: 1px dashed var(--border); margin: 6px 4px; }}
    .nav-meta {{ padding: 6px 10px; font-size: 11px; color: var(--ink-3); line-height: 1.5; }}

    .studio-main {{ min-width: 0; }}
    .pane {{ display: none; animation: paneIn 0.18s ease; }}
    .pane.active {{ display: block; }}
    @keyframes paneIn {{ from {{ opacity: 0; transform: translateY(4px); }} to {{ opacity: 1; transform: translateY(0); }} }}

    .pane-head {{
      display: flex; align-items: flex-end; justify-content: space-between; gap: 12px;
      margin-bottom: 16px; flex-wrap: wrap;
    }}
    .pane-head h2 {{ margin: 0; font-family: var(--font-serif); font-size: 22px; font-weight: 900; }}
    .pane-head p {{ margin: 3px 0 0; font-size: 12.8px; color: var(--ink-2); }}

    /* Cards & Grids */
    .card {{
      background: var(--surface); border: 1px solid var(--border);
      border-radius: 16px; padding: 16px 18px; box-shadow: var(--shadow-sm);
      margin-bottom: 14px;
    }}
    .card-dashed {{ border-style: dashed; border-color: color-mix(in srgb, var(--warn) 65%, var(--border-strong)); }}
    .card-head {{
      display: flex; align-items: center; justify-content: space-between; gap: 10px;
      margin-bottom: 12px; flex-wrap: wrap;
    }}
    .card-title {{ margin: 0; font-size: 14.5px; font-weight: 800; display: flex; align-items: center; gap: 7px; }}

    .kpi-grid {{ display: grid; grid-template-columns: repeat(4, minmax(0, 1fr)); gap: 12px; margin-bottom: 14px; }}
    .kpi-card {{
      background: var(--surface); border: 1px solid var(--border);
      border-radius: 15px; padding: 14px 16px; box-shadow: var(--shadow-sm);
    }}
    .kpi-lbl {{ font-size: 11.8px; font-weight: 700; color: var(--ink-3); margin-bottom: 6px; }}
    .kpi-val {{ font-family: var(--font-serif); font-size: 26px; font-weight: 900; line-height: 1.15; font-variant-numeric: tabular-nums; }}
    .kpi-sub {{ margin-top: 5px; font-size: 11.5px; color: var(--ink-2); white-space: nowrap; overflow: hidden; text-overflow: ellipsis; }}

    .split-2 {{ display: grid; grid-template-columns: repeat(2, minmax(0, 1fr)); gap: 14px; margin-bottom: 14px; }}

    /* Tables */
    .table-wrap {{ overflow-x: auto; }}
    table.tbl {{ width: 100%; border-collapse: collapse; font-size: 12.6px; }}
    table.tbl th {{
      text-align: left; font-size: 11.2px; font-weight: 800; color: var(--ink-3);
      text-transform: uppercase; letter-spacing: 0.4px;
      padding: 8px 10px; border-bottom: 1px solid var(--border-strong); white-space: nowrap;
    }}
    table.tbl td {{ padding: 10px; border-bottom: 1px solid var(--border); vertical-align: middle; }}
    table.tbl tr:last-child td {{ border-bottom: 0; }}
    table.tbl tr:hover td {{ background: color-mix(in srgb, var(--surface-2) 55%, transparent); }}

    /* Course Item Rows */
    .book-row {{
      display: flex; align-items: center; justify-content: space-between; gap: 12px;
      padding: 12px 14px; border-radius: 12px;
      background: var(--surface-2); border: 1px solid var(--border);
      margin-bottom: 9px; flex-wrap: wrap;
    }}
    .book-row.is-vault {{ border-style: dashed; border-color: color-mix(in srgb, var(--warn) 65%, var(--border-strong)); background: color-mix(in srgb, var(--warn-soft) 45%, var(--surface)); }}
    .book-accent-dot {{ width: 11px; height: 11px; border-radius: 50%; flex-shrink: 0; box-shadow: 0 0 0 2px rgba(0,0,0,0.08) inset; }}
    .book-info {{ min-width: 220px; flex: 1; }}
    .book-title {{ font-size: 14px; font-weight: 800; display: flex; align-items: center; gap: 8px; flex-wrap: wrap; }}
    .book-meta {{ font-size: 11.8px; color: var(--ink-3); margin-top: 4px; display: flex; gap: 7px; flex-wrap: wrap; align-items: center; }}
    .book-actions {{ display: inline-flex; gap: 6px; flex-wrap: wrap; align-items: center; }}

    /* Feedback Banners */
    .banner {{
      padding: 10px 13px; border-radius: 11px; font-size: 12.6px; font-weight: 700;
      margin-top: 10px; line-height: 1.55; display: none;
    }}
    .banner.show {{ display: block; }}
    .banner-ok {{ background: var(--ok-soft); color: var(--ok); border: 1px solid color-mix(in srgb, var(--ok) 35%, transparent); }}
    .banner-err {{ background: var(--err-soft); color: var(--err); border: 1px solid color-mix(in srgb, var(--err) 35%, transparent); }}
    .banner-warn {{ background: var(--warn-soft); color: var(--warn); border: 1px solid color-mix(in srgb, var(--warn) 35%, transparent); }}
    .banner-info {{ background: var(--accent-soft); color: var(--accent); border: 1px solid color-mix(in srgb, var(--accent) 30%, transparent); }}

    /* Forms */
    .form-grid {{ display: grid; grid-template-columns: repeat(2, minmax(0, 1fr)); gap: 11px; }}
    .form-grid .full {{ grid-column: 1 / -1; }}
    .field label {{ display: block; font-size: 12px; font-weight: 700; color: var(--ink-2); margin-bottom: 4px; }}
    .input, .textarea, .select {{
      width: 100%; border: 1px solid var(--border-strong); background: var(--bg); color: var(--ink);
      font-family: inherit; font-size: 12.8px; padding: 8px 10px; border-radius: 9px; outline: none;
    }}
    .input:focus, .textarea:focus, .select:focus {{ border-color: var(--accent); box-shadow: 0 0 0 3px var(--accent-soft); }}
    .textarea {{ min-height: 68px; resize: vertical; }}

    /* Sandbox Viewer */
    .sandbox-shell {{
      border: 1px solid var(--border-strong); border-radius: 14px; overflow: hidden;
      background: var(--surface-3); margin-top: 12px;
    }}
    .sandbox-bar {{
      display: flex; align-items: center; justify-content: space-between; gap: 8px; flex-wrap: wrap;
      padding: 8px 12px; background: var(--surface-2); border-bottom: 1px solid var(--border);
    }}
    .vp-group {{ display: inline-flex; padding: 2px; border-radius: 8px; border: 1px solid var(--border-strong); background: var(--surface); }}
    .vp-group button {{
      border: 0; background: transparent; color: var(--ink-2);
      font-family: inherit; font-size: 11.6px; font-weight: 700; padding: 4px 9px; border-radius: 6px; cursor: pointer;
    }}
    .vp-group button.active {{ background: var(--ink); color: var(--surface); }}
    .sandbox-stage {{
      display: flex; justify-content: center; padding: 14px;
      background: repeating-conic-gradient(color-mix(in srgb, var(--ink) 4%, transparent) 0% 25%, transparent 0% 50%) 50% / 18px 18px;
      min-height: 520px;
    }}
    .sandbox-iframe {{
      width: 100%; height: 640px; border: 1px solid var(--border-strong);
      border-radius: 10px; background: #fff; box-shadow: var(--shadow-md);
      transition: width 0.25s ease;
    }}

    /* Collapsible Details */
    details.fold > summary {{
      list-style: none; cursor: pointer; font-weight: 800; font-size: 13.6px;
      display: flex; align-items: center; justify-content: space-between; gap: 8px;
      padding: 2px 0;
    }}
    details.fold > summary::-webkit-details-marker {{ display: none; }}
    details.fold[open] > summary {{ margin-bottom: 12px; padding-bottom: 10px; border-bottom: 1px dashed var(--border); }}

    /* Custom Confirm Modal */
    .modal-bg {{
      display: none; position: fixed; inset: 0; z-index: 120;
      background: rgba(24, 18, 12, 0.48); backdrop-filter: blur(4px);
      align-items: center; justify-content: center; padding: 18px;
    }}
    .modal-bg.open {{ display: flex; }}
    .modal-card {{
      width: min(500px, 100%); background: var(--surface); border: 1px solid var(--border-strong);
      border-radius: 18px; padding: 22px 22px 18px; box-shadow: var(--shadow-lg);
    }}
    .modal-card.wide {{ width: min(1160px, 96vw); max-height: 92vh; overflow-y: auto; padding: 16px 18px; }}
    .modal-card h3 {{ margin: 0 0 8px; font-family: var(--font-serif); font-size: 18px; font-weight: 900; }}
    .modal-card p {{ margin: 0 0 14px; font-size: 13.2px; color: var(--ink-2); line-height: 1.6; }}
    .modal-actions {{ display: flex; justify-content: flex-end; gap: 8px; flex-wrap: wrap; margin-top: 12px; }}

    /* Toast */
    .toast {{
      position: fixed; left: 50%; bottom: 24px; transform: translateX(-50%) translateY(16px);
      z-index: 200; background: var(--ink); color: var(--surface);
      padding: 9px 18px; border-radius: 999px; font-size: 13px; font-weight: 700;
      opacity: 0; pointer-events: none; transition: opacity 0.2s, transform 0.2s; box-shadow: var(--shadow-lg);
    }}
    .toast.show {{ opacity: 1; transform: translateX(-50%) translateY(0); }}

    .empty-state {{
      padding: 20px 14px; text-align: center; font-size: 12.8px; color: var(--ink-3);
      border: 1px dashed var(--border-strong); border-radius: 12px; background: var(--surface-2);
    }}

    /* ===== Private File & Folder Library ===== */
    .files-layout {{
      display: grid; grid-template-columns: 256px minmax(0, 1fr); gap: 16px; align-items: start;
    }}
    .folder-tree {{
      background: var(--surface); border: 1px solid var(--border);
      border-radius: 16px; padding: 12px 10px; box-shadow: var(--shadow-sm);
      max-height: calc(100vh - 150px); overflow-y: auto;
    }}
    .folder-tree-head {{
      display: flex; align-items: center; justify-content: space-between;
      padding: 2px 6px 8px; margin-bottom: 6px; border-bottom: 1px dashed var(--border);
      font-size: 12px; font-weight: 800; color: var(--ink-2);
    }}
    .ft-item {{
      width: 100%; appearance: none; border: 1px solid transparent; background: transparent;
      color: var(--ink-2); font-family: inherit; font-size: 12.6px; font-weight: 700;
      padding: 7px 8px; padding-left: calc(8px + var(--depth, 0) * 14px);
      border-radius: 9px; cursor: pointer; text-align: left;
      display: flex; align-items: center; justify-content: space-between; gap: 6px;
      transition: all 0.12s ease; margin-bottom: 2px;
    }}
    .ft-item:hover {{ background: var(--surface-2); color: var(--ink); }}
    .ft-item.active {{ background: var(--ink); color: var(--surface); }}
    .ft-label {{ min-width: 0; overflow: hidden; text-overflow: ellipsis; white-space: nowrap; display: flex; align-items: center; gap: 6px; }}
    .ft-hint {{ font-size: 10.2px; opacity: 0.68; font-weight: 600; }}
    .ft-cnt {{
      flex-shrink: 0; font-family: var(--font-mono); font-size: 10.6px; font-weight: 800;
      padding: 1px 6px; border-radius: 999px; background: var(--surface-3); color: var(--ink-2);
    }}
    .ft-item.active .ft-cnt {{ background: rgba(255,255,255,0.22); color: inherit; }}

    .crumb-bar {{
      display: flex; align-items: center; justify-content: space-between; gap: 10px; flex-wrap: wrap;
      padding: 10px 14px; border-radius: 13px; background: var(--surface);
      border: 1px solid var(--border); box-shadow: var(--shadow-sm); margin-bottom: 12px;
    }}
    .crumbs {{ display: flex; align-items: center; gap: 4px; flex-wrap: wrap; font-size: 12.8px; font-weight: 700; }}
    .crumb-btn {{
      border: 0; background: transparent; color: var(--accent); font-family: inherit;
      font-size: 12.8px; font-weight: 800; padding: 3px 6px; border-radius: 6px; cursor: pointer;
    }}
    .crumb-btn:hover {{ background: var(--accent-soft); }}
    .crumb-btn.current {{ color: var(--ink); cursor: default; }}
    .crumb-btn.current:hover {{ background: transparent; }}
    .crumb-sep {{ color: var(--ink-3); font-size: 12px; }}

    .file-filter-bar {{
      display: flex; align-items: center; justify-content: space-between; gap: 10px; flex-wrap: wrap;
      margin-bottom: 12px;
    }}
    .type-chips {{ display: flex; gap: 6px; flex-wrap: wrap; }}
    .type-chip {{
      border: 1px solid var(--border-strong); background: var(--surface); color: var(--ink-2);
      font-family: inherit; font-size: 11.8px; font-weight: 700; padding: 4px 10px;
      border-radius: 999px; cursor: pointer;
    }}
    .type-chip.active {{ background: var(--ink); color: var(--surface); border-color: var(--ink); }}

    .drop-zone {{
      border: 2px dashed var(--border-strong); border-radius: 14px;
      background: color-mix(in srgb, var(--surface-2) 65%, var(--surface));
      padding: 16px 18px; text-align: center; cursor: pointer;
      transition: border-color 0.16s ease, background 0.16s ease;
      margin-bottom: 12px;
    }}
    .drop-zone:hover, .drop-zone.is-dragover {{
      border-color: var(--warm); background: var(--warm-soft);
    }}
    .drop-zone-title {{ font-size: 13.4px; font-weight: 800; color: var(--ink); }}
    .drop-zone-sub {{ font-size: 11.8px; color: var(--ink-3); margin-top: 4px; }}
    .upload-prog {{
      display: none; margin-bottom: 12px; padding: 10px 13px; border-radius: 11px;
      background: var(--accent-soft); border: 1px solid color-mix(in srgb, var(--accent) 30%, transparent);
      font-size: 12.4px; font-weight: 700; color: var(--accent);
    }}
    .upload-prog.show {{ display: block; }}
    .upload-prog-track {{ height: 6px; border-radius: 999px; background: rgba(61, 90, 128, 0.18); overflow: hidden; margin-top: 6px; }}
    .upload-prog-fill {{ height: 100%; background: var(--accent); width: 0%; transition: width 0.2s ease; }}

    .subfolder-grid {{
      display: grid; grid-template-columns: repeat(auto-fill, minmax(175px, 1fr));
      gap: 9px; margin-bottom: 12px;
    }}
    .subfolder-card {{
      display: flex; align-items: center; gap: 9px; padding: 10px 12px;
      border-radius: 11px; background: var(--surface-2); border: 1px solid var(--border);
      cursor: pointer; text-align: left; font-family: inherit; color: var(--ink);
      transition: all 0.14s ease;
    }}
    .subfolder-card:hover {{ border-color: var(--warm); background: var(--warm-soft); transform: translateY(-1px); }}
    .sf-icon {{ font-size: 19px; flex-shrink: 0; }}
    .sf-name {{ font-size: 13px; font-weight: 800; overflow: hidden; text-overflow: ellipsis; white-space: nowrap; }}
    .sf-cnt {{ font-size: 11px; color: var(--ink-3); }}

    .file-row {{
      display: flex; align-items: center; justify-content: space-between; gap: 12px;
      padding: 10px 13px; border-radius: 12px; background: var(--surface-2);
      border: 1px solid var(--border); margin-bottom: 8px; flex-wrap: wrap;
    }}
    .file-row:hover {{ border-color: var(--border-strong); }}
    .file-icon-box {{
      width: 38px; height: 38px; border-radius: 10px; display: grid; place-items: center;
      font-size: 11px; font-weight: 900; font-family: var(--font-mono); flex-shrink: 0;
      border: 1px solid var(--border);
    }}
    .fi-pdf {{ background: #fde8e8; color: #b42318; border-color: #f3c4c4; }}
    .fi-doc {{ background: #e8f0fe; color: #1d4ed8; border-color: #c5d9fc; }}
    .fi-sheet {{ background: #e5f5ec; color: #157347; border-color: #bce3ce; }}
    .fi-img {{ background: #f3e8ff; color: #7e22ce; border-color: #dec7f8; }}
    .fi-zip {{ background: #fef3c7; color: #a16207; border-color: #f3dba0; }}
    .fi-other {{ background: var(--surface); color: var(--ink-2); }}
    .file-info {{ min-width: 190px; flex: 1; }}
    .file-name {{ font-size: 13.4px; font-weight: 800; word-break: break-all; }}
    .file-meta {{ font-size: 11.4px; color: var(--ink-3); margin-top: 3px; display: flex; gap: 7px; flex-wrap: wrap; align-items: center; }}
    .file-actions {{ display: inline-flex; gap: 5px; flex-wrap: wrap; align-items: center; }}

    .preview-media-stage {{
      display: flex; align-items: center; justify-content: center;
      min-height: 320px; border-radius: 12px; border: 1px solid var(--border-strong);
      background: var(--surface-2); overflow: hidden; padding: 12px;
    }}
    .preview-media-stage img {{ max-width: 100%; max-height: 70vh; object-fit: contain; border-radius: 8px; box-shadow: var(--shadow-md); }}
    .preview-media-stage iframe {{ width: 100%; height: 72vh; border: 0; border-radius: 8px; background: #fff; }}
    .preview-media-stage pre {{
      width: 100%; max-height: 70vh; overflow: auto; margin: 0; padding: 14px;
      border-radius: 8px; background: var(--surface); border: 1px solid var(--border);
      font-family: var(--font-mono); font-size: 12.2px; line-height: 1.58; white-space: pre-wrap; word-break: break-word;
    }}

    @media (max-width: 900px) {{
      .files-layout {{ grid-template-columns: 1fr; }}
      .folder-tree {{ max-height: 220px; }}
    }}

    @media (max-width: 1020px) {{
      .kpi-grid {{ grid-template-columns: repeat(2, minmax(0, 1fr)); }}
      .split-2 {{ grid-template-columns: 1fr; }}
    }}
    @media (max-width: 820px) {{
      .studio-body {{ grid-template-columns: 1fr; padding: 12px 12px 36px; }}
      .studio-nav {{ position: static; flex-direction: row; overflow-x: auto; gap: 6px; padding: 8px; }}
      .nav-btn {{ white-space: nowrap; flex-shrink: 0; padding: 7px 11px; }}
      .nav-sep, .nav-meta {{ display: none; }}
      .form-grid {{ grid-template-columns: 1fr; }}
      .sandbox-iframe {{ height: 520px; }}
    }}
  </style>
</head>
<body>
  <!-- ===== FULL-SCREEN PASSWORD GATE ===== -->
  <section class="auth-screen" id="authGateScreen" aria-label="管理员登录验证">
    <main class="auth-card">
      <div class="auth-emblem" aria-hidden="true">🧪</div>
      <span class="pill pill-warn">🔒 内部管理与预发测试工作室</span>
      <h1>管理员口令验证</h1>
      <p class="auth-desc">这里是 <strong>TGU 自动化 · 科学抱佛脚</strong> 的独立后台。<br/>新课程与门户界面均在此先完成沙盒内测，确认无误后再一键推至正式对外站。</p>
      <form id="loginForm" autocomplete="off">
        <div class="pw-wrap">
          <input id="loginPwInput" type="password" placeholder="请输入管理员口令" required autofocus />
          <button type="button" class="pw-toggle" id="loginToggleBtn">显示</button>
        </div>
        <button type="submit" class="btn btn-primary" id="loginSubmitBtn" style="width:100%;height:42px;margin-top:13px;font-size:14px;">验证并进入工作室</button>
        <div class="banner banner-err" id="loginErrBanner" role="status"></div>
      </form>
      <div class="auth-foot">
        <a href="../">← 返回正式书桌门户</a>
        <span>PBKDF2-SHA256 本地校验</span>
      </div>
    </main>
  </section>

  <!-- ===== AUTHENTICATED ADMIN & STAGING STUDIO ===== -->
  <div class="studio-shell" id="studioShell">
    <header class="studio-topbar">
      <div class="studio-topbar-inner">
        <div class="tb-brand">
          <div class="tb-icon" aria-hidden="true">🧪</div>
          <div>
            <div class="tb-title">管理员测试与发布工作室</div>
            <div class="tb-sub">TGU_AUTOMATION_Speedrun · /admin/</div>
          </div>
        </div>
        <div class="tb-actions">
          <span class="pill" id="globalSyncPill">⚪ 等待同步</span>
          <button type="button" class="btn btn-sm btn-primary" id="refreshAllBtn">🔄 刷新全部状态</button>
          <button type="button" class="btn btn-sm" id="themeToggleBtn" title="切换日间/夜间">🌙 夜间</button>
          <a class="btn btn-sm" href="../" target="_blank" rel="noopener">打开正式站 ↗</a>
          <button type="button" class="btn btn-sm btn-danger" id="topLogoutBtn">🔒 锁定退出</button>
        </div>
      </div>
    </header>

    <div class="studio-body">
      <nav class="studio-nav" aria-label="后台导航">
        <button type="button" class="nav-btn active" data-pane="overview">📊 总览与动态</button>
        <button type="button" class="nav-btn" data-pane="books">📚 书目上下架与测试</button>
        <button type="button" class="nav-btn" data-pane="files">📁 资料与文件库</button>
        <button type="button" class="nav-btn" data-pane="ui-staging">🧪 门户界面内部测试沙盒</button>
        <button type="button" class="nav-btn" data-pane="diag">🩺 全站诊断与缓存工具</button>
        <hr class="nav-sep" />
        <button type="button" class="nav-btn" data-pane="password">🔐 管理员口令管理</button>
        <button type="button" class="nav-btn" data-pane="settings">☁️ 仓库连接与 Token</button>
        <hr class="nav-sep" />
        <div class="nav-meta">
          <div>正式库：<span class="mono">Speedrun</span></div>
          <div>缓冲库：<span class="mono" id="navVaultName">Vault</span></div>
          <div style="margin-top:4px;"><a href="{skill_url}" target="_blank" rel="noopener">Skill 制作规范 ↗</a></div>
        </div>
      </nav>

      <main class="studio-main">
        <!-- 1. OVERVIEW -->
        <section class="pane active" id="pane-overview">
          <div class="pane-head">
            <div>
              <h2>总览与发布动态</h2>
              <p>实时掌握正式站书目、私有缓冲库待测课程、门户预发界面与 GitHub Actions 部署记录。</p>
            </div>
            <div style="display:flex;gap:8px;flex-wrap:wrap;">
              <button type="button" class="btn btn-sm" data-goto-pane="books">📚 去测试 / 上架书目</button>
              <button type="button" class="btn btn-sm" data-goto-pane="files">📁 打开资料文件库</button>
              <button type="button" class="btn btn-sm btn-warm" data-goto-pane="ui-staging">🧪 打开界面沙盒</button>
            </div>
          </div>

          <div class="kpi-grid">
            <div class="kpi-card">
              <div class="kpi-lbl">🟢 正式站已上架</div>
              <div class="kpi-val" id="kpiPubCount">—</div>
              <div class="kpi-sub" id="kpiPubSub">Public courses.json</div>
            </div>
            <div class="kpi-card">
              <div class="kpi-lbl">🔒 私有库待上架</div>
              <div class="kpi-val" id="kpiVaultPending">—</div>
              <div class="kpi-sub" id="kpiVaultSub">需连接 Token 读取</div>
            </div>
            <div class="kpi-card">
              <div class="kpi-lbl">🧪 界面预发状态</div>
              <div class="kpi-val" id="kpiUiParity" style="font-size:20px;padding-top:4px;">—</div>
              <div class="kpi-sub" id="kpiUiSub">portal-staging vs main</div>
            </div>
            <div class="kpi-card">
              <div class="kpi-lbl">🌐 最新 Deploy Pages</div>
              <div class="kpi-val" id="kpiDeployStatus" style="font-size:20px;padding-top:4px;">—</div>
              <div class="kpi-sub" id="kpiDeploySub">等待查询 Actions</div>
            </div>
          </div>

          <div class="card">
            <div class="card-head">
              <h3 class="card-title">⚡ 工作流推荐流程</h3>
              <span class="pill pill-accent">Staging → Production</span>
            </div>
            <div style="display:grid;grid-template-columns:repeat(auto-fit,minmax(220px,1fr));gap:10px;font-size:12.6px;color:var(--ink-2);">
              <div style="padding:11px 13px;border-radius:11px;background:var(--surface-2);border:1px solid var(--border);">
                <strong style="color:var(--ink);">1. 新书先入私有库</strong>
                <div style="margin-top:4px;">将新课分支推送至私有 Vault，在「书目上下架与测试」打开沙盒内测。</div>
              </div>
              <div style="padding:11px 13px;border-radius:11px;background:var(--surface-2);border:1px solid var(--border);">
                <strong style="color:var(--ink);">2. 界面先推预发分支</strong>
                <div style="margin-top:4px;">门户改动先推至 Vault 的 <code>portal-staging</code>，在「界面沙盒」多端核验。</div>
              </div>
              <div style="padding:11px 13px;border-radius:11px;background:var(--surface-2);border:1px solid var(--border);">
                <strong style="color:var(--ink);">3. 一键推向正式对外站</strong>
                <div style="margin-top:4px;">测试确认无误后点击发布，自动触发云端工作流并实时跟踪部署结果。</div>
              </div>
            </div>
          </div>

          <div class="card">
            <div class="card-head">
              <h3 class="card-title">🧾 最近云端工作流记录（Actions）</h3>
              <a class="btn btn-xs" href="{repo_url}/actions" target="_blank" rel="noopener">查看全部 ↗</a>
            </div>
            <div class="table-wrap">
              <table class="tbl">
                <thead>
                  <tr>
                    <th>工作流</th>
                    <th>状态</th>
                    <th>提交 / 触发说明</th>
                    <th>时间</th>
                    <th>日志</th>
                  </tr>
                </thead>
                <tbody id="actionsLogBody">
                  <tr><td colspan="5" style="text-align:center;color:var(--ink-3);padding:18px;">正在等待拉取 Actions 记录…</td></tr>
                </tbody>
              </table>
            </div>
          </div>
        </section>

        <!-- 2. BOOKS & SHELF MANAGEMENT -->
        <section class="pane" id="pane-books">
          <div class="pane-head">
            <div>
              <h2>书目上下架与测试</h2>
              <p>对比正式库与私有缓冲库各分支 HEAD SHA，支持嵌入式沙盒内测、新标签预览、同步更新、一键上架/下架与元信息编辑。</p>
            </div>
            <button type="button" class="btn btn-sm" id="booksReloadBtn">🔄 刷新书目对比</button>
          </div>

          <div class="banner banner-info" id="shelfWfBanner"></div>
          <div class="banner banner-ok" id="booksOkBanner"></div>
          <div class="banner banner-err" id="booksErrBanner"></div>

          <div class="card">
            <div class="card-head">
              <h3 class="card-title">🟢 已上架书目（正式站公开可见）</h3>
              <span class="pill pill-ok" id="booksPubCount">0 本</span>
            </div>
            <div id="publishedBooksList"></div>
          </div>

          <div class="card card-dashed">
            <div class="card-head">
              <h3 class="card-title">🔒 私有缓冲库 · 未上架 / 待测书目</h3>
              <span class="pill pill-warn" id="booksVaultCount">未连接</span>
            </div>
            <div id="vaultPendingList"></div>
          </div>

          <div class="card">
            <details class="fold" id="metaEditorFold">
              <summary>
                <span>📝 在线编辑私有库 <code>vault_courses.json</code> 元信息（登记新书 / 改版本号与简介）</span>
                <span class="pill">展开 / 收起 ▾</span>
              </summary>
              <p style="margin:0 0 12px;font-size:12.4px;color:var(--ink-2);">可直接修改现有课程的标题、简介、版本号、分类、关键词、统计数字或登记新课程分支，提交后立即写入私有缓冲库 <code>main/vault_courses.json</code>。</p>
              <div style="display:flex;align-items:center;gap:8px;flex-wrap:wrap;margin-bottom:12px;">
                <select class="select" id="metaCourseSelect" style="max-width:300px;"></select>
                <button type="button" class="btn btn-sm" id="metaNewBtn">+ 新建课程登记</button>
              </div>
              <form id="metaEditForm">
                <div class="form-grid">
                  <div class="field"><label>slug / 课程代号（必填，小写字母数字）</label><input class="input mono" id="mSlug" required /></div>
                  <div class="field"><label>分支名 branch（留空同 slug）</label><input class="input mono" id="mBranch" /></div>
                  <div class="field"><label>课程标题 title</label><input class="input" id="mTitle" required /></div>
                  <div class="field"><label>版本号 version</label><input class="input mono" id="mVersion" placeholder="v1.0.0" /></div>
                  <div class="field"><label>分类 / tag</label><input class="input" id="mTag" placeholder="专业课 / 公共必修" /></div>
                  <div class="field"><label>主题色 accent</label><input class="input mono" id="mAccent" placeholder="#2563eb" /></div>
                  <div class="field"><label>图标文字 icon</label><input class="input" id="mIcon" placeholder="ICN" /></div>
                  <div class="field"><label>离线下载文件名 downloadName</label><input class="input" id="mDownloadName" placeholder="课程期末复习指南.html" /></div>
                  <div class="field full"><label>简介 subtitle</label><textarea class="textarea" id="mSubtitle"></textarea></div>
                  <div class="field full"><label>关键词 keywords（用中文或英文逗号分隔）</label><input class="input" id="mKeywords" placeholder="CAN总线, CRC计算, OSI七层" /></div>
                  <div class="field"><label>章节数 chapters</label><input class="input" id="mChapters" type="number" min="0" /></div>
                  <div class="field"><label>卡片数 cards</label><input class="input" id="mCards" type="number" min="0" /></div>
                  <div class="field"><label>题目数 quizzes</label><input class="input" id="mQuizzes" type="number" min="0" /></div>
                  <div class="field"><label>闪卡数 flashcards</label><input class="input" id="mFlashcards" type="number" min="0" /></div>
                  <div class="field full"><label>本地存储键 storage.key（可选，用于门户汇总进度）</label><input class="input mono" id="mStorageKey" placeholder="my_course_state_v1" /></div>
                </div>
                <div style="display:flex;gap:8px;flex-wrap:wrap;margin-top:12px;">
                  <button type="submit" class="btn btn-primary" id="metaSaveBtn">💾 保存并提交至私有库 vault_courses.json</button>
                  <button type="button" class="btn btn-danger" id="metaDeleteBtn" style="display:none;">删除此登记项</button>
                </div>
              </form>
              <div class="banner banner-ok" id="metaOkBanner"></div>
              <div class="banner banner-err" id="metaErrBanner"></div>
            </details>
          </div>
        </section>

        <!-- 2.5 PRIVATE FILES & FOLDER LIBRARY -->
        <section class="pane" id="pane-files">
          <div class="pane-head">
            <div>
              <h2>资料与文件库（私有库 <code>assets</code> 分支）</h2>
              <p>按课程与类别建立文件夹（如 <code>icn/实验报告/</code>），支持上传 PDF、DOCX、PPTX、XLSX、PNG/JPG、Markdown、ZIP 等资料，永不对外公开。</p>
            </div>
            <div style="display:flex;gap:8px;flex-wrap:wrap;">
              <button type="button" class="btn btn-sm btn-primary" id="newFolderBtn">+ 新建文件夹</button>
              <button type="button" class="btn btn-sm" id="refreshFilesBtn">🔄 刷新文件树</button>
            </div>
          </div>

          <div class="banner banner-ok" id="filesOkBanner"></div>
          <div class="banner banner-err" id="filesErrBanner"></div>

          <div class="files-layout">
            <aside class="folder-tree" aria-label="文件夹目录">
              <div class="folder-tree-head">
                <span>📂 文件夹目录</span>
                <span class="mono" id="filesTotalBadge">0 个</span>
              </div>
              <div id="folderTreeList">
                <div class="empty-state" style="padding:14px 10px;font-size:12px;">等待加载目录…</div>
              </div>
            </aside>

            <div style="min-width:0;">
              <div class="crumb-bar">
                <div class="crumbs" id="filesBreadcrumb">
                  <button type="button" class="crumb-btn current" data-nav-folder="">全部资料</button>
                </div>
                <div style="display:flex;gap:6px;flex-wrap:wrap;">
                  <button type="button" class="btn btn-xs btn-primary" id="uploadTriggerBtn">⬆️ 上传到此文件夹</button>
                  <button type="button" class="btn btn-xs btn-danger" id="deleteFolderBtn" style="display:none;">🗑️ 删除空文件夹</button>
                </div>
              </div>

              <div class="file-filter-bar">
                <input type="search" class="input" id="fileSearchInput" placeholder="全局搜索文件名或路径（如 实验一、CAN、pdf）..." style="max-width:340px;" />
                <div class="type-chips" id="fileTypeChips">
                  <button type="button" class="type-chip active" data-ftype="all">全部</button>
                  <button type="button" class="type-chip" data-ftype="pdf">PDF</button>
                  <button type="button" class="type-chip" data-ftype="doc">文档/表格</button>
                  <button type="button" class="type-chip" data-ftype="img">图片</button>
                  <button type="button" class="type-chip" data-ftype="other">其他</button>
                </div>
              </div>

              <div class="drop-zone" id="fileDropZone" role="button" tabindex="0" aria-label="点击或拖拽文件到此上传">
                <input type="file" id="fileUploadInput" multiple accept=".pdf,.doc,.docx,.ppt,.pptx,.xls,.xlsx,.png,.jpg,.jpeg,.webp,.gif,.svg,.md,.txt,.csv,.json,.zip,.rar,.7z" style="display:none;" />
                <div class="drop-zone-title" id="dropZoneTitle">📤 点击选择或拖拽多个文件到此上传</div>
                <div class="drop-zone-sub" id="dropZoneSub">支持 PDF、DOCX、PPTX、XLSX、PNG、JPG、SVG、MD、TXT、ZIP（单文件上限 25 MB，串行安全提交）</div>
              </div>

              <div class="upload-prog" id="uploadProgressBox">
                <div id="uploadProgressText">准备上传…</div>
                <div class="upload-prog-track"><div class="upload-prog-fill" id="uploadProgressFill"></div></div>
              </div>

              <div class="card" style="padding:14px 16px;">
                <div id="subfoldersMount"></div>
                <div id="filesListMount">
                  <div class="empty-state">切换至此页面或点击「刷新文件树」加载私有库 <code>assets</code> 分支内容。</div>
                </div>
              </div>
            </div>
          </div>
        </section>

        <!-- 3. UI STAGING SANDBOX -->
        <section class="pane" id="pane-ui-staging">
          <div class="pane-head">
            <div>
              <h2>门户界面内部测试沙盒</h2>
              <p>先将门户界面改动推送至私有库 <code>portal-staging</code> 分支，在此多尺寸沙盒内测通过后，再一键发布或回滚正式对外网站。</p>
            </div>
            <button type="button" class="btn btn-sm" id="uiRefreshBtn">🔄 刷新版本对比</button>
          </div>

          <div class="split-2">
            <div class="card card-dashed" style="margin-bottom:0;">
              <div class="card-head">
                <h3 class="card-title">🧪 预发测试版（Private Vault）</h3>
                <span class="pill pill-warn" id="stagingBranchPill">portal-staging</span>
              </div>
              <div id="stagingMetaBox" style="font-size:12.6px;color:var(--ink-2);line-height:1.65;">
                连接 Token 后自动读取 <code>staging_meta.json</code> 与最新提交。
              </div>
            </div>
            <div class="card" style="margin-bottom:0;">
              <div class="card-head">
                <h3 class="card-title">🌐 当前正式站（Public main）</h3>
                <span class="pill pill-ok">scripts/build_portal.py</span>
              </div>
              <div id="prodMetaBox" style="font-size:12.6px;color:var(--ink-2);line-height:1.65;">
                正在读取正式站 <code>main</code> 分支最近一次门户代码提交…
              </div>
            </div>
          </div>

          <div class="card">
            <div style="display:flex;align-items:center;justify-content:space-between;gap:10px;flex-wrap:wrap;">
              <div style="display:flex;align-items:center;gap:8px;flex-wrap:wrap;">
                <button type="button" class="btn btn-primary" id="loadStagingPreviewBtn">🔄 载入测试版首页</button>
                <button type="button" class="btn" id="openStagingNewTabBtn" disabled>↗ 新标签打开测试版</button>
              </div>
              <button type="button" class="btn btn-warm" id="promoteUiBtn">🚀 推送界面更新到正式对外网站</button>
            </div>
            <div class="banner banner-info" id="uiWfBanner"></div>
            <div class="banner banner-ok" id="uiOkBanner"></div>
            <div class="banner banner-err" id="uiErrBanner"></div>

            <div class="sandbox-shell">
              <div class="sandbox-bar">
                <span style="font-size:12px;font-weight:800;color:var(--ink-2);" id="uiSandboxStatus">沙盒待命 · 点击上方「载入测试版首页」</span>
                <div class="vp-group" data-vp-target="uiSandboxFrame">
                  <button type="button" class="active" data-vp="100%">🖥️ 桌面 100%</button>
                  <button type="button" data-vp="768px">📱 平板 768px</button>
                  <button type="button" data-vp="390px">📲 手机 390px</button>
                </div>
              </div>
              <div class="sandbox-stage">
                <iframe id="uiSandboxFrame" class="sandbox-iframe" title="门户预发界面沙盒预览" sandbox="allow-scripts allow-same-origin allow-forms allow-popups allow-downloads"></iframe>
              </div>
            </div>
            <div style="margin-top:8px;font-size:11.6px;color:var(--ink-3);">提示：沙盒内展示的是私有库 <code>portal-staging/staging_index.html</code> 的独立单文件快照，界面交互、昼夜开关、拖拽布局、木鱼与弹窗均可完整测试；跨页课程跳转请回书目列表打开。</div>
          </div>

          <div class="card">
            <div class="card-head">
              <h3 class="card-title">⏪ 回滚正式站界面</h3>
              <span class="pill">最近 6 次门户代码提交</span>
            </div>
            <div id="rollbackHistoryList">
              <div class="empty-state">点击上方「刷新版本对比」加载 <code>scripts/build_portal.py</code> 历史提交。</div>
            </div>
          </div>
        </section>

        <!-- 4. DIAGNOSTICS & LOCAL STORAGE -->
        <section class="pane" id="pane-diag">
          <div class="pane-head">
            <div>
              <h2>全站诊断与缓存工具</h2>
              <p>一键检测正式站各路径 HTTP 可达性、工作流配置与本地浏览器各课程进度占用。</p>
            </div>
            <button type="button" class="btn btn-sm btn-primary" id="runDiagBtn">▶ 运行全站体检</button>
          </div>

          <div class="card">
            <div class="card-head">
              <h3 class="card-title">🩺 线上端点与工作流健康检查</h3>
              <span class="pill" id="diagSummaryPill">待运行</span>
            </div>
            <div class="table-wrap">
              <table class="tbl">
                <thead>
                  <tr><th>检查项</th><th>目标</th><th>结果</th><th>说明</th></tr>
                </thead>
                <tbody id="diagTableBody">
                  <tr><td colspan="4" style="text-align:center;color:var(--ink-3);padding:16px;">点击右上角「运行全站体检」开始检测。</td></tr>
                </tbody>
              </table>
            </div>
          </div>

          <div class="card">
            <div class="card-head">
              <h3 class="card-title">💾 本地浏览器学习数据（localStorage）</h3>
              <button type="button" class="btn btn-sm btn-primary" id="exportLocalDataBtn">💾 一键导出全部本地数据 (.json)</button>
            </div>
            <div class="table-wrap">
              <table class="tbl">
                <thead>
                  <tr><th>科目 / 键名</th><th>storage key</th><th>占用大小</th><th>状态</th></tr>
                </thead>
                <tbody id="storageTableBody"></tbody>
              </table>
            </div>
          </div>
        </section>

        <!-- 5. PASSWORD MANAGEMENT -->
        <section class="pane" id="pane-password">
          <div class="pane-head">
            <div>
              <h2>管理员口令管理</h2>
              <p>仅生成随机盐 <code>PBKDF2-SHA256</code>（200,000 次迭代）校验摘要，<strong>永不保存或上传明文口令</strong>。</p>
            </div>
          </div>
          <div class="card" style="max-width:640px;">
            <form id="changePwForm" autocomplete="off">
              <div class="field" style="margin-bottom:10px;"><label for="curPwInput">当前口令</label><input class="input" id="curPwInput" type="password" required /></div>
              <div class="field" style="margin-bottom:10px;"><label for="newPwInput">新口令（至少 6 位）</label><input class="input" id="newPwInput" type="password" minlength="6" required /></div>
              <div class="field" style="margin-bottom:14px;"><label for="cfPwInput">确认新口令</label><input class="input" id="cfPwInput" type="password" minlength="6" required /></div>
              <div style="display:flex;flex-wrap:wrap;gap:8px;">
                <button type="submit" class="btn btn-primary">💾 生成并应用新口令</button>
                <button type="button" class="btn" id="syncAuthBtn">🚀 同步新密码到全站 (admin_auth.json)</button>
                <button type="button" class="btn" id="copyAuthBtn">📋 复制 admin_auth.json</button>
                <button type="button" class="btn btn-ghost" id="resetAuthBtn">↺ 恢复仓库默认密码</button>
              </div>
            </form>
            <div class="banner banner-ok" id="pwOkBanner"></div>
            <div class="banner banner-err" id="pwErrBanner"></div>
          </div>
        </section>

        <!-- 6. REPO & TOKEN SETTINGS -->
        <section class="pane" id="pane-settings">
          <div class="pane-head">
            <div>
              <h2>仓库连接与 Token</h2>
              <p>Token 仅保存在当前浏览器，绝不会提交至任何仓库或包含在学习数据备份中。</p>
            </div>
          </div>
          <div class="card" style="max-width:680px;">
            <p style="margin:0 0 12px;font-size:12.6px;color:var(--ink-2);line-height:1.6;">
              请填入 Fine-Grained Personal Access Token，授权范围勾选公开库 <code>TGU_AUTOMATION_Speedrun</code> 与私有缓冲库两个仓库，权限需包含 <code>Contents: Read and write</code> 与 <code>Actions: Read and write</code>。
            </p>
            <div class="form-grid">
              <div class="field">
                <label for="vaultRepoInput">私有缓冲仓库（owner/repo）</label>
                <input class="input mono" id="vaultRepoInput" placeholder="Luminescence114/TGU_AUTOMATION_Vault" />
              </div>
              <div class="field">
                <label for="stagingBranchInput">界面预发分支名</label>
                <input class="input mono" id="stagingBranchInput" placeholder="portal-staging" />
              </div>
              <div class="field full">
                <label for="ghTokenInput">GitHub Fine-Grained Token</label>
                <input class="input mono" id="ghTokenInput" type="password" placeholder="github_pat_..." />
              </div>
            </div>
            <label style="display:flex;align-items:center;gap:8px;font-size:12.4px;color:var(--ink-2);margin:12px 0;cursor:pointer;">
              <input type="checkbox" id="persistTokenChk" />
              <span>在本设备浏览器记住此 Token（不勾选则仅当前标签页有效，关闭即销毁）</span>
            </label>
            <div style="display:flex;flex-wrap:wrap;gap:8px;">
              <button type="button" class="btn btn-primary" id="saveSettingsBtn">💾 保存设置</button>
              <button type="button" class="btn" id="testAllConnBtn">🔍 全面测试连接</button>
              <button type="button" class="btn btn-ghost" id="clearTokenBtn">清除 Token</button>
            </div>
            <div id="connCheckResult" style="margin-top:12px;"></div>
            <div class="banner banner-ok" id="settingsOkBanner"></div>
            <div class="banner banner-err" id="settingsErrBanner"></div>
            <hr style="border:0;border-top:1px dashed var(--border);margin:18px 0 14px;" />
            <div style="font-size:12px;color:var(--ink-3);margin-bottom:12px;line-height:1.58;">
              云端一键上下架、界面发布与回滚均需在公开仓库 <strong>Settings → Secrets and variables → Actions</strong> 配置同名 Secret：<code>VAULT_SYNC_TOKEN</code>。
            </div>
            <button type="button" class="btn btn-warm" id="settingsLogoutBtn" style="width:100%;">🔒 锁定并退出管理员模式</button>
          </div>
        </section>
      </main>
    </div>
  </div>

  <!-- ===== EMBEDDED COURSE SANDBOX MODAL ===== -->
  <div class="modal-bg" id="courseSandboxModal" role="dialog" aria-modal="true" aria-label="课程沙盒内测">
    <div class="modal-card wide">
      <div class="card-head" style="margin-bottom:10px;">
        <div>
          <h3 id="csTitle" style="margin:0;">课程沙盒内测</h3>
          <div style="font-size:11.8px;color:var(--ink-3);" id="csSub">从私有缓冲库拉取并本地渲染</div>
        </div>
        <div style="display:flex;align-items:center;gap:8px;flex-wrap:wrap;">
          <div class="vp-group" data-vp-target="csFrame">
            <button type="button" class="active" data-vp="100%">🖥️ 桌面</button>
            <button type="button" data-vp="768px">📱 平板</button>
            <button type="button" data-vp="390px">📲 手机</button>
          </div>
          <button type="button" class="btn btn-sm" id="csOpenTabBtn" disabled>↗ 新标签</button>
          <button type="button" class="btn btn-sm" id="csCloseBtn">✕ 关闭</button>
        </div>
      </div>
      <div class="sandbox-stage" style="padding:10px;min-height:460px;border-radius:12px;border:1px solid var(--border-strong);background:var(--surface-3);">
        <iframe id="csFrame" class="sandbox-iframe" style="height:72vh;" title="课程预览沙盒" sandbox="allow-scripts allow-same-origin allow-forms allow-popups allow-downloads"></iframe>
      </div>
    </div>
  </div>

  <!-- ===== NEW FOLDER MODAL ===== -->
  <div class="modal-bg" id="newFolderModal" role="dialog" aria-modal="true" aria-label="新建文件夹">
    <div class="modal-card">
      <h3>📁 新建文件夹</h3>
      <p>在私有库 <code>assets</code> 分支下创建分类文件夹（支持多级路径，如 <code>实验报告/第1次</code>）。</p>
      <div class="field" style="margin-bottom:10px;">
        <label>快速选择上级前缀</label>
        <div id="nfQuickPrefixes" style="display:flex;flex-wrap:wrap;gap:6px;"></div>
      </div>
      <form id="newFolderForm" autocomplete="off">
        <div class="field" style="margin-bottom:10px;">
          <label for="nfParentInput">上级路径（留空表示根目录）</label>
          <input class="input mono" id="nfParentInput" placeholder="如 icn 或 icn/实验报告" />
        </div>
        <div class="field">
          <label for="nfNameInput">新文件夹名称</label>
          <input class="input" id="nfNameInput" placeholder="如 实验报告 或 2026真题" required />
        </div>
        <div class="modal-actions">
          <button type="button" class="btn" id="nfCancelBtn">取消</button>
          <button type="submit" class="btn btn-primary" id="nfSubmitBtn">创建文件夹</button>
        </div>
      </form>
    </div>
  </div>

  <!-- ===== MOVE FILE MODAL ===== -->
  <div class="modal-bg" id="moveFileModal" role="dialog" aria-modal="true" aria-label="移动文件">
    <div class="modal-card">
      <h3>📂 移动文件</h3>
      <p id="mvSourceText" style="word-break:break-all;"></p>
      <form id="moveFileForm" autocomplete="off">
        <div class="field" style="margin-bottom:10px;">
          <label for="mvFolderSelect">选择已有目标文件夹</label>
          <select class="select" id="mvFolderSelect"></select>
        </div>
        <div class="field">
          <label for="mvCustomInput">或输入新目标路径（填写后优先使用，留空则用上方下拉项）</label>
          <input class="input mono" id="mvCustomInput" placeholder="如 icn/实验报告/最终版" />
        </div>
        <div class="modal-actions">
          <button type="button" class="btn" id="mvCancelBtn">取消</button>
          <button type="submit" class="btn btn-primary" id="mvSubmitBtn">确认移动</button>
        </div>
      </form>
    </div>
  </div>

  <!-- ===== FILE PREVIEW MODAL ===== -->
  <div class="modal-bg" id="filePreviewModal" role="dialog" aria-modal="true" aria-label="文件预览">
    <div class="modal-card wide">
      <div class="card-head" style="margin-bottom:10px;">
        <div style="min-width:0;">
          <h3 id="fpTitle" style="margin:0;word-break:break-all;">文件预览</h3>
          <div style="font-size:11.8px;color:var(--ink-3);" id="fpMeta">—</div>
        </div>
        <div style="display:flex;align-items:center;gap:8px;flex-wrap:wrap;">
          <button type="button" class="btn btn-sm" id="fpOpenTabBtn" style="display:none;">↗ 新标签打开</button>
          <button type="button" class="btn btn-sm btn-primary" id="fpDownloadBtn">⬇️ 下载原文件</button>
          <button type="button" class="btn btn-sm" id="fpCloseBtn">✕ 关闭</button>
        </div>
      </div>
      <div class="preview-media-stage" id="filePreviewBody">
        <span style="color:var(--ink-3);font-size:13px;">正在读取文件…</span>
      </div>
    </div>
  </div>

  <!-- ===== IN-PAGE CONFIRM MODAL (replaces native confirm()) ===== -->
  <div class="modal-bg" id="confirmModal" role="dialog" aria-modal="true" aria-label="操作确认">
    <div class="modal-card">
      <h3 id="confirmTitle">确认操作</h3>
      <p id="confirmBody"></p>
      <div class="modal-actions">
        <button type="button" class="btn" id="confirmCancelBtn">取消</button>
        <button type="button" class="btn btn-primary" id="confirmOkBtn">确认执行</button>
      </div>
    </div>
  </div>

  <div class="toast" id="studioToast" role="status" aria-live="polite"></div>

  <script>
const BUILT_COURSES = {courses_json};
const ADMIN_AUTH = {auth_json};
const REPO_URL = {repo_url_json};
const SKILL_URL = {skill_url_json};

(function () {{
  "use strict";

  const PORTAL_KEY = "tgu_portal_v1_state";
  const ADMIN_SESSION_KEY = "tgu_admin_session_v1";
  const ADMIN_AUTH_OVERRIDE_KEY = "tgu_admin_auth_override_v1";
  const GH_TOKEN_LOCAL_KEY = "tgu_admin_gh_pat_v1";
  const GH_TOKEN_SESSION_KEY = "tgu_admin_gh_pat_sess_v1";
  const VAULT_REPO_KEY = "tgu_admin_vault_repo_v1";
  const STAGING_BRANCH_KEY = "tgu_admin_staging_branch_v1";
  const DEFAULT_VAULT_REPO = "Luminescence114/TGU_AUTOMATION_Vault";
  const DEFAULT_STAGING_BRANCH = "portal-staging";
  const ASSETS_BRANCH = "assets";
  const MAX_UPLOAD_BYTES = 25 * 1024 * 1024;
  const PUBLIC_REPO = "Luminescence114/TGU_AUTOMATION_Speedrun";

  const $ = (s, r) => (r || document).querySelector(s);
  const $$ = (s, r) => Array.from((r || document).querySelectorAll(s));

  let livePublicCourses = BUILT_COURSES.slice();
  let vaultCatalog = [];
  let publicBranchShas = {{}};
  let vaultBranchShas = {{}};
  let stagingMeta = null;
  let stagingCommit = null;
  let prodBuildCommit = null;
  let rollbackCommits = [];
  let stagingBlobUrl = "";
  let courseSandboxBlobUrl = "";
  let shelfWfPoll = null;
  let shelfDepPoll = null;
  let uiWfPoll = null;
  let uiDepPoll = null;
  let confirmResolver = null;
  let editingNewMeta = false;
  let assetsFolders = new Set();
  let assetsFiles = [];
  let assetsLoaded = false;
  let isUploadingAssets = false;
  let currentFolder = "";
  let fileSearchQuery = "";
  let fileTypeFilter = "all";
  let movingFilePath = "";
  let previewFileObj = null;
  let previewBlobUrl = "";

  function esc(s) {{
    return String(s == null ? "" : s)
      .replace(/&/g, "&amp;").replace(/</g, "&lt;")
      .replace(/>/g, "&gt;").replace(/"/g, "&quot;").replace(/'/g, "&#39;");
  }}
  function toast(msg) {{
    const el = $("#studioToast");
    if (!el) return;
    el.textContent = msg; el.classList.add("show");
    clearTimeout(toast._t);
    toast._t = setTimeout(() => el.classList.remove("show"), 2700);
  }}
  function showBanner(sel, text, isHtml) {{
    const el = $(sel);
    if (!el) return;
    if (!text) {{ el.classList.remove("show"); el.innerHTML = ""; return; }}
    if (isHtml) el.innerHTML = text; else el.textContent = text;
    el.classList.add("show");
  }}
  function askConfirm(title, bodyText, okLabel, okClass) {{
    return new Promise(resolve => {{
      confirmResolver = resolve;
      $("#confirmTitle").textContent = title;
      $("#confirmBody").textContent = bodyText;
      const okBtn = $("#confirmOkBtn");
      okBtn.textContent = okLabel || "确认执行";
      okBtn.className = "btn " + (okClass || "btn-primary");
      $("#confirmModal").classList.add("open");
    }});
  }}
  function closeConfirm(result) {{
    $("#confirmModal").classList.remove("open");
    if (confirmResolver) {{ const fn = confirmResolver; confirmResolver = null; fn(!!result); }}
  }}
  function shortSha(sha) {{ return sha ? String(sha).slice(0, 7) : "—"; }}
  function fmtTime(iso) {{
    if (!iso) return "—";
    try {{
      const d = new Date(iso);
      return d.toLocaleString("zh-CN", {{ month: "2-digit", day: "2-digit", hour: "2-digit", minute: "2-digit" }});
    }} catch (e) {{ return String(iso).slice(0, 16); }}
  }}

  /* ===== Storage & Config ===== */
  function getToken() {{
    try {{ return sessionStorage.getItem(GH_TOKEN_SESSION_KEY) || localStorage.getItem(GH_TOKEN_LOCAL_KEY) || ""; }} catch (e) {{ return ""; }}
  }}
  function getVaultRepo() {{
    try {{ return (localStorage.getItem(VAULT_REPO_KEY) || "").trim() || DEFAULT_VAULT_REPO; }} catch (e) {{ return DEFAULT_VAULT_REPO; }}
  }}
  function getStagingBranch() {{
    try {{ return (localStorage.getItem(STAGING_BRANCH_KEY) || "").trim() || DEFAULT_STAGING_BRANCH; }} catch (e) {{ return DEFAULT_STAGING_BRANCH; }}
  }}
  function ghHeaders(raw) {{
    const tok = getToken();
    const h = {{ Accept: raw ? "application/vnd.github.raw" : "application/vnd.github+json" }};
    if (tok) h.Authorization = `Bearer ${{tok}}`;
    return h;
  }}

  /* ===== Base64 & PBKDF2 Auth ===== */
  function b64ToBytes(b64) {{
    const bin = atob(String(b64 || "").replace(/\\s+/g, ""));
    const out = new Uint8Array(bin.length);
    for (let i = 0; i < bin.length; i++) out[i] = bin.charCodeAt(i);
    return out;
  }}
  function bytesToB64(bytes) {{
    let bin = "";
    for (let i = 0; i < bytes.length; i++) bin += String.fromCharCode(bytes[i]);
    return btoa(bin);
  }}
  function b64DecodeUtf8(b64) {{
    return new TextDecoder("utf-8").decode(b64ToBytes(b64));
  }}
  function isAuthed() {{
    try {{ return sessionStorage.getItem(ADMIN_SESSION_KEY) === "1"; }} catch (e) {{ return false; }}
  }}
  function getEffectiveAuth() {{
    try {{
      const raw = localStorage.getItem(ADMIN_AUTH_OVERRIDE_KEY);
      if (raw) {{
        const p = JSON.parse(raw);
        if (p && p.salt && p.hash && p.iter) return p;
      }}
    }} catch (e) {{}}
    return ADMIN_AUTH;
  }}
  async function deriveAuth(pw) {{
    if (!window.crypto || !window.crypto.subtle) throw new Error("当前环境不支持 Web Crypto API");
    const salt = new Uint8Array(16);
    window.crypto.getRandomValues(salt);
    const iter = 200000;
    const key = await window.crypto.subtle.importKey("raw", new TextEncoder().encode(pw), "PBKDF2", false, ["deriveBits"]);
    const bits = await window.crypto.subtle.deriveBits({{ name: "PBKDF2", salt, iterations: iter, hash: "SHA-256" }}, key, 256);
    return {{ v: 1, kdf: "PBKDF2-SHA256", iter, salt: bytesToB64(salt), hash: bytesToB64(new Uint8Array(bits)) }};
  }}
  async function verifyPw(pw) {{
    const auth = getEffectiveAuth();
    if (!auth || !auth.salt || !auth.hash || !window.crypto || !window.crypto.subtle) return false;
    const key = await window.crypto.subtle.importKey("raw", new TextEncoder().encode(pw), "PBKDF2", false, ["deriveBits"]);
    const bits = await window.crypto.subtle.deriveBits({{ name: "PBKDF2", salt: b64ToBytes(auth.salt), iterations: auth.iter || 200000, hash: "SHA-256" }}, key, 256);
    const got = new Uint8Array(bits), exp = b64ToBytes(auth.hash);
    if (got.length !== exp.length) return false;
    let diff = 0;
    for (let i = 0; i < got.length; i++) diff |= got[i] ^ exp[i];
    return diff === 0;
  }}

  /* ===== Theme Sync ===== */
  function applyTheme(mode) {{
    const m = mode === "dark" ? "dark" : "light";
    document.documentElement.setAttribute("data-mode", m);
    const btn = $("#themeToggleBtn");
    if (btn) btn.textContent = m === "dark" ? "☀️ 日间" : "🌙 夜间";
    try {{
      const raw = localStorage.getItem(PORTAL_KEY);
      const st = raw ? JSON.parse(raw) : {{}};
      st.mode = m;
      localStorage.setItem(PORTAL_KEY, JSON.stringify(st));
    }} catch (e) {{}}
  }}
  function loadInitialTheme() {{
    try {{
      const raw = localStorage.getItem(PORTAL_KEY);
      if (raw) {{
        const st = JSON.parse(raw);
        if (st && st.mode === "dark") {{ applyTheme("dark"); return; }}
      }}
    }} catch (e) {{}}
    applyTheme("light");
  }}

  /* ===== GitHub API Helpers ===== */
  async function fetchRepoFileText(repo, filePath, ref) {{
    const headers = ghHeaders(false);
    const url = `https://api.github.com/repos/${{repo}}/contents/${{filePath}}?ref=${{encodeURIComponent(ref || "main")}}`;
    const r = await fetch(url, {{ headers, cache: "no-store" }});
    if (!r.ok) throw new Error(`读取 ${{repo}}/${{filePath}}@${{ref}} 失败（HTTP ${{r.status}}）`);
    const meta = await r.json();
    if (meta.content && meta.encoding === "base64") return {{ text: b64DecodeUtf8(meta.content), sha: meta.sha }};
    if (meta.sha) {{
      const br = await fetch(`https://api.github.com/repos/${{repo}}/git/blobs/${{meta.sha}}`, {{ headers, cache: "no-store" }});
      if (!br.ok) throw new Error(`拉取大文件 Blob 失败（HTTP ${{br.status}}）`);
      const bj = await br.json();
      return {{ text: b64DecodeUtf8(bj.content), sha: meta.sha }};
    }}
    throw new Error(`文件 ${{filePath}} 未返回有效内容`);
  }}
  async function fetchBranchesMap(repo) {{
    const r = await fetch(`https://api.github.com/repos/${{repo}}/branches?per_page=100`, {{ headers: ghHeaders(false), cache: "no-store" }});
    if (!r.ok) return {{}};
    const arr = await r.json();
    const map = {{}};
    if (Array.isArray(arr)) arr.forEach(b => {{ if (b && b.name && b.commit) map[b.name] = b.commit.sha || ""; }});
    return map;
  }}
  async function commitJsonFile(repo, repoPath, branch, obj, message) {{
    const tok = getToken();
    if (!tok) throw new Error("请先在「仓库连接与 Token」配置 GitHub Token。");
    const apiUrl = `https://api.github.com/repos/${{repo}}/contents/${{repoPath}}`;
    const headers = {{ Authorization: `Bearer ${{tok}}`, Accept: "application/vnd.github+json", "Content-Type": "application/json" }};
    let sha = undefined;
    const gr = await fetch(`${{apiUrl}}?ref=${{encodeURIComponent(branch)}}`, {{ headers, cache: "no-store" }});
    if (gr.ok) {{ const m = await gr.json(); sha = m.sha; }}
    const text = JSON.stringify(obj, null, 2) + "\\n";
    const body = {{ message, content: bytesToB64(new TextEncoder().encode(text)), branch }};
    if (sha) body.sha = sha;
    const pr = await fetch(apiUrl, {{ method: "PUT", headers, body: JSON.stringify(body) }});
    if (!pr.ok) throw new Error(`提交 ${{repo}}/${{repoPath}} 失败（HTTP ${{pr.status}}）`);
    return pr.json();
  }}

  /* ===== Navigation ===== */
  function switchPane(name) {{
    $$(".nav-btn").forEach(b => b.classList.toggle("active", b.dataset.pane === name));
    $$(".pane").forEach(p => p.classList.toggle("active", p.id === "pane-" + name));
    if (name === "diag") renderStorageTable();
    if (name === "files" && !assetsLoaded) loadAssetsTree();
  }}

  /* ===== Render Functions ===== */
  function renderStatusBadge(status, conclusion) {{
    if (status && status !== "completed") return `<span class="pill pill-warn">🟡 ${{esc(status)}}</span>`;
    if (conclusion === "success") return `<span class="pill pill-ok">✅ success</span>`;
    if (conclusion === "failure") return `<span class="pill pill-err">❌ failure</span>`;
    if (conclusion === "cancelled") return `<span class="pill">⚪ cancelled</span>`;
    return `<span class="pill">${{esc(conclusion || status || "—")}}</span>`;
  }}

  function renderPublishedBooks() {{
    const list = livePublicCourses || BUILT_COURSES;
    const builtSlugs = new Set(BUILT_COURSES.map(c => c.slug));
    $("#booksPubCount").textContent = `${{list.length}} 本`;
    $("#kpiPubCount").textContent = String(list.length);
    $("#publishedBooksList").innerHTML = list.length ? list.map(c => {{
      const br = c.branch || c.slug;
      const pubSha = publicBranchShas[br] || "";
      const vSha = vaultBranchShas[br] || "";
      const hasDiff = pubSha && vSha && pubSha !== vSha;
      const pendingReload = !builtSlugs.has(c.slug);
      let parityPill = `<span class="pill">无私有库对比</span>`;
      if (pubSha && vSha) {{
        parityPill = hasDiff
          ? `<span class="pill pill-warn">⬆️ 私有库有更新</span>`
          : `<span class="pill pill-ok">✓ 与私有库一致</span>`;
      }} else if (pubSha && !vSha && getToken()) {{
        parityPill = `<span class="pill">仅公开库</span>`;
      }}
      const stats = c.stats || {{}};
      return `<div class="book-row">
        <span class="book-accent-dot" style="background:${{esc(c.accent || "#3d5a80")}};"></span>
        <div class="book-info">
          <div class="book-title">
            <span>${{esc(c.title || c.slug)}}</span>
            ${{c.version ? `<span class="code-tag">${{esc(c.version)}}</span>` : ""}}
            ${{parityPill}}
            ${{pendingReload ? `<span class="pill pill-accent">新上架·待构建刷新</span>` : ""}}
          </div>
          <div class="book-meta">
            <span class="code-tag">${{esc(c.slug)}}</span>
            <span>正式 SHA: <code class="mono">${{shortSha(pubSha)}}</code></span>
            ${{vSha ? `<span>私有 SHA: <code class="mono">${{shortSha(vSha)}}</code></span>` : ""}}
            <span>${{stats.cards || 0}} 卡 · ${{stats.quizzes || 0}} 题</span>
          </div>
        </div>
        <div class="book-actions">
          ${{vSha ? `<button type="button" class="btn btn-sm" data-sandbox-course="${{esc(c.slug)}}">🖥️ 沙盒</button>` : ""}}
          ${{vSha ? `<button type="button" class="btn btn-sm ${{hasDiff ? "btn-primary" : ""}}" data-publish-slug="${{esc(c.slug)}}" data-publish-mode="sync">⬆️ 同步更新到正式站</button>` : ""}}
          <a class="btn btn-sm" href="../${{encodeURIComponent(c.slug)}}/" target="_blank" rel="noopener">👁️ 打开正式页 ↗</a>
          <button type="button" class="btn btn-sm btn-danger" data-unpublish-slug="${{esc(c.slug)}}">📦 下架</button>
        </div>
      </div>`;
    }}).join("") : `<div class="empty-state">当前正式站暂无已上架书目</div>`;
  }}

  function renderVaultPending() {{
    const tok = getToken();
    const mount = $("#vaultPendingList");
    const cnt = $("#booksVaultCount");
    if (!tok) {{
      cnt.textContent = "未连接";
      $("#kpiVaultPending").textContent = "—";
      $("#kpiVaultSub").textContent = "需连接 Token 读取";
      mount.innerHTML = `<div class="empty-state">未配置 GitHub Fine-Grained Token。<br/>连接私有缓冲库 <code>${{esc(getVaultRepo())}}</code> 后，即可在此沙盒内测未上架书目并一键发布。<div style="margin-top:10px;"><button type="button" class="btn btn-sm btn-primary" data-goto-pane="settings">前往配置 Token →</button></div></div>`;
      return;
    }}
    const pubSlugs = new Set((livePublicCourses || BUILT_COURSES).map(c => c.slug));
    const pending = (vaultCatalog || []).filter(c => c && c.slug && !pubSlugs.has(c.slug));
    cnt.textContent = `${{pending.length}} 本`;
    $("#kpiVaultPending").textContent = String(pending.length);
    $("#kpiVaultSub").textContent = `私有库共 ${{vaultCatalog.length}} 本已登记`;
    if (!pending.length) {{
      mount.innerHTML = `<div class="empty-state">私有缓冲库暂无未上架书目（所有已登记课程均已在正式站上架）。</div>`;
      return;
    }}
    mount.innerHTML = pending.map(c => {{
      const br = c.branch || c.slug;
      const vSha = vaultBranchShas[br] || "";
      const stats = c.stats || {{}};
      return `<div class="book-row is-vault">
        <span class="book-accent-dot" style="background:${{esc(c.accent || "#b5654d")}};"></span>
        <div class="book-info">
          <div class="book-title">
            <span>${{esc(c.title || c.slug)}}</span>
            <span class="pill pill-warn">PRIVATE 待测</span>
            ${{c.version ? `<span class="code-tag">${{esc(c.version)}}</span>` : ""}}
          </div>
          <div class="book-meta">
            <span class="code-tag">${{esc(c.slug)}}</span>
            <span>分支 SHA: <code class="mono">${{shortSha(vSha)}}</code></span>
            <span>${{stats.cards || 0}} 卡 · ${{stats.quizzes || 0}} 题</span>
          </div>
        </div>
        <div class="book-actions">
          <button type="button" class="btn btn-sm" data-sandbox-course="${{esc(c.slug)}}">🖥️ 沙盒内测</button>
          <button type="button" class="btn btn-sm" data-newtab-course="${{esc(c.slug)}}">👁️ 新标签预览</button>
          <button type="button" class="btn btn-sm btn-ok" data-publish-slug="${{esc(c.slug)}}" data-publish-mode="publish">🚀 测试通过 · 正式上架</button>
        </div>
      </div>`;
    }}).join("");
  }}

  function renderMetaEditorSelect() {{
    const sel = $("#metaCourseSelect");
    if (!sel) return;
    sel.innerHTML = vaultCatalog.length
      ? vaultCatalog.map(c => `<option value="${{esc(c.slug)}}">${{esc(c.title || c.slug)}} (${{esc(c.slug)}})</option>`).join("")
      : `<option value="">（尚未加载私有库目录）</option>`;
    if (vaultCatalog.length && !editingNewMeta) fillMetaForm(vaultCatalog[0]);
  }}
  function fillMetaForm(c) {{
    editingNewMeta = !c;
    const st = (c && c.stats) || {{}};
    const sto = (c && c.storage) || {{}};
    $("#mSlug").value = (c && c.slug) || "";
    $("#mSlug").readOnly = !!c;
    $("#mBranch").value = (c && c.branch) || "";
    $("#mTitle").value = (c && c.title) || "";
    $("#mVersion").value = (c && c.version) || "v1.0.0";
    $("#mTag").value = (c && (c.tag || c.category)) || "专业课";
    $("#mAccent").value = (c && c.accent) || "#3d5a80";
    $("#mIcon").value = (c && c.icon) || "";
    $("#mDownloadName").value = (c && c.downloadName) || "";
    $("#mSubtitle").value = (c && c.subtitle) || "";
    $("#mKeywords").value = (c && Array.isArray(c.keywords) ? c.keywords.join(", ") : "");
    $("#mChapters").value = st.chapters != null ? st.chapters : 0;
    $("#mCards").value = st.cards != null ? st.cards : 0;
    $("#mQuizzes").value = st.quizzes != null ? st.quizzes : 0;
    $("#mFlashcards").value = st.flashcards != null ? st.flashcards : 0;
    $("#mStorageKey").value = sto.key || "";
    $("#metaDeleteBtn").style.display = c ? "inline-flex" : "none";
  }}

  function renderUiComparison() {{
    const sb = $("#stagingBranchPill");
    if (sb) sb.textContent = getStagingBranch();
    const sBox = $("#stagingMetaBox");
    if (!getToken()) {{
      sBox.innerHTML = `未连接 Token。请前往「仓库连接与 Token」填写后读取 <code>${{esc(getStagingBranch())}}</code>。`;
      $("#kpiUiParity").textContent = "未连接";
      $("#kpiUiSub").textContent = "需 Token 读取预发分支";
    }} else if (!stagingMeta && !stagingCommit) {{
      sBox.innerHTML = `未检测到 <code>${{esc(getStagingBranch())}}</code> 分支或 <code>staging_meta.json</code>。`;
      $("#kpiUiParity").textContent = "无预发";
      $("#kpiUiSub").textContent = getStagingBranch();
    }} else {{
      const sSha = stagingCommit ? stagingCommit.sha : "";
      const sMsg = stagingCommit && stagingCommit.commit ? stagingCommit.commit.message.split("\\n")[0] : "";
      const sTime = stagingCommit && stagingCommit.commit && stagingCommit.commit.committer ? fmtTime(stagingCommit.commit.committer.date) : "";
      const baseProd = (stagingMeta && stagingMeta.baseMainSha) || "";
      const ver = (stagingMeta && stagingMeta.version) || "—";
      const note = (stagingMeta && stagingMeta.note) || "";
      const builtAt = (stagingMeta && stagingMeta.builtAt) ? fmtTime(stagingMeta.builtAt) : sTime;
      sBox.innerHTML = `
        <div><strong>版本标记：</strong><span class="code-tag">${{esc(ver)}}</span></div>
        <div><strong>提交 SHA：</strong><code class="mono">${{shortSha(sSha)}}</code> · ${{esc(builtAt)}}</div>
        ${{baseProd ? `<div><strong>基于 main：</strong><code class="mono">${{shortSha(baseProd)}}</code></div>` : ""}}
        ${{note ? `<div style="margin-top:4px;"><strong>更新说明：</strong>${{esc(note)}}</div>` : ""}}
        ${{sMsg ? `<div style="margin-top:4px;color:var(--ink-3);">Commit: ${{esc(sMsg)}}</div>` : ""}}
      `;
      const pSha = prodBuildCommit ? prodBuildCommit.sha : "";
      const same = baseProd && pSha && pSha.startsWith(baseProd.slice(0, 7));
      $("#kpiUiParity").textContent = same ? "已同步" : "有待发";
      $("#kpiUiSub").textContent = same ? `main @ ${{shortSha(pSha)}}` : `staging @ ${{shortSha(sSha)}}`;
    }}

    const pBox = $("#prodMetaBox");
    if (prodBuildCommit) {{
      const msg = prodBuildCommit.commit ? prodBuildCommit.commit.message.split("\\n")[0] : "";
      const dt = prodBuildCommit.commit && prodBuildCommit.commit.committer ? fmtTime(prodBuildCommit.commit.committer.date) : "";
      pBox.innerHTML = `
        <div><strong>最新门户提交：</strong><code class="mono">${{shortSha(prodBuildCommit.sha)}}</code></div>
        <div><strong>发布时间：</strong>${{esc(dt)}}</div>
        <div style="margin-top:4px;"><strong>说明：</strong>${{esc(msg)}}</div>
      `;
    }} else {{
      pBox.innerHTML = `尚未读取到 <code>scripts/build_portal.py</code> 提交记录。`;
    }}

    const rList = $("#rollbackHistoryList");
    if (!rollbackCommits.length) {{
      rList.innerHTML = `<div class="empty-state">暂无可回滚提交记录（需网络或 Token 可读 Public 仓库 commits API）。</div>`;
    }} else {{
      rList.innerHTML = rollbackCommits.map((cm, idx) => {{
        const msg = cm.commit ? cm.commit.message.split("\\n")[0] : cm.sha;
        const dt = cm.commit && cm.commit.committer ? fmtTime(cm.commit.committer.date) : "";
        return `<div class="book-row" style="margin-bottom:7px;">
          <div class="book-info">
            <div class="book-title">
              <code class="mono">${{shortSha(cm.sha)}}</code>
              ${{idx === 0 ? `<span class="pill pill-ok">当前线上</span>` : ""}}
              <span style="font-size:13px;font-weight:700;">${{esc(msg)}}</span>
            </div>
            <div class="book-meta"><span>${{esc(dt)}}</span><a href="${{esc(cm.html_url || "#")}}" target="_blank" rel="noopener">查看 Commit ↗</a></div>
          </div>
          <div class="book-actions">
            ${{idx === 0 ? `<span class="pill">当前版本</span>` : `<button type="button" class="btn btn-sm btn-danger" data-rollback-sha="${{esc(cm.sha)}}">⏪ 回滚到此版本</button>`}}
          </div>
        </div>`;
      }}).join("");
    }}
  }}

  function renderActionsTable(runs) {{
    const body = $("#actionsLogBody");
    if (!runs || !runs.length) {{
      body.innerHTML = `<tr><td colspan="5" style="text-align:center;color:var(--ink-3);padding:16px;">暂无 Actions 运行记录（或未配置可读 Token / 触发限流）。</td></tr>`;
      return;
    }}
    body.innerHTML = runs.slice(0, 8).map(r => `
      <tr>
        <td><strong>${{esc(r._wfLabel || r.name || "workflow")}}</strong></td>
        <td>${{renderStatusBadge(r.status, r.conclusion)}}</td>
        <td style="max-width:340px;overflow:hidden;text-overflow:ellipsis;white-space:nowrap;">${{esc(r.display_title || r.head_commit && r.head_commit.message || "—")}}</td>
        <td style="white-space:nowrap;color:var(--ink-3);">${{esc(fmtTime(r.created_at))}}</td>
        <td><a class="btn btn-xs" href="${{esc(r.html_url || "#")}}" target="_blank" rel="noopener">日志 ↗</a></td>
      </tr>
    `).join("");
  }}

  function renderStorageTable() {{
    const body = $("#storageTableBody");
    const keys = [];
    const seen = new Set();
    const addEntry = (label, key) => {{
      if (!key || seen.has(key)) return;
      seen.add(key);
      let bytes = 0;
      try {{ const v = localStorage.getItem(key); if (v) bytes = new Blob([v]).size; }} catch (e) {{}}
      keys.push({{ label, key, bytes }});
    }};
    addEntry("门户书桌/书架/木鱼/日历状态", PORTAL_KEY);
    BUILT_COURSES.concat(vaultCatalog || []).forEach(c => {{
      if (c && c.storage && c.storage.key) addEntry(c.title || c.slug, c.storage.key);
    }});
    try {{
      for (let i = 0; i < localStorage.length; i++) {{
        const k = localStorage.key(i);
        if (k && k.startsWith("tgu_") && !seen.has(k) && k !== GH_TOKEN_LOCAL_KEY) addEntry("其他本地键", k);
      }}
    }} catch (e) {{}}
    body.innerHTML = keys.map(it => `
      <tr>
        <td><strong>${{esc(it.label)}}</strong></td>
        <td><code class="mono">${{esc(it.key)}}</code></td>
        <td><span class="mono">${{it.bytes ? (it.bytes / 1024).toFixed(2) + " KB" : "0 B"}}</span></td>
        <td>${{it.bytes ? `<span class="pill pill-ok">已存储</span>` : `<span class="pill">无数据</span>`}}</td>
      </tr>
    `).join("");
  }}

  /* ===== Refresh All Status ===== */
  async function refreshAll() {{
    const btn = $("#refreshAllBtn");
    const pill = $("#globalSyncPill");
    const tok = getToken();
    const vr = getVaultRepo();
    const sb = getStagingBranch();
    $("#navVaultName").textContent = vr.split("/").pop() || vr;

    if (btn) {{ btn.disabled = true; btn.textContent = "🔄 刷新中…"; }}
    pill.className = "pill pill-warn";
    pill.textContent = "⏳ 同步中…";

    const rawHdr = ghHeaders(true);
    const jsonHdr = ghHeaders(false);

    const tasks = {{
      pubCourses: fetch(`https://api.github.com/repos/${{PUBLIC_REPO}}/contents/courses.json?ref=main`, {{ headers: rawHdr, cache: "no-store" }}).then(r => r.ok ? r.json() : Promise.reject(new Error(`courses.json HTTP ${{r.status}}`))),
      pubBranches: fetchBranchesMap(PUBLIC_REPO).catch(() => ({{}})),
      vaultCourses: tok ? fetch(`https://api.github.com/repos/${{vr}}/contents/vault_courses.json?ref=main`, {{ headers: rawHdr, cache: "no-store" }}).then(r => r.ok ? r.json() : Promise.reject(new Error(`Vault HTTP ${{r.status}}`))) : Promise.resolve(null),
      vaultBranches: tok ? fetchBranchesMap(vr).catch(() => ({{}})) : Promise.resolve({{}}),
      stagingMeta: tok ? fetch(`https://api.github.com/repos/${{vr}}/contents/staging_meta.json?ref=${{encodeURIComponent(sb)}}`, {{ headers: rawHdr, cache: "no-store" }}).then(r => r.ok ? r.json() : null).catch(() => null) : Promise.resolve(null),
      stagingCommit: tok ? fetch(`https://api.github.com/repos/${{vr}}/commits/${{encodeURIComponent(sb)}}`, {{ headers: jsonHdr, cache: "no-store" }}).then(r => r.ok ? r.json() : null).catch(() => null) : Promise.resolve(null),
      prodCommits: fetch(`https://api.github.com/repos/${{PUBLIC_REPO}}/commits?path=scripts/build_portal.py&per_page=6`, {{ headers: jsonHdr, cache: "no-store" }}).then(r => r.ok ? r.json() : []).catch(() => []),
      wfDeploy: fetch(`https://api.github.com/repos/${{PUBLIC_REPO}}/actions/workflows/deploy-pages.yml/runs?per_page=4`, {{ headers: jsonHdr, cache: "no-store" }}).then(r => r.ok ? r.json() : null).catch(() => null),
      wfShelf: fetch(`https://api.github.com/repos/${{PUBLIC_REPO}}/actions/workflows/shelf-manage.yml/runs?per_page=4`, {{ headers: jsonHdr, cache: "no-store" }}).then(r => r.ok ? r.json() : null).catch(() => null),
      wfPromote: fetch(`https://api.github.com/repos/${{PUBLIC_REPO}}/actions/workflows/promote-ui.yml/runs?per_page=4`, {{ headers: jsonHdr, cache: "no-store" }}).then(r => r.ok ? r.json() : null).catch(() => null)
    }};

    const res = await Promise.allSettled(Object.values(tasks));
    const keys = Object.keys(tasks);
    const out = {{}};
    keys.forEach((k, i) => {{ out[k] = res[i]; }});

    const errs = [];
    if (out.pubCourses.status === "fulfilled" && Array.isArray(out.pubCourses.value)) livePublicCourses = out.pubCourses.value;
    else if (out.pubCourses.status === "rejected") errs.push(out.pubCourses.reason.message);

    publicBranchShas = out.pubBranches.status === "fulfilled" ? out.pubBranches.value : {{}};
    vaultBranchShas = out.vaultBranches.status === "fulfilled" ? out.vaultBranches.value : {{}};

    if (tok) {{
      if (out.vaultCourses.status === "fulfilled" && Array.isArray(out.vaultCourses.value)) vaultCatalog = out.vaultCourses.value;
      else if (out.vaultCourses.status === "rejected") errs.push(out.vaultCourses.reason.message);
    }} else {{
      vaultCatalog = [];
    }}

    stagingMeta = out.stagingMeta.status === "fulfilled" ? out.stagingMeta.value : null;
    stagingCommit = out.stagingCommit.status === "fulfilled" ? out.stagingCommit.value : null;
    rollbackCommits = (out.prodCommits.status === "fulfilled" && Array.isArray(out.prodCommits.value)) ? out.prodCommits.value : [];
    prodBuildCommit = rollbackCommits[0] || null;

    // Merge Actions logs
    const mergedRuns = [];
    const pushRuns = (resItem, label) => {{
      if (resItem.status === "fulfilled" && resItem.value && Array.isArray(resItem.value.workflow_runs)) {{
        resItem.value.workflow_runs.forEach(r => mergedRuns.push(Object.assign({{ _wfLabel: label }}, r)));
      }}
    }};
    pushRuns(out.wfDeploy, "Deploy Pages");
    pushRuns(out.wfShelf, "Shelf Manage");
    pushRuns(out.wfPromote, "Promote UI");
    mergedRuns.sort((a, b) => String(b.created_at || "").localeCompare(String(a.created_at || "")));
    renderActionsTable(mergedRuns);

    const latestDep = (out.wfDeploy.status === "fulfilled" && out.wfDeploy.value && out.wfDeploy.value.workflow_runs) ? out.wfDeploy.value.workflow_runs[0] : null;
    if (latestDep) {{
      $("#kpiDeployStatus").textContent = latestDep.status !== "completed" ? latestDep.status : (latestDep.conclusion === "success" ? "正常" : (latestDep.conclusion || "异常"));
      $("#kpiDeploySub").textContent = fmtTime(latestDep.created_at);
    }} else {{
      $("#kpiDeployStatus").textContent = "—";
      $("#kpiDeploySub").textContent = "无记录或限流";
    }}

    renderPublishedBooks();
    renderVaultPending();
    renderMetaEditorSelect();
    renderUiComparison();
    renderStorageTable();
    if ($("#pane-files").classList.contains("active") || assetsLoaded) loadAssetsTree(true);

    if (errs.length) {{
      pill.className = "pill pill-err";
      pill.textContent = `⚠️ ${{errs[0]}}`;
    }} else if (latestDep && latestDep.status !== "completed") {{
      pill.className = "pill pill-warn";
      pill.textContent = "🟡 Pages 部署中";
    }} else {{
      pill.className = "pill pill-ok";
      pill.textContent = `🟢 已同步 ${{new Date().toTimeString().slice(0, 8)}}`;
    }}
    if (btn) {{ btn.disabled = false; btn.textContent = "🔄 刷新全部状态"; }}
  }}

  /* ===== Private Vault File & Folder Library (assets branch) ===== */
  const MIME_MAP = {{
    pdf: "application/pdf",
    png: "image/png", jpg: "image/jpeg", jpeg: "image/jpeg", webp: "image/webp", gif: "image/gif", svg: "image/svg+xml",
    doc: "application/msword",
    docx: "application/vnd.openxmlformats-officedocument.wordprocessingml.document",
    ppt: "application/vnd.ms-powerpoint",
    pptx: "application/vnd.openxmlformats-officedocument.presentationml.presentation",
    xls: "application/vnd.ms-excel",
    xlsx: "application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
    md: "text/markdown;charset=utf-8", txt: "text/plain;charset=utf-8",
    csv: "text/csv;charset=utf-8", json: "application/json;charset=utf-8",
    html: "text/html;charset=utf-8", zip: "application/zip", rar: "application/vnd.rar", "7z": "application/x-7z-compressed"
  }};
  function encodeRepoPath(p) {{
    return String(p || "").split("/").filter(Boolean).map(encodeURIComponent).join("/");
  }}
  function cleanFolderPath(raw) {{
    return String(raw || "")
      .replace(/\\\\/g, "/")
      .split("/")
      .map(s => s.trim())
      .filter(s => s && s !== "." && s !== "..")
      .join("/");
  }}
  function fmtSize(bytes) {{
    const n = Number(bytes) || 0;
    if (n >= 1024 * 1024) return (n / (1024 * 1024)).toFixed(2) + " MB";
    if (n >= 1024) return (n / 1024).toFixed(1) + " KB";
    return n + " B";
  }}
  function getFileExt(name) {{
    const i = String(name || "").lastIndexOf(".");
    return i >= 0 ? name.slice(i + 1).toLowerCase() : "";
  }}
  function classifyFile(ext) {{
    if (ext === "pdf") return {{ kind: "pdf", badge: "PDF", cls: "fi-pdf" }};
    if (["doc", "docx", "md", "txt"].includes(ext)) return {{ kind: "doc", badge: ext.toUpperCase().slice(0, 4), cls: "fi-doc" }};
    if (["xls", "xlsx", "csv", "ppt", "pptx"].includes(ext)) return {{ kind: "doc", badge: ext.toUpperCase().slice(0, 4), cls: "fi-sheet" }};
    if (["png", "jpg", "jpeg", "webp", "gif", "svg"].includes(ext)) return {{ kind: "img", badge: "IMG", cls: "fi-img" }};
    if (["zip", "rar", "7z"].includes(ext)) return {{ kind: "other", badge: "ZIP", cls: "fi-zip" }};
    return {{ kind: "other", badge: (ext || "FILE").toUpperCase().slice(0, 4), cls: "fi-other" }};
  }}
  function folderFriendlyHint(segment) {{
    const all = (vaultCatalog || []).concat(BUILT_COURSES || []);
    const hit = all.find(c => c && c.slug === segment);
    if (!hit || !hit.title) return "";
    if (hit.title.includes("习近平")) return "习概";
    return hit.title.slice(0, 6);
  }}
  function fileToBase64(file) {{
    return new Promise((resolve, reject) => {{
      const reader = new FileReader();
      reader.onload = () => {{
        const res = String(reader.result || "");
        const idx = res.indexOf(",");
        resolve(idx >= 0 ? res.slice(idx + 1) : res);
      }};
      reader.onerror = () => reject(new Error("读取本地文件失败：" + file.name));
      reader.readAsDataURL(file);
    }});
  }}
  function countFilesUnder(folderPath) {{
    if (!folderPath) return assetsFiles.length;
    const prefix = folderPath + "/";
    return assetsFiles.filter(f => f.path.startsWith(prefix)).length;
  }}

  async function loadAssetsTree(silent) {{
    const tok = getToken();
    const mount = $("#filesListMount");
    const treeEl = $("#folderTreeList");
    if (!tok) {{
      assetsLoaded = false;
      treeEl.innerHTML = `<div class="empty-state" style="padding:12px 8px;font-size:11.6px;">未连接 Token</div>`;
      $("#subfoldersMount").innerHTML = "";
      mount.innerHTML = `<div class="empty-state">请先前往「仓库连接与 Token」配置 GitHub Fine-Grained Token，以访问私有缓冲库 <code>${{esc(getVaultRepo())}}</code> 的 <code>${{ASSETS_BRANCH}}</code> 分支。<div style="margin-top:10px;"><button type="button" class="btn btn-sm btn-primary" data-goto-pane="settings">前往配置 Token →</button></div></div>`;
      return;
    }}
    if (!silent) {{
      mount.innerHTML = `<div class="empty-state">⏳ 正在加载私有库 <code>${{ASSETS_BRANCH}}</code> 文件树…</div>`;
    }}
    try {{
      const r = await fetch(`https://api.github.com/repos/${{getVaultRepo()}}/git/trees/${{encodeURIComponent(ASSETS_BRANCH)}}?recursive=1&_t=${{Date.now()}}`, {{
        headers: ghHeaders(false),
        cache: "no-store"
      }});
      if (!r.ok) {{
        throw new Error(r.status === 404
          ? `私有库未找到 '${{ASSETS_BRANCH}}' 分支，请确认分支已创建且 Token 可读写 Contents。`
          : `读取文件树失败（HTTP ${{r.status}}）`);
      }}
      const data = await r.json();
      const nextFolders = new Set();
      const nextFiles = [];
      (data.tree || []).forEach(item => {{
        if (!item || !item.path) return;
        if (item.type === "tree") {{
          nextFolders.add(item.path);
          return;
        }}
        if (item.type === "blob") {{
          const slash = item.path.lastIndexOf("/");
          const folder = slash >= 0 ? item.path.slice(0, slash) : "";
          const name = slash >= 0 ? item.path.slice(slash + 1) : item.path;
          if (folder) {{
            const parts = folder.split("/");
            let acc = "";
            parts.forEach(pt => {{
              acc = acc ? (acc + "/" + pt) : pt;
              nextFolders.add(acc);
            }});
          }}
          if (name === ".keep" || item.path === "README.md") return;
          const ext = getFileExt(name);
          const meta = classifyFile(ext);
          nextFiles.push({{
            path: item.path,
            name,
            folder,
            size: item.size || 0,
            sha: item.sha || "",
            ext,
            kind: meta.kind,
            badge: meta.badge,
            cls: meta.cls
          }});
        }}
      }});
      assetsFolders = nextFolders;
      assetsFiles = nextFiles.sort((a, b) => a.path.localeCompare(b.path, "zh-CN"));
      assetsLoaded = true;
      if (currentFolder && !assetsFolders.has(currentFolder)) currentFolder = "";
      renderFilesUI();
    }} catch (err) {{
      showBanner("#filesErrBanner", err.message);
      mount.innerHTML = `<div class="empty-state">${{esc(err.message)}}</div>`;
    }}
  }}

  function renderFilesUI() {{
    $("#filesTotalBadge").textContent = `${{assetsFiles.length}} 个`;
    const dzTitle = $("#dropZoneTitle");
    if (dzTitle) {{
      dzTitle.textContent = currentFolder
        ? `📤 点击选择或拖拽文件上传到「${{currentFolder}}/」`
        : `📤 点击选择或拖拽多个文件到「根目录」`;
    }}

    // 1. Folder Tree
    const sortedFolders = Array.from(assetsFolders).sort((a, b) => a.localeCompare(b, "zh-CN"));
    const treeHtml = [
      `<button type="button" class="ft-item ${{currentFolder === "" ? "active" : ""}}" style="--depth:0;" data-nav-folder="">
        <span class="ft-label">📂 全部资料</span>
        <span class="ft-cnt">${{assetsFiles.length}}</span>
      </button>`
    ];
    sortedFolders.forEach(fp => {{
      const parts = fp.split("/");
      const depth = parts.length;
      const seg = parts[parts.length - 1];
      const hint = depth === 1 ? folderFriendlyHint(seg) : "";
      const cnt = countFilesUnder(fp);
      treeHtml.push(`<button type="button" class="ft-item ${{currentFolder === fp ? "active" : ""}}" style="--depth:${{Math.min(depth, 4)}};" data-nav-folder="${{esc(fp)}}" title="${{esc(fp)}}">
        <span class="ft-label">📁 ${{esc(seg)}}${{hint ? ` <span class="ft-hint">${{esc(hint)}}</span>` : ""}}</span>
        <span class="ft-cnt">${{cnt}}</span>
      </button>`);
    }});
    $("#folderTreeList").innerHTML = treeHtml.join("");

    // 2. Breadcrumb & Delete Empty Folder button
    const crumbs = [`<button type="button" class="crumb-btn ${{currentFolder === "" ? "current" : ""}}" data-nav-folder="">全部资料</button>`];
    if (currentFolder) {{
      let acc = "";
      const parts = currentFolder.split("/");
      parts.forEach((pt, idx) => {{
        acc = acc ? (acc + "/" + pt) : pt;
        const isLast = idx === parts.length - 1;
        crumbs.push(`<span class="crumb-sep">/</span>`);
        crumbs.push(`<button type="button" class="crumb-btn ${{isLast ? "current" : ""}}" data-nav-folder="${{esc(acc)}}">${{esc(pt)}}</button>`);
      }});
    }}
    $("#filesBreadcrumb").innerHTML = crumbs.join("");
    const hasChildFolders = currentFolder && sortedFolders.some(fp => fp.startsWith(currentFolder + "/"));
    const isFolderEmpty = currentFolder && countFilesUnder(currentFolder) === 0 && !hasChildFolders;
    $("#deleteFolderBtn").style.display = isFolderEmpty ? "inline-flex" : "none";

    // 3. Immediate Subfolder Cards (hidden during active search)
    const q = fileSearchQuery.trim().toLowerCase();
    const subMount = $("#subfoldersMount");
    if (!q && fileTypeFilter === "all") {{
      const directSubs = sortedFolders.filter(fp => {{
        if (!currentFolder) return !fp.includes("/");
        if (!fp.startsWith(currentFolder + "/")) return false;
        return !fp.slice(currentFolder.length + 1).includes("/");
      }});
      subMount.innerHTML = directSubs.length
        ? `<div class="subfolder-grid">` + directSubs.map(fp => {{
            const seg = fp.split("/").pop();
            const hint = !currentFolder ? folderFriendlyHint(seg) : "";
            return `<button type="button" class="subfolder-card" data-nav-folder="${{esc(fp)}}">
              <span class="sf-icon">📁</span>
              <span style="min-width:0;">
                <div class="sf-name">${{esc(seg)}}${{hint ? ` · ${{esc(hint)}}` : ""}}</div>
                <div class="sf-cnt">${{countFilesUnder(fp)}} 个文件</div>
              </span>
            </button>`;
          }}).join("") + `</div>`
        : "";
    }} else {{
      subMount.innerHTML = "";
    }}

    // 4. File List (global when searching, scoped to currentFolder otherwise)
    let shown = assetsFiles.slice();
    if (q) {{
      shown = shown.filter(f => f.name.toLowerCase().includes(q) || f.path.toLowerCase().includes(q));
    }} else {{
      shown = shown.filter(f => f.folder === currentFolder);
    }}
    if (fileTypeFilter !== "all") {{
      shown = shown.filter(f => f.kind === fileTypeFilter);
    }}

    const mount = $("#filesListMount");
    if (!shown.length) {{
      mount.innerHTML = q || fileTypeFilter !== "all"
        ? `<div class="empty-state">未找到匹配的文件。试试切换筛选条件或清空搜索关键词。</div>`
        : `<div class="empty-state">当前文件夹暂无文件，直接拖拽 PDF / DOCX / PNG 等文件到上方即可上传。</div>`;
      return;
    }}
    mount.innerHTML = shown.map(f => `
      <div class="file-row">
        <div class="file-icon-box ${{esc(f.cls)}}">${{esc(f.badge)}}</div>
        <div class="file-info">
          <div class="file-name">${{esc(f.name)}}</div>
          <div class="file-meta">
            ${{q ? `<span class="code-tag">${{esc(f.folder || "根目录")}}</span>` : ""}}
            <span>${{fmtSize(f.size)}}</span>
            <code class="mono">${{shortSha(f.sha)}}</code>
          </div>
        </div>
        <div class="file-actions">
          <button type="button" class="btn btn-xs" data-preview-file="${{esc(f.path)}}">👁️ 预览</button>
          <button type="button" class="btn btn-xs" data-download-file="${{esc(f.path)}}">⬇️ 下载</button>
          <button type="button" class="btn btn-xs" data-move-file="${{esc(f.path)}}">📂 移动</button>
          <button type="button" class="btn btn-xs btn-danger" data-delete-file="${{esc(f.path)}}">🗑️ 删除</button>
        </div>
      </div>
    `).join("");
  }}

  function xhrPutJson(url, token, payloadObj, onUploadPct) {{
    return new Promise((resolve, reject) => {{
      const xhr = new XMLHttpRequest();
      xhr.open("PUT", url, true);
      xhr.setRequestHeader("Authorization", `Bearer ${{token}}`);
      xhr.setRequestHeader("Accept", "application/vnd.github+json");
      xhr.setRequestHeader("Content-Type", "application/json");
      xhr.upload.onprogress = ev => {{
        if (ev.lengthComputable && typeof onUploadPct === "function") {{
          onUploadPct(Math.min(100, Math.round((ev.loaded / ev.total) * 100)));
        }}
      }};
      xhr.onload = () => {{
        let json = null;
        try {{ json = JSON.parse(xhr.responseText || "null"); }} catch (e) {{}}
        resolve({{ ok: xhr.status >= 200 && xhr.status < 300, status: xhr.status, json }});
      }};
      xhr.onerror = () => reject(new Error("网络请求失败，请检查代理或连接"));
      xhr.send(JSON.stringify(payloadObj));
    }});
  }}

  async function uploadFilesToFolder(fileList, targetFolder) {{
    const tok = getToken();
    if (!tok) {{ switchPane("settings"); toast("请先配置 GitHub Token"); return; }}
    if (isUploadingAssets) {{ toast("正在上传中，请稍候…"); return; }}
    const files = Array.from(fileList || []);
    if (!files.length) return;

    isUploadingAssets = true;
    const triggerBtn = $("#uploadTriggerBtn");
    if (triggerBtn) triggerBtn.disabled = true;
    showBanner("#filesOkBanner", ""); showBanner("#filesErrBanner", "");
    const prog = $("#uploadProgressBox");
    const progTxt = $("#uploadProgressText");
    const progFill = $("#uploadProgressFill");
    prog.classList.add("show");
    progFill.style.width = "4%";

    const setFileBar = (fileIdx, filePct, label) => {{
      const overall = Math.round(((fileIdx + filePct / 100) / files.length) * 100);
      progFill.style.width = `${{Math.max(4, Math.min(100, overall))}}%`;
      progTxt.textContent = label;
    }};

    let okCount = 0;
    const errs = [];
    try {{
      for (let i = 0; i < files.length; i++) {{
        const file = files[i];
        const safeName = file.name.trim();
        if (!safeName || safeName.includes("/") || safeName.includes("\\\\") || safeName.includes("..")) {{
          errs.push(`${{file.name}}：文件名不合法`);
          continue;
        }}
        if (file.size > MAX_UPLOAD_BYTES) {{
          errs.push(`${{file.name}}：超过 25 MB 上限（${{fmtSize(file.size)}}）`);
          continue;
        }}
        try {{
          setFileBar(i, 10, `正在读取 ${{i + 1}} / ${{files.length}}：${{file.name}}（${{fmtSize(file.size)}}）…`);
          const b64 = await fileToBase64(file);
          const fullPath = targetFolder ? `${{targetFolder}}/${{safeName}}` : safeName;
          const putUrl = `https://api.github.com/repos/${{getVaultRepo()}}/contents/${{encodeRepoPath(fullPath)}}`;
          const existing = assetsFiles.find(x => x.path === fullPath);
          const body = {{
            message: `chore(assets): upload ${{fullPath}}`,
            content: b64,
            branch: ASSETS_BRANCH
          }};
          if (existing && existing.sha) body.sha = existing.sha;

          const sendPut = payload => xhrPutJson(putUrl, tok, payload, pct => {{
            const mapped = 15 + Math.round(pct * 0.77);
            setFileBar(
              i,
              mapped,
              pct < 100
                ? `正在上传 ${{i + 1}} / ${{files.length}}：${{file.name}}（${{pct}}%）…`
                : `等待 GitHub 写入提交：${{file.name}}…`
            );
          }});

          let res = await sendPut(body);
          if (!res.ok && (res.status === 422 || res.status === 409)) {{
            setFileBar(i, 92, `检测到同名文件或状态冲突，正在拉取最新 SHA 并自动重试：${{file.name}}…`);
            const metaRes = await fetch(`${{putUrl}}?ref=${{encodeURIComponent(ASSETS_BRANCH)}}&_t=${{Date.now()}}`, {{
              headers: ghHeaders(false),
              cache: "no-store"
            }});
            if (metaRes.ok) {{
              const liveMeta = await metaRes.json();
              if (liveMeta && liveMeta.sha) {{
                body.sha = liveMeta.sha;
                res = await sendPut(body);
              }}
            }}
          }}
          if (!res.ok) {{
            const msg = (res.json && res.json.message) ? `: ${{res.json.message}}` : "";
            throw new Error(`HTTP ${{res.status}}${{msg}}`);
          }}
          setFileBar(i, 100, `✅ 已上传 ${{i + 1}} / ${{files.length}}：${{file.name}}`);
          okCount++;
        }} catch (err) {{
          errs.push(`${{file.name}}：${{err.message}}`);
        }}
      }}
      progFill.style.width = "100%";
      await loadAssetsTree(true);
      if (okCount > 0) showBanner("#filesOkBanner", `✅ 成功上传 ${{okCount}} 个文件到「${{targetFolder || "根目录"}}」。`);
      if (errs.length) showBanner("#filesErrBanner", `部分文件上传失败：${{errs.join("；")}}`);
    }} finally {{
      isUploadingAssets = false;
      if (triggerBtn) triggerBtn.disabled = false;
      setTimeout(() => prog.classList.remove("show"), 900);
    }}
  }}

  async function fetchAssetBlob(fileObj) {{
    const r = await fetch(`https://api.github.com/repos/${{getVaultRepo()}}/git/blobs/${{fileObj.sha}}`, {{
      headers: ghHeaders(false),
      cache: "no-store"
    }});
    if (!r.ok) throw new Error(`拉取文件失败（HTTP ${{r.status}}）`);
    const bj = await r.json();
    const bytes = b64ToBytes(bj.content);
    const mime = MIME_MAP[fileObj.ext] || "application/octet-stream";
    return {{ bytes, mime, blob: new Blob([bytes], {{ type: mime }}), base64: String(bj.content || "").replace(/\\s+/g, "") }};
  }}

  async function previewAssetFile(path) {{
    const f = assetsFiles.find(x => x.path === path);
    if (!f) return;
    previewFileObj = f;
    const modal = $("#filePreviewModal");
    const body = $("#filePreviewBody");
    const openBtn = $("#fpOpenTabBtn");
    $("#fpTitle").textContent = f.name;
    $("#fpMeta").textContent = `路径：${{f.path}} · 大小：${{fmtSize(f.size)}} · 分支：${{ASSETS_BRANCH}}`;
    openBtn.style.display = "none";
    body.innerHTML = `<span style="color:var(--ink-3);font-size:13px;">⏳ 正在从私有库读取预览…</span>`;
    modal.classList.add("open");
    if (f.kind !== "img" && f.ext !== "pdf" && !["txt", "md", "json", "csv"].includes(f.ext)) {{
      body.innerHTML = `<div style="text-align:center;padding:34px 20px;">
        <div class="file-icon-box ${{esc(f.cls)}}" style="width:68px;height:68px;font-size:15px;margin:0 auto 14px;">${{esc(f.badge)}}</div>
        <div style="font-size:15px;font-weight:800;margin-bottom:6px;">${{esc(f.name)}}</div>
        <div style="font-size:12.6px;color:var(--ink-2);margin-bottom:16px;">此格式（<code>.${{esc(f.ext || "file")}}</code>）不支持浏览器内直显，请点击右上角「下载原文件」用本地软件打开。</div>
      </div>`;
      return;
    }}
    try {{
      if (previewBlobUrl) {{ URL.revokeObjectURL(previewBlobUrl); previewBlobUrl = ""; }}
      const data = await fetchAssetBlob(f);
      previewBlobUrl = URL.createObjectURL(data.blob);
      if (f.kind === "img") {{
        body.innerHTML = `<img src="${{previewBlobUrl}}" alt="${{esc(f.name)}}" />`;
        openBtn.style.display = "inline-flex";
      }} else if (f.ext === "pdf") {{
        body.innerHTML = `<iframe src="${{previewBlobUrl}}" title="${{esc(f.name)}}"></iframe>`;
        openBtn.style.display = "inline-flex";
      }} else {{
        const txt = new TextDecoder("utf-8").decode(data.bytes);
        body.innerHTML = `<pre>${{esc(txt)}}</pre>`;
      }}
    }} catch (err) {{
      body.innerHTML = `<div style="color:var(--err);font-weight:700;padding:24px;">预览失败：${{esc(err.message)}}</div>`;
    }}
  }}

  async function downloadAssetFile(path) {{
    const f = assetsFiles.find(x => x.path === path);
    if (!f) return;
    try {{
      toast(`⏳ 正在下载 ${{f.name}}…`);
      const data = await fetchAssetBlob(f);
      const url = URL.createObjectURL(data.blob);
      const a = document.createElement("a");
      a.href = url; a.download = f.name;
      document.body.appendChild(a); a.click(); a.remove();
      setTimeout(() => URL.revokeObjectURL(url), 2500);
      toast(`✅ 已开始下载 ${{f.name}}`);
    }} catch (err) {{
      showBanner("#filesErrBanner", `下载失败：${{err.message}}`);
    }}
  }}

  async function createFolder(fullFolderPath) {{
    const clean = cleanFolderPath(fullFolderPath);
    if (!clean) {{ toast("请输入有效的文件夹名称"); return; }}
    const tok = getToken();
    if (!tok) {{ switchPane("settings"); toast("请先配置 GitHub Token"); return; }}
    const keepPath = `${{clean}}/.keep`;
    const r = await fetch(`https://api.github.com/repos/${{getVaultRepo()}}/contents/${{encodeRepoPath(keepPath)}}`, {{
      method: "PUT",
      headers: {{ Authorization: `Bearer ${{tok}}`, Accept: "application/vnd.github+json", "Content-Type": "application/json" }},
      body: JSON.stringify({{ message: `chore(assets): create folder ${{clean}}/`, content: "", branch: ASSETS_BRANCH }})
    }});
    if (!r.ok) throw new Error(`创建文件夹失败（HTTP ${{r.status}}）`);
    currentFolder = clean;
    await loadAssetsTree(true);
    showBanner("#filesOkBanner", `✅ 已创建文件夹「${{clean}}/」`);
  }}

  async function moveAssetFile(oldPath, destFolderRaw) {{
    const f = assetsFiles.find(x => x.path === oldPath);
    if (!f) return;
    const destFolder = cleanFolderPath(destFolderRaw);
    const newPath = destFolder ? `${{destFolder}}/${{f.name}}` : f.name;
    if (newPath === oldPath) {{ toast("目标文件夹与当前位置相同"); return; }}
    const tok = getToken();
    if (!tok) {{ switchPane("settings"); toast("请先配置 GitHub Token"); return; }}
    const headers = {{ Authorization: `Bearer ${{tok}}`, Accept: "application/vnd.github+json", "Content-Type": "application/json" }};
    const data = await fetchAssetBlob(f);
    const existing = assetsFiles.find(x => x.path === newPath);
    const putBody = {{ message: `chore(assets): move ${{oldPath}} -> ${{newPath}}`, content: data.base64, branch: ASSETS_BRANCH }};
    if (existing && existing.sha) putBody.sha = existing.sha;
    const putRes = await fetch(`https://api.github.com/repos/${{getVaultRepo()}}/contents/${{encodeRepoPath(newPath)}}`, {{
      method: "PUT", headers, body: JSON.stringify(putBody)
    }});
    if (!putRes.ok) throw new Error(`写入目标路径失败（HTTP ${{putRes.status}}）`);
    const delRes = await fetch(`https://api.github.com/repos/${{getVaultRepo()}}/contents/${{encodeRepoPath(oldPath)}}`, {{
      method: "DELETE", headers,
      body: JSON.stringify({{ message: `chore(assets): remove old path after moving ${{f.name}}`, sha: f.sha, branch: ASSETS_BRANCH }})
    }});
    if (!delRes.ok) throw new Error(`新文件已写入，但删除旧路径失败（HTTP ${{delRes.status}}）`);
    await loadAssetsTree(true);
    showBanner("#filesOkBanner", `✅ 已将「${{f.name}}」移动到「${{destFolder || "根目录"}}」`);
  }}

  async function deleteAssetFile(path) {{
    const f = assetsFiles.find(x => x.path === path);
    if (!f) return;
    const ok = await askConfirm(`删除文件「${{f.name}}」？`, `将从私有库 ${{ASSETS_BRANCH}} 分支删除 ${{f.path}}（Git 提交历史中仍可找回）。`, "确认删除", "btn-warm");
    if (!ok) return;
    const tok = getToken();
    const r = await fetch(`https://api.github.com/repos/${{getVaultRepo()}}/contents/${{encodeRepoPath(f.path)}}`, {{
      method: "DELETE",
      headers: {{ Authorization: `Bearer ${{tok}}`, Accept: "application/vnd.github+json", "Content-Type": "application/json" }},
      body: JSON.stringify({{ message: `chore(assets): delete ${{f.path}}`, sha: f.sha, branch: ASSETS_BRANCH }})
    }});
    if (!r.ok) {{ showBanner("#filesErrBanner", `删除失败（HTTP ${{r.status}}）`); return; }}
    await loadAssetsTree(true);
    showBanner("#filesOkBanner", `✅ 已删除「${{f.name}}」`);
  }}

  async function deleteEmptyFolder(folderPath) {{
    if (!folderPath) return;
    const ok = await askConfirm(`删除空文件夹「${{folderPath}}/」？`, `将移除该文件夹下的 .keep 占位文件。`, "确认删除", "btn-warm");
    if (!ok) return;
    const tok = getToken();
    const keepPath = `${{folderPath}}/.keep`;
    const metaRes = await fetch(`https://api.github.com/repos/${{getVaultRepo()}}/contents/${{encodeRepoPath(keepPath)}}?ref=${{encodeURIComponent(ASSETS_BRANCH)}}`, {{
      headers: ghHeaders(false), cache: "no-store"
    }});
    if (!metaRes.ok) {{ showBanner("#filesErrBanner", `未找到占位文件 ${{keepPath}}（HTTP ${{metaRes.status}}）`); return; }}
    const meta = await metaRes.json();
    const delRes = await fetch(`https://api.github.com/repos/${{getVaultRepo()}}/contents/${{encodeRepoPath(keepPath)}}`, {{
      method: "DELETE",
      headers: {{ Authorization: `Bearer ${{tok}}`, Accept: "application/vnd.github+json", "Content-Type": "application/json" }},
      body: JSON.stringify({{ message: `chore(assets): delete empty folder ${{folderPath}}/`, sha: meta.sha, branch: ASSETS_BRANCH }})
    }});
    if (!delRes.ok) {{ showBanner("#filesErrBanner", `删除失败（HTTP ${{delRes.status}}）`); return; }}
    const slash = folderPath.lastIndexOf("/");
    currentFolder = slash >= 0 ? folderPath.slice(0, slash) : "";
    await loadAssetsTree(true);
    showBanner("#filesOkBanner", `✅ 已删除空文件夹「${{folderPath}}/」`);
  }}

  function openNewFolderModal() {{
    $("#nfParentInput").value = currentFolder;
    $("#nfNameInput").value = "";
    const prefixes = Array.from(new Set(["icn", "ict", "xigai", "公共资料"].concat((vaultCatalog || []).map(c => c.slug).filter(Boolean))));
    $("#nfQuickPrefixes").innerHTML = prefixes.map(p => `<button type="button" class="btn btn-xs" data-nf-prefix="${{esc(p)}}">${{esc(p)}}</button>`).join("");
    $("#newFolderModal").classList.add("open");
    setTimeout(() => $("#nfNameInput").focus(), 20);
  }}
  function openMoveFileModal(path) {{
    const f = assetsFiles.find(x => x.path === path);
    if (!f) return;
    movingFilePath = path;
    $("#mvSourceText").textContent = `当前文件：${{f.path}}`;
    $("#mvCustomInput").value = "";
    const opts = [`<option value="">（根目录）</option>`].concat(
      Array.from(assetsFolders).sort((a, b) => a.localeCompare(b, "zh-CN"))
        .map(fp => `<option value="${{esc(fp)}}" ${{fp === f.folder ? "selected" : ""}}>${{esc(fp)}}/</option>`)
    );
    $("#mvFolderSelect").innerHTML = opts.join("");
    $("#moveFileModal").classList.add("open");
  }}

  /* ===== Course Sandbox & New-Tab Preview ===== */
  async function loadCourseHtmlFromVault(slug) {{
    const tok = getToken();
    if (!tok) throw new Error("请先配置 GitHub Token。");
    const c = (vaultCatalog || []).find(x => x.slug === slug) || {{ slug, branch: slug, title: slug }};
    const branch = c.branch || slug;
    const f = await fetchRepoFileText(getVaultRepo(), "index.html", branch);
    return {{ course: c, html: f.text }};
  }}
  async function openCourseSandbox(slug) {{
    if (!getToken()) {{ switchPane("settings"); toast("请先填写 GitHub Token"); return; }}
    const modal = $("#courseSandboxModal");
    const frame = $("#csFrame");
    const openBtn = $("#csOpenTabBtn");
    $("#csTitle").textContent = `正在载入《${{slug}}》…`;
    $("#csSub").textContent = `从私有库 ${{getVaultRepo()}} 读取分支内容`;
    openBtn.disabled = true;
    frame.srcdoc = `<!DOCTYPE html><html lang="zh-CN"><head><meta charset="UTF-8"><\\/head><body style="font-family:sans-serif;background:#f5efe4;color:#2c231c;display:grid;place-items:center;height:100vh;margin:0;"><div><h3>🔒 正在载入私有课程沙盒…</h3></div><\\/body><\\/html>`;
    modal.classList.add("open");
    try {{
      const data = await loadCourseHtmlFromVault(slug);
      if (courseSandboxBlobUrl) URL.revokeObjectURL(courseSandboxBlobUrl);
      courseSandboxBlobUrl = URL.createObjectURL(new Blob([data.html], {{ type: "text/html;charset=utf-8" }}));
      frame.removeAttribute("srcdoc");
      frame.src = courseSandboxBlobUrl;
      $("#csTitle").textContent = `沙盒内测 · ${{data.course.title || slug}}`;
      $("#csSub").textContent = `分支：${{data.course.branch || slug}} · 单文件 ${{(data.html.length / 1024).toFixed(0)}} KB · 仅在当前浏览器渲染`;
      openBtn.disabled = false;
    }} catch (err) {{
      frame.srcdoc = `<!DOCTYPE html><html lang="zh-CN"><head><meta charset="UTF-8"><\\/head><body style="font-family:sans-serif;padding:32px;color:#b8423f;"><h3>载入失败</h3><p>${{esc(err.message)}}</p><\\/body><\\/html>`;
      showBanner("#booksErrBanner", err.message);
    }}
  }}
  async function openCourseNewTab(slug) {{
    if (!getToken()) {{ switchPane("settings"); toast("请先填写 GitHub Token"); return; }}
    const win = window.open("", "_blank");
    if (win) {{
      win.document.write(`<!DOCTYPE html><html lang="zh-CN"><head><meta charset="UTF-8"><title>正在载入…</title><\\/head><body style="font-family:sans-serif;background:#f5efe4;color:#2c231c;display:grid;place-items:center;height:100vh;margin:0;"><div style="text-align:center;"><h3>🔒 正在从私有缓冲库载入《${{esc(slug)}}》…</h3></div><\\/body><\\/html>`);
    }}
    try {{
      const data = await loadCourseHtmlFromVault(slug);
      const url = URL.createObjectURL(new Blob([data.html], {{ type: "text/html;charset=utf-8" }}));
      if (win) win.location.replace(url);
      else toast("浏览器拦截了新标签页，请允许弹窗或改用沙盒内测。");
      setTimeout(() => URL.revokeObjectURL(url), 60000);
    }} catch (err) {{
      if (win) win.document.body.innerHTML = `<div style="font-family:sans-serif;padding:32px;color:#b8423f;"><h3>载入失败</h3><p>${{esc(err.message)}}</p></div>`;
      showBanner("#booksErrBanner", err.message);
    }}
  }}

  /* ===== Workflow Dispatch & Race-Free Polling ===== */
  async function dispatchAndPollWorkflow(wfFile, inputs, bannerSel, okLabel, onDone) {{
    const tok = getToken();
    if (!tok) {{ switchPane("settings"); toast("请先配置 GitHub Token"); return; }}
    const headers = {{ Authorization: `Bearer ${{tok}}`, Accept: "application/vnd.github+json", "Content-Type": "application/json" }};
    showBanner(bannerSel, `⏳ 正在快照工作流状态并发送「${{esc(okLabel)}}」指令…`, true);
    try {{
      let prevWfId = 0, prevDepId = 0;
      const [p1, p2] = await Promise.all([
        fetch(`https://api.github.com/repos/${{PUBLIC_REPO}}/actions/workflows/${{wfFile}}/runs?per_page=1`, {{ headers, cache: "no-store" }}),
        fetch(`https://api.github.com/repos/${{PUBLIC_REPO}}/actions/workflows/deploy-pages.yml/runs?per_page=1`, {{ headers, cache: "no-store" }})
      ]);
      if (p1.ok) {{ const j = await p1.json(); prevWfId = (j.workflow_runs && j.workflow_runs[0] && j.workflow_runs[0].id) || 0; }}
      if (p2.ok) {{ const j = await p2.json(); prevDepId = (j.workflow_runs && j.workflow_runs[0] && j.workflow_runs[0].id) || 0; }}

      const disp = await fetch(`https://api.github.com/repos/${{PUBLIC_REPO}}/actions/workflows/${{wfFile}}/dispatches`, {{
        method: "POST", headers, body: JSON.stringify({{ ref: "main", inputs }})
      }});
      if (!disp.ok) throw new Error(`触发 ${{wfFile}} 失败（HTTP ${{disp.status}}），请确认 Token 含 Actions: Read and write。`);

      showBanner(bannerSel, `🚀 已触发「${{esc(okLabel)}}」，等待云端启动… <a href="${{REPO_URL}}/actions/workflows/${{esc(wfFile)}}" target="_blank" rel="noopener">查看 Actions ↗</a>`, true);

      const startDeployPoll = () => {{
        let dTries = 0;
        const dTimer = setInterval(async () => {{
          dTries++;
          try {{
            const dr = await fetch(`https://api.github.com/repos/${{PUBLIC_REPO}}/actions/workflows/deploy-pages.yml/runs?per_page=2`, {{ headers, cache: "no-store" }});
            if (dr.ok) {{
              const dj = await dr.json();
              const run = (dj.workflow_runs || []).find(item => item.id !== prevDepId);
              if (run) {{
                if (run.status === "completed") {{
                  clearInterval(dTimer);
                  await refreshAll();
                  if (run.conclusion === "success") {{
                    showBanner(bannerSel, `✅ 「${{esc(okLabel)}}」已完成并成功部署至正式站！ <a href="../" target="_blank" rel="noopener">打开正式站 ↗</a>`, true);
                  }} else {{
                    showBanner(bannerSel, `⚠️ 「${{esc(okLabel)}}」同步完毕，但 Pages 部署状态为 ${{esc(run.conclusion)}}。<a href="${{esc(run.html_url)}}" target="_blank" rel="noopener">查看日志 ↗</a>`, true);
                  }}
                  if (onDone) onDone(run.conclusion === "success");
                  return;
                }}
                showBanner(bannerSel, `🌐 正在重新部署 GitHub Pages（${{esc(run.status)}}）… <a href="${{esc(run.html_url)}}" target="_blank" rel="noopener">实时日志 ↗</a>`, true);
              }}
            }}
          }} catch (e) {{}}
          if (dTries >= 32) clearInterval(dTimer);
        }}, 4000);
        return dTimer;
      }};

      let tries = 0;
      const timer = setInterval(async () => {{
        tries++;
        try {{
          const r = await fetch(`https://api.github.com/repos/${{PUBLIC_REPO}}/actions/workflows/${{wfFile}}/runs?per_page=3`, {{ headers, cache: "no-store" }});
          if (r.ok) {{
            const j = await r.json();
            const run = (j.workflow_runs || []).find(item => item.id !== prevWfId);
            if (run) {{
              if (run.status === "completed") {{
                clearInterval(timer);
                if (run.conclusion === "success") {{
                  showBanner(bannerSel, `✅ 「${{esc(okLabel)}}」云端执行成功，正在等待 GitHub Pages 部署… <a href="${{esc(run.html_url)}}" target="_blank" rel="noopener">查看记录 ↗</a>`, true);
                  if (wfFile === "shelf-manage.yml") shelfDepPoll = startDeployPoll();
                  else uiDepPoll = startDeployPoll();
                }} else {{
                  showBanner(bannerSel, `❌ 「${{esc(okLabel)}}」执行失败（${{esc(run.conclusion)}}）。<a href="${{esc(run.html_url)}}" target="_blank" rel="noopener">查看错误日志 ↗</a>`, true);
                  await refreshAll();
                }}
                return;
              }}
              showBanner(bannerSel, `🔄 「${{esc(okLabel)}}」执行中（${{esc(run.status)}}）… <a href="${{esc(run.html_url)}}" target="_blank" rel="noopener">实时日志 ↗</a>`, true);
            }}
          }}
        }} catch (e) {{}}
        if (tries >= 32) clearInterval(timer);
      }}, 4000);
      if (wfFile === "shelf-manage.yml") shelfWfPoll = timer;
      else uiWfPoll = timer;
    }} catch (err) {{
      showBanner(bannerSel, `❌ ${{esc(err.message)}}`, true);
    }}
  }}

  /* ===== UI Staging Sandbox Loader ===== */
  async function loadStagingPreview() {{
    if (!getToken()) {{ switchPane("settings"); toast("请先配置 GitHub Token"); return; }}
    const frame = $("#uiSandboxFrame");
    const status = $("#uiSandboxStatus");
    const openBtn = $("#openStagingNewTabBtn");
    const btn = $("#loadStagingPreviewBtn");
    btn.disabled = true; btn.textContent = "⏳ 载入中…";
    status.textContent = `正在从私有库 ${{getStagingBranch()}} 拉取 staging_index.html…`;
    openBtn.disabled = true;
    try {{
      const f = await fetchRepoFileText(getVaultRepo(), "staging_index.html", getStagingBranch());
      if (stagingBlobUrl) URL.revokeObjectURL(stagingBlobUrl);
      stagingBlobUrl = URL.createObjectURL(new Blob([f.text], {{ type: "text/html;charset=utf-8" }}));
      frame.removeAttribute("srcdoc");
      frame.src = stagingBlobUrl;
      openBtn.disabled = false;
      status.textContent = `🟢 已载入预发测试版首页（${{f.text.length < 10240 ? (f.text.length / 1024).toFixed(1) : (f.text.length / 1024).toFixed(0)}} KB · ${{getStagingBranch()}}）`;
      toast("✅ 已载入测试版门户首页");
    }} catch (err) {{
      status.textContent = `❌ 载入失败：${{err.message}}`;
      showBanner("#uiErrBanner", err.message);
    }}
    btn.disabled = false; btn.textContent = "🔄 载入测试版首页";
  }}

  /* ===== Full-Site Diagnostics ===== */
  async function runDiagnostics() {{
    const btn = $("#runDiagBtn");
    const body = $("#diagTableBody");
    const pill = $("#diagSummaryPill");
    btn.disabled = true; btn.textContent = "检测中…";
    pill.className = "pill pill-warn"; pill.textContent = "检查中…";

    const checks = [];
    const probeHttp = async (label, url, expectOk) => {{
      try {{
        const r = await fetch(url, {{ method: "HEAD", cache: "no-store" }});
        const ok = expectOk ? r.ok : (r.status === 404);
        checks.push({{ label, target: url, ok, detail: `HTTP ${{r.status}}${{expectOk ? "" : "（未上架应为 404）"}}` }});
      }} catch (e) {{
        checks.push({{ label, target: url, ok: false, detail: `请求失败: ${{e.message}}` }});
      }}
    }};

    const httpTasks = [
      probeHttp("正式站首页", "../", true),
      probeHttp("管理工作室", "./", true)
    ];
    (livePublicCourses || BUILT_COURSES).forEach(c => {{
      httpTasks.push(probeHttp(`已上架：${{c.slug}}`, `../${{encodeURIComponent(c.slug)}}/`, true));
    }});
    const pubSlugs = new Set((livePublicCourses || BUILT_COURSES).map(c => c.slug));
    (vaultCatalog || []).filter(c => !pubSlugs.has(c.slug)).forEach(c => {{
      httpTasks.push(probeHttp(`未上架隔离：${{c.slug}}`, `../${{encodeURIComponent(c.slug)}}/`, false));
    }});

    const wfCheck = async wf => {{
      try {{
        const r = await fetch(`https://api.github.com/repos/${{PUBLIC_REPO}}/actions/workflows/${{wf}}`, {{ headers: ghHeaders(false), cache: "no-store" }});
        checks.push({{ label: `工作流：${{wf}}`, target: PUBLIC_REPO, ok: r.ok, detail: r.ok ? "存在且可读取" : `HTTP ${{r.status}}` }});
      }} catch (e) {{
        checks.push({{ label: `工作流：${{wf}}`, target: PUBLIC_REPO, ok: false, detail: e.message }});
      }}
    }};
    await Promise.all(httpTasks.concat([wfCheck("deploy-pages.yml"), wfCheck("shelf-manage.yml"), wfCheck("promote-ui.yml")]));

    // Branch parity check
    (livePublicCourses || []).forEach(c => {{
      const br = c.branch || c.slug;
      if (publicBranchShas[br] && vaultBranchShas[br]) {{
        const same = publicBranchShas[br] === vaultBranchShas[br];
        checks.push({{
          label: `分支同步：${{br}}`,
          target: `Public vs Vault`,
          ok: same,
          detail: same ? `一致 (${{shortSha(publicBranchShas[br])}})` : `Public ${{shortSha(publicBranchShas[br])}} ≠ Vault ${{shortSha(vaultBranchShas[br])}}`
        }});
      }}
    }});

    const passCnt = checks.filter(x => x.ok).length;
    pill.className = passCnt === checks.length ? "pill pill-ok" : "pill pill-warn";
    pill.textContent = `${{passCnt}} / ${{checks.length}} 通过`;
    body.innerHTML = checks.map(ch => `
      <tr>
        <td><strong>${{esc(ch.label)}}</strong></td>
        <td><code class="mono">${{esc(ch.target)}}</code></td>
        <td>${{ch.ok ? `<span class="pill pill-ok">通过</span>` : `<span class="pill pill-err">需关注</span>`}}</td>
        <td>${{esc(ch.detail)}}</td>
      </tr>
    `).join("");
    btn.disabled = false; btn.textContent = "▶ 运行全站体检";
  }}

  function exportAllLocalData() {{
    const data = {{ format: "tgu_portal_all_backup_v1", exportedAt: new Date().toISOString(), portalState: null, courses: {{}} }};
    try {{ const p = localStorage.getItem(PORTAL_KEY); if (p) data.portalState = JSON.parse(p); }} catch (e) {{}}
    const allCourses = BUILT_COURSES.concat(vaultCatalog || []);
    allCourses.forEach(c => {{
      const key = c && c.storage && c.storage.key;
      if (!key) return;
      try {{ const raw = localStorage.getItem(key); if (raw) data.courses[key] = JSON.parse(raw); }} catch (e) {{}}
    }});
    const url = URL.createObjectURL(new Blob([JSON.stringify(data, null, 2)], {{ type: "application/json;charset=utf-8" }}));
    const a = document.createElement("a");
    a.href = url;
    a.download = `TGU自动化_本地数据备份_${{new Date().toISOString().slice(0, 10)}}.json`;
    document.body.appendChild(a); a.click(); a.remove();
    setTimeout(() => URL.revokeObjectURL(url), 1500);
    toast("✅ 已导出全部本地学习数据");
  }}

  /* ===== Auth Gate Control ===== */
  function enterStudio() {{
    $("#authGateScreen").style.display = "none";
    $("#studioShell").classList.add("is-open");
    $("#vaultRepoInput").value = getVaultRepo();
    $("#stagingBranchInput").value = getStagingBranch();
    $("#ghTokenInput").value = getToken();
    try {{ $("#persistTokenChk").checked = !!localStorage.getItem(GH_TOKEN_LOCAL_KEY); }} catch (e) {{}}
    renderPublishedBooks();
    renderVaultPending();
    renderStorageTable();
    refreshAll();
  }}
  function lockAndLogout() {{
    [shelfWfPoll, shelfDepPoll, uiWfPoll, uiDepPoll].forEach(t => {{ if (t) clearInterval(t); }});
    try {{
      sessionStorage.removeItem(ADMIN_SESSION_KEY);
      BUILT_COURSES.forEach(c => sessionStorage.removeItem("tgu_preview_pass_" + c.slug));
    }} catch (e) {{}}
    if (stagingBlobUrl) {{ URL.revokeObjectURL(stagingBlobUrl); stagingBlobUrl = ""; }}
    if (courseSandboxBlobUrl) {{ URL.revokeObjectURL(courseSandboxBlobUrl); courseSandboxBlobUrl = ""; }}
    if (previewBlobUrl) {{ URL.revokeObjectURL(previewBlobUrl); previewBlobUrl = ""; }}
    assetsLoaded = false; assetsFiles = []; assetsFolders = new Set();
    $("#studioShell").classList.remove("is-open");
    $("#authGateScreen").style.display = "flex";
    $("#loginPwInput").value = "";
    toast("🔒 已锁定并退出工作室");
  }}

  /* ===== Bind Events ===== */
  function bindEvents() {{
    $("#loginToggleBtn").addEventListener("click", () => {{
      const inp = $("#loginPwInput");
      const show = inp.type === "password";
      inp.type = show ? "text" : "password";
      $("#loginToggleBtn").textContent = show ? "隐藏" : "显示";
    }});
    $("#loginForm").addEventListener("submit", async e => {{
      e.preventDefault();
      showBanner("#loginErrBanner", "");
      const pw = $("#loginPwInput").value.trim();
      const btn = $("#loginSubmitBtn");
      btn.disabled = true; btn.textContent = "验证中…";
      try {{
        const ok = await verifyPw(pw);
        if (!ok) {{
          showBanner("#loginErrBanner", "口令不正确，请重试。");
          btn.disabled = false; btn.textContent = "验证并进入工作室";
          $("#loginPwInput").select();
          return;
        }}
        sessionStorage.setItem(ADMIN_SESSION_KEY, "1");
        BUILT_COURSES.forEach(c => {{ try {{ sessionStorage.setItem("tgu_preview_pass_" + c.slug, pw); }} catch (er) {{}} }});
        btn.disabled = false; btn.textContent = "验证并进入工作室";
        enterStudio();
      }} catch (err) {{
        showBanner("#loginErrBanner", "当前环境不支持 Web Crypto API（请使用 HTTPS 或 localhost）。");
        btn.disabled = false; btn.textContent = "验证并进入工作室";
      }}
    }});

    $("#themeToggleBtn").addEventListener("click", () => {{
      applyTheme(document.documentElement.getAttribute("data-mode") === "dark" ? "light" : "dark");
    }});
    $("#refreshAllBtn").addEventListener("click", refreshAll);
    $("#booksReloadBtn").addEventListener("click", refreshAll);
    $("#uiRefreshBtn").addEventListener("click", refreshAll);
    $("#topLogoutBtn").addEventListener("click", lockAndLogout);
    $("#settingsLogoutBtn").addEventListener("click", lockAndLogout);

    $$(".nav-btn").forEach(b => b.addEventListener("click", () => switchPane(b.dataset.pane)));
    document.addEventListener("click", async e => {{
      const gp = e.target.closest("[data-goto-pane]");
      if (gp) {{ switchPane(gp.dataset.gotoPane); return; }}

      const sb = e.target.closest("[data-sandbox-course]");
      if (sb) {{ openCourseSandbox(sb.dataset.sandboxCourse); return; }}

      const nt = e.target.closest("[data-newtab-course]");
      if (nt) {{ openCourseNewTab(nt.dataset.newtabCourse); return; }}

      const pub = e.target.closest("[data-publish-slug]");
      if (pub) {{
        const slug = pub.dataset.publishSlug;
        const isSync = pub.dataset.publishMode === "sync";
        const ok = await askConfirm(
          isSync ? `同步更新《${{slug}}》到正式站？` : `确认正式上架《${{slug}}》？`,
          isSync
            ? `将把私有缓冲库 '${{slug}}' 分支的最新内容强制同步到公开库，并更新正式站 courses.json 与 GitHub Pages。`
            : `将把私有缓冲库 '${{slug}}' 分支发布至公开仓库，所有访客均可公开访问。确认已在沙盒完成内测？`,
          isSync ? "确认同步更新" : "确认正式上架",
          "btn-ok"
        );
        if (ok) dispatchAndPollWorkflow("shelf-manage.yml", {{ action: "publish", slug, vault_repo: getVaultRepo() }}, "#shelfWfBanner", `${{slug}} ${{isSync ? "同步更新" : "上架"}}`);
        return;
      }}

      const unp = e.target.closest("[data-unpublish-slug]");
      if (unp) {{
        const slug = unp.dataset.unpublishSlug;
        const ok = await askConfirm(
          `确认下架《${{slug}}》？`,
          `将从正式站公开仓库移除 '${{slug}}'（私有缓冲库中的源码与历史记录完整保留，随时可重新上架）。`,
          "确认下架",
          "btn-warm"
        );
        if (ok) dispatchAndPollWorkflow("shelf-manage.yml", {{ action: "unpublish", slug, vault_repo: getVaultRepo() }}, "#shelfWfBanner", `${{slug}} 下架`);
        return;
      }}

      const rb = e.target.closest("[data-rollback-sha]");
      if (rb) {{
        const sha = rb.dataset.rollbackSha;
        const ok = await askConfirm(
          `回滚正式站界面到 ${{shortSha(sha)}}？`,
          `将通过 promote-ui.yml 把正式站 scripts/build_portal.py（及 render_admin.py）恢复到提交 ${{sha}}，不会影响 courses.json 与 admin_auth.json。`,
          "确认回滚",
          "btn-warm"
        );
        if (ok) dispatchAndPollWorkflow("promote-ui.yml", {{ action: "rollback", vault_repo: getVaultRepo(), staging_branch: getStagingBranch(), rollback_sha: sha }}, "#uiWfBanner", `界面回滚 ${{shortSha(sha)}}`);
        return;
      }}

      const nfPref = e.target.closest("[data-nf-prefix]");
      if (nfPref) {{ $("#nfParentInput").value = nfPref.dataset.nfPrefix; $("#nfNameInput").focus(); return; }}
      const navFld = e.target.closest("[data-nav-folder]");
      if (navFld) {{ currentFolder = navFld.dataset.navFolder || ""; fileSearchQuery = ""; $("#fileSearchInput").value = ""; renderFilesUI(); return; }}
      const pvFile = e.target.closest("[data-preview-file]");
      if (pvFile) {{ previewAssetFile(pvFile.dataset.previewFile); return; }}
      const dlFile = e.target.closest("[data-download-file]");
      if (dlFile) {{ downloadAssetFile(dlFile.dataset.downloadFile); return; }}
      const mvFile = e.target.closest("[data-move-file]");
      if (mvFile) {{ openMoveFileModal(mvFile.dataset.moveFile); return; }}
      const delFile = e.target.closest("[data-delete-file]");
      if (delFile) {{ deleteAssetFile(delFile.dataset.deleteFile); return; }}
    }});

    // Private Files & Folder Library controls
    $("#newFolderBtn").addEventListener("click", openNewFolderModal);
    $("#refreshFilesBtn").addEventListener("click", () => loadAssetsTree(false));
    $("#uploadTriggerBtn").addEventListener("click", () => {{ if (!isUploadingAssets) $("#fileUploadInput").click(); }});
    $("#deleteFolderBtn").addEventListener("click", () => deleteEmptyFolder(currentFolder));
    $("#fileSearchInput").addEventListener("input", e => {{ fileSearchQuery = e.target.value; renderFilesUI(); }});
    $("#fileTypeChips").addEventListener("click", e => {{
      const b = e.target.closest("[data-ftype]");
      if (!b) return;
      fileTypeFilter = b.dataset.ftype;
      $$(".type-chip", $("#fileTypeChips")).forEach(x => x.classList.toggle("active", x === b));
      renderFilesUI();
    }});
    const dz = $("#fileDropZone"), fInp = $("#fileUploadInput");
    fInp.addEventListener("click", e => e.stopPropagation());
    dz.addEventListener("click", e => {{ if (e.target === fInp || isUploadingAssets) return; fInp.click(); }});
    dz.addEventListener("keydown", e => {{ if ((e.key === "Enter" || e.key === " ") && !isUploadingAssets) {{ e.preventDefault(); fInp.click(); }} }});
    dz.addEventListener("dragover", e => {{ e.preventDefault(); dz.classList.add("is-dragover"); }});
    dz.addEventListener("dragleave", () => dz.classList.remove("is-dragover"));
    dz.addEventListener("drop", e => {{
      e.preventDefault(); dz.classList.remove("is-dragover");
      if (e.dataTransfer && e.dataTransfer.files && e.dataTransfer.files.length) uploadFilesToFolder(e.dataTransfer.files, currentFolder);
    }});
    fInp.addEventListener("change", () => {{
      if (fInp.files && fInp.files.length) uploadFilesToFolder(fInp.files, currentFolder);
      fInp.value = "";
    }});

    $("#nfCancelBtn").addEventListener("click", () => $("#newFolderModal").classList.remove("open"));
    $("#newFolderModal").addEventListener("click", e => {{ if (e.target.id === "newFolderModal") $("#newFolderModal").classList.remove("open"); }});
    $("#newFolderForm").addEventListener("submit", async e => {{
      e.preventDefault();
      const parent = cleanFolderPath($("#nfParentInput").value);
      const name = cleanFolderPath($("#nfNameInput").value);
      if (!name) return;
      const btn = $("#nfSubmitBtn");
      btn.disabled = true; btn.textContent = "创建中…";
      try {{
        await createFolder(parent ? `${{parent}}/${{name}}` : name);
        $("#newFolderModal").classList.remove("open");
      }} catch (err) {{ showBanner("#filesErrBanner", err.message); }}
      btn.disabled = false; btn.textContent = "创建文件夹";
    }});

    $("#mvCancelBtn").addEventListener("click", () => $("#moveFileModal").classList.remove("open"));
    $("#moveFileModal").addEventListener("click", e => {{ if (e.target.id === "moveFileModal") $("#moveFileModal").classList.remove("open"); }});
    $("#moveFileForm").addEventListener("submit", async e => {{
      e.preventDefault();
      const dest = $("#mvCustomInput").value.trim() || $("#mvFolderSelect").value;
      const btn = $("#mvSubmitBtn");
      btn.disabled = true; btn.textContent = "移动中…";
      try {{
        await moveAssetFile(movingFilePath, dest);
        $("#moveFileModal").classList.remove("open");
      }} catch (err) {{ showBanner("#filesErrBanner", err.message); }}
      btn.disabled = false; btn.textContent = "确认移动";
    }});

    $("#fpCloseBtn").addEventListener("click", () => $("#filePreviewModal").classList.remove("open"));
    $("#filePreviewModal").addEventListener("click", e => {{ if (e.target.id === "filePreviewModal") $("#filePreviewModal").classList.remove("open"); }});
    $("#fpDownloadBtn").addEventListener("click", () => {{ if (previewFileObj) downloadAssetFile(previewFileObj.path); }});
    $("#fpOpenTabBtn").addEventListener("click", () => {{ if (previewBlobUrl) window.open(previewBlobUrl, "_blank"); }});

    // Viewport switchers
    $$(".vp-group").forEach(grp => {{
      const targetId = grp.dataset.vpTarget;
      grp.addEventListener("click", e => {{
        const b = e.target.closest("[data-vp]");
        if (!b) return;
        $$("button", grp).forEach(x => x.classList.toggle("active", x === b));
        const frame = document.getElementById(targetId);
        if (frame) frame.style.width = b.dataset.vp;
      }});
    }});

    // Course Sandbox modal
    $("#csCloseBtn").addEventListener("click", () => $("#courseSandboxModal").classList.remove("open"));
    $("#courseSandboxModal").addEventListener("click", e => {{ if (e.target.id === "courseSandboxModal") $("#courseSandboxModal").classList.remove("open"); }});
    $("#csOpenTabBtn").addEventListener("click", () => {{ if (courseSandboxBlobUrl) window.open(courseSandboxBlobUrl, "_blank"); }});

    // UI Staging buttons
    $("#loadStagingPreviewBtn").addEventListener("click", loadStagingPreview);
    $("#openStagingNewTabBtn").addEventListener("click", () => {{ if (stagingBlobUrl) window.open(stagingBlobUrl, "_blank"); }});
    $("#promoteUiBtn").addEventListener("click", async () => {{
      const ok = await askConfirm(
        "推送测试版界面到正式对外网站？",
        `将从私有库 '${{getVaultRepo()}}' 的 '${{getStagingBranch()}}' 分支同步 scripts/build_portal.py 与 scripts/render_admin.py 到公开仓库 main，保留现有 courses.json 与 admin_auth.json。`,
        "确认正式发布",
        "btn-warm"
      );
      if (ok) dispatchAndPollWorkflow("promote-ui.yml", {{ action: "promote", vault_repo: getVaultRepo(), staging_branch: getStagingBranch(), rollback_sha: "" }}, "#uiWfBanner", "门户界面正式发布");
    }});

    // Confirm modal
    $("#confirmCancelBtn").addEventListener("click", () => closeConfirm(false));
    $("#confirmOkBtn").addEventListener("click", () => closeConfirm(true));
    $("#confirmModal").addEventListener("click", e => {{ if (e.target.id === "confirmModal") closeConfirm(false); }});

    // Metadata Editor
    $("#metaCourseSelect").addEventListener("change", () => {{
      const c = vaultCatalog.find(x => x.slug === $("#metaCourseSelect").value);
      if (c) fillMetaForm(c);
    }});
    $("#metaNewBtn").addEventListener("click", () => {{ fillMetaForm(null); $("#mSlug").focus(); }});
    $("#metaEditForm").addEventListener("submit", async e => {{
      e.preventDefault();
      showBanner("#metaOkBanner", ""); showBanner("#metaErrBanner", "");
      const slug = $("#mSlug").value.trim().toLowerCase();
      if (!/^[a-z0-9][a-z0-9_-]{{0,40}}$/.test(slug)) {{ showBanner("#metaErrBanner", "slug 只能包含小写字母、数字、下划线或短横线。"); return; }}
      const kw = $("#mKeywords").value.split(/[,，]/).map(s => s.trim()).filter(Boolean);
      const entry = {{
        slug,
        branch: $("#mBranch").value.trim() || slug,
        title: $("#mTitle").value.trim() || slug,
        subtitle: $("#mSubtitle").value.trim(),
        version: $("#mVersion").value.trim() || "v1.0.0",
        tag: $("#mTag").value.trim() || "专业课",
        category: $("#mTag").value.trim() || "专业课",
        semester: $("#mTag").value.trim() === "公共必修" ? "公共基础" : "专业核心",
        icon: $("#mIcon").value.trim() || slug.toUpperCase().slice(0, 3),
        downloadName: $("#mDownloadName").value.trim() || `${{$("#mTitle").value.trim() || slug}}.html`,
        accent: $("#mAccent").value.trim() || "#3d5a80",
        keywords: kw,
        stats: {{
          chapters: Number($("#mChapters").value) || 0,
          cards: Number($("#mCards").value) || 0,
          quizzes: Number($("#mQuizzes").value) || 0,
          flashcards: Number($("#mFlashcards").value) || 0
        }},
        storage: {{
          key: $("#mStorageKey").value.trim() || `tgu_${{slug}}_state_v1`,
          masteredField: "mastered",
          starredField: "starred",
          wrongField: "wrongQuizIds"
        }}
      }};
      const next = vaultCatalog.slice();
      const idx = next.findIndex(x => x.slug === slug);
      if (idx >= 0) {{
        entry.storage = Object.assign({{}}, next[idx].storage || {{}}, {{ key: entry.storage.key }});
        next[idx] = Object.assign({{}}, next[idx], entry);
      }} else {{
        next.push(entry);
      }}
      const btn = $("#metaSaveBtn");
      btn.disabled = true; btn.textContent = "提交中…";
      try {{
        await commitJsonFile(getVaultRepo(), "vault_courses.json", "main", next, `chore(meta): update '${{slug}}' via admin studio`);
        vaultCatalog = next;
        editingNewMeta = false;
        renderMetaEditorSelect();
        $("#metaCourseSelect").value = slug;
        renderVaultPending();
        renderPublishedBooks();
        showBanner("#metaOkBanner", `✅ 已保存并提交 '${{slug}}' 至私有库 vault_courses.json。`);
      }} catch (err) {{
        showBanner("#metaErrBanner", err.message);
      }}
      btn.disabled = false; btn.textContent = "💾 保存并提交至私有库 vault_courses.json";
    }});
    $("#metaDeleteBtn").addEventListener("click", async () => {{
      const slug = $("#mSlug").value.trim();
      if (!slug) return;
      const ok = await askConfirm(`删除 '${{slug}}' 的登记项？`, `仅从私有库 vault_courses.json 移除登记，不会删除 Git 分支。`, "确认删除", "btn-warm");
      if (!ok) return;
      try {{
        const next = vaultCatalog.filter(x => x.slug !== slug);
        await commitJsonFile(getVaultRepo(), "vault_courses.json", "main", next, `chore(meta): remove '${{slug}}' from vault catalog`);
        vaultCatalog = next;
        renderMetaEditorSelect();
        renderVaultPending();
        showBanner("#metaOkBanner", `✅ 已从 vault_courses.json 移除 '${{slug}}'。`);
      }} catch (err) {{ showBanner("#metaErrBanner", err.message); }}
    }});

    // Diagnostics & Export
    $("#runDiagBtn").addEventListener("click", runDiagnostics);
    $("#exportLocalDataBtn").addEventListener("click", exportAllLocalData);

    // Password Management
    $("#changePwForm").addEventListener("submit", async e => {{
      e.preventDefault();
      showBanner("#pwOkBanner", ""); showBanner("#pwErrBanner", "");
      const cur = $("#curPwInput").value.trim(), nw = $("#newPwInput").value.trim(), cf = $("#cfPwInput").value.trim();
      if (nw.length < 6) {{ showBanner("#pwErrBanner", "新口令至少需要 6 位字符。"); return; }}
      if (nw !== cf) {{ showBanner("#pwErrBanner", "两次输入的新口令不一致。"); return; }}
      try {{
        const ok = await verifyPw(cur);
        if (!ok) {{ showBanner("#pwErrBanner", "当前口令验证失败。"); return; }}
        const nextAuth = await deriveAuth(nw);
        localStorage.setItem(ADMIN_AUTH_OVERRIDE_KEY, JSON.stringify(nextAuth));
        BUILT_COURSES.forEach(c => {{ try {{ sessionStorage.setItem("tgu_preview_pass_" + c.slug, nw); }} catch (er) {{}} }});
        $("#changePwForm").reset();
        showBanner("#pwOkBanner", "✅ 已生成新口令摘要并在本浏览器立即生效！如需全站生效，请点击「同步新密码到全站 (admin_auth.json)」。");
      }} catch (err) {{ showBanner("#pwErrBanner", err.message); }}
    }});
    $("#syncAuthBtn").addEventListener("click", async () => {{
      showBanner("#pwOkBanner", ""); showBanner("#pwErrBanner", "");
      try {{
        await commitJsonFile(PUBLIC_REPO, "admin_auth.json", "main", getEffectiveAuth(), "chore(admin): update salted verifier via admin studio");
        showBanner("#pwOkBanner", "✅ 已提交新密码摘要至公开仓库 main/admin_auth.json（仅哈希，不含明文）。");
      }} catch (err) {{ showBanner("#pwErrBanner", err.message); }}
    }});
    $("#copyAuthBtn").addEventListener("click", () => {{
      const txt = JSON.stringify(getEffectiveAuth(), null, 2);
      if (navigator.clipboard && navigator.clipboard.writeText) {{
        navigator.clipboard.writeText(txt).then(() => showBanner("#pwOkBanner", "已复制 admin_auth.json 摘要到剪贴板。")).catch(() => showBanner("#pwErrBanner", "复制失败。"));
      }}
    }});
    $("#resetAuthBtn").addEventListener("click", () => {{
      localStorage.removeItem(ADMIN_AUTH_OVERRIDE_KEY);
      showBanner("#pwOkBanner", "已清除本机覆盖，恢复使用仓库默认 admin_auth.json。");
    }});

    // Settings
    $("#saveSettingsBtn").addEventListener("click", () => {{
      showBanner("#settingsOkBanner", ""); showBanner("#settingsErrBanner", "");
      const vr = $("#vaultRepoInput").value.trim() || DEFAULT_VAULT_REPO;
      const sb = $("#stagingBranchInput").value.trim() || DEFAULT_STAGING_BRANCH;
      const tok = $("#ghTokenInput").value.trim();
      const persist = $("#persistTokenChk").checked;
      try {{
        localStorage.setItem(VAULT_REPO_KEY, vr);
        localStorage.setItem(STAGING_BRANCH_KEY, sb);
        sessionStorage.removeItem(GH_TOKEN_SESSION_KEY);
        localStorage.removeItem(GH_TOKEN_LOCAL_KEY);
        if (tok) {{
          if (persist) localStorage.setItem(GH_TOKEN_LOCAL_KEY, tok);
          else sessionStorage.setItem(GH_TOKEN_SESSION_KEY, tok);
        }}
        showBanner("#settingsOkBanner", tok ? "✅ 设置与 Token 已保存（仅存当前浏览器）。" : "已保存仓库地址（Token 为空）。");
        refreshAll();
      }} catch (e) {{ showBanner("#settingsErrBanner", e.message); }}
    }});
    $("#clearTokenBtn").addEventListener("click", () => {{
      sessionStorage.removeItem(GH_TOKEN_SESSION_KEY);
      localStorage.removeItem(GH_TOKEN_LOCAL_KEY);
      $("#ghTokenInput").value = "";
      vaultCatalog = [];
      showBanner("#settingsOkBanner", "已清除本地 Token。");
      refreshAll();
    }});
    $("#testAllConnBtn").addEventListener("click", async () => {{
      showBanner("#settingsOkBanner", ""); showBanner("#settingsErrBanner", "");
      const tok = $("#ghTokenInput").value.trim() || getToken();
      const vr = $("#vaultRepoInput").value.trim() || DEFAULT_VAULT_REPO;
      const sb = $("#stagingBranchInput").value.trim() || DEFAULT_STAGING_BRANCH;
      if (!tok) {{ showBanner("#settingsErrBanner", "请先填写 GitHub Fine-Grained Token。"); return; }}
      const h = {{ Authorization: `Bearer ${{tok}}`, Accept: "application/vnd.github+json" }};
      const probes = [
        ["私有库目录 vault_courses.json", `https://api.github.com/repos/${{vr}}/contents/vault_courses.json?ref=main`],
        [`预发分支 ${{sb}}`, `https://api.github.com/repos/${{vr}}/branches/${{encodeURIComponent(sb)}}`],
        [`资料库分支 ${{ASSETS_BRANCH}}`, `https://api.github.com/repos/${{vr}}/branches/${{encodeURIComponent(ASSETS_BRANCH)}}`],
        ["正式库目录 courses.json", `https://api.github.com/repos/${{PUBLIC_REPO}}/contents/courses.json?ref=main`],
        ["工作流 shelf-manage.yml", `https://api.github.com/repos/${{PUBLIC_REPO}}/actions/workflows/shelf-manage.yml`],
        ["工作流 promote-ui.yml", `https://api.github.com/repos/${{PUBLIC_REPO}}/actions/workflows/promote-ui.yml`]
      ];
      const results = await Promise.all(probes.map(async ([name, url]) => {{
        try {{
          const r = await fetch(url, {{ headers: h, cache: "no-store" }});
          return {{ name, ok: r.ok, code: r.status }};
        }} catch (e) {{
          return {{ name, ok: false, code: e.message }};
        }}
      }}));
      $("#connCheckResult").innerHTML = results.map(x => `<div style="display:flex;justify-content:space-between;align-items:center;padding:7px 10px;border-radius:8px;background:var(--surface-2);border:1px solid var(--border);margin-bottom:6px;font-size:12.4px;"><span>${{esc(x.name)}}</span>${{x.ok ? `<span class="pill pill-ok">✓ HTTP ${{esc(x.code)}}</span>` : `<span class="pill pill-err">✕ ${{esc(x.code)}}</span>`}}</div>`).join("");
      const allOk = results.every(x => x.ok);
      if (allOk) showBanner("#settingsOkBanner", "✅ 全部 6 项连接检查均已通过，可流畅执行资料管理、内测与发布工作流！");
      else showBanner("#settingsErrBanner", "部分检查未通过，请确认仓库名、分支名及 Token 权限（Contents & Actions RW）。");
    }});

    document.addEventListener("keydown", e => {{
      if (e.key === "Escape") {{
        $("#courseSandboxModal").classList.remove("open");
        $("#newFolderModal").classList.remove("open");
        $("#moveFileModal").classList.remove("open");
        $("#filePreviewModal").classList.remove("open");
        closeConfirm(false);
      }}
    }});
  }}

  loadInitialTheme();
  bindEvents();
  if (isAuthed()) enterStudio();
}})();
  </script>
</body>
</html>
"""
