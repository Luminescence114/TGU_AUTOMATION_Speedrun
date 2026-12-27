#!/usr/bin/env python3
"""Build Scheme A (Academic Bento Cockpit) unified GitHub Pages portal.

Pure Python 3 standard library. Reads courses.json, copies each checked-out
course branch's index.html into site/<slug>/index.html, extracts a lightweight
cross-course chapter/card search index, writes site/.nojekyll, and generates a
responsive Bento portal at site/index.html.
"""

from __future__ import annotations

import argparse
import html
import json
import pathlib
import re
import shutil
import subprocess
import sys


REPO_URL = "https://github.com/Luminescence114/TGU_AUTOMATION_Speedrun"
SKILL_URL = f"{REPO_URL}/blob/main/skills/interactive-study-web-guide/SKILL.md"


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


def strip_tags(raw: str) -> str:
    txt = re.sub(r"<[^>]+>", "", raw or "")
    txt = html.unescape(txt)
    return re.sub(r"\s+", " ", txt).strip()


def extract_js_json_array(text: str, var_name: str):
    """Extract a JSON array assigned to `const <var_name> = [...];` or `window.<var_name> = [...];`."""
    m = re.search(rf"(?:\b(?:const|let|var)\s+|window\.){re.escape(var_name)}\s*=\s*\[", text)
    if not m:
        return None
    start = m.end() - 1
    depth = 0
    in_str = False
    esc = False
    for i in range(start, len(text)):
        ch = text[i]
        if in_str:
            if esc:
                esc = False
            elif ch == "\\":
                esc = True
            elif ch == '"':
                in_str = False
        else:
            if ch == '"':
                in_str = True
            elif ch == "[":
                depth += 1
            elif ch == "]":
                depth -= 1
                if depth == 0:
                    try:
                        return json.loads(text[start : i + 1])
                    except json.JSONDecodeError:
                        return None
    return None


def extract_course_index(html_text: str, slug: str) -> tuple[str, list[dict]]:
    """Extract (detected_storage_key, lightweight_index_items) from any course index.html."""
    key_m = re.search(r"""(?:STORAGE_KEY|STORE_KEY)\s*=\s*['"]([^'"]+)['"]""", html_text)
    detected_key = key_m.group(1) if key_m else ""

    items: list[dict] = []

    # 1. Data-driven course (e.g., ICN: CHAPTERS/CARDS_DATA; ICT: window.ICT_CHAPTERS/ICT_CARDS)
    chapters_data = extract_js_json_array(html_text, "CHAPTERS")
    cards_data = extract_js_json_array(html_text, "CARDS_DATA")
    ch_anchor_prefix = "chapter-"
    if not (isinstance(chapters_data, list) and isinstance(cards_data, list) and cards_data):
        chapters_data = extract_js_json_array(html_text, "ICT_CHAPTERS")
        cards_data = extract_js_json_array(html_text, "ICT_CARDS")
        ch_anchor_prefix = "sec-"
    if isinstance(chapters_data, list) and isinstance(cards_data, list) and cards_data:
        ch_map = {}
        for ch in chapters_data:
            if isinstance(ch, dict) and ch.get("id"):
                code = str(ch.get("code") or ch.get("short") or ch["id"]).strip()
                name = str(ch.get("name") or ch.get("title") or "").strip()
                ch_map[ch["id"]] = code
                items.append({
                    "slug": slug,
                    "anchor": f"{ch_anchor_prefix}{ch['id']}",
                    "title": f"{code} {name}".strip() if code not in name else name,
                    "ch": code,
                    "kind": "chapter",
                })
        for c in cards_data:
            if isinstance(c, dict) and c.get("id") and c.get("title"):
                ch_label = ch_map.get(c.get("ch", ""), str(c.get("ch", "")).upper())
                items.append({
                    "slug": slug,
                    "anchor": f"card-{c['id']}",
                    "title": strip_tags(str(c["title"])),
                    "ch": ch_label,
                    "kind": "card",
                })
        return detected_key, items

    # 2. DOM-driven course (e.g., Xigai: <section class="chapter" id="ch0">...<article class="card" id="0-c1">)
    ch_sections = list(re.finditer(r'<section\s+class="chapter"[^>]*\bid="([^"]+)"[^>]*>', html_text))
    if ch_sections:
        ch_ranges = []
        for idx, sm in enumerate(ch_sections):
            ch_id = sm.group(1)
            sec_start = sm.start()
            sec_end = ch_sections[idx + 1].start() if idx + 1 < len(ch_sections) else len(html_text)
            seg = html_text[sec_start:sec_end]
            h2_m = re.search(r"<h2[^>]*>([\s\S]*?)</h2>", seg)
            num_m = re.search(r'class="ch-num"[^>]*>([\s\S]*?)</span>', seg)
            ch_num = strip_tags(num_m.group(1)) if num_m else ch_id.upper()
            ch_name = strip_tags(h2_m.group(1)) if h2_m else ch_id
            items.append({
                "slug": slug,
                "anchor": ch_id,
                "title": f"{ch_num} {ch_name}".strip(),
                "ch": ch_num,
                "kind": "chapter",
            })
            ch_ranges.append((sec_start, sec_end, ch_num))

        for cm in re.finditer(r'<article\s+class="card[^"]*"[^>]*\bid="([^"]+)"[^>]*>([\s\S]{0,1200}?)class="card-title"[^>]*>([\s\S]*?)</(?:h3|h4|div|span)>', html_text):
            card_id = cm.group(1)
            card_title = strip_tags(cm.group(3))
            if not card_title:
                continue
            pos = cm.start()
            ch_label = ""
            for s0, s1, lbl in ch_ranges:
                if s0 <= pos < s1:
                    ch_label = lbl
                    break
            items.append({
                "slug": slug,
                "anchor": card_id,
                "title": card_title,
                "ch": ch_label,
                "kind": "card",
            })
        return detected_key, items

    # 3. Generic fallback for future standalone HTML notes/summaries
    for hm in re.finditer(r'<(h[23])\s+[^>]*id="([^"]+)"[^>]*>([\s\S]*?)</\1>', html_text):
        title = strip_tags(hm.group(3))
        if title:
            items.append({
                "slug": slug,
                "anchor": hm.group(2),
                "title": title,
                "ch": "专题",
                "kind": "section",
            })
    return detected_key, items


def safe_json_for_script(obj) -> str:
    return json.dumps(obj, ensure_ascii=False).replace("</", "<\\/")


def render_portal(courses: list[dict], search_index: list[dict]) -> str:
    courses_json = safe_json_for_script(courses)
    index_json = safe_json_for_script(search_index)
    repo_url_json = safe_json_for_script(REPO_URL)

    return f"""<!DOCTYPE html>
<html lang="zh-CN" data-theme="crimson" data-mode="light">
<head>
  <meta charset="UTF-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1.0" />
  <title>TGU_AUTOMATION速通焚诀 · 学术 Bento 学习驾驶舱</title>
  <style>
    :root {{
      --font-sans: -apple-system, BlinkMacSystemFont, "Segoe UI", "PingFang SC", "Hiragino Sans GB", "Microsoft YaHei", Roboto, sans-serif;
      --font-mono: ui-monospace, SFMono-Regular, Menlo, Monaco, Consolas, monospace;

      /* 1. 绯红纸墨 (Default Light) */
      --bg: #faf7f5;
      --bg-subtle: #f3ede9;
      --surface: rgba(255, 255, 255, 0.84);
      --surface-solid: #ffffff;
      --surface-2: rgba(248, 244, 241, 0.92);
      --border: rgba(215, 200, 190, 0.78);
      --border-strong: #d5c5ba;
      --text: #27211e;
      --text-2: #5c504a;
      --text-3: #8a7b72;
      --accent: #b83b4a;
      --accent-soft: #fae9eb;
      --accent-text: #962836;
      --ok: #2f7d57;
      --ok-soft: #e6f5ed;
      --warn: #b45309;
      --warn-soft: #fef6e4;
      --err: #c4323b;
      --err-soft: #fde8e9;
      --shadow: 0 4px 18px rgba(39, 33, 30, 0.06);
      --shadow-lg: 0 14px 38px rgba(39, 33, 30, 0.14);
      --amb-1: rgba(236, 136, 154, 0.48);
      --amb-2: rgba(248, 188, 134, 0.44);
      --amb-3: rgba(154, 176, 244, 0.42);
      --radius: 18px;
    }}
    [data-theme="flexoki-light"] {{
      --bg: #fffcf0; --bg-subtle: #f2f0e5; --surface: rgba(255, 254, 248, 0.86); --surface-solid: #fffef8; --surface-2: #f6f4ea;
      --border: #e6e4d9; --border-strong: #cecdc3; --text: #100f0f; --text-2: #575653; --text-3: #878580;
      --accent: #205ea6; --accent-soft: #e6eff9; --accent-text: #17467d;
      --ok: #66800b; --ok-soft: #eff3df; --warn: #ad8301; --warn-soft: #fbf1d8;
      --amb-1: rgba(116, 182, 236, 0.48); --amb-2: rgba(244, 202, 118, 0.48); --amb-3: rgba(122, 212, 196, 0.42);
    }}
    [data-theme="vitesse-light"] {{
      --bg: #f8faf9; --bg-subtle: #eef3f1; --surface: rgba(255, 255, 255, 0.86); --surface-solid: #ffffff; --surface-2: #f3f7f5;
      --border: #dde6e2; --border-strong: #c5d4ce; --text: #27322e; --text-2: #53645e; --text-3: #7d8f88;
      --accent: #1c6b48; --accent-soft: #e3f3eb; --accent-text: #145236;
      --ok: #1e754f; --ok-soft: #e3f4ec; --warn-soft: #faf3dc;
      --amb-1: rgba(108, 206, 166, 0.46); --amb-2: rgba(132, 196, 228, 0.45); --amb-3: rgba(196, 226, 148, 0.42);
    }}
    [data-theme="aurora-mist"] {{
      --bg: #f5f7fc; --bg-subtle: #ebeef8; --surface: rgba(255, 255, 255, 0.85); --surface-solid: #ffffff; --surface-2: #f2f5fc;
      --border: #dde3f2; --border-strong: #c5cfe8; --text: #252b3b; --text-2: #525c75; --text-3: #7e88a3;
      --accent: #4f6bed; --accent-soft: #e9eeff; --accent-text: #364fc7;
      --ok: #1b8a6b; --ok-soft: #e3f6f0; --warn-soft: #fef5e0;
      --amb-1: rgba(118, 156, 254, 0.48); --amb-2: rgba(190, 146, 254, 0.44); --amb-3: rgba(108, 224, 210, 0.42);
    }}
    [data-theme="tokyo-night"] {{
      --bg: #161822; --bg-subtle: #11131b; --surface: rgba(31, 35, 53, 0.82); --surface-solid: #1f2335; --surface-2: rgba(38, 43, 66, 0.9);
      --border: #333957; --border-strong: #475078; --text: #d5ddf8; --text-2: #a9b4d9; --text-3: #7c87ad;
      --accent: #7aa2f7; --accent-soft: rgba(122, 162, 247, 0.17); --accent-text: #9ec0ff;
      --ok: #9ece6a; --ok-soft: rgba(158, 206, 106, 0.15);
      --warn: #e0af68; --warn-soft: rgba(224, 175, 104, 0.15);
      --err: #f7768e; --err-soft: rgba(247, 118, 142, 0.16);
      --shadow: 0 6px 22px rgba(6, 8, 16, 0.40); --shadow-lg: 0 16px 40px rgba(4, 6, 14, 0.58);
      --amb-1: rgba(122, 162, 247, 0.36); --amb-2: rgba(187, 154, 247, 0.32); --amb-3: rgba(115, 218, 202, 0.28);
    }}
    [data-theme="kanagawa"] {{
      --bg: #1c1c24; --bg-subtle: #16161d; --surface: rgba(38, 38, 50, 0.84); --surface-solid: #262632; --surface-2: #2f2f3f;
      --border: #3d3d52; --border-strong: #54546d; --text: #e2dec8; --text-2: #b9b49c; --text-3: #8c8875;
      --accent: #7e9cd8; --accent-soft: rgba(126, 156, 216, 0.18); --accent-text: #a2bdf0;
      --ok: #98bb6c; --ok-soft: rgba(152, 187, 108, 0.15);
      --warn: #ffa066; --warn-soft: rgba(255, 160, 102, 0.15);
      --err: #e46876; --err-soft: rgba(228, 104, 118, 0.16);
      --shadow: 0 6px 22px rgba(8, 8, 14, 0.42); --shadow-lg: 0 16px 40px rgba(6, 6, 12, 0.58);
      --amb-1: rgba(126, 156, 216, 0.34); --amb-2: rgba(230, 195, 132, 0.26); --amb-3: rgba(149, 127, 184, 0.32);
    }}
    [data-theme="rosepine-moon"] {{
      --bg: #201e30; --bg-subtle: #191726; --surface: rgba(42, 39, 63, 0.84); --surface-solid: #2a273f; --surface-2: #34304d;
      --border: #444061; --border-strong: #5b557f; --text: #e6e4f7; --text-2: #b5b1cf; --text-3: #8c88a8;
      --accent: #ea9a97; --accent-soft: rgba(234, 154, 151, 0.17); --accent-text: #f3b7b4;
      --ok: #9ccfd8; --ok-soft: rgba(156, 207, 216, 0.15);
      --warn: #f6c177; --warn-soft: rgba(246, 193, 119, 0.14);
      --err: #eb6f92; --err-soft: rgba(235, 111, 146, 0.17);
      --shadow: 0 6px 22px rgba(10, 8, 20, 0.42); --shadow-lg: 0 16px 40px rgba(8, 6, 18, 0.58);
      --amb-1: rgba(234, 154, 151, 0.34); --amb-2: rgba(196, 167, 231, 0.34); --amb-3: rgba(156, 207, 216, 0.28);
    }}
    [data-theme="flexoki-dark"] {{
      --bg: #121110; --bg-subtle: #0c0b0a; --surface: rgba(29, 28, 26, 0.86); --surface-solid: #1d1c1a; --surface-2: #272522;
      --border: #3a3733; --border-strong: #524e48; --text: #dedcd1; --text-2: #b0ada2; --text-3: #858278;
      --accent: #da702c; --accent-soft: rgba(218, 112, 44, 0.18); --accent-text: #f0955a;
      --ok: #879a39; --ok-soft: rgba(135, 154, 57, 0.16);
      --warn: #d0a215; --warn-soft: rgba(208, 162, 21, 0.15);
      --err: #d14d41; --err-soft: rgba(209, 77, 65, 0.17);
      --shadow: 0 6px 22px rgba(0, 0, 0, 0.44); --shadow-lg: 0 16px 40px rgba(0, 0, 0, 0.62);
      --amb-1: rgba(218, 112, 44, 0.32); --amb-2: rgba(208, 162, 21, 0.28); --amb-3: rgba(58, 169, 159, 0.28);
    }}

    * {{ box-sizing: border-box; }}
    html {{ background: var(--bg); scroll-behavior: smooth; }}
    body {{
      margin: 0;
      min-height: 100vh;
      position: relative;
      overflow-x: clip;
      font-family: var(--font-sans);
      color: var(--text);
      background: transparent;
      line-height: 1.58;
      -webkit-font-smoothing: antialiased;
    }}

    /* Dual-layer Aurora Ambient Mesh Background */
    .ambient-bg {{
      position: fixed; inset: 0; z-index: 0; pointer-events: none; overflow: hidden; contain: strict;
      background: linear-gradient(125deg, var(--bg) 0%, var(--amb-1) 26%, var(--bg) 50%, var(--amb-2) 76%, var(--amb-3) 100%);
      background-size: 300% 300%;
      animation: ambMeshFlow 14s ease-in-out infinite alternate;
    }}
    .ambient-orb {{
      position: absolute; border-radius: 50%;
      filter: blur(36px); -webkit-filter: blur(36px);
      opacity: 0.9; will-change: transform;
    }}
    .ambient-orb-1 {{
      width: 52vmax; height: 52vmax; top: -18vmax; left: -14vmax;
      background: radial-gradient(circle at 38% 38%, var(--amb-1), transparent 70%);
      animation: ambDriftA 11s ease-in-out infinite alternate;
    }}
    .ambient-orb-2 {{
      width: 54vmax; height: 54vmax; bottom: -20vmax; right: -14vmax;
      background: radial-gradient(circle at 60% 60%, var(--amb-3), transparent 70%);
      animation: ambDriftB 13s ease-in-out infinite alternate;
    }}
    .ambient-orb-3 {{
      width: 40vmax; height: 40vmax; top: 20vh; left: 32vw;
      background: radial-gradient(circle at 50% 50%, var(--amb-2), transparent 70%);
      animation: ambDriftC 15s ease-in-out infinite alternate;
    }}
    @keyframes ambMeshFlow {{ 0% {{ background-position: 0% 20%; }} 100% {{ background-position: 100% 80%; }} }}
    @keyframes ambDriftA {{ 0% {{ transform: translate3d(-3vw, -2vh, 0) scale(0.95); }} 100% {{ transform: translate3d(18vw, 12vh, 0) scale(1.12); }} }}
    @keyframes ambDriftB {{ 0% {{ transform: translate3d(3vw, 2vh, 0) scale(1); }} 100% {{ transform: translate3d(-18vw, -14vh, 0) scale(1.1); }} }}
    @keyframes ambDriftC {{ 0% {{ transform: translate3d(-14vw, 8vh, 0) scale(0.92); }} 100% {{ transform: translate3d(14vw, -10vh, 0) scale(1.1); }} }}
    html.ambient-off .ambient-bg {{ background: var(--bg); animation: none; }}
    html.ambient-off .ambient-orb {{ display: none; }}

    /* Sticky Top Glass Navbar */
    .topbar {{
      position: sticky; top: 0; z-index: 50;
      background: var(--surface);
      backdrop-filter: blur(14px); -webkit-backdrop-filter: blur(14px);
      border-bottom: 1px solid var(--border);
      box-shadow: 0 2px 14px rgba(0,0,0,0.04);
    }}
    .topbar-inner {{
      max-width: 1180px; margin: 0 auto; padding: 10px 20px;
      display: grid; grid-template-columns: auto minmax(0, 1fr) auto;
      align-items: center; gap: 14px;
    }}
    .brand {{
      display: inline-flex; align-items: center; gap: 10px;
      text-decoration: none; color: var(--text); font-weight: 800; font-size: 15.5px; white-space: nowrap;
    }}
    .brand-badge {{
      width: 34px; height: 34px; border-radius: 10px; display: grid; place-items: center;
      font-size: 11.5px; font-weight: 900; letter-spacing: 0.4px; color: #fff;
      background: linear-gradient(135deg, var(--accent), #2563eb);
      box-shadow: 0 4px 12px rgba(0,0,0,0.16);
    }}
    .cmd-trigger {{
      justify-self: center; width: 100%; max-width: 440px; height: 36px;
      display: flex; align-items: center; justify-content: space-between; gap: 8px;
      padding: 0 10px 0 12px; border-radius: 999px;
      border: 1px solid var(--border-strong); background: var(--surface-2);
      color: var(--text-3); font-family: inherit; font-size: 13px; cursor: pointer;
      transition: border-color 0.16s, box-shadow 0.16s, color 0.16s;
    }}
    .cmd-trigger:hover {{ border-color: var(--accent); color: var(--text); box-shadow: 0 0 0 3px var(--accent-soft); }}
    .cmd-trigger-left {{ display: inline-flex; align-items: center; gap: 6px; min-width: 0; overflow: hidden; text-overflow: ellipsis; white-space: nowrap; }}
    .kbd {{
      font-family: var(--font-mono); font-size: 11px; font-weight: 700;
      padding: 1px 6px; border-radius: 6px; background: var(--surface-solid);
      border: 1px solid var(--border-strong); color: var(--text-2); flex-shrink: 0;
    }}
    .top-actions {{ display: inline-flex; align-items: center; gap: 6px; }}

    .btn {{
      appearance: none; border: 1px solid var(--border); background: var(--surface-2); color: var(--text);
      font-family: inherit; font-size: 12.8px; font-weight: 700; padding: 6px 12px;
      border-radius: 10px; cursor: pointer; text-decoration: none;
      display: inline-flex; align-items: center; justify-content: center; gap: 5px;
      white-space: nowrap; transition: border-color 0.15s, background 0.15s, color 0.15s, transform 0.15s;
    }}
    .btn:hover {{ border-color: var(--accent); color: var(--accent-text); }}
    .btn-primary {{
      background: var(--accent); color: #fff; border-color: var(--accent);
    }}
    .btn-primary:hover {{ filter: brightness(1.07); color: #fff; }}
    .btn-card-primary {{
      background: var(--card-accent, var(--accent)); color: #fff; border-color: transparent;
    }}
    .btn-card-primary:hover {{ filter: brightness(1.07); color: #fff; border-color: transparent; }}
    .btn-ghost {{ background: transparent; border-color: transparent; }}
    .btn-ghost:hover {{ background: var(--surface-2); border-color: var(--border); }}
    .btn-icon {{ width: 34px; height: 34px; padding: 0; border-radius: 10px; font-size: 15px; }}
    .btn-sm {{ padding: 4px 10px; font-size: 12px; border-radius: 8px; }}

    /* Main Container */
    .wrap {{
      position: relative; z-index: 1;
      max-width: 1180px; margin: 0 auto; padding: 24px 20px 64px;
    }}

    /* Bento Hero Cockpit */
    .bento-grid {{
      display: grid;
      grid-template-columns: repeat(4, minmax(0, 1fr));
      grid-auto-rows: minmax(112px, auto);
      gap: 14px;
      margin-bottom: 26px;
    }}
    .bento-card {{
      background: var(--surface);
      backdrop-filter: blur(12px); -webkit-backdrop-filter: blur(12px);
      border: 1px solid var(--border);
      border-radius: var(--radius);
      padding: 18px 20px;
      box-shadow: var(--shadow);
      display: flex; flex-direction: column; justify-content: space-between; gap: 10px;
      min-width: 0;
    }}
    .bento-hero {{
      grid-column: span 2;
      grid-row: span 2;
      padding: 24px 26px;
      background: linear-gradient(140deg, var(--surface) 0%, color-mix(in srgb, var(--accent-soft) 55%, var(--surface)) 100%);
      position: relative; overflow: hidden;
    }}
    .hero-badge {{
      display: inline-flex; align-items: center; gap: 6px; align-self: flex-start;
      padding: 4px 12px; border-radius: 999px; font-size: 12px; font-weight: 700;
      background: var(--surface-solid); border: 1px solid var(--border); color: var(--accent-text);
    }}
    .bento-hero h1 {{
      margin: 8px 0 6px; font-size: clamp(26px, 3.6vw, 36px); line-height: 1.18; letter-spacing: -0.025em;
    }}
    .hero-lead {{ margin: 0; font-size: 14.2px; color: var(--text-2); max-width: 520px; }}
    .hero-actions {{ display: flex; flex-wrap: wrap; gap: 9px; margin-top: 8px; }}
    .bento-title {{
      font-size: 12.2px; font-weight: 800; color: var(--text-3);
      display: flex; align-items: center; justify-content: space-between; gap: 6px;
    }}
    .bento-ring-row {{ display: flex; align-items: center; gap: 14px; }}
    .ring-wrap {{ position: relative; width: 64px; height: 64px; flex-shrink: 0; display: grid; place-items: center; }}
    .ring-svg {{ width: 64px; height: 64px; transform: rotate(-90deg); }}
    .ring-bg {{ fill: none; stroke: var(--border); stroke-width: 6; }}
    .ring-fg {{ fill: none; stroke: var(--ok); stroke-width: 6; stroke-linecap: round; transition: stroke-dashoffset 0.5s ease; }}
    .ring-pct {{ position: absolute; font-size: 13px; font-weight: 800; color: var(--text); font-variant-numeric: tabular-nums; }}
    .bento-stat-big {{ font-size: 24px; font-weight: 800; line-height: 1.15; font-variant-numeric: tabular-nums; }}
    .bento-stat-sub {{ font-size: 12px; color: var(--text-2); margin-top: 3px; }}
    .bento-kpis {{ display: grid; grid-template-columns: repeat(2, 1fr); gap: 8px; }}
    .kpi-tile {{
      background: var(--surface-2); border: 1px solid var(--border); border-radius: 10px; padding: 7px 10px;
    }}
    .kpi-num {{ font-size: 17px; font-weight: 800; color: var(--text); font-variant-numeric: tabular-nums; line-height: 1.2; }}
    .kpi-lbl {{ font-size: 11px; color: var(--text-3); font-weight: 600; }}
    .bento-exam {{ grid-column: span 2; }}
    .exam-list {{ display: flex; flex-wrap: wrap; gap: 8px; }}
    .exam-chip {{
      flex: 1 1 170px; display: flex; align-items: center; justify-content: space-between; gap: 8px;
      background: var(--surface-2); border: 1px solid var(--border); border-radius: 11px; padding: 8px 11px;
      font-size: 12.5px;
    }}
    .exam-chip.is-urgent {{ border-color: var(--err); background: var(--err-soft); }}
    .exam-chip-days {{
      font-family: var(--font-mono); font-weight: 800; font-size: 12.5px;
      color: var(--accent-text); white-space: nowrap;
    }}
    .exam-chip.is-urgent .exam-chip-days {{ color: var(--err); }}
    .exam-empty {{ font-size: 12.5px; color: var(--text-3); }}

    /* Filter Toolbar */
    .lib-toolbar {{
      display: flex; flex-wrap: wrap; align-items: center; justify-content: space-between;
      gap: 10px; margin-bottom: 14px;
    }}
    .cat-pills {{ display: flex; flex-wrap: wrap; align-items: center; gap: 6px; }}
    .chip {{
      border: 1px solid var(--border); background: var(--surface); color: var(--text-2);
      font-family: inherit; font-size: 12.5px; font-weight: 700; padding: 5px 12px;
      border-radius: 999px; cursor: pointer; transition: all 0.15s;
    }}
    .chip:hover {{ border-color: var(--accent); color: var(--text); }}
    .chip.active {{ background: var(--accent); color: #fff; border-color: var(--accent); }}
    .lib-right {{ display: flex; align-items: center; gap: 8px; flex-wrap: wrap; }}
    .filter-input {{
      height: 33px; border: 1px solid var(--border); background: var(--surface); color: var(--text);
      border-radius: 9px; padding: 0 11px; font-family: inherit; font-size: 12.8px; outline: none; min-width: 190px;
    }}
    .filter-input:focus {{ border-color: var(--accent); box-shadow: 0 0 0 3px var(--accent-soft); }}
    .view-switch {{
      display: inline-flex; padding: 2px; border-radius: 9px;
      border: 1px solid var(--border); background: var(--surface);
    }}
    .view-switch button {{
      border: none; background: transparent; color: var(--text-2); font-family: inherit;
      font-size: 12px; font-weight: 700; padding: 4px 10px; border-radius: 7px; cursor: pointer;
    }}
    .view-switch button.active {{ background: var(--accent-soft); color: var(--accent-text); }}

    .sec-label {{
      font-size: 12.5px; font-weight: 800; color: var(--text-3);
      margin: 14px 0 8px; display: flex; align-items: center; gap: 6px;
    }}

    /* Course Cards Grid & List Mode */
    .course-grid {{
      display: grid;
      grid-template-columns: repeat(auto-fill, minmax(340px, 1fr));
      gap: 16px;
    }}
    .course-grid.is-list {{
      grid-template-columns: 1fr;
      gap: 10px;
    }}
    .c-card {{
      background: var(--surface);
      backdrop-filter: blur(12px); -webkit-backdrop-filter: blur(12px);
      border: 1px solid var(--border);
      border-top: 4px solid var(--card-accent, var(--accent));
      border-radius: var(--radius);
      padding: 20px;
      box-shadow: var(--shadow);
      display: flex; flex-direction: column; gap: 12px;
      transition: transform 0.18s ease, box-shadow 0.18s ease, border-color 0.18s ease;
    }}
    .c-card:hover {{ transform: translateY(-2px); box-shadow: var(--shadow-lg); }}
    .course-grid.is-list .c-card {{
      border-top: 1px solid var(--border);
      border-left: 5px solid var(--card-accent, var(--accent));
      flex-direction: row; align-items: center; justify-content: space-between;
      flex-wrap: wrap; padding: 14px 18px; gap: 14px;
    }}
    .course-grid.is-list .c-main {{ flex: 1 1 320px; min-width: 0; }}
    .course-grid.is-list .c-prog-box {{ flex: 0 0 210px; }}
    .course-grid.is-list .c-kw-row, .course-grid.is-list .c-meta-extra {{ display: none; }}
    .c-top {{ display: flex; align-items: center; justify-content: space-between; gap: 8px; flex-wrap: wrap; }}
    .c-top-left {{ display: flex; align-items: center; gap: 8px; flex-wrap: wrap; }}
    .c-emblem {{
      width: 38px; height: 38px; border-radius: 11px; flex-shrink: 0;
      display: grid; place-items: center; font-weight: 900; font-size: 13px; color: #fff;
      background: var(--card-accent, var(--accent));
      box-shadow: 0 4px 12px color-mix(in srgb, var(--card-accent, var(--accent)) 35%, transparent);
    }}
    .c-tag {{
      font-size: 11.5px; font-weight: 800; padding: 2px 9px; border-radius: 999px;
      background: color-mix(in srgb, var(--card-accent, var(--accent)) 14%, transparent);
      color: var(--card-accent, var(--accent));
    }}
    .c-sem {{
      font-size: 11px; font-weight: 700; padding: 2px 8px; border-radius: 999px;
      background: var(--surface-2); color: var(--text-3); border: 1px solid var(--border);
    }}
    .pin-btn {{
      border: 1px solid var(--border); background: var(--surface-2); color: var(--text-3);
      width: 28px; height: 28px; border-radius: 8px; cursor: pointer; display: grid; place-items: center;
      font-size: 13px; transition: all 0.15s;
    }}
    .pin-btn:hover, .pin-btn.active {{ border-color: var(--accent); color: var(--accent-text); background: var(--accent-soft); }}
    .c-title {{ margin: 4px 0 4px; font-size: 19px; line-height: 1.32; font-weight: 800; }}
    .c-sub {{ margin: 0; font-size: 13.5px; color: var(--text-2); line-height: 1.55; }}
    .c-kw-row {{ display: flex; flex-wrap: wrap; gap: 5px; margin-top: 2px; }}
    .kw-chip {{
      border: 1px solid var(--border); background: var(--surface-2); color: var(--text-2);
      font-family: inherit; font-size: 11.5px; font-weight: 600; padding: 2px 8px; border-radius: 999px;
      cursor: pointer; transition: all 0.14s;
    }}
    .kw-chip:hover {{ border-color: var(--card-accent, var(--accent)); color: var(--card-accent, var(--accent)); }}

    /* Live Local Progress Bar */
    .c-prog-box {{
      background: var(--surface-2); border: 1px solid var(--border); border-radius: 12px; padding: 9px 11px;
    }}
    .c-prog-head {{
      display: flex; align-items: center; justify-content: space-between; gap: 6px;
      font-size: 11.8px; font-weight: 700; color: var(--text-2); margin-bottom: 5px;
      font-variant-numeric: tabular-nums;
    }}
    .c-prog-track {{
      height: 6px; border-radius: 999px; background: var(--border); overflow: hidden;
    }}
    .c-prog-fill {{
      height: 100%; border-radius: 999px; background: var(--card-accent, var(--ok));
      transition: width 0.45s cubic-bezier(0.22, 1, 0.36, 1);
    }}
    .c-prog-badges {{ display: flex; flex-wrap: wrap; gap: 8px; margin-top: 6px; font-size: 11.5px; color: var(--text-3); font-weight: 600; }}

    .c-meta {{
      font-size: 12px; color: var(--text-3); display: flex; align-items: center; flex-wrap: wrap; gap: 6px;
    }}
    .c-meta code {{
      font-family: var(--font-mono); font-size: 11.5px;
      background: var(--surface-2); padding: 1px 5px; border-radius: 5px; border: 1px solid var(--border);
    }}
    .pill-ver {{
      background: var(--surface-2); color: var(--text); border: 1px solid var(--border);
      padding: 1px 7px; border-radius: 6px; font-weight: 700; font-family: var(--font-mono); font-size: 11.5px;
    }}
    .c-actions {{ display: flex; flex-wrap: wrap; gap: 8px; margin-top: auto; }}

    /* Theme Popover */
    .theme-pop {{
      position: fixed; top: 58px; right: 16px; z-index: 90; display: none; width: 256px;
      background: var(--surface-solid); border: 1px solid var(--border-strong);
      border-radius: 14px; box-shadow: var(--shadow-lg); padding: 12px;
    }}
    .theme-pop.open {{ display: block; }}
    .theme-pop-title {{ font-size: 11.5px; font-weight: 800; color: var(--text-3); margin: 4px 0 6px; }}
    .theme-grid {{ display: grid; grid-template-columns: repeat(2, 1fr); gap: 6px; margin-bottom: 10px; }}
    .theme-opt {{
      border: 1px solid var(--border); background: var(--surface-2); color: var(--text);
      font-family: inherit; font-size: 11.8px; font-weight: 700; padding: 6px 8px; border-radius: 8px;
      cursor: pointer; display: flex; align-items: center; gap: 6px; text-align: left;
    }}
    .theme-opt.active {{ border-color: var(--accent); background: var(--accent-soft); color: var(--accent-text); }}
    .t-dot {{ width: 10px; height: 10px; border-radius: 999px; flex-shrink: 0; }}
    .switch-row {{
      display: flex; align-items: center; justify-content: space-between; font-size: 12.2px;
      font-weight: 700; padding-top: 8px; border-top: 1px solid var(--border);
    }}

    /* Modals (Command Palette, Backup, Exam Manager) */
    .modal-backdrop {{
      display: none; position: fixed; inset: 0; z-index: 120;
      background: rgba(15, 18, 28, 0.48); backdrop-filter: blur(4px);
      align-items: flex-start; justify-content: center; padding: 10vh 14px 20px;
    }}
    .modal-backdrop.open {{ display: flex; }}
    .modal-box {{
      width: min(620px, 100%); max-height: 80vh; overflow-y: auto;
      background: var(--surface-solid); border: 1px solid var(--border-strong);
      border-radius: 16px; box-shadow: var(--shadow-lg); padding: 18px 20px;
    }}
    .cmd-box {{ padding: 0; overflow: hidden; display: flex; flex-direction: column; }}
    .cmd-input-row {{
      display: flex; align-items: center; gap: 10px; padding: 13px 16px; border-bottom: 1px solid var(--border);
    }}
    .cmd-input {{
      flex: 1; border: none; background: transparent; color: var(--text); outline: none;
      font-family: inherit; font-size: 15px; font-weight: 600;
    }}
    .cmd-results {{ overflow-y: auto; max-height: 56vh; padding: 8px; }}
    .cmd-item {{
      display: flex; align-items: center; justify-content: space-between; gap: 10px;
      padding: 9px 11px; border-radius: 10px; text-decoration: none; color: var(--text);
      cursor: pointer; border: 1px solid transparent;
    }}
    .cmd-item:hover, .cmd-item.is-active {{ background: var(--accent-soft); border-color: var(--accent); }}
    .cmd-item-left {{ min-width: 0; flex: 1; }}
    .cmd-item-title {{ font-size: 13.5px; font-weight: 700; white-space: nowrap; overflow: hidden; text-overflow: ellipsis; }}
    .cmd-item-meta {{ font-size: 11.5px; color: var(--text-3); }}
    .cmd-course-pill {{
      font-size: 11px; font-weight: 800; padding: 2px 8px; border-radius: 999px;
      background: color-mix(in srgb, var(--pill-c, var(--accent)) 16%, transparent);
      color: var(--pill-c, var(--accent)); flex-shrink: 0;
    }}
    mark.p-hl {{
      background: #e0f2fe; color: #0369a1; border-radius: 3px; padding: 0 2px; font-weight: 800;
    }}
    html[data-mode="dark"] mark.p-hl {{ background: rgba(56, 189, 248, 0.28); color: #bae6fd; }}
    .cmd-foot {{
      padding: 8px 14px; border-top: 1px solid var(--border); font-size: 11.5px;
      color: var(--text-3); display: flex; justify-content: space-between; gap: 8px; flex-wrap: wrap;
    }}

    .modal-head {{ display: flex; align-items: center; justify-content: space-between; margin-bottom: 12px; }}
    .modal-head h3 {{ margin: 0; font-size: 16.5px; font-weight: 800; }}
    .backup-row {{
      display: flex; align-items: center; justify-content: space-between; gap: 10px;
      padding: 10px 12px; border-radius: 10px; background: var(--surface-2); border: 1px solid var(--border);
      font-size: 13px; margin-bottom: 8px;
    }}
    .exam-form {{
      display: grid; grid-template-columns: 1.2fr 1fr 1fr auto; gap: 7px; margin-bottom: 12px;
    }}
    .form-input {{
      border: 1px solid var(--border); background: var(--bg); color: var(--text);
      font-family: inherit; font-size: 12.8px; padding: 7px 9px; border-radius: 8px; width: 100%;
    }}

    /* Footer */
    footer {{
      margin-top: 38px; border-top: 1px solid var(--border); padding-top: 20px;
      color: var(--text-3); font-size: 12.8px; display: flex; flex-direction: column; gap: 8px;
    }}
    footer a {{ color: var(--text-2); text-decoration: underline; text-underline-offset: 2px; }}
    details.add-guide summary {{ cursor: pointer; font-weight: 700; color: var(--text-2); }}
    details.add-guide pre {{
      margin: 8px 0 0; padding: 12px; border-radius: 10px; overflow-x: auto;
      background: var(--surface); border: 1px solid var(--border);
      font-family: var(--font-mono); font-size: 12px; color: var(--text);
    }}

    .toast {{
      position: fixed; left: 50%; bottom: 26px; transform: translateX(-50%) translateY(16px);
      z-index: 180; background: var(--text); color: var(--bg);
      padding: 9px 18px; border-radius: 999px; font-size: 13px; font-weight: 700;
      opacity: 0; pointer-events: none; transition: opacity 0.2s, transform 0.2s;
      box-shadow: var(--shadow-lg);
    }}
    .toast.show {{ opacity: 1; transform: translateX(-50%) translateY(0); }}

    .preview-banner {{
      display: none; align-items: center; justify-content: space-between; gap: 10px; flex-wrap: wrap;
      padding: 10px 16px; margin-bottom: 16px; border-radius: 13px;
      background: var(--warn-soft); border: 1.5px dashed var(--warn); color: var(--text);
      font-size: 13px; font-weight: 700;
    }}
    .preview-banner.open {{ display: flex; }}
    .c-card.is-preview {{ border-style: dashed; border-color: var(--warn); border-top-style: solid; border-top-width: 4px; }}
    .c-preview-badge {{
      font-size: 11px; font-weight: 800; padding: 2px 8px; border-radius: 999px;
      background: var(--warn-soft); color: var(--warn); border: 1px dashed var(--warn);
    }}
    .admin-mode-grid {{ display: grid; grid-template-columns: repeat(2, minmax(0, 1fr)); gap: 10px; margin-top: 10px; }}
    .admin-mode-card {{
      border: 1.5px solid var(--border); background: var(--surface-2); border-radius: 12px;
      padding: 12px; cursor: pointer; text-align: left; font-family: inherit; color: var(--text);
    }}
    .admin-mode-card.active {{ border-color: var(--accent); background: var(--accent-soft); }}
    .admin-mode-card strong {{ display: block; font-size: 14px; margin-bottom: 4px; }}
    .admin-mode-card span {{ font-size: 12px; color: var(--text-2); line-height: 1.45; }}

    @media (max-width: 980px) {{
      .bento-grid {{ grid-template-columns: repeat(2, minmax(0, 1fr)); }}
      .bento-hero {{ grid-column: span 2; grid-row: span 1; }}
      .bento-exam {{ grid-column: span 2; }}
    }}
    @media (max-width: 700px) {{
      .topbar-inner {{ grid-template-columns: auto auto; row-gap: 8px; padding: 9px 14px; }}
      .cmd-trigger {{ grid-column: 1 / -1; max-width: none; order: 3; }}
      .bento-grid {{ grid-template-columns: 1fr; }}
      .bento-hero, .bento-exam {{ grid-column: span 1; }}
      .course-grid {{ grid-template-columns: 1fr; }}
      .exam-form {{ grid-template-columns: 1fr; }}
      .hide-xs {{ display: none; }}
    }}
  </style>
</head>
<body>
  <div class="ambient-bg" aria-hidden="true">
    <div class="ambient-orb ambient-orb-1"></div>
    <div class="ambient-orb ambient-orb-2"></div>
    <div class="ambient-orb ambient-orb-3"></div>
  </div>

  <header class="topbar">
    <div class="topbar-inner">
      <a class="brand" href="./">
        <span class="brand-badge">TGU</span>
        <span>TGU_AUTOMATION速通焚诀</span>
      </a>

      <button type="button" class="cmd-trigger" id="openCmdBtn" aria-label="跨课搜索知识点">
        <span class="cmd-trigger-left">🔍 <span id="cmdPlaceholder">搜索课程或全站知识点...</span></span>
        <span class="kbd">Ctrl K</span>
      </button>

      <div class="top-actions">
        <button type="button" class="btn" id="openBackupBtn" title="一键导出或恢复全站所有课程本地笔记">📦 <span class="hide-xs">全站备份</span></button>
        <button type="button" class="btn btn-icon" id="dayNightBtn" title="切换日间 / 夜间模式">🌙</button>
        <button type="button" class="btn btn-icon" id="themeBtn" title="切换配色主题">🎨</button>
        <a class="btn btn-ghost hide-xs" href="{REPO_URL}" target="_blank" rel="noopener">GitHub ↗</a>
      </div>
    </div>
  </header>

  <!-- Theme Popover -->
  <div class="theme-pop" id="themePop" role="dialog" aria-label="主题设置">
    <div class="theme-pop-title">浅色柔和</div>
    <div class="theme-grid">
      <button type="button" class="theme-opt" data-theme-set="crimson"><span class="t-dot" style="background:#b83b4a;"></span>绯红纸墨</button>
      <button type="button" class="theme-opt" data-theme-set="flexoki-light"><span class="t-dot" style="background:#205ea6;"></span>暖宣纸</button>
      <button type="button" class="theme-opt" data-theme-set="vitesse-light"><span class="t-dot" style="background:#1c6b48;"></span>极简青雾</button>
      <button type="button" class="theme-opt" data-theme-set="aurora-mist"><span class="t-dot" style="background:#4f6bed;"></span>极光晴岚</button>
    </div>
    <div class="theme-pop-title">深色柔和</div>
    <div class="theme-grid">
      <button type="button" class="theme-opt" data-theme-set="tokyo-night"><span class="t-dot" style="background:#7aa2f7;"></span>Tokyo Night</button>
      <button type="button" class="theme-opt" data-theme-set="kanagawa"><span class="t-dot" style="background:#7e9cd8;"></span>Kanagawa</button>
      <button type="button" class="theme-opt" data-theme-set="rosepine-moon"><span class="t-dot" style="background:#ea9a97;"></span>Rosé Pine</button>
      <button type="button" class="theme-opt" data-theme-set="flexoki-dark"><span class="t-dot" style="background:#da702c;"></span>墨夜暖纸</button>
    </div>
    <label class="switch-row">
      <span>流动极光背景</span>
      <input type="checkbox" id="ambToggle" checked />
    </label>
  </div>

  <main class="wrap">
    <!-- Admin Testing Preview Mode Banner -->
    <div class="preview-banner" id="previewBanner">
      <span>🧪 当前为管理员测试预览模式（包含尚未公开的测试课程，普通访客仅可见已公开课程）</span>
      <div style="display:inline-flex;gap:8px;flex-wrap:wrap;">
        <button type="button" class="btn btn-sm" id="copyPreviewUrlBtn">🔗 复制测试链接</button>
        <button type="button" class="btn btn-sm btn-primary" id="exitPreviewBtn">退出预览（切回公开视角）</button>
      </div>
    </div>

    <!-- Hero Bento Cockpit -->
    <section class="bento-grid" aria-label="学习驾驶舱概览">
      <div class="bento-card bento-hero">
        <div>
          <span class="hero-badge" id="heroBadge">一分支一课程 · 零依赖单文件离线</span>
          <h1>TGU_AUTOMATION<br>速通焚诀</h1>
          <p class="hero-lead">面向天津工业大学自动化相关课程的互动复习网页与专题总结知识库。免登录即开，同域名自动聚合每门课的本地进度、错题与笔记。</p>
        </div>
        <div class="hero-actions">
          <a class="btn btn-primary" id="continueBtn" href="./">▶ 继续上次复习</a>
          <button type="button" class="btn" id="heroSearchBtn">🔍 跨课搜索 (Ctrl+K)</button>
          <a class="btn" href="{SKILL_URL}" target="_blank" rel="noopener">📖 Skill 规范</a>
        </div>
      </div>

      <div class="bento-card">
        <div class="bento-title"><span>🎯 全站掌握度总览</span><span id="totalLocalHint">实时读取</span></div>
        <div class="bento-ring-row">
          <div class="ring-wrap">
            <svg class="ring-svg" viewBox="0 0 64 64" aria-hidden="true">
              <circle class="ring-bg" cx="32" cy="32" r="26"></circle>
              <circle class="ring-fg" id="totalRingFg" cx="32" cy="32" r="26" stroke-dasharray="163.4" stroke-dashoffset="163.4"></circle>
            </svg>
            <span class="ring-pct" id="totalRingPct">0%</span>
          </div>
          <div>
            <div class="bento-stat-big" id="totalMasteredText">0 / 0</div>
            <div class="bento-stat-sub" id="totalSubStats">📕 错题 0 · ⭐ 收藏 0</div>
          </div>
        </div>
      </div>

      <div class="bento-card">
        <div class="bento-title"><span>📚 知识库规模</span><span id="latestDateText">--</span></div>
        <div class="bento-kpis">
          <div class="kpi-tile"><div class="kpi-num" id="kpiCourses">0</div><div class="kpi-lbl">课程/专题</div></div>
          <div class="kpi-tile"><div class="kpi-num" id="kpiCards">0</div><div class="kpi-lbl">考点卡片</div></div>
          <div class="kpi-tile"><div class="kpi-num" id="kpiQuizzes">0</div><div class="kpi-lbl">题库题目</div></div>
          <div class="kpi-tile"><div class="kpi-num" id="kpiFlash">0</div><div class="kpi-lbl">3D 闪卡</div></div>
        </div>
      </div>

      <div class="bento-card bento-exam">
        <div class="bento-title">
          <span>⏳ 期末考试倒计时</span>
          <button type="button" class="btn btn-sm" id="openExamBtn">⚙️ 管理日程</button>
        </div>
        <div class="exam-list" id="examList"></div>
      </div>
    </section>

    <!-- Scalable Library Toolbar & Grids -->
    <section id="librarySection" aria-label="全部课程与知识点总结">
      <div class="lib-toolbar">
        <div class="cat-pills" id="catPills"></div>
        <div class="lib-right">
          <input type="search" class="filter-input" id="courseFilterInput" placeholder="筛选课程名 / 关键词..." />
          <div class="view-switch" role="group" aria-label="视图模式">
            <button type="button" data-view="grid" class="active">▦ 卡片</button>
            <button type="button" data-view="list">☰ 列表</button>
          </div>
        </div>
      </div>

      <div id="pinnedSection" hidden>
        <div class="sec-label">📌 已置顶常用</div>
        <div class="course-grid" id="pinnedGrid"></div>
      </div>

      <div class="sec-label" id="allSecLabel">🗂️ 全部课程与总结</div>
      <div class="course-grid" id="courseGrid"></div>
    </section>

    <footer>
      <div style="display:flex;align-items:center;justify-content:space-between;gap:10px;flex-wrap:wrap;">
        <span>📦 仓库地址：<a href="{REPO_URL}" target="_blank" rel="noopener">{REPO_URL}</a>（<code>main</code> 分支维护门户首页、Skill 目录与聚合发布配置）</span>
        <button type="button" class="btn btn-sm btn-ghost" id="openAdminModalBtn" title="切换公开视角 / 管理员测试预览（Ctrl+Shift+D）">🔒 管理员预览</button>
      </div>
      <div>💡 微信 / QQ 内打开时建议点击右上角「在浏览器中打开」，避免内置 WebView 清理缓存导致本地刷题进度与笔记丢失。</div>
      <details class="add-guide">
        <summary>➕ 如何继续加入新的课程或知识点总结？</summary>
        <pre>在 main 分支的 courses.json 新增一项即可自动出现在首页（并支持无 branch 的专题外链）：
{{ "slug": "plc-note", "branch": "plc", "title": "PLC 核心指令速查", "category": "专题速查", "accent": "#0d9488", "subtitle": "..." }}</pre>
      </details>
    </footer>
  </main>

  <!-- Ctrl+K Command Search Palette -->
  <div class="modal-backdrop" id="cmdModal" role="dialog" aria-modal="true" aria-label="跨课知识点搜索">
    <div class="modal-box cmd-box">
      <div class="cmd-input-row">
        <span>🔍</span>
        <input type="search" class="cmd-input" id="cmdInput" placeholder="搜索课程、章节或具体考点（如 CAN 仲裁、CRC、高质量发展）..." autocomplete="off" />
        <button type="button" class="btn btn-sm" id="closeCmdBtn">Esc</button>
      </div>
      <div class="cmd-results" id="cmdResults"></div>
      <div class="cmd-foot">
        <span>↑/↓ 选择 · Enter 直达 · Esc 关闭</span>
        <span id="cmdCount"></span>
      </div>
    </div>
  </div>

  <!-- All-in-One Cross-Course Backup Modal -->
  <div class="modal-backdrop" id="backupModal" role="dialog" aria-modal="true" aria-label="全站学习数据备份">
    <div class="modal-box">
      <div class="modal-head">
        <h3>📦 全站笔记与进度打包备份</h3>
        <button type="button" class="btn btn-sm" id="closeBackupBtn">✕</button>
      </div>
      <p style="margin:0 0 12px;font-size:13px;color:var(--text-2);">同域名下的所有课程进度、高亮、批注、错题本与考试倒计时可一键合并导出为单个 <code>.json</code>，换设备或清缓存后直接恢复。</p>
      <div id="backupSummary"></div>
      <div style="display:flex;flex-wrap:wrap;gap:8px;margin-top:14px;">
        <button type="button" class="btn btn-primary" id="exportAllBtn">💾 一键导出全站备份 (.json)</button>
        <input type="file" id="importAllInput" accept=".json" style="display:none;" />
        <button type="button" class="btn" id="importAllBtn">📥 导入并恢复备份</button>
      </div>
    </div>
  </div>

  <!-- Exam Countdown Manager Modal -->
  <div class="modal-backdrop" id="examModal" role="dialog" aria-modal="true" aria-label="管理考试日程">
    <div class="modal-box">
      <div class="modal-head">
        <h3>⏳ 管理期末考试倒计时</h3>
        <button type="button" class="btn btn-sm" id="closeExamBtn">✕</button>
      </div>
      <form class="exam-form" id="examForm">
        <input type="text" class="form-input" id="examNameInput" placeholder="科目（如 工业控制网络）" required />
        <input type="date" class="form-input" id="examDateInput" required />
        <input type="text" class="form-input" id="examNoteInput" placeholder="考场/备注（选填）" />
        <button type="submit" class="btn btn-primary">添加</button>
      </form>
      <div id="examManageList"></div>
    </div>
  </div>

  <!-- Admin Preview Mode Switcher Modal -->
  <div class="modal-backdrop" id="adminModal" role="dialog" aria-modal="true" aria-label="站点显示模式">
    <div class="modal-box">
      <div class="modal-head">
        <h3>🔒 站点显示模式（公开 / 测试预览）</h3>
        <button type="button" class="btn btn-sm" id="closeAdminModalBtn">✕</button>
      </div>
      <p style="margin:0 0 8px;font-size:12.8px;color:var(--text-2);line-height:1.55;">
        GitHub Pages 为纯静态托管：标记为 <code>preview</code> 的课程默认对普通访客<strong>隐藏</strong>（首页卡片、统计、搜索与备份均不显示）；切换至「测试预览」或使用 <code>?preview=1</code> 链接即可进入调试。
      </p>
      <div class="admin-mode-grid">
        <button type="button" class="admin-mode-card" id="modePublicBtn">
          <strong>🌐 公开模式</strong>
          <span>普通访客视角：仅展示 <code>visibility: "public"</code> 的正式课程。</span>
        </button>
        <button type="button" class="admin-mode-card" id="modePreviewBtn">
          <strong>🧪 测试预览模式</strong>
          <span>管理员调试视角：额外展示全部 <code>preview</code> 测试中课程。</span>
        </button>
      </div>
    </div>
  </div>

  <div class="toast" id="portalToast" role="status" aria-live="polite"></div>

  <script>
const COURSES = {courses_json};
const SEARCH_INDEX = {index_json};
const REPO_URL = {repo_url_json};

(function () {{
  "use strict";

  const PORTAL_KEY = "tgu_portal_v1_state";
  const DARK_THEMES = new Set(["tokyo-night", "kanagawa", "rosepine-moon", "flexoki-dark"]);
  const $ = (sel, root) => (root || document).querySelector(sel);
  const $$ = (sel, root) => Array.from((root || document).querySelectorAll(sel));

  function escHtml(s) {{
    return String(s == null ? "" : s)
      .replace(/&/g, "&amp;").replace(/</g, "&lt;")
      .replace(/>/g, "&gt;").replace(/"/g, "&quot;").replace(/'/g, "&#39;");
  }}

  function showToast(msg) {{
    const el = $("#portalToast");
    if (!el) return;
    el.textContent = msg;
    el.classList.add("show");
    clearTimeout(showToast._t);
    showToast._t = setTimeout(() => el.classList.remove("show"), 2400);
  }}

  let pState = {{
    theme: "crimson",
    lastLightTheme: "crimson",
    lastDarkTheme: "tokyo-night",
    ambientOff: false,
    viewMode: "grid",
    previewMode: false,
    pinned: [],
    lastVisited: null,
    exams: []
  }};

  function isPreviewMode() {{
    return !!pState.previewMode;
  }}
  function getVisibleCourses(allCourses, previewFlag) {{
    const list = allCourses || COURSES;
    const prev = previewFlag !== undefined ? !!previewFlag : isPreviewMode();
    return prev ? list.slice() : list.filter(c => (c.visibility || "public") === "public");
  }}
  function getVisibleIndex() {{
    const allowed = new Set(getVisibleCourses().map(c => c.slug));
    return SEARCH_INDEX.filter(it => allowed.has(it.slug));
  }}

  function loadPortalState() {{
    try {{
      const raw = localStorage.getItem(PORTAL_KEY);
      if (raw) pState = Object.assign(pState, JSON.parse(raw));
    }} catch (e) {{}}
    try {{
      const sp = new URLSearchParams(window.location.search);
      if (sp.get("preview") === "1") {{ pState.previewMode = true; savePortalState(); }}
      else if (sp.get("preview") === "0") {{ pState.previewMode = false; savePortalState(); }}
    }} catch (e) {{}}
    if (!Array.isArray(pState.pinned)) pState.pinned = [];
    if (!Array.isArray(pState.exams)) pState.exams = [];
  }}
  function savePortalState() {{
    try {{ localStorage.setItem(PORTAL_KEY, JSON.stringify(pState)); }} catch (e) {{}}
  }}

  function countActive(val) {{
    if (!val) return 0;
    if (Array.isArray(val)) return val.length;
    if (typeof val === "object") return Object.keys(val).filter(k => !!val[k]).length;
    return 0;
  }}

  function readCourseProgress(course) {{
    const st = course.storage || {{}};
    const key = st.key || "";
    const totalCards = (course.stats && course.stats.cards) || 0;
    if (!key) return {{ done: 0, total: totalCards, starred: 0, wrong: 0, pct: 0, bytes: 0, rawObj: null }};
    try {{
      const raw = localStorage.getItem(key);
      if (!raw) return {{ done: 0, total: totalCards, starred: 0, wrong: 0, pct: 0, bytes: 0, rawObj: null }};
      const obj = JSON.parse(raw);
      const done = countActive(obj[st.masteredField || "mastered"] ?? obj.done ?? obj.mastered);
      const starred = countActive(obj[st.starredField || "starred"] ?? obj.starred);
      const wrong = countActive(obj[st.wrongField || "wrongQuizIds"] ?? obj.wrongQs ?? obj.wrongQuizIds);
      const pct = totalCards > 0 ? Math.min(100, Math.round((done / totalCards) * 100)) : 0;
      return {{ done, total: totalCards, starred, wrong, pct, bytes: raw.length, rawObj: obj }};
    }} catch (e) {{
      return {{ done: 0, total: totalCards, starred: 0, wrong: 0, pct: 0, bytes: 0, rawObj: null }};
    }}
  }}

  function daysUntil(dateStr) {{
    if (!dateStr) return null;
    const m = /^(\\d{{4}})-(\\d{{2}})-(\\d{{2}})$/.exec(String(dateStr).trim());
    if (!m) return null;
    const now = new Date();
    const today = new Date(now.getFullYear(), now.getMonth(), now.getDate()).getTime();
    const target = new Date(Number(m[1]), Number(m[2]) - 1, Number(m[3])).getTime();
    return Math.round((target - today) / 86400000);
  }}

  function scorePortalMatch(query, title, sub) {{
    const q = String(query || "").trim().toLowerCase();
    if (!q) return 1;
    const t = String(title || "").toLowerCase();
    const s = String(sub || "").toLowerCase();
    const all = t + " " + s;
    if (t === q) return 10000;
    if (t.startsWith(q)) return 6500;
    const ti = t.indexOf(q);
    if (ti >= 0) return 4500 - Math.min(ti, 400);
    if (s.includes(q)) return 2500;
    const tokens = q.split(/\\s+/).filter(Boolean);
    if (tokens.length > 1 && tokens.every(tok => all.includes(tok))) {{
      return 1800 + tokens.filter(tok => t.includes(tok)).length * 400;
    }}
    // Ordered subsequence fallback
    let i = 0;
    for (let k = 0; k < t.length && i < q.length; k++) {{
      if (t[k] === q[i]) i++;
    }}
    if (i === q.length && q.length >= 2) return 120;
    return 0;
  }}

  function highlightHtml(text, query) {{
    const src = String(text || "");
    const q = String(query || "").trim();
    if (!q) return escHtml(src);
    const toks = q.split(/\\s+/).filter(Boolean).sort((a, b) => b.length - a.length);
    if (!toks.length) return escHtml(src);
    const re = new RegExp("(" + toks.map(t => t.replace(/[.*+?^${{}}()|[\\]\\\\]/g, "\\\\$&")).join("|") + ")", "gi");
    let out = "", last = 0, m;
    while ((m = re.exec(src)) !== null) {{
      if (m.index > last) out += escHtml(src.slice(last, m.index));
      out += `<mark class="p-hl">${{escHtml(m[0])}}</mark>`;
      last = m.index + m[0].length;
    }}
    return out + escHtml(src.slice(last));
  }}

  function applyTheme(t) {{
    const dark = DARK_THEMES.has(t);
    pState.theme = t;
    if (dark) pState.lastDarkTheme = t;
    else pState.lastLightTheme = t;
    document.documentElement.setAttribute("data-theme", t);
    document.documentElement.setAttribute("data-mode", dark ? "dark" : "light");
    document.documentElement.classList.toggle("ambient-off", !!pState.ambientOff);
    const dn = $("#dayNightBtn");
    if (dn) dn.textContent = dark ? "☀️" : "🌙";
    const amb = $("#ambToggle");
    if (amb) amb.checked = !pState.ambientOff;
    $$("[data-theme-set]").forEach(b => b.classList.toggle("active", b.dataset.themeSet === t));
  }}

  let activeCategory = "all";
  let filterText = "";

  function courseHref(c) {{
    return c.url ? c.url : `./${{c.slug}}/`;
  }}

  function renderHeroBento() {{
    const visibleCourses = getVisibleCourses();
    const visibleIndex = getVisibleIndex();
    const pb = $("#previewBanner");
    if (pb) pb.classList.toggle("open", isPreviewMode());
    const mbPub = $("#modePublicBtn"), mbPre = $("#modePreviewBtn");
    if (mbPub) mbPub.classList.toggle("active", !isPreviewMode());
    if (mbPre) mbPre.classList.toggle("active", isPreviewMode());

    const badge = $("#heroBadge");
    if (badge) badge.textContent = `一分支一课程 · 零依赖离线 · ${{visibleCourses.length}} 项 / ${{visibleIndex.length}} 条可检索考点`;
    const cp = $("#cmdPlaceholder");
    if (cp) cp.textContent = `搜索课程或全站 ${{visibleIndex.length}} 条知识点...`;

    let totalDone = 0, totalCards = 0, totalWrong = 0, totalStar = 0, totalQuizzes = 0, totalFlash = 0;
    let latestDate = "";
    visibleCourses.forEach(c => {{
      const prog = readCourseProgress(c);
      totalDone += prog.done;
      totalCards += prog.total;
      totalWrong += prog.wrong;
      totalStar += prog.starred;
      totalQuizzes += (c.stats && c.stats.quizzes) || 0;
      totalFlash += (c.stats && c.stats.flashcards) || 0;
      if (c._date && c._date > latestDate) latestDate = c._date;
    }});
    const pct = totalCards > 0 ? Math.min(100, Math.round((totalDone / totalCards) * 100)) : 0;
    const circ = 163.4;
    $("#totalRingFg").setAttribute("stroke-dashoffset", String((circ * (1 - pct / 100)).toFixed(1)));
    $("#totalRingPct").textContent = pct + "%";
    $("#totalMasteredText").textContent = `${{totalDone}} / ${{totalCards}}`;
    $("#totalSubStats").textContent = `📕 错题 ${{totalWrong}} · ⭐ 收藏 ${{totalStar}}`;
    $("#kpiCourses").textContent = String(visibleCourses.length);
    $("#kpiCards").textContent = String(totalCards);
    $("#kpiQuizzes").textContent = String(totalQuizzes);
    $("#kpiFlash").textContent = String(totalFlash);
    $("#latestDateText").textContent = latestDate ? `更新 ${{latestDate}}` : "";

    const lastCourse = visibleCourses.find(c => c.slug === pState.lastVisited) || visibleCourses[0];
    const cont = $("#continueBtn");
    if (cont && lastCourse) {{
      cont.href = courseHref(lastCourse);
      cont.dataset.visitSlug = lastCourse.slug;
      cont.textContent = `▶ 继续：${{lastCourse.title.length > 10 ? lastCourse.title.slice(0, 10) + "…" : lastCourse.title}}`;
    }}

    renderExamsBento();
  }}

  function renderExamsBento() {{
    const el = $("#examList");
    if (!el) return;
    const list = pState.exams.slice().sort((a, b) => String(a.date).localeCompare(String(b.date)));
    if (!list.length) {{
      el.innerHTML = `<span class="exam-empty">还没有添加考试日程，点击右上角「管理日程」添加科目与日期，自动倒计时提醒。</span>`;
      return;
    }}
    el.innerHTML = list.slice(0, 4).map(ex => {{
      const d = daysUntil(ex.date);
      const label = d === null ? ex.date : (d > 0 ? `还剩 ${{d}} 天` : (d === 0 ? "今天考试" : `已过 ${{-d}} 天`));
      const urgent = d !== null && d >= 0 && d <= 7;
      return `<div class="exam-chip ${{urgent ? "is-urgent" : ""}}">
        <div><div style="font-weight:800;">${{escHtml(ex.name)}}</div><div style="font-size:11px;color:var(--text-3);">${{escHtml(ex.date)}}${{ex.note ? " · " + escHtml(ex.note) : ""}}</div></div>
        <span class="exam-chip-days">${{escHtml(label)}}</span>
      </div>`;
    }}).join("");
  }}

  function buildCourseCardHtml(c) {{
    const prog = readCourseProgress(c);
    const isPinned = pState.pinned.includes(c.slug);
    const cat = c.category || c.tag || "课程";
    const sem = c.semester || "";
    const icon = c.icon || c.slug.slice(0, 2).toUpperCase();
    const kws = (c.keywords || []).map(k => `<button type="button" class="kw-chip" data-open-kw="${{escHtml(k)}}">${{escHtml(k)}}</button>`).join("");
    const statsParts = [];
    if (c.stats && c.stats.chapters) statsParts.push(`${{c.stats.chapters}}章`);
    if (c.stats && c.stats.cards) statsParts.push(`${{c.stats.cards}}卡`);
    if (c.stats && c.stats.quizzes) statsParts.push(`${{c.stats.quizzes}}题`);
    const href = courseHref(c);
    const dlBtn = !c.url ? `<a class="btn btn-sm" href="./${{escHtml(c.slug)}}/index.html" download="${{escHtml(c.downloadName || (c.slug + ".html"))}}">⬇️ 离线版</a>` : "";
    const brBtn = c.branch ? `<a class="btn btn-sm btn-ghost" href="${{REPO_URL}}/tree/${{encodeURIComponent(c.branch)}}" target="_blank" rel="noopener">分支 ↗</a>` : "";

    const isPrev = c.visibility === "preview";
    return `
      <article class="c-card ${{isPrev ? "is-preview" : ""}}" style="--card-accent:${{escHtml(c.accent || "#2563eb")}};">
        <div class="c-main" style="display:flex;flex-direction:column;gap:8px;min-width:0;">
          <div class="c-top">
            <div class="c-top-left">
              <span class="c-emblem">${{escHtml(icon)}}</span>
              <span class="c-tag">${{escHtml(cat)}}</span>
              ${{sem ? `<span class="c-sem">${{escHtml(sem)}}</span>` : ""}}
              ${{isPrev ? `<span class="c-preview-badge">🧪 测试中 · 仅管理员可见</span>` : ""}}
            </div>
            <button type="button" class="pin-btn ${{isPinned ? "active" : ""}}" data-pin="${{escHtml(c.slug)}}" title="${{isPinned ? "取消置顶" : "置顶常用"}}">${{isPinned ? "📌" : "☆"}}</button>
          </div>
          <div>
            <h2 class="c-title">${{escHtml(c.title)}}</h2>
            <p class="c-sub">${{escHtml(c.subtitle)}}</p>
          </div>
          ${{kws ? `<div class="c-kw-row">${{kws}}</div>` : ""}}
          <div class="c-meta c-meta-extra">
            ${{c.version ? `<span class="pill-ver">${{escHtml(c.version)}}</span>` : ""}}
            ${{c._date ? `<span>更新 ${{escHtml(c._date)}}</span>` : ""}}
            ${{c._sha ? `<code>${{escHtml(c._sha)}}</code>` : ""}}
            ${{c._size ? `<span>${{escHtml(c._size)}}</span>` : ""}}
            ${{statsParts.length ? `<span>· ${{statsParts.join(" / ")}}</span>` : ""}}
          </div>
        </div>

        <div class="c-prog-box">
          <div class="c-prog-head">
            <span>本地掌握进度</span>
            <span>${{prog.done}} / ${{prog.total || "—"}} (${{prog.pct}}%)</span>
          </div>
          <div class="c-prog-track"><div class="c-prog-fill" style="width:${{prog.pct}}%;"></div></div>
          <div class="c-prog-badges">
            <span>📕 错题 ${{prog.wrong}}</span>
            <span>⭐ 收藏 ${{prog.starred}}</span>
          </div>
        </div>

        <div class="c-actions">
          <a class="btn btn-card-primary" href="${{escHtml(href)}}" data-visit-slug="${{escHtml(c.slug)}}">打开在线网页 →</a>
          ${{dlBtn}}
          ${{brBtn}}
        </div>
      </article>
    `;
  }}

  function renderLibrary() {{
    const visibleCourses = getVisibleCourses();
    const previewCnt = visibleCourses.filter(c => c.visibility === "preview").length;
    const cats = ["all", "__pinned__"].concat(Array.from(new Set(visibleCourses.map(c => c.category || c.tag || "课程"))));
    if (isPreviewMode() && previewCnt > 0) cats.push("__preview__");
    const cp = $("#catPills");
    if (cp) {{
      cp.innerHTML = cats.map(cat => {{
        const lbl = cat === "all" ? `全部 (${{visibleCourses.length}})` : (cat === "__pinned__" ? `📌 已置顶 (${{pState.pinned.filter(s => visibleCourses.some(c => c.slug === s)).length}})` : (cat === "__preview__" ? `🧪 测试预览 (${{previewCnt}})` : cat));
        return `<button type="button" class="chip ${{activeCategory === cat ? "active" : ""}}" data-cat="${{escHtml(cat)}}">${{escHtml(lbl)}}</button>`;
      }}).join("");
    }}

    $$(".view-switch button").forEach(b => b.classList.toggle("active", b.dataset.view === pState.viewMode));
    const isList = pState.viewMode === "list";

    const filtered = visibleCourses.filter(c => {{
      const cat = c.category || c.tag || "课程";
      if (activeCategory === "__pinned__" && !pState.pinned.includes(c.slug)) return false;
      if (activeCategory === "__preview__" && c.visibility !== "preview") return false;
      if (activeCategory !== "all" && activeCategory !== "__pinned__" && activeCategory !== "__preview__" && cat !== activeCategory) return false;
      if (filterText.trim()) {{
        const hay = [c.title, c.subtitle, c.slug, cat, (c.keywords || []).join(" ")].join(" ");
        return scorePortalMatch(filterText, c.title, hay) > 0;
      }}
      return true;
    }});

    const pinnedList = (activeCategory === "all" && !filterText.trim()) ? filtered.filter(c => pState.pinned.includes(c.slug)) : [];
    const pinSec = $("#pinnedSection");
    const pinGrid = $("#pinnedGrid");
    if (pinSec && pinGrid) {{
      pinSec.hidden = pinnedList.length === 0;
      pinGrid.classList.toggle("is-list", isList);
      pinGrid.innerHTML = pinnedList.map(buildCourseCardHtml).join("");
    }}

    const grid = $("#courseGrid");
    grid.classList.toggle("is-list", isList);
    if (!filtered.length) {{
      grid.innerHTML = `<div class="bento-card" style="grid-column:1/-1;text-align:center;color:var(--text-3);padding:34px;">没有匹配的课程或总结，试试清空筛选条件或使用 Ctrl+K 跨课搜索。</div>`;
      return;
    }}
    grid.innerHTML = filtered.map(buildCourseCardHtml).join("");
  }}

  // Ctrl+K Command Search Palette
  let cmdActiveIdx = 0;
  let cmdMatches = [];

  function openCmdModal(initialQuery) {{
    $("#cmdModal").classList.add("open");
    const inp = $("#cmdInput");
    if (typeof initialQuery === "string") inp.value = initialQuery;
    renderCmdResults(inp.value);
    setTimeout(() => inp.focus(), 20);
  }}
  function closeCmdModal() {{
    $("#cmdModal").classList.remove("open");
  }}

  function renderCmdResults(q) {{
    const visibleCourses = getVisibleCourses();
    const courseMap = {{}};
    visibleCourses.forEach(c => {{ courseMap[c.slug] = c; }});
    const list = [];

    visibleCourses.forEach(c => {{
      const sc = scorePortalMatch(q, c.title, c.subtitle + " " + (c.keywords || []).join(" "));
      if (sc > 0) {{
        list.push({{
          score: sc + (q.trim() ? 600 : 100),
          slug: c.slug,
          href: courseHref(c),
          title: c.title,
          meta: `${{c.category || c.tag || "课程"}} · ${{c.version || ""}}${{c.visibility === "preview" ? " · 测试中" : ""}}`,
          course: c,
          badge: "课程入口"
        }});
      }}
    }});

    if (q.trim()) {{
      getVisibleIndex().forEach(it => {{
        const c = courseMap[it.slug];
        if (!c) return;
        const sc = scorePortalMatch(q, it.title, it.ch + " " + c.title);
        if (sc > 0) {{
          list.push({{
            score: sc + (it.kind === "chapter" ? 120 : 0),
            slug: it.slug,
            href: `${{courseHref(c)}}#${{encodeURIComponent(it.anchor)}}`,
            title: it.title,
            meta: `${{it.ch}} · ${{it.kind === "chapter" ? "章节" : "考点卡片"}}`,
            course: c,
            badge: c.icon || c.slug.toUpperCase()
          }});
        }}
      }});
    }}

    list.sort((a, b) => b.score - a.score);
    cmdMatches = list.slice(0, 32);
    cmdActiveIdx = 0;

    const el = $("#cmdResults");
    $("#cmdCount").textContent = `找到 ${{list.length}} 条结果${{list.length > 32 ? "（展示前 32 条）" : ""}}`;
    if (!cmdMatches.length) {{
      el.innerHTML = `<div style="padding:26px;text-align:center;color:var(--text-3);font-size:13.5px;">未找到与「${{escHtml(q)}}」相关的课程或考点。</div>`;
      return;
    }}
    el.innerHTML = cmdMatches.map((m, idx) => `
      <a class="cmd-item ${{idx === cmdActiveIdx ? "is-active" : ""}}" href="${{escHtml(m.href)}}" data-cmd-idx="${{idx}}" data-visit-slug="${{escHtml(m.slug)}}">
        <div class="cmd-item-left">
          <div class="cmd-item-title">${{highlightHtml(m.title, q)}}</div>
          <div class="cmd-item-meta">${{escHtml(m.meta)}}</div>
        </div>
        <span class="cmd-course-pill" style="--pill-c:${{escHtml(m.course.accent || "#2563eb")}};">${{escHtml(m.badge)}}</span>
      </a>
    `).join("");
  }}

  // All-in-One Backup & Restore
  function renderBackupSummary() {{
    const rows = getVisibleCourses().map(c => {{
      const p = readCourseProgress(c);
      const kb = (p.bytes / 1024).toFixed(1);
      return `<div class="backup-row">
        <div><strong>${{escHtml(c.title)}}</strong><div style="font-size:11.5px;color:var(--text-3);">掌握 ${{p.done}}/${{p.total}} · 错题 ${{p.wrong}} · 收藏 ${{p.starred}}</div></div>
        <span class="pill-ver">${{p.bytes ? kb + " KB" : "无本地记录"}}</span>
      </div>`;
    }}).join("");
    $("#backupSummary").innerHTML = rows;
  }}

  function exportAllBackup() {{
    const coursesData = {{}};
    COURSES.forEach(c => {{
      const key = c.storage && c.storage.key;
      if (!key) return;
      try {{
        const raw = localStorage.getItem(key);
        if (raw) coursesData[key] = JSON.parse(raw);
      }} catch (e) {{}}
    }});
    const payload = {{
      format: "tgu_portal_all_backup_v1",
      exportedAt: new Date().toISOString(),
      portalState: pState,
      courses: coursesData
    }};
    const blob = new Blob([JSON.stringify(payload, null, 2)], {{ type: "application/json;charset=utf-8" }});
    const url = URL.createObjectURL(blob);
    const a = document.createElement("a");
    a.href = url;
    a.download = `TGU速通焚诀_全站备份_${{new Date().toISOString().slice(0, 10)}}.json`;
    document.body.appendChild(a); a.click(); a.remove();
    setTimeout(() => URL.revokeObjectURL(url), 1500);
    showToast("✅ 已导出全站所有课程备份！");
  }}

  function importAllBackup(file) {{
    if (!file) return;
    const reader = new FileReader();
    reader.onload = () => {{
      try {{
        const data = JSON.parse(String(reader.result || ""));
        let restored = 0;
        if (data.format === "tgu_portal_all_backup_v1") {{
          if (data.portalState) {{ pState = Object.assign(pState, data.portalState); savePortalState(); applyTheme(pState.theme); }}
          if (data.courses && typeof data.courses === "object") {{
            Object.keys(data.courses).forEach(k => {{
              try {{ localStorage.setItem(k, JSON.stringify(data.courses[k])); restored++; }} catch (e) {{}}
            }});
          }}
        }} else {{
          showToast("备份格式不匹配，请选择「一键导出全站备份」生成的 .json");
          return;
        }}
        renderHeroBento(); renderLibrary(); renderBackupSummary();
        showToast(`✅ 已恢复 ${{restored}} 门课程的本地笔记与进度！`);
      }} catch (e) {{
        showToast("解析备份文件失败，请确认文件完整。");
      }}
    }};
    reader.readAsText(file, "utf-8");
  }}

  // Exam Countdown Modal
  function renderExamManageList() {{
    const el = $("#examManageList");
    if (!el) return;
    const list = pState.exams.slice().sort((a, b) => String(a.date).localeCompare(String(b.date)));
    el.innerHTML = list.length ? list.map((ex, i) => `
      <div class="backup-row">
        <div><strong>${{escHtml(ex.name)}}</strong><div style="font-size:11.5px;color:var(--text-3);">${{escHtml(ex.date)}}${{ex.note ? " · " + escHtml(ex.note) : ""}}</div></div>
        <button type="button" class="btn btn-sm" style="color:var(--err);" data-del-exam="${{escHtml(ex.id)}}">删除</button>
      </div>
    `).join("") : `<div style="font-size:13px;color:var(--text-3);text-align:center;padding:14px;">暂无考试日程</div>`;
  }}

  function bindEvents() {{
    // Theme & Day/Night
    $("#dayNightBtn").addEventListener("click", () => {{
      const next = DARK_THEMES.has(pState.theme) ? (pState.lastLightTheme || "crimson") : (pState.lastDarkTheme || "tokyo-night");
      applyTheme(next); savePortalState();
    }});
    $("#themeBtn").addEventListener("click", e => {{
      e.stopPropagation();
      $("#themePop").classList.toggle("open");
    }});
    $("#themePop").addEventListener("click", e => {{
      const opt = e.target.closest("[data-theme-set]");
      if (opt) {{ applyTheme(opt.dataset.themeSet); savePortalState(); }}
    }});
    $("#ambToggle").addEventListener("change", e => {{
      pState.ambientOff = !e.target.checked;
      applyTheme(pState.theme); savePortalState();
    }});
    document.addEventListener("click", e => {{
      if (!e.target.closest("#themePop, #themeBtn")) $("#themePop").classList.remove("open");
    }});

    // Category / Search / View toggle / Pin / Keyword chips / Visit tracking
    $("#catPills").addEventListener("click", e => {{
      const b = e.target.closest("[data-cat]");
      if (b) {{ activeCategory = b.dataset.cat; renderLibrary(); }}
    }});
    $("#courseFilterInput").addEventListener("input", e => {{ filterText = e.target.value; renderLibrary(); }});
    $$(".view-switch button").forEach(b => b.addEventListener("click", () => {{
      pState.viewMode = b.dataset.view; savePortalState(); renderLibrary();
    }}));
    document.addEventListener("click", e => {{
      const pin = e.target.closest("[data-pin]");
      if (pin) {{
        const slug = pin.dataset.pin;
        if (pState.pinned.includes(slug)) pState.pinned = pState.pinned.filter(x => x !== slug);
        else pState.pinned.push(slug);
        savePortalState(); renderLibrary();
        return;
      }}
      const kw = e.target.closest("[data-open-kw]");
      if (kw) {{ openCmdModal(kw.dataset.openKw); return; }}
      const vis = e.target.closest("[data-visit-slug]");
      if (vis) {{ pState.lastVisited = vis.dataset.visitSlug; savePortalState(); }}
    }});

    // Command Palette
    $("#openCmdBtn").addEventListener("click", () => openCmdModal(""));
    $("#heroSearchBtn").addEventListener("click", () => openCmdModal(""));
    $("#closeCmdBtn").addEventListener("click", closeCmdModal);
    $("#cmdModal").addEventListener("click", e => {{ if (e.target.id === "cmdModal") closeCmdModal(); }});
    $("#cmdInput").addEventListener("input", e => renderCmdResults(e.target.value));
    $("#cmdInput").addEventListener("keydown", e => {{
      if (!cmdMatches.length) return;
      if (e.key === "ArrowDown") {{
        e.preventDefault();
        cmdActiveIdx = (cmdActiveIdx + 1) % cmdMatches.length;
        $$(".cmd-item", $("#cmdResults")).forEach((el, i) => el.classList.toggle("is-active", i === cmdActiveIdx));
      }} else if (e.key === "ArrowUp") {{
        e.preventDefault();
        cmdActiveIdx = (cmdActiveIdx - 1 + cmdMatches.length) % cmdMatches.length;
        $$(".cmd-item", $("#cmdResults")).forEach((el, i) => el.classList.toggle("is-active", i === cmdActiveIdx));
      }} else if (e.key === "Enter") {{
        const target = cmdMatches[cmdActiveIdx];
        if (target) {{ pState.lastVisited = target.slug; savePortalState(); window.location.href = target.href; }}
      }}
    }});
    // Admin Preview Mode Switcher
    const setPreviewMode = flag => {{
      pState.previewMode = !!flag;
      savePortalState();
      if (!pState.previewMode && activeCategory === "__preview__") activeCategory = "all";
      renderHeroBento(); renderLibrary();
      showToast(pState.previewMode ? "🧪 已进入管理员测试预览模式" : "🌐 已切回公开模式（普通访客视角）");
    }};
    $("#openAdminModalBtn").addEventListener("click", () => $("#adminModal").classList.add("open"));
    $("#closeAdminModalBtn").addEventListener("click", () => $("#adminModal").classList.remove("open"));
    $("#adminModal").addEventListener("click", e => {{ if (e.target.id === "adminModal") $("#adminModal").classList.remove("open"); }});
    $("#modePublicBtn").addEventListener("click", () => {{ setPreviewMode(false); $("#adminModal").classList.remove("open"); }});
    $("#modePreviewBtn").addEventListener("click", () => {{ setPreviewMode(true); $("#adminModal").classList.remove("open"); }});
    $("#exitPreviewBtn").addEventListener("click", () => setPreviewMode(false));
    $("#copyPreviewUrlBtn").addEventListener("click", () => {{
      const u = window.location.origin + window.location.pathname + "?preview=1";
      if (navigator.clipboard && navigator.clipboard.writeText) navigator.clipboard.writeText(u).then(() => showToast("已复制测试预览链接！")).catch(() => showToast(u));
      else showToast(u);
    }});

    document.addEventListener("keydown", e => {{
      if ((e.ctrlKey || e.metaKey) && e.shiftKey && e.key.toLowerCase() === "d") {{
        e.preventDefault(); $("#adminModal").classList.toggle("open");
      }} else if ((e.ctrlKey || e.metaKey) && e.key.toLowerCase() === "k") {{
        e.preventDefault(); openCmdModal();
      }} else if (e.key === "/" && !["INPUT", "TEXTAREA"].includes((e.target && e.target.tagName) || "")) {{
        e.preventDefault(); openCmdModal();
      }} else if (e.key === "Escape") {{
        closeCmdModal();
        $("#backupModal").classList.remove("open");
        $("#examModal").classList.remove("open");
        $("#adminModal").classList.remove("open");
        $("#themePop").classList.remove("open");
      }}
    }});

    // Backup Modal
    $("#openBackupBtn").addEventListener("click", () => {{ renderBackupSummary(); $("#backupModal").classList.add("open"); }});
    $("#closeBackupBtn").addEventListener("click", () => $("#backupModal").classList.remove("open"));
    $("#backupModal").addEventListener("click", e => {{ if (e.target.id === "backupModal") $("#backupModal").classList.remove("open"); }});
    $("#exportAllBtn").addEventListener("click", exportAllBackup);
    $("#importAllBtn").addEventListener("click", () => $("#importAllInput").click());
    $("#importAllInput").addEventListener("change", e => {{ importAllBackup(e.target.files[0]); e.target.value = ""; }});

    // Exam Manager Modal
    $("#openExamBtn").addEventListener("click", () => {{ renderExamManageList(); $("#examModal").classList.add("open"); }});
    $("#closeExamBtn").addEventListener("click", () => $("#examModal").classList.remove("open"));
    $("#examModal").addEventListener("click", e => {{ if (e.target.id === "examModal") $("#examModal").classList.remove("open"); }});
    $("#examForm").addEventListener("submit", e => {{
      e.preventDefault();
      const name = $("#examNameInput").value.trim();
      const date = $("#examDateInput").value.trim();
      const note = $("#examNoteInput").value.trim();
      if (!name || !date) return;
      pState.exams.push({{ id: "ex-" + Date.now(), name, date, note }});
      savePortalState();
      $("#examForm").reset();
      renderExamManageList();
      renderExamsBento();
      showToast("已添加考试日程！");
    }});
    $("#examManageList").addEventListener("click", e => {{
      const d = e.target.closest("[data-del-exam]");
      if (!d) return;
      pState.exams = pState.exams.filter(x => x.id !== d.dataset.delExam);
      savePortalState(); renderExamManageList(); renderExamsBento();
    }});

    window.addEventListener("storage", () => {{ renderHeroBento(); renderLibrary(); }});
  }}

  loadPortalState();
  applyTheme(pState.theme || "crimson");
  renderHeroBento();
  renderLibrary();
  bindEvents();
}})();
  </script>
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

    search_index: list[dict] = []

    for course in courses:
        slug = course["slug"]
        branch = (course.get("branch") or "").strip()
        if not branch:
            print(f"Included external/static entry '{slug}' (url={course.get('url', '')})")
            continue

        src_dir = courses_dir / slug
        src_html = src_dir / "index.html"
        if not src_html.is_file():
            print(f"ERROR: missing index.html for course '{slug}' (branch '{branch}') at {src_html}", file=sys.stderr)
            return 1

        dest_dir = out_dir / slug
        dest_dir.mkdir(parents=True, exist_ok=True)
        shutil.copy2(src_html, dest_dir / "index.html")

        html_text = src_html.read_text(encoding="utf-8", errors="replace")
        detected_key, c_items = extract_course_index(html_text, slug)
        if detected_key:
            course.setdefault("storage", {})
            course["storage"].setdefault("key", detected_key)
        search_index.extend(c_items)

        sha, date = git_meta(src_dir)
        course["_sha"] = sha
        course["_date"] = date
        course["_size"] = format_size(src_html.stat().st_size)
        print(f"Packed {slug} (branch={branch}, sha={sha}, date={date}, size={course['_size']}, index_items={len(c_items)})")

    (out_dir / "index.html").write_text(render_portal(courses, search_index), encoding="utf-8")
    print(f"Portal written to {out_dir / 'index.html'} ({len(search_index)} total searchable items)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
