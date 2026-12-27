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
<html lang="zh-CN" data-mode="light">
<head>
  <meta charset="UTF-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1.0" />
  <title>天工自控 · 考前书房 | TGU Automation Study Atelier</title>
  <style>
    :root {{
      --font-sans: -apple-system, BlinkMacSystemFont, "Segoe UI", "PingFang SC", "Hiragino Sans GB", "Microsoft YaHei", sans-serif;
      --font-serif: "Noto Serif SC", "Songti SC", "STSong", "PMingLiU", Georgia, serif;
      --font-mono: ui-monospace, SFMono-Regular, Menlo, Monaco, Consolas, monospace;

      /* Warm Sunlit Paper & Birch Wood (Default Light) */
      --wall-bg: #f6f1e8;
      --wall-light: rgba(255, 250, 238, 0.72);
      --wall-shade: rgba(168, 146, 118, 0.14);
      --linen-dot: rgba(145, 122, 96, 0.055);
      --topbar-bg: rgba(252, 249, 243, 0.84);
      --paper: #fffcf7;
      --paper-2: #f4efe6;
      --paper-edge: #e9e0d2;
      --border: #e1d6c5;
      --border-strong: #c9baa3;
      --ink: #2c241e;
      --ink-2: #625449;
      --ink-3: #8e7e71;
      --accent: #3d5a80;
      --accent-soft: #e8eef5;
      --accent-warm: #b5654d;
      --accent-warm-soft: #f7eae4;
      --ok: #3a7d5c;
      --ok-soft: #e5f3ec;
      --err: #b8423f;
      --err-soft: #fae8e7;

      /* Oak Floating Shelf */
      --wood-top: #e8d2b0;
      --wood-front: #d1b083;
      --wood-front-2: #be9a6c;
      --wood-edge: #9d7b52;
      --wood-shadow: 0 22px 26px -14px rgba(68, 48, 28, 0.34), 0 8px 12px -6px rgba(68, 48, 28, 0.22);

      --shadow-sm: 0 3px 10px rgba(62, 46, 32, 0.07);
      --shadow-md: 0 10px 26px rgba(62, 46, 32, 0.11);
      --shadow-lg: 0 26px 60px rgba(48, 36, 24, 0.22);
      --washi: rgba(182, 210, 194, 0.62);
    }}

    [data-mode="dark"] {{
      --wall-bg: #1b1714;
      --wall-light: rgba(255, 224, 178, 0.06);
      --wall-shade: rgba(0, 0, 0, 0.34);
      --linen-dot: rgba(255, 240, 218, 0.03);
      --topbar-bg: rgba(34, 29, 25, 0.86);
      --paper: #2a2420;
      --paper-2: #332c27;
      --paper-edge: #443a33;
      --border: #433a33;
      --border-strong: #5c4f45;
      --ink: #efe7dc;
      --ink-2: #c6b9a9;
      --ink-3: #968776;
      --accent: #82a4cf;
      --accent-soft: rgba(130, 164, 207, 0.18);
      --accent-warm: #e0987e;
      --accent-warm-soft: rgba(224, 152, 126, 0.18);
      --ok: #7dc09d;
      --ok-soft: rgba(125, 192, 157, 0.16);
      --err: #e88985;
      --err-soft: rgba(232, 137, 133, 0.16);

      --wood-top: #564232;
      --wood-front: #433225;
      --wood-front-2: #36271d;
      --wood-edge: #241912;
      --wood-shadow: 0 24px 30px -12px rgba(0, 0, 0, 0.65), 0 8px 14px -4px rgba(0, 0, 0, 0.45);
      --shadow-sm: 0 4px 12px rgba(0, 0, 0, 0.30);
      --shadow-md: 0 12px 28px rgba(0, 0, 0, 0.42);
      --shadow-lg: 0 28px 66px rgba(0, 0, 0, 0.68);
      --washi: rgba(134, 168, 150, 0.40);
    }}

    * {{ box-sizing: border-box; }}
    html {{ background: var(--wall-bg); scroll-behavior: smooth; }}
    body {{
      margin: 0;
      min-height: 100vh;
      position: relative;
      overflow-x: clip;
      font-family: var(--font-sans);
      color: var(--ink);
      background: var(--wall-bg);
      line-height: 1.58;
      -webkit-font-smoothing: antialiased;
    }}

    /* Subtle Sunlit Linen Wall + Morning Window Light Shafts */
    .sunlit-backdrop {{
      position: fixed; inset: 0; z-index: 0; pointer-events: none; overflow: hidden; contain: strict;
      background-color: var(--wall-bg);
      background-image:
        radial-gradient(var(--linen-dot) 1px, transparent 1px),
        linear-gradient(122deg, var(--wall-light) 0%, transparent 32%, var(--wall-shade) 54%, var(--wall-light) 78%, transparent 100%);
      background-size: 18px 18px, 100% 100%;
    }}
    .window-shadow {{
      position: absolute; top: -12%; right: -8%; width: 56vw; height: 90vh;
      background:
        repeating-linear-gradient(
          -18deg,
          transparent 0px,
          transparent 72px,
          var(--wall-shade) 72px,
          var(--wall-shade) 86px
        );
      filter: blur(18px);
      opacity: 0.45;
      transform: skewX(-12deg);
    }}

    /* Top Translucent Studio Header */
    .topbar {{
      position: sticky; top: 0; z-index: 40;
      background: var(--topbar-bg);
      backdrop-filter: blur(14px); -webkit-backdrop-filter: blur(14px);
      border-bottom: 1px solid var(--border);
    }}
    .topbar-inner {{
      max-width: 1200px; margin: 0 auto; padding: 11px 22px;
      display: grid; grid-template-columns: auto minmax(0, 1fr) auto;
      align-items: center; gap: 16px;
    }}
    .brand {{
      display: inline-flex; align-items: center; gap: 11px;
      text-decoration: none; color: var(--ink);
    }}
    .brand-icon {{
      width: 38px; height: 38px; border-radius: 10px;
      background: var(--paper); border: 1px solid var(--border-strong);
      display: grid; place-items: center; box-shadow: var(--shadow-sm);
      color: var(--accent); flex-shrink: 0;
    }}
    .brand-text {{ display: flex; flex-direction: column; line-height: 1.16; }}
    .brand-title {{ font-family: var(--font-serif); font-size: 18px; font-weight: 800; letter-spacing: 0.5px; }}
    .brand-sub {{ font-size: 9.8px; font-weight: 700; letter-spacing: 1.2px; color: var(--ink-3); text-transform: uppercase; margin-top: 2px; }}

    .cmd-trigger {{
      justify-self: center; width: 100%; max-width: 380px; height: 38px;
      display: flex; align-items: center; justify-content: space-between; gap: 8px;
      padding: 0 11px 0 14px; border-radius: 999px;
      border: 1px solid var(--border-strong); background: var(--paper);
      color: var(--ink-3); font-family: inherit; font-size: 13px; cursor: pointer;
      box-shadow: inset 0 1px 2px rgba(0,0,0,0.03);
      transition: border-color 0.16s, box-shadow 0.16s, color 0.16s;
    }}
    .cmd-trigger:hover {{ border-color: var(--accent); color: var(--ink); box-shadow: 0 0 0 3px var(--accent-soft); }}
    .cmd-trigger-left {{ display: inline-flex; align-items: center; gap: 7px; min-width: 0; overflow: hidden; text-overflow: ellipsis; white-space: nowrap; }}
    .kbd {{
      font-family: var(--font-mono); font-size: 10.5px; font-weight: 700;
      padding: 2px 6px; border-radius: 6px; background: var(--paper-2);
      border: 1px solid var(--border); color: var(--ink-2); flex-shrink: 0;
    }}
    .top-actions {{ display: inline-flex; align-items: center; gap: 7px; }}

    .btn {{
      appearance: none; border: 1px solid var(--border-strong); background: var(--paper); color: var(--ink);
      font-family: inherit; font-size: 12.6px; font-weight: 700; padding: 6px 12px;
      border-radius: 999px; cursor: pointer; text-decoration: none;
      display: inline-flex; align-items: center; justify-content: center; gap: 5px;
      white-space: nowrap; transition: all 0.15s ease;
      box-shadow: 0 1px 3px rgba(0,0,0,0.04);
    }}
    .btn:hover {{ border-color: var(--ink); background: var(--paper-2); }}
    .btn-espresso {{
      background: var(--ink); color: var(--paper); border-color: var(--ink);
    }}
    .btn-espresso:hover {{ opacity: 0.9; background: var(--ink); color: var(--paper); }}
    .btn-accent {{
      background: var(--accent); color: #fff; border-color: var(--accent);
    }}
    .btn-accent:hover {{ filter: brightness(1.06); background: var(--accent); color: #fff; }}
    .btn-ghost {{ background: transparent; border-color: transparent; box-shadow: none; color: var(--ink-2); }}
    .btn-ghost:hover {{ background: var(--paper-2); border-color: var(--border); color: var(--ink); }}
    .btn-icon {{ width: 34px; height: 34px; padding: 0; font-size: 15px; }}
    .btn-sm {{ padding: 4px 10px; font-size: 12px; }}

    /* Main Study Desk Container (Scheme 3 Layout) */
    .desk-wrap {{
      position: relative; z-index: 1;
      max-width: 1200px; margin: 0 auto; padding: 28px 22px 60px;
    }}
    .desk-layout {{
      display: grid;
      grid-template-columns: 274px minmax(0, 1fr);
      gap: 32px;
      align-items: start;
    }}

    /* ===== Left Tactile Desk Widgets (Scheme 3) ===== */
    .desk-aside {{
      display: flex; flex-direction: column; gap: 22px; align-items: stretch;
    }}

    /* 3D Mechanical Flip-Card Exam Countdown Calendar */
    .flip-cal {{
      position: relative; cursor: pointer;
      background: var(--paper);
      border: 1px solid var(--border-strong);
      border-radius: 16px;
      padding: 20px 18px 16px;
      box-shadow: 0 6px 0 -2px var(--paper-edge), 0 7px 0 -1px var(--border-strong), var(--shadow-md);
      text-align: center;
      transition: transform 0.2s ease, box-shadow 0.2s ease;
    }}
    .flip-cal:hover {{ transform: translateY(-2px); box-shadow: 0 8px 0 -2px var(--paper-edge), 0 9px 0 -1px var(--border-strong), var(--shadow-lg); }}
    .cal-rings {{
      position: absolute; top: -8px; left: 0; right: 0;
      display: flex; justify-content: center; gap: 46px; pointer-events: none;
    }}
    .cal-ring {{
      width: 12px; height: 22px; border-radius: 999px;
      background: linear-gradient(90deg, #b8945e, #e5cfa3 50%, #9b7744);
      box-shadow: 0 2px 4px rgba(0,0,0,0.22);
      border: 1px solid rgba(90, 62, 26, 0.35);
    }}
    .cal-kicker {{ font-size: 11.5px; font-weight: 800; letter-spacing: 1px; color: var(--accent-warm); margin-bottom: 10px; }}
    .cal-tiles {{
      display: flex; align-items: center; justify-content: center; gap: 6px;
    }}
    .cal-label {{ font-size: 13px; font-weight: 800; color: var(--ink-2); }}
    .cal-digit {{
      position: relative; min-width: 34px; height: 48px; padding: 0 6px;
      display: grid; place-items: center; border-radius: 8px;
      background: linear-gradient(180deg, var(--paper-2) 0%, var(--paper) 50%, var(--paper-2) 100%);
      border: 1px solid var(--border-strong);
      font-family: var(--font-mono); font-size: 26px; font-weight: 900; color: var(--ink);
      box-shadow: 0 2px 4px rgba(0,0,0,0.08);
    }}
    .cal-digit::after {{
      content: ""; position: absolute; left: 0; right: 0; top: 50%; height: 1px;
      background: var(--border-strong); opacity: 0.7;
    }}
    .cal-digit.is-urgent {{ color: var(--err); border-color: var(--err); background: var(--err-soft); }}
    .cal-sub {{
      margin-top: 10px; font-size: 11.8px; color: var(--ink-3); font-weight: 600;
      display: flex; align-items: center; justify-content: center; gap: 4px;
    }}

    /* Round Birch-Wood & Ceramic Mastery Coaster */
    .coaster-card {{
      display: flex; flex-direction: column; align-items: center; gap: 12px;
      background: var(--paper); border: 1px solid var(--border); border-radius: 18px;
      padding: 18px 16px; box-shadow: var(--shadow-sm);
    }}
    .wood-coaster {{
      width: 150px; height: 150px; border-radius: 50%; padding: 11px;
      background:
        repeating-radial-gradient(circle at 46% 42%, rgba(162, 126, 84, 0.14) 0px, rgba(162, 126, 84, 0.14) 2px, transparent 2px, transparent 7px),
        linear-gradient(145deg, var(--wood-top), var(--wood-front) 70%, var(--wood-edge));
      box-shadow:
        inset 0 2px 4px rgba(255,255,255,0.45),
        inset 0 -3px 6px rgba(60,40,20,0.22),
        0 10px 22px rgba(60,42,24,0.18);
      display: grid; place-items: center;
    }}
    .coaster-inner {{
      width: 100%; height: 100%; border-radius: 50%;
      background: var(--paper); border: 1px solid var(--border);
      box-shadow: inset 0 2px 6px rgba(0,0,0,0.06);
      position: relative; display: grid; place-items: center;
    }}
    .coaster-ring-svg {{ position: absolute; inset: 4px; width: calc(100% - 8px); height: calc(100% - 8px); transform: rotate(-90deg); }}
    .c-ring-bg {{ fill: none; stroke: var(--paper-edge); stroke-width: 7; }}
    .c-ring-fg {{ fill: none; stroke: var(--accent-warm); stroke-width: 7; stroke-linecap: round; transition: stroke-dashoffset 0.5s ease; }}
    .coaster-center {{ text-align: center; line-height: 1.2; z-index: 1; }}
    .coaster-lbl {{ font-size: 11px; font-weight: 700; color: var(--ink-3); }}
    .coaster-pct {{ font-family: var(--font-serif); font-size: 27px; font-weight: 800; color: var(--ink); font-variant-numeric: tabular-nums; }}
    .coaster-meta {{ font-size: 12px; color: var(--ink-2); font-weight: 600; text-align: center; }}
    .coaster-pills {{ display: flex; gap: 8px; flex-wrap: wrap; justify-content: center; font-size: 11.5px; font-weight: 700; color: var(--ink-2); }}
    .coaster-pill {{
      background: var(--paper-2); border: 1px solid var(--border); border-radius: 999px; padding: 2px 9px;
    }}

    /* Compact Stats Note Card */
    .desk-note {{
      background: var(--paper); border: 1px solid var(--border); border-radius: 14px;
      padding: 13px 15px; box-shadow: var(--shadow-sm);
      font-size: 12.2px; color: var(--ink-2); display: flex; flex-direction: column; gap: 8px;
    }}
    .desk-note-grid {{ display: grid; grid-template-columns: repeat(2, 1fr); gap: 7px; }}
    .dn-item {{ background: var(--paper-2); border-radius: 8px; padding: 6px 9px; }}
    .dn-num {{ font-size: 16px; font-weight: 800; color: var(--ink); font-variant-numeric: tabular-nums; line-height: 1.2; }}
    .dn-lbl {{ font-size: 10.5px; color: var(--ink-3); }}

    /* ===== Right Main 3D Bookshelf Stage (Scheme 1) ===== */
    .shelf-stage {{ min-width: 0; }}
    .shelf-toolbar {{
      display: flex; flex-wrap: wrap; align-items: center; justify-content: space-between;
      gap: 10px; margin-bottom: 18px;
    }}
    .cat-pills {{ display: flex; flex-wrap: wrap; align-items: center; gap: 6px; }}
    .chip {{
      border: 1px solid var(--border-strong); background: var(--paper); color: var(--ink-2);
      font-family: inherit; font-size: 12.4px; font-weight: 700; padding: 5px 12px;
      border-radius: 999px; cursor: pointer; transition: all 0.15s;
    }}
    .chip:hover {{ border-color: var(--ink); color: var(--ink); }}
    .chip.active {{ background: var(--ink); color: var(--paper); border-color: var(--ink); }}
    .shelf-tb-right {{ display: flex; align-items: center; gap: 8px; flex-wrap: wrap; }}
    .filter-input {{
      height: 32px; border: 1px solid var(--border-strong); background: var(--paper); color: var(--ink);
      border-radius: 999px; padding: 0 12px; font-family: inherit; font-size: 12.5px; outline: none; width: 175px;
    }}
    .filter-input:focus {{ border-color: var(--accent); box-shadow: 0 0 0 3px var(--accent-soft); }}
    .view-switch {{
      display: inline-flex; padding: 2px; border-radius: 999px;
      border: 1px solid var(--border-strong); background: var(--paper);
    }}
    .view-switch button {{
      border: none; background: transparent; color: var(--ink-2); font-family: inherit;
      font-size: 12px; font-weight: 700; padding: 4px 10px; border-radius: 999px; cursor: pointer;
    }}
    .view-switch button.active {{ background: var(--accent-warm-soft); color: var(--accent-warm); }}

    /* Multi-Tier Floating 3D Oak Bookshelves */
    .bookshelf-stack {{
      display: flex; flex-direction: column; gap: 38px;
      padding: 6px 2px 16px;
    }}
    .shelf-unit {{
      position: relative;
      display: flex; flex-direction: column;
    }}
    .shelf-books-row {{
      position: relative; z-index: 2;
      display: flex; align-items: flex-end; justify-content: flex-start;
      gap: 10px;
      min-height: 220px;
      padding: 18px 26px 0;
      perspective: 1100px;
      overflow-x: auto;
      scrollbar-width: none;
    }}
    .shelf-books-row::-webkit-scrollbar {{ display: none; }}
    .shelf-plank {{
      position: relative; z-index: 1; margin-top: -1px;
      height: 22px; border-radius: 3px 3px 6px 6px;
      background:
        repeating-linear-gradient(90deg, rgba(130, 96, 58, 0.06) 0px, rgba(130, 96, 58, 0.06) 2px, transparent 2px, transparent 16px),
        linear-gradient(180deg, var(--wood-top) 0%, var(--wood-top) 22%, var(--wood-front) 22%, var(--wood-front-2) 86%, var(--wood-edge) 100%);
      box-shadow: var(--wood-shadow);
    }}
    .shelf-plank::before {{
      content: ""; position: absolute; left: 10px; right: 10px; top: 0; height: 2px;
      background: rgba(255, 250, 238, 0.35);
      pointer-events: none;
    }}

    /* 3D Upright Hardcover Notebook Spine */
    .book-3d {{
      --book-c: #3d5a80;
      --book-h: 204px;
      --book-w: 62px;
      position: relative;
      flex: 0 0 var(--book-w);
      height: var(--book-h);
      border: none;
      padding: 0;
      background: transparent;
      cursor: pointer;
      transform-style: preserve-3d;
      transform-origin: bottom center;
      transition: transform 0.34s cubic-bezier(0.22, 0.92, 0.28, 1), filter 0.25s ease;
      outline: none;
    }}
    .book-3d:hover, .book-3d:focus-visible {{
      transform: translateY(-12px) translateZ(18px) rotateY(-14deg) rotateZ(-1.5deg);
      z-index: 6;
    }}
    .book-3d.is-pulled {{
      transform: translateY(-22px) translateZ(34px) rotateY(-24deg) scale(1.04);
      z-index: 8;
    }}
    .book-spine {{
      position: relative;
      width: 100%; height: 100%;
      border-radius: 5px 3px 2px 3px;
      background:
        linear-gradient(90deg, rgba(255,250,240,0.22) 0%, rgba(255,250,240,0.06) 18%, rgba(240,232,216,0.06) 46%, rgba(0,0,0,0.24) 100%),
        var(--book-c);
      filter: saturate(0.76) brightness(0.96);
      color: #fdf9f2;
      box-shadow: -3px 6px 14px rgba(40, 28, 16, 0.24), inset 0 1px 0 rgba(255,255,255,0.25);
      display: flex; flex-direction: column; align-items: center; justify-content: space-between;
      padding: 12px 6px 10px;
      backface-visibility: hidden;
    }}
    /* Cream page thickness on right side of the book */
    .book-pages {{
      position: absolute; top: 3px; right: -12px; width: 12px; height: calc(100% - 6px);
      background: repeating-linear-gradient(90deg, #f7f1e6 0px, #f7f1e6 2px, #dfd4c2 2px, #dfd4c2 3px);
      transform: rotateY(88deg);
      transform-origin: left center;
      border-radius: 0 2px 2px 0;
      box-shadow: inset 1px 0 3px rgba(0,0,0,0.18);
    }}
    /* Decorative gold-foil lines on book spine */
    .book-spine::before, .book-spine::after {{
      content: ""; width: 72%; height: 1.5px; background: rgba(247, 229, 188, 0.55); border-radius: 2px; flex-shrink: 0;
    }}
    .book-spine-code {{
      font-family: var(--font-mono); font-size: 9.5px; font-weight: 800; letter-spacing: 0.6px;
      color: rgba(255, 248, 232, 0.85); margin-top: 2px;
    }}
    .book-spine-title {{
      writing-mode: vertical-rl;
      text-orientation: mixed;
      font-family: var(--font-serif);
      font-size: 14.5px;
      font-weight: 700;
      letter-spacing: 2.2px;
      color: #fffaf0;
      text-shadow: 0 1px 2px rgba(0,0,0,0.28);
      max-height: 118px;
      overflow: hidden;
      flex: 1;
      display: flex; align-items: center; justify-content: center;
    }}
    .book-pin-dot {{
      position: absolute; top: 6px; right: 6px; font-size: 10px; line-height: 1;
      filter: drop-shadow(0 1px 1px rgba(0,0,0,0.35));
    }}
    .book-prog-strip {{
      width: 72%; height: 4px; border-radius: 999px;
      background: rgba(255,255,255,0.24); overflow: hidden; margin-bottom: 2px; flex-shrink: 0;
    }}
    .book-prog-strip i {{
      display: block; height: 100%; border-radius: 999px;
      background: #f6e2b3; transition: width 0.4s ease;
    }}
    .book-caption {{
      position: absolute; left: 50%; top: -30px; transform: translateX(-50%);
      white-space: nowrap; font-size: 11px; font-weight: 800;
      padding: 2px 8px; border-radius: 999px;
      background: var(--ink); color: var(--paper);
      opacity: 0; pointer-events: none; transition: opacity 0.16s, transform 0.16s;
      box-shadow: var(--shadow-sm);
    }}
    .book-3d:hover .book-caption {{ opacity: 1; transform: translateX(-50%) translateY(-2px); }}

    /* Subtle Decorative Leaning Notebooks (adds cozy Scheme 1 shelf richness) */
    .deco-book {{
      flex: 0 0 28px; height: 158px; border-radius: 4px 3px 3px 4px;
      box-shadow: -2px 5px 10px rgba(45, 32, 18, 0.2);
      position: relative; pointer-events: none; opacity: 0.9;
    }}
    .deco-book.d1 {{ background: linear-gradient(90deg, rgba(255,255,255,0.16), transparent 55%, rgba(0,0,0,0.18)), #8d9f87; height: 164px; }}
    .deco-book.d2 {{ background: linear-gradient(90deg, rgba(255,255,255,0.16), transparent 55%, rgba(0,0,0,0.18)), #c8a6a6; height: 146px; transform: rotate(9deg) translateX(8px); transform-origin: bottom left; }}
    .deco-book.d3 {{ background: linear-gradient(90deg, rgba(255,255,255,0.16), transparent 55%, rgba(0,0,0,0.18)), #c2ab82; height: 158px; }}
    .deco-book.d4 {{ background: linear-gradient(90deg, rgba(255,255,255,0.16), transparent 55%, rgba(0,0,0,0.18)), #8e9ba6; height: 142px; transform: rotate(8deg) translateX(7px); transform-origin: bottom left; }}

    /* + Add New Notebook Slot on Shelf */
    .add-book-slot {{
      flex: 0 0 116px; height: 162px; margin-left: auto;
      border: 1.8px dashed var(--border-strong); border-radius: 10px 10px 3px 3px;
      background: color-mix(in srgb, var(--paper) 64%, transparent);
      color: var(--ink-3); font-family: inherit; font-size: 12.2px; font-weight: 700;
      display: flex; flex-direction: column; align-items: center; justify-content: center; gap: 6px;
      cursor: pointer; transition: all 0.16s;
    }}
    .add-book-slot:hover {{
      border-color: var(--accent-warm); color: var(--accent-warm);
      background: var(--paper); transform: translateY(-4px);
    }}
    .shelf-hint {{
      margin-top: 4px; font-size: 12px; color: var(--ink-3); text-align: center;
    }}

    /* Optional Compact List View (for 20+ items) */
    .course-list {{ display: flex; flex-direction: column; gap: 10px; }}
    .list-row {{
      background: var(--paper); border: 1px solid var(--border);
      border-left: 5px solid var(--row-c, var(--accent));
      border-radius: 13px; padding: 13px 16px; box-shadow: var(--shadow-sm);
      display: flex; align-items: center; justify-content: space-between; gap: 14px; flex-wrap: wrap;
    }}
    .list-main {{ flex: 1 1 260px; min-width: 0; }}
    .list-title {{ font-family: var(--font-serif); font-size: 16.5px; font-weight: 800; color: var(--ink); margin: 0 0 3px; }}
    .list-meta {{ font-size: 12px; color: var(--ink-3); display: flex; gap: 8px; flex-wrap: wrap; }}
    .list-prog {{ flex: 0 0 150px; }}
    .lp-track {{ height: 6px; background: var(--paper-edge); border-radius: 999px; overflow: hidden; margin-top: 4px; }}
    .lp-fill {{ height: 100%; background: var(--row-c, var(--accent)); border-radius: 999px; }}
    .list-actions {{ display: inline-flex; gap: 7px; flex-wrap: wrap; }}

    /* ===== Scheme 5 Bi-Fold Minimalist Open Book Spread Modal ===== */
    .modal-backdrop {{
      display: none; position: fixed; inset: 0; z-index: 100;
      background: rgba(38, 30, 22, 0.42); backdrop-filter: blur(5px);
      align-items: center; justify-content: center; padding: 20px 14px;
    }}
    .modal-backdrop.open {{ display: flex; }}
    .modal-backdrop.align-top {{ align-items: flex-start; padding-top: 10vh; }}

    .folio-book {{
      position: relative;
      width: min(820px, 96vw);
      max-height: 86vh;
      display: grid;
      grid-template-columns: 1fr 1fr;
      background: var(--paper);
      border: 1px solid var(--border-strong);
      border-radius: 14px;
      box-shadow: 0 30px 70px rgba(32, 22, 14, 0.28), 0 0 0 1px rgba(255,255,255,0.4) inset;
      overflow: hidden;
      animation: folioOpen 0.34s cubic-bezier(0.2, 0.92, 0.28, 1);
      transform-origin: center bottom;
    }}
    @keyframes folioOpen {{
      from {{ opacity: 0; transform: perspective(1000px) translateY(20px) scale(0.92) rotateX(8deg); }}
      to {{ opacity: 1; transform: perspective(1000px) translateY(0) scale(1) rotateX(0deg); }}
    }}
    /* Subtle center spine fold shadow */
    .folio-book::before {{
      content: ""; position: absolute; top: 0; bottom: 0; left: 50%; width: 32px;
      transform: translateX(-50%); pointer-events: none; z-index: 2;
      background: linear-gradient(90deg, transparent, rgba(50, 36, 22, 0.08) 46%, rgba(50, 36, 22, 0.14) 50%, rgba(50, 36, 22, 0.06) 56%, transparent);
    }}
    /* Pastel Washi Tape Corner Accent (Scheme 5 signature touch!) */
    .washi-tape {{
      position: absolute; top: 10px; right: -22px; width: 96px; height: 22px; z-index: 4;
      background: var(--washi); transform: rotate(34deg); pointer-events: none;
      box-shadow: 0 1px 3px rgba(0,0,0,0.08);
      border-left: 1px dashed rgba(255,255,255,0.5); border-right: 1px dashed rgba(255,255,255,0.5);
    }}
    .folio-page {{
      padding: 28px 30px; overflow-y: auto; max-height: 86vh;
      display: flex; flex-direction: column; gap: 14px;
    }}
    .folio-left {{ background: var(--paper); }}
    .folio-right {{ background: linear-gradient(135deg, var(--paper) 0%, var(--paper-2) 100%); }}
    .folio-kicker-row {{
      display: flex; align-items: center; justify-content: space-between; gap: 8px;
      font-family: var(--font-mono); font-size: 11px; font-weight: 700; color: var(--ink-3);
      letter-spacing: 0.4px;
    }}
    .folio-title {{
      margin: 0; font-family: var(--font-serif); font-size: 23px; font-weight: 800;
      line-height: 1.3; color: var(--ink);
    }}
    .folio-chapters {{
      display: flex; flex-direction: column; gap: 5px;
      margin: 2px 0 4px;
    }}
    .folio-ch-link {{
      display: flex; align-items: center; gap: 8px; padding: 6px 8px;
      border-radius: 7px; border-bottom: 1px solid var(--border);
      text-decoration: none; color: var(--ink-2); font-size: 12.8px; font-weight: 600;
      transition: background 0.14s, color 0.14s, padding-left 0.14s;
    }}
    .folio-ch-link:hover {{ background: var(--paper-2); color: var(--ink); padding-left: 12px; }}
    .folio-ch-idx {{ font-family: var(--font-mono); font-size: 11px; font-weight: 800; color: var(--book-accent, var(--accent)); flex-shrink: 0; }}
    .folio-ring-row {{
      display: flex; align-items: center; gap: 12px; margin-top: auto; padding-top: 8px;
    }}
    .folio-ring-wrap {{ position: relative; width: 64px; height: 64px; flex-shrink: 0; display: grid; place-items: center; }}
    .folio-ring-svg {{ width: 64px; height: 64px; transform: rotate(-90deg); }}
    .f-ring-bg {{ fill: none; stroke: var(--paper-edge); stroke-width: 6; }}
    .f-ring-fg {{ fill: none; stroke: var(--book-accent, var(--ok)); stroke-width: 6; stroke-linecap: round; }}
    .folio-ring-pct {{ position: absolute; font-size: 13px; font-weight: 800; color: var(--ink); }}

    .folio-section-label {{
      font-size: 11.5px; font-weight: 800; letter-spacing: 0.8px; color: var(--ink-3);
      text-transform: uppercase;
    }}
    .folio-topics {{ display: flex; flex-wrap: wrap; gap: 6px; }}
    .topic-chip {{
      border: 1px solid var(--border-strong); background: var(--paper); color: var(--ink-2);
      font-family: inherit; font-size: 12px; font-weight: 600; padding: 4px 10px;
      border-radius: 999px; cursor: pointer; transition: all 0.14s;
    }}
    .topic-chip:hover {{ border-color: var(--book-accent, var(--accent)); color: var(--book-accent, var(--accent)); }}
    .folio-desc {{ margin: 0; font-size: 13px; color: var(--ink-2); line-height: 1.6; }}
    .folio-meta {{
      font-size: 12px; color: var(--ink-3); padding: 8px 11px; border-radius: 9px;
      background: var(--paper); border: 1px solid var(--border);
    }}
    .folio-actions {{ display: flex; flex-direction: column; gap: 9px; margin-top: auto; padding-top: 6px; }}
    .folio-actions .btn {{ width: 100%; height: 40px; font-size: 13.5px; }}
    .folio-branch-link {{
      text-align: center; font-size: 12px; color: var(--ink-3); text-decoration: underline;
      text-underline-offset: 2px; margin-top: 2px;
    }}

    /* Standard Modals (Search, Backup, Exam, Add Guide) */
    .modal-box {{
      width: min(600px, 100%); max-height: 82vh; overflow-y: auto;
      background: var(--paper); border: 1px solid var(--border-strong);
      border-radius: 16px; box-shadow: var(--shadow-lg); padding: 20px 22px;
    }}
    .cmd-box {{ padding: 0; overflow: hidden; display: flex; flex-direction: column; }}
    .cmd-input-row {{
      display: flex; align-items: center; gap: 10px; padding: 13px 16px; border-bottom: 1px solid var(--border);
    }}
    .cmd-input {{
      flex: 1; border: none; background: transparent; color: var(--ink); outline: none;
      font-family: inherit; font-size: 15px; font-weight: 600;
    }}
    .cmd-results {{ overflow-y: auto; max-height: 55vh; padding: 8px; }}
    .cmd-item {{
      display: flex; align-items: center; justify-content: space-between; gap: 10px;
      padding: 9px 11px; border-radius: 10px; text-decoration: none; color: var(--ink);
      cursor: pointer; border: 1px solid transparent;
    }}
    .cmd-item:hover, .cmd-item.is-active {{ background: var(--accent-soft); border-color: var(--accent); }}
    .cmd-item-left {{ min-width: 0; flex: 1; }}
    .cmd-item-title {{ font-size: 13.5px; font-weight: 700; white-space: nowrap; overflow: hidden; text-overflow: ellipsis; }}
    .cmd-item-meta {{ font-size: 11.5px; color: var(--ink-3); }}
    .cmd-course-pill {{
      font-size: 11px; font-weight: 800; padding: 2px 8px; border-radius: 999px;
      background: color-mix(in srgb, var(--pill-c, var(--accent)) 16%, transparent);
      color: var(--pill-c, var(--accent)); flex-shrink: 0;
    }}
    mark.p-hl {{ background: #fef08a; color: #422006; border-radius: 3px; padding: 0 2px; font-weight: 800; }}
    [data-mode="dark"] mark.p-hl {{ background: rgba(250, 204, 21, 0.28); color: #fef08a; }}
    .cmd-foot {{
      padding: 8px 14px; border-top: 1px solid var(--border); font-size: 11.5px; color: var(--ink-3);
      display: flex; justify-content: space-between; gap: 8px; flex-wrap: wrap;
    }}
    .modal-head {{ display: flex; align-items: center; justify-content: space-between; margin-bottom: 12px; }}
    .modal-head h3 {{ margin: 0; font-family: var(--font-serif); font-size: 17px; font-weight: 800; }}
    .backup-row {{
      display: flex; align-items: center; justify-content: space-between; gap: 10px;
      padding: 10px 12px; border-radius: 10px; background: var(--paper-2); border: 1px solid var(--border);
      font-size: 13px; margin-bottom: 8px;
    }}
    .exam-form {{ display: grid; grid-template-columns: 1.2fr 1fr 1fr auto; gap: 7px; margin-bottom: 12px; }}
    .form-input {{
      border: 1px solid var(--border-strong); background: var(--wall-bg); color: var(--ink);
      font-family: inherit; font-size: 12.8px; padding: 7px 10px; border-radius: 8px; width: 100%;
    }}
    .guide-pre {{
      background: var(--paper-2); border: 1px solid var(--border); border-radius: 10px;
      padding: 12px; font-family: var(--font-mono); font-size: 12px; overflow-x: auto; color: var(--ink);
    }}

    footer {{
      margin-top: 34px; border-top: 1px solid var(--border); padding-top: 16px;
      color: var(--ink-3); font-size: 12.2px; display: flex; justify-content: space-between; flex-wrap: wrap; gap: 8px;
    }}
    footer a {{ color: var(--ink-2); text-decoration: underline; text-underline-offset: 2px; }}

    .toast {{
      position: fixed; left: 50%; bottom: 26px; transform: translateX(-50%) translateY(16px);
      z-index: 160; background: var(--ink); color: var(--paper);
      padding: 9px 18px; border-radius: 999px; font-size: 13px; font-weight: 700;
      opacity: 0; pointer-events: none; transition: opacity 0.2s, transform 0.2s;
      box-shadow: var(--shadow-lg);
    }}
    .toast.show {{ opacity: 1; transform: translateX(-50%) translateY(0); }}

    .preview-banner {{
      display: none; align-items: center; justify-content: space-between; gap: 10px; flex-wrap: wrap;
      padding: 10px 16px; margin-bottom: 18px; border-radius: 13px;
      background: #fef6e4; border: 1.5px dashed #b45309; color: var(--ink);
      font-size: 13px; font-weight: 700;
    }}
    [data-mode="dark"] .preview-banner {{ background: rgba(224, 175, 104, 0.14); border-color: #e0af68; }}
    .preview-banner.open {{ display: flex; }}
    .book-3d.is-preview .book-spine {{ outline: 1.5px dashed #f6e2b3; outline-offset: -4px; }}
    .book-preview-tag {{
      position: absolute; bottom: 18px; font-size: 9px; font-weight: 800;
      padding: 1px 4px; border-radius: 4px; background: rgba(246, 226, 179, 0.92); color: #5c3a00;
      letter-spacing: 0.2px;
    }}
    .list-row.is-preview {{ border-style: dashed; border-color: #b45309; border-left-style: solid; }}
    .c-preview-badge {{
      font-size: 11px; font-weight: 800; padding: 1px 7px; border-radius: 999px;
      background: #fef6e4; color: #b45309; border: 1px dashed #b45309;
    }}
    [data-mode="dark"] .c-preview-badge {{ background: rgba(224, 175, 104, 0.16); color: #f6d594; border-color: #e0af68; }}
    .admin-mode-grid {{ display: grid; grid-template-columns: repeat(2, minmax(0, 1fr)); gap: 10px; margin-top: 10px; }}
    .admin-mode-card {{
      border: 1.5px solid var(--border-strong); background: var(--paper-2); border-radius: 12px;
      padding: 12px; cursor: pointer; text-align: left; font-family: inherit; color: var(--ink);
    }}
    .admin-mode-card.active {{ border-color: var(--accent); background: var(--accent-soft); }}
    .admin-mode-card strong {{ display: block; font-size: 14px; margin-bottom: 4px; }}
    .admin-mode-card span {{ font-size: 12px; color: var(--ink-2); line-height: 1.45; }}

    @media (max-width: 900px) {{
      .desk-layout {{ grid-template-columns: 1fr; gap: 22px; }}
      .desk-aside {{
        display: grid; grid-template-columns: repeat(auto-fit, minmax(220px, 1fr)); gap: 14px;
      }}
      .topbar-inner {{ grid-template-columns: auto auto; row-gap: 8px; padding: 10px 14px; }}
      .cmd-trigger {{ grid-column: 1 / -1; max-width: none; order: 3; }}
      .hide-xs {{ display: none; }}
    }}
    @media (max-width: 680px) {{
      .folio-book {{ grid-template-columns: 1fr; max-height: 90vh; }}
      .folio-book::before {{ display: none; }}
      .folio-page {{ padding: 20px; max-height: none; }}
      .folio-left {{ border-bottom: 1px dashed var(--border-strong); }}
      .exam-form {{ grid-template-columns: 1fr; }}
    }}
  </style>
</head>
<body>
  <div class="sunlit-backdrop" aria-hidden="true"><div class="window-shadow"></div></div>

  <header class="topbar">
    <div class="topbar-inner">
      <a class="brand" href="./">
        <span class="brand-icon" aria-hidden="true">
          <svg width="22" height="22" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round">
            <path d="M2 5.5A2.5 2.5 0 0 1 4.5 3H12v17H4.5A2.5 2.5 0 0 0 2 22z"/>
            <path d="M22 5.5A2.5 2.5 0 0 0 19.5 3H12v17h7.5A2.5 2.5 0 0 1 22 22z"/>
          </svg>
        </span>
        <span class="brand-text">
          <span class="brand-title">天工自控 · 考前书房</span>
          <span class="brand-sub">TGU Automation Study Atelier</span>
        </span>
      </a>

      <button type="button" class="cmd-trigger" id="openCmdBtn" aria-label="搜索全站知识点">
        <span class="cmd-trigger-left">🔍 <span id="cmdPlaceholder">搜索书架或全站知识点...</span></span>
        <span class="kbd">Ctrl K</span>
      </button>

      <div class="top-actions">
        <button type="button" class="btn" id="openBackupBtn" title="一键导出或恢复全站本地笔记">📦 <span class="hide-xs">全站备份</span></button>
        <button type="button" class="btn btn-icon" id="dayNightBtn" title="切换日间暖光 / 夜间胡桃木模式">🌙</button>
        <a class="btn btn-ghost hide-xs" href="{REPO_URL}" target="_blank" rel="noopener">GitHub ↗</a>
      </div>
    </div>
  </header>

  <main class="desk-wrap">
    <!-- Admin Testing Preview Mode Banner -->
    <div class="preview-banner" id="previewBanner">
      <span>🧪 当前为管理员测试预览模式（包含尚未公开的测试课程，普通访客仅可见已公开课程）</span>
      <div style="display:inline-flex;gap:8px;flex-wrap:wrap;">
        <button type="button" class="btn btn-sm" id="copyPreviewUrlBtn">🔗 复制测试链接</button>
        <button type="button" class="btn btn-sm" id="exitPreviewBtn">🌐 退出预览</button>
      </div>
    </div>

    <div class="desk-layout">
      <!-- Scheme 3 Left Desk Column: Flip Calendar + Wooden Coaster + Stats -->
      <aside class="desk-aside" aria-label="书桌概览">
        <div class="flip-cal" id="flipCalendar" role="button" tabindex="0" title="点击管理考试倒计时日程">
          <div class="cal-rings" aria-hidden="true"><span class="cal-ring"></span><span class="cal-ring"></span></div>
          <div class="cal-kicker" id="calKicker">考前冲刺</div>
          <div class="cal-tiles" id="calTiles"></div>
          <div class="cal-sub" id="calSub">点击添加考试日程 ✎</div>
        </div>

        <div class="coaster-card">
          <div class="wood-coaster">
            <div class="coaster-inner">
              <svg class="coaster-ring-svg" viewBox="0 0 120 120" aria-hidden="true">
                <circle class="c-ring-bg" cx="60" cy="60" r="52"></circle>
                <circle class="c-ring-fg" id="totalRingFg" cx="60" cy="60" r="52" stroke-dasharray="326.7" stroke-dashoffset="326.7"></circle>
              </svg>
              <div class="coaster-center">
                <div class="coaster-lbl">总进度</div>
                <div class="coaster-pct" id="totalRingPct">0%</div>
              </div>
            </div>
          </div>
          <div class="coaster-meta" id="totalMasteredText">已掌握 0 / 0 张考点</div>
          <div class="coaster-pills">
            <span class="coaster-pill" id="totalWrongPill">📕 错题 0</span>
            <span class="coaster-pill" id="totalStarPill">⭐ 收藏 0</span>
          </div>
          <a class="btn btn-espresso" id="continueBtn" href="./" style="width:100%;">▶ 继续上次复习</a>
        </div>

        <div class="desk-note">
          <div style="font-weight:800;color:var(--ink);display:flex;justify-content:space-between;align-items:center;">
            <span>书房藏书概览</span>
            <a href="{SKILL_URL}" target="_blank" rel="noopener" style="font-size:11px;color:var(--accent);text-decoration:none;">Skill 规范 ↗</a>
          </div>
          <div class="desk-note-grid">
            <div class="dn-item"><div class="dn-num" id="kpiCourses">0</div><div class="dn-lbl">科目 / 专题</div></div>
            <div class="dn-item"><div class="dn-num" id="kpiCards">0</div><div class="dn-lbl">考点卡片</div></div>
            <div class="dn-item"><div class="dn-num" id="kpiQuizzes">0</div><div class="dn-lbl">题库题目</div></div>
            <div class="dn-item"><div class="dn-num" id="kpiFlash">0</div><div class="dn-lbl">3D 闪卡</div></div>
          </div>
        </div>
      </aside>

      <!-- Scheme 1 Multi-Tier Floating 3D Oak Bookshelves -->
      <section class="shelf-stage" aria-label="课程立体书架">
        <div class="shelf-toolbar">
          <div class="cat-pills" id="catPills"></div>
          <div class="shelf-tb-right">
            <input type="search" class="filter-input" id="courseFilterInput" placeholder="筛书名 / 关键词..." />
            <div class="view-switch" role="group" aria-label="陈列方式">
              <button type="button" data-view="shelf" class="active">📚 书架</button>
              <button type="button" data-view="list">☰ 清单</button>
            </div>
          </div>
        </div>

        <div id="bookshelfMount"></div>
        <div class="shelf-hint" id="shelfHint">点击书架上任意一本笔记，取出摊开查看章节目录与掌握进度，再决定是否进入复习</div>
      </section>
    </div>

    <footer>
      <div style="display:flex;align-items:center;gap:10px;flex-wrap:wrap;">
        <span>📦 <a href="{REPO_URL}" target="_blank" rel="noopener">Luminescence114/TGU_AUTOMATION_Speedrun</a> · 免登录公开访问 · 单文件离线可用</span>
        <button type="button" class="btn btn-sm btn-ghost" id="openAdminModalBtn" title="切换公开视角 / 管理员测试预览（Ctrl+Shift+D）">🔒 管理员预览</button>
      </div>
      <div>💡 微信 / QQ 内打开时建议「在浏览器中打开」，以免内置 WebView 清理缓存丢失本地进度</div>
    </footer>
  </main>

  <!-- Scheme 5 Bi-Fold Minimalist Open Book Spread Modal -->
  <div class="modal-backdrop" id="bookModal" role="dialog" aria-modal="true" aria-label="课程笔记预览折页">
    <div class="folio-book" id="folioBook">
      <div class="washi-tape" aria-hidden="true"></div>
      <div class="folio-page folio-left" id="folioLeft"></div>
      <div class="folio-page folio-right" id="folioRight"></div>
    </div>
  </div>

  <!-- Ctrl+K Cross-Course Search Modal -->
  <div class="modal-backdrop align-top" id="cmdModal" role="dialog" aria-modal="true" aria-label="跨课知识点搜索">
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
  <div class="modal-backdrop align-top" id="backupModal" role="dialog" aria-modal="true" aria-label="全站学习数据备份">
    <div class="modal-box">
      <div class="modal-head">
        <h3>📦 全站笔记与进度打包备份</h3>
        <button type="button" class="btn btn-sm" id="closeBackupBtn">✕</button>
      </div>
      <p style="margin:0 0 12px;font-size:13px;color:var(--ink-2);">同域名下每本笔记的进度、高亮、批注、错题本与考试日程可一键合并导出为单个 <code>.json</code>，换设备随时还原。</p>
      <div id="backupSummary"></div>
      <div style="display:flex;flex-wrap:wrap;gap:8px;margin-top:14px;">
        <button type="button" class="btn btn-espresso" id="exportAllBtn">💾 一键导出全站备份 (.json)</button>
        <input type="file" id="importAllInput" accept=".json" style="display:none;" />
        <button type="button" class="btn" id="importAllBtn">📥 导入并恢复备份</button>
      </div>
    </div>
  </div>

  <!-- Exam Countdown Manager Modal -->
  <div class="modal-backdrop align-top" id="examModal" role="dialog" aria-modal="true" aria-label="管理考试日程">
    <div class="modal-box">
      <div class="modal-head">
        <h3>⏳ 管理期末考试倒计时</h3>
        <button type="button" class="btn btn-sm" id="closeExamBtn">✕</button>
      </div>
      <form class="exam-form" id="examForm">
        <input type="text" class="form-input" id="examNameInput" placeholder="科目（如 工业控制网络）" required />
        <input type="date" class="form-input" id="examDateInput" required />
        <input type="text" class="form-input" id="examNoteInput" placeholder="考场/备注（选填）" />
        <button type="submit" class="btn btn-espresso">添加</button>
      </form>
      <div id="examManageList"></div>
    </div>
  </div>

  <!-- Add New Note Guide Modal -->
  <div class="modal-backdrop align-top" id="addGuideModal" role="dialog" aria-modal="true" aria-label="放入新笔记指南">
    <div class="modal-box">
      <div class="modal-head">
        <h3>＋ 在书架上放入一本新笔记</h3>
        <button type="button" class="btn btn-sm" id="closeAddGuideBtn">✕</button>
      </div>
      <p style="margin:0 0 10px;font-size:13.2px;color:var(--ink-2);">只需在仓库 <code>main</code> 分支的 <code>courses.json</code> 追加一条配置并推送，GitHub Actions 就会自动把新书立到书架上，并纳入全站跨课搜索：</p>
      <pre class="guide-pre">{{
  "slug": "auto-control",
  "branch": "auto-control",
  "title": "自动控制原理",
  "subtitle": "经典控制理论 · 时域/频域/根轨迹/校正速查",
  "version": "v1.0.0",
  "category": "专业课",
  "accent": "#5f7a61",
  "keywords": ["传递函数", "劳斯判据", "伯德图", "PID"]
}}</pre>
      <p style="margin:10px 0 0;font-size:12.2px;color:var(--ink-3);">提示：单页外链笔记可省略 <code>branch</code> 字段并改填 <code>url</code>，书架同样会自动兼容陈列。</p>
    </div>
  </div>

  <!-- Admin Public / Preview Mode Modal -->
  <div class="modal-backdrop align-top" id="adminModal" role="dialog" aria-modal="true" aria-label="站点显示模式">
    <div class="modal-box">
      <div class="modal-head">
        <h3>🔒 站点显示模式（公开 / 测试预览）</h3>
        <button type="button" class="btn btn-sm" id="closeAdminModalBtn">✕</button>
      </div>
      <p style="margin:0 0 8px;font-size:12.8px;color:var(--ink-2);line-height:1.55;">
        GitHub Pages 为纯静态托管：标记为 <code>preview</code> 的课程默认对普通访客<strong>隐藏</strong>（书架、统计、搜索与备份均不显示）；切换至「测试预览」或使用 <code>?preview=1</code> 链接即可进入调试。
      </p>
      <div class="admin-mode-grid">
        <button type="button" class="admin-mode-card" id="modePublicBtn">
          <strong>🌐 公开模式（默认）</strong>
          <span>普通访客视角，仅展示已完成验收的公开课程。</span>
        </button>
        <button type="button" class="admin-mode-card" id="modePreviewBtn">
          <strong>🧪 测试预览模式</strong>
          <span>包含所有 <code>preview</code> 阶段的新课程（书脊虚线标注测试中）。</span>
        </button>
      </div>
      <div style="margin-top:12px;font-size:11.8px;color:var(--ink-3);">提示：快捷键 <code>Ctrl+Shift+D</code> 可随时呼出此切换窗；访问 <code>?preview=1</code> 直达测试模式，<code>?preview=0</code> 退出。</div>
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
  const MORANDI_FALLBACKS = ["#3d5a80", "#9e5353", "#5f7a61", "#b08952", "#6b6e8a", "#5c7d82", "#8e6c62"];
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
    mode: "light",
    previewMode: false,
    viewMode: "shelf",
    pinned: [],
    lastVisited: null,
    exams: []
  }};

  function isPreviewMode() {{ return !!pState.previewMode; }}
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
      if (raw) {{
        const parsed = JSON.parse(raw);
        pState = Object.assign(pState, parsed);
        if (!["light", "dark"].includes(pState.mode)) pState.mode = "light";
        if (!["shelf", "list"].includes(pState.viewMode)) pState.viewMode = "shelf";
      }}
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
    if (!key) return {{ done: 0, total: totalCards, starred: 0, wrong: 0, pct: 0, bytes: 0 }};
    try {{
      const raw = localStorage.getItem(key);
      if (!raw) return {{ done: 0, total: totalCards, starred: 0, wrong: 0, pct: 0, bytes: 0 }};
      const obj = JSON.parse(raw);
      const done = countActive(obj[st.masteredField || "mastered"] ?? obj.done ?? obj.mastered);
      const starred = countActive(obj[st.starredField || "starred"] ?? obj.starred);
      const wrong = countActive(obj[st.wrongField || "wrongQuizIds"] ?? obj.wrongQs ?? obj.wrongQuizIds);
      const pct = totalCards > 0 ? Math.min(100, Math.round((done / totalCards) * 100)) : 0;
      return {{ done, total: totalCards, starred, wrong, pct, bytes: raw.length }};
    }} catch (e) {{
      return {{ done: 0, total: totalCards, starred: 0, wrong: 0, pct: 0, bytes: 0 }};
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

  function courseHref(c) {{ return c.url ? c.url : `./${{c.slug}}/`; }}
  function bookColor(c, idx) {{ return c.accent || MORANDI_FALLBACKS[idx % MORANDI_FALLBACKS.length]; }}
  function shortSpineTitle(title) {{
    const t = String(title || "").trim();
    if (t.length <= 10) return t;
    if (t.includes("习近平新时代中国特色社会主义思想")) return "习概总复习";
    return t.slice(0, 9);
  }}

  function applyMode(mode) {{
    const m = mode === "dark" ? "dark" : "light";
    pState.mode = m;
    document.documentElement.setAttribute("data-mode", m);
    const btn = $("#dayNightBtn");
    if (btn) btn.textContent = m === "dark" ? "☀️" : "🌙";
  }}

  let activeCategory = "all";
  let filterText = "";
  let pulledSlug = null;

  function renderDeskWidgets() {{
    const visibleCourses = getVisibleCourses();
    const visibleIndex = getVisibleIndex();
    const pb = $("#previewBanner");
    if (pb) pb.classList.toggle("open", isPreviewMode());
    const mbPub = $("#modePublicBtn"), mbPre = $("#modePreviewBtn");
    if (mbPub) mbPub.classList.toggle("active", !isPreviewMode());
    if (mbPre) mbPre.classList.toggle("active", isPreviewMode());

    const cp = $("#cmdPlaceholder");
    if (cp) cp.textContent = `搜索书架或全站 ${{visibleIndex.length}} 条知识点...`;

    let totalDone = 0, totalCards = 0, totalWrong = 0, totalStar = 0, totalQuizzes = 0, totalFlash = 0;
    visibleCourses.forEach(c => {{
      const p = readCourseProgress(c);
      totalDone += p.done; totalCards += p.total; totalWrong += p.wrong; totalStar += p.starred;
      totalQuizzes += (c.stats && c.stats.quizzes) || 0;
      totalFlash += (c.stats && c.stats.flashcards) || 0;
    }});
    const pct = totalCards > 0 ? Math.min(100, Math.round((totalDone / totalCards) * 100)) : 0;
    const circ = 326.7;
    $("#totalRingFg").setAttribute("stroke-dashoffset", String((circ * (1 - pct / 100)).toFixed(1)));
    $("#totalRingPct").textContent = pct + "%";
    $("#totalMasteredText").textContent = `已掌握 ${{totalDone}} / ${{totalCards}} 张考点`;
    $("#totalWrongPill").textContent = `📕 错题 ${{totalWrong}}`;
    $("#totalStarPill").textContent = `⭐ 收藏 ${{totalStar}}`;
    $("#kpiCourses").textContent = String(visibleCourses.length);
    $("#kpiCards").textContent = String(totalCards);
    $("#kpiQuizzes").textContent = String(totalQuizzes);
    $("#kpiFlash").textContent = String(totalFlash);

    const lastCourse = visibleCourses.find(c => c.slug === pState.lastVisited) || visibleCourses[0];
    const cont = $("#continueBtn");
    if (cont && lastCourse) {{
      cont.href = courseHref(lastCourse);
      cont.dataset.visitSlug = lastCourse.slug;
      const lbl = shortSpineTitle(lastCourse.title);
      cont.textContent = `▶ 继续：${{lbl}}`;
    }}

    // 3D Flip-Card Exam Countdown Calendar
    const upcoming = pState.exams
      .map(ex => Object.assign({{}}, ex, {{ d: daysUntil(ex.date) }}))
      .sort((a, b) => String(a.date).localeCompare(String(b.date)));
    const nextEx = upcoming.find(x => x.d !== null && x.d >= 0) || upcoming[0];
    const tilesEl = $("#calTiles");
    const kickerEl = $("#calKicker");
    const subEl = $("#calSub");
    if (!nextEx) {{
      kickerEl.textContent = "考试日程台历";
      tilesEl.innerHTML = `<span class="cal-label">距期末</span><span class="cal-digit">—</span><span class="cal-digit">—</span><span class="cal-label">天</span>`;
      subEl.textContent = "点击设定你的考试日期 ✎";
    }} else if (nextEx.d === 0) {{
      kickerEl.textContent = nextEx.name;
      tilesEl.innerHTML = `<span class="cal-digit is-urgent" style="width:auto;padding:0 14px;font-size:20px;">今天</span>`;
      subEl.textContent = `${{nextEx.date}}${{nextEx.note ? " · " + nextEx.note : ""}} · 稳住必过`;
    }} else if (nextEx.d > 0) {{
      const s = String(nextEx.d).padStart(2, "0");
      const urg = nextEx.d <= 7 ? "is-urgent" : "";
      kickerEl.textContent = `冲刺 · ${{nextEx.name}}`;
      tilesEl.innerHTML = `<span class="cal-label">还剩</span>` + s.split("").map(ch => `<span class="cal-digit ${{urg}}">${{ch}}</span>`).join("") + `<span class="cal-label">天</span>`;
      subEl.textContent = `${{nextEx.date}}${{nextEx.note ? " · " + nextEx.note : ""}} · 点击管理`;
    }} else {{
      kickerEl.textContent = nextEx.name;
      tilesEl.innerHTML = `<span class="cal-label">已考完</span><span class="cal-digit" style="font-size:20px;">✓</span>`;
      subEl.textContent = "点击添加下一门考试 ✎";
    }}
  }}

  function buildBookHtml(c, globalIdx) {{
    const prog = readCourseProgress(c);
    const col = bookColor(c, globalIdx);
    const isPinned = pState.pinned.includes(c.slug);
    const isPulled = pulledSlug === c.slug;
    const cardCnt = (c.stats && c.stats.cards) || 30;
    const w = Math.max(58, Math.min(74, Math.round(54 + Math.min(20, cardCnt / 7))));
    const h = 192 + (globalIdx % 3) * 8;
    const noStr = String(globalIdx + 1).padStart(2, "0");
    const spineTitle = shortSpineTitle(c.title);
    const isPrev = c.visibility === "preview";
    return `
      <button type="button" class="book-3d ${{isPulled ? "is-pulled" : ""}} ${{isPrev ? "is-preview" : ""}}" data-open-book="${{escHtml(c.slug)}}" style="--book-c:${{escHtml(col)}};--book-w:${{w}}px;--book-h:${{h}}px;" aria-label="取出《${{escHtml(c.title)}}》">
        <span class="book-caption">${{escHtml(c.title)}}${{isPrev ? "（测试中）" : ""}} · ${{prog.pct}}%</span>
        <span class="book-spine">
          ${{isPinned ? '<span class="book-pin-dot" title="已置顶">★</span>' : ""}}
          <span class="book-spine-code">${{noStr}}</span>
          <span class="book-spine-title">${{escHtml(spineTitle)}}</span>
          ${{isPrev ? '<span class="book-preview-tag">测试</span>' : ""}}
          <span class="book-prog-strip" title="掌握度 ${{prog.pct}}%"><i style="width:${{prog.pct}}%;"></i></span>
        </span>
        <span class="book-pages" aria-hidden="true"></span>
      </button>
    `;
  }}

  function renderShelf() {{
    const visibleCourses = getVisibleCourses();
    const previewCnt = visibleCourses.filter(c => c.visibility === "preview").length;
    const cats = ["all", "__pinned__"].concat(Array.from(new Set(visibleCourses.map(c => c.category || c.tag || "课程"))));
    if (isPreviewMode() && previewCnt > 0) cats.push("__preview__");
    $("#catPills").innerHTML = cats.map(cat => {{
      const lbl = cat === "all" ? `全部 (${{visibleCourses.length}})` : (cat === "__pinned__" ? `📌 置顶 (${{pState.pinned.length}})` : (cat === "__preview__" ? `🧪 测试预览 (${{previewCnt}})` : cat));
      return `<button type="button" class="chip ${{activeCategory === cat ? "active" : ""}}" data-cat="${{escHtml(cat)}}">${{escHtml(lbl)}}</button>`;
    }}).join("");

    $$(".view-switch button").forEach(b => b.classList.toggle("active", b.dataset.view === pState.viewMode));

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
    }}).sort((a, b) => Number(pState.pinned.includes(b.slug)) - Number(pState.pinned.includes(a.slug)));

    const mount = $("#bookshelfMount");
    const hint = $("#shelfHint");

    if (pState.viewMode === "list") {{
      hint.style.display = "none";
      if (!filtered.length) {{
        mount.innerHTML = `<div class="desk-note" style="text-align:center;padding:28px;color:var(--ink-3);">书架上暂未找到匹配的笔记，试试 Ctrl+K 全站检索。</div>`;
        return;
      }}
      mount.innerHTML = `<div class="course-list">` + filtered.map((c, idx) => {{
        const p = readCourseProgress(c);
        const col = bookColor(c, idx);
        const dlBtn = !c.url ? `<a class="btn btn-sm" href="./${{escHtml(c.slug)}}/index.html" download="${{escHtml(c.downloadName || (c.slug + ".html"))}}">⬇️ 离线版</a>` : "";
        return `<div class="list-row ${{c.visibility === "preview" ? "is-preview" : ""}}" style="--row-c:${{escHtml(col)}};">
          <div class="list-main">
            <h3 class="list-title">${{pState.pinned.includes(c.slug) ? "📌 " : ""}}${{escHtml(c.title)}} ${{c.visibility === "preview" ? '<span class="c-preview-badge">🧪 测试中</span>' : ""}}</h3>
            <div class="list-meta"><span>${{escHtml(c.category || c.tag || "课程")}}</span>${{c.version ? `<span>${{escHtml(c.version)}}</span>` : ""}}${{c._size ? `<span>${{escHtml(c._size)}}</span>` : ""}}<span>错题 ${{p.wrong}}</span></div>
          </div>
          <div class="list-prog">
            <div style="display:flex;justify-content:space-between;font-size:11.5px;font-weight:700;color:var(--ink-2);"><span>进度</span><span>${{p.done}}/${{p.total || "—"}} (${{p.pct}}%)</span></div>
            <div class="lp-track"><div class="lp-fill" style="width:${{p.pct}}%;"></div></div>
          </div>
          <div class="list-actions">
            <button type="button" class="btn btn-sm" data-open-book="${{escHtml(c.slug)}}">翻开摘要</button>
            <a class="btn btn-sm btn-espresso" href="${{escHtml(courseHref(c))}}" data-visit-slug="${{escHtml(c.slug)}}">进入复习 →</a>
            ${{dlBtn}}
          </div>
        </div>`;
      }}).join("") + `</div>`;
      return;
    }}

    hint.style.display = "block";
    // Multi-tier 3D Oak Bookshelves (8 books per plank, always at least 2 airy planks)
    const perRow = 8;
    const rows = [];
    for (let i = 0; i < filtered.length; i += perRow) rows.push(filtered.slice(i, i + perRow));
    if (rows.length === 0) rows.push([]);
    if (rows.length < 2) rows.push([]);

    mount.innerHTML = `<div class="bookshelf-stack">` + rows.map((rowCourses, ri) => {{
      const isLast = ri === rows.length - 1;
      const booksHtml = rowCourses.map(c => buildBookHtml(c, COURSES.indexOf(c))).join("");
      const decoHtml = (ri === 0 && rowCourses.length <= 5) ? `<div class="deco-book d1" aria-hidden="true"></div><div class="deco-book d2" aria-hidden="true"></div>` : (isLast ? `<div class="deco-book d3" aria-hidden="true"></div><div class="deco-book d4" aria-hidden="true"></div>` : "");
      const emptyMsg = (ri === 0 && !filtered.length) ? `<div style="padding:36px 12px;color:var(--ink-3);font-size:13px;">没有匹配的笔记</div>` : "";
      const addSlot = isLast ? `<button type="button" class="add-book-slot" id="addBookSlotBtn"><span style="font-size:20px;">＋</span><span>放入新笔记</span></button>` : "";
      return `
        <div class="shelf-unit">
          <div class="shelf-books-row">${{booksHtml}}${{emptyMsg}}${{decoHtml}}${{addSlot}}</div>
          <div class="shelf-plank" aria-hidden="true"></div>
        </div>
      `;
    }}).join("") + `</div>`;
  }}

  // ===== Scheme 5 Bi-Fold Open Book Spread =====
  function openBookSpread(slug) {{
    const idx = COURSES.findIndex(c => c.slug === slug);
    if (idx < 0) return;
    const c = COURSES[idx];
    pulledSlug = slug;
    $$(".book-3d").forEach(el => el.classList.toggle("is-pulled", el.dataset.openBook === slug));

    const p = readCourseProgress(c);
    const col = bookColor(c, idx);
    const isPinned = pState.pinned.includes(c.slug);
    const noStr = String(idx + 1).padStart(2, "0");
    const href = courseHref(c);
    const chItems = SEARCH_INDEX.filter(it => it.slug === c.slug && it.kind === "chapter");
    const shownChs = chItems.slice(0, 6);
    const chHtml = shownChs.length
      ? shownChs.map(ch => `<a class="folio-ch-link" href="${{escHtml(href)}}#${{encodeURIComponent(ch.anchor)}}" data-visit-slug="${{escHtml(c.slug)}}"><span class="folio-ch-idx">▸</span><span style="overflow:hidden;text-overflow:ellipsis;white-space:nowrap;">${{escHtml(ch.title)}}</span></a>`).join("") +
        (chItems.length > 6 ? `<div style="font-size:11.5px;color:var(--ink-3);padding:3px 8px;">… 共 ${{chItems.length}} 章，进入后可完整浏览</div>` : "")
      : `<div style="font-size:12.8px;color:var(--ink-3);padding:8px 0;">点击右侧「进入学科复习」开始阅读</div>`;

    const circ = 163.4;
    const dashOff = (circ * (1 - p.pct / 100)).toFixed(1);

    $("#folioBook").style.setProperty("--book-accent", col);
    $("#folioLeft").innerHTML = `
      <div class="folio-kicker-row">
        <span>No. ${{noStr}} · ${{escHtml(c.category || c.tag || "课程")}} · ${{escHtml(c.version || "v1.0")}}</span>
        <button type="button" class="btn btn-sm" id="folioPinBtn" data-pin="${{escHtml(c.slug)}}">${{isPinned ? "📌 已置顶" : "☆ 置顶"}}</button>
      </div>
      <h2 class="folio-title">${{escHtml(c.title)}}</h2>
      <div class="folio-chapters">${{chHtml}}</div>
      <div class="folio-ring-row">
        <div class="folio-ring-wrap">
          <svg class="folio-ring-svg" viewBox="0 0 64 64" aria-hidden="true">
            <circle class="f-ring-bg" cx="32" cy="32" r="26"></circle>
            <circle class="f-ring-fg" cx="32" cy="32" r="26" stroke-dasharray="${{circ}}" stroke-dashoffset="${{dashOff}}"></circle>
          </svg>
          <span class="folio-ring-pct">${{p.pct}}%</span>
        </div>
        <div style="font-size:12.4px;color:var(--ink-2);line-height:1.5;">
          <div style="font-weight:800;color:var(--ink);">掌握进度</div>
          <div>已掌握 ${{p.done}} / ${{p.total || "—"}} · 错题 ${{p.wrong}} · 收藏 ${{p.starred}}</div>
        </div>
      </div>
    `;

    const kwHtml = (c.keywords || []).map(k => `<button type="button" class="topic-chip" data-open-kw="${{escHtml(k)}}">${{escHtml(k)}}</button>`).join("");
    const metaParts = [];
    if (c.stats && c.stats.cards) metaParts.push(`${{c.stats.cards}} 张考点`);
    if (c.stats && c.stats.quizzes) metaParts.push(`${{c.stats.quizzes}} 道题`);
    if (c.stats && c.stats.flashcards) metaParts.push(`${{c.stats.flashcards}} 张闪卡`);
    if (c._date) metaParts.push(`更新 ${{c._date}}`);
    if (c._size) metaParts.push(c._size);

    const dlBtn = !c.url ? `<a class="btn" href="./${{escHtml(c.slug)}}/index.html" download="${{escHtml(c.downloadName || (c.slug + ".html"))}}">⬇️ 下载离线单文件版</a>` : "";
    const brLink = c.branch ? `<a class="folio-branch-link" href="${{REPO_URL}}/tree/${{encodeURIComponent(c.branch)}}" target="_blank" rel="noopener">查看 GitHub 分支源码（${{escHtml(c.branch)}}）↗</a>` : "";

    $("#folioRight").innerHTML = `
      <div class="folio-section-label">重点知识模块 · KEY TOPICS</div>
      <div class="folio-topics">${{kwHtml || `<span style="font-size:12px;color:var(--ink-3);">综合考纲精背</span>`}}</div>
      <p class="folio-desc">${{escHtml(c.subtitle)}}</p>
      <div class="folio-meta">${{escHtml(metaParts.join(" · "))}}</div>
      <div class="folio-actions">
        <a class="btn btn-espresso" href="${{escHtml(href)}}" data-visit-slug="${{escHtml(c.slug)}}">进入学科复习 →</a>
        ${{dlBtn}}
        <button type="button" class="btn btn-ghost" id="closeBookBtn">合上书本，放回书架</button>
        ${{brLink}}
      </div>
    `;

    $("#bookModal").classList.add("open");
  }}

  function closeBookSpread() {{
    $("#bookModal").classList.remove("open");
    pulledSlug = null;
    $$(".book-3d.is-pulled").forEach(el => el.classList.remove("is-pulled"));
  }}

  // ===== Ctrl+K Cross-Course Search =====
  let cmdActiveIdx = 0;
  let cmdMatches = [];

  function openCmdModal(initialQuery) {{
    closeBookSpread();
    $("#cmdModal").classList.add("open");
    const inp = $("#cmdInput");
    if (typeof initialQuery === "string") inp.value = initialQuery;
    renderCmdResults(inp.value);
    setTimeout(() => inp.focus(), 20);
  }}
  function closeCmdModal() {{ $("#cmdModal").classList.remove("open"); }}

  function renderCmdResults(q) {{
    const visibleCourses = getVisibleCourses();
    const cMap = {{}};
    visibleCourses.forEach(c => {{ cMap[c.slug] = c; }});
    const list = [];
    visibleCourses.forEach(c => {{
      const sc = scorePortalMatch(q, c.title, c.subtitle + " " + (c.keywords || []).join(" "));
      if (sc > 0) list.push({{ score: sc + (q.trim() ? 600 : 100), slug: c.slug, href: courseHref(c), title: c.title, meta: `${{c.category || c.tag || "课程"}} · ${{c.version || ""}}${{c.visibility === "preview" ? " · 测试中" : ""}}`, course: c, badge: "打开笔记本" }});
    }});
    if (q.trim()) {{
      getVisibleIndex().forEach(it => {{
        const c = cMap[it.slug];
        if (!c) return;
        const sc = scorePortalMatch(q, it.title, it.ch + " " + c.title);
        if (sc > 0) list.push({{ score: sc + (it.kind === "chapter" ? 120 : 0), slug: it.slug, href: `${{courseHref(c)}}#${{encodeURIComponent(it.anchor)}}`, title: it.title, meta: `${{it.ch}} · ${{it.kind === "chapter" ? "章节" : "考点卡片"}}`, course: c, badge: shortSpineTitle(c.title).slice(0, 5) }});
      }});
    }}
    list.sort((a, b) => b.score - a.score);
    cmdMatches = list.slice(0, 32);
    cmdActiveIdx = 0;
    $("#cmdCount").textContent = `找到 ${{list.length}} 条结果${{list.length > 32 ? "（展示前 32 条）" : ""}}`;
    $("#cmdResults").innerHTML = cmdMatches.length ? cmdMatches.map((m, idx) => `
      <a class="cmd-item ${{idx === cmdActiveIdx ? "is-active" : ""}}" href="${{escHtml(m.href)}}" data-visit-slug="${{escHtml(m.slug)}}">
        <div class="cmd-item-left">
          <div class="cmd-item-title">${{highlightHtml(m.title, q)}}</div>
          <div class="cmd-item-meta">${{escHtml(m.meta)}}</div>
        </div>
        <span class="cmd-course-pill" style="--pill-c:${{escHtml(m.course.accent || "#3d5a80")}};">${{escHtml(m.badge)}}</span>
      </a>
    `).join("") : `<div style="padding:26px;text-align:center;color:var(--ink-3);font-size:13.5px;">未找到与「${{escHtml(q)}}」相关的课程或考点。</div>`;
  }}

  // ===== All-in-One Backup & Exam Manager =====
  function renderBackupSummary() {{
    $("#backupSummary").innerHTML = getVisibleCourses().map(c => {{
      const p = readCourseProgress(c);
      return `<div class="backup-row"><div><strong>${{escHtml(c.title)}}</strong><div style="font-size:11.5px;color:var(--ink-3);">掌握 ${{p.done}}/${{p.total}} · 错题 ${{p.wrong}} · 收藏 ${{p.starred}}</div></div><span class="kbd">${{p.bytes ? (p.bytes / 1024).toFixed(1) + " KB" : "无本地记录"}}</span></div>`;
    }}).join("");
  }}
  function exportAllBackup() {{
    const coursesData = {{}};
    COURSES.forEach(c => {{
      const key = c.storage && c.storage.key;
      if (!key) return;
      try {{ const raw = localStorage.getItem(key); if (raw) coursesData[key] = JSON.parse(raw); }} catch (e) {{}}
    }});
    const payload = {{ format: "tgu_portal_all_backup_v1", exportedAt: new Date().toISOString(), portalState: pState, courses: coursesData }};
    const blob = new Blob([JSON.stringify(payload, null, 2)], {{ type: "application/json;charset=utf-8" }});
    const url = URL.createObjectURL(blob);
    const a = document.createElement("a"); a.href = url; a.download = `天工自控考前书房_全站备份_${{new Date().toISOString().slice(0, 10)}}.json`;
    document.body.appendChild(a); a.click(); a.remove();
    setTimeout(() => URL.revokeObjectURL(url), 1500);
    showToast("✅ 已导出全站所有笔记备份！");
  }}
  function importAllBackup(file) {{
    if (!file) return;
    const reader = new FileReader();
    reader.onload = () => {{
      try {{
        const data = JSON.parse(String(reader.result || ""));
        if (data.format !== "tgu_portal_all_backup_v1") {{ showToast("备份格式不匹配，请选择全站备份 .json"); return; }}
        let restored = 0;
        if (data.portalState) {{ pState = Object.assign(pState, data.portalState); savePortalState(); applyMode(pState.mode); }}
        if (data.courses && typeof data.courses === "object") {{
          Object.keys(data.courses).forEach(k => {{ try {{ localStorage.setItem(k, JSON.stringify(data.courses[k])); restored++; }} catch (e) {{}} }});
        }}
        renderDeskWidgets(); renderShelf(); renderBackupSummary();
        showToast(`✅ 已恢复 ${{restored}} 本笔记的本地进度与高亮！`);
      }} catch (e) {{ showToast("解析备份文件失败，请确认文件完整。"); }}
    }};
    reader.readAsText(file, "utf-8");
  }}
  function renderExamManageList() {{
    const list = pState.exams.slice().sort((a, b) => String(a.date).localeCompare(String(b.date)));
    $("#examManageList").innerHTML = list.length ? list.map(ex => `
      <div class="backup-row">
        <div><strong>${{escHtml(ex.name)}}</strong><div style="font-size:11.5px;color:var(--ink-3);">${{escHtml(ex.date)}}${{ex.note ? " · " + escHtml(ex.note) : ""}}</div></div>
        <button type="button" class="btn btn-sm" style="color:var(--err);" data-del-exam="${{escHtml(ex.id)}}">删除</button>
      </div>
    `).join("") : `<div style="font-size:13px;color:var(--ink-3);text-align:center;padding:14px;">暂无考试日程</div>`;
  }}

  function bindEvents() {{
    $("#dayNightBtn").addEventListener("click", () => {{
      applyMode(pState.mode === "dark" ? "light" : "dark");
      savePortalState();
    }});
    $("#catPills").addEventListener("click", e => {{
      const b = e.target.closest("[data-cat]");
      if (b) {{ activeCategory = b.dataset.cat; renderShelf(); }}
    }});
    $("#courseFilterInput").addEventListener("input", e => {{ filterText = e.target.value; renderShelf(); }});
    $$(".view-switch button").forEach(b => b.addEventListener("click", () => {{
      pState.viewMode = b.dataset.view; savePortalState(); renderShelf();
    }}));

    document.addEventListener("click", e => {{
      const ob = e.target.closest("[data-open-book]");
      if (ob) {{ openBookSpread(ob.dataset.openBook); return; }}
      if (e.target.closest("#closeBookBtn")) {{ closeBookSpread(); return; }}
      if (e.target.closest("#addBookSlotBtn")) {{ $("#addGuideModal").classList.add("open"); return; }}
      const pin = e.target.closest("[data-pin]");
      if (pin) {{
        const slug = pin.dataset.pin;
        if (pState.pinned.includes(slug)) pState.pinned = pState.pinned.filter(x => x !== slug);
        else pState.pinned.push(slug);
        savePortalState(); renderShelf();
        const fpb = $("#folioPinBtn");
        if (fpb) fpb.textContent = pState.pinned.includes(slug) ? "📌 已置顶" : "☆ 置顶";
        return;
      }}
      const kw = e.target.closest("[data-open-kw]");
      if (kw) {{ openCmdModal(kw.dataset.openKw); return; }}
      const vis = e.target.closest("[data-visit-slug]");
      if (vis) {{ pState.lastVisited = vis.dataset.visitSlug; savePortalState(); }}
    }});

    $("#bookModal").addEventListener("click", e => {{ if (e.target.id === "bookModal") closeBookSpread(); }});
    $("#closeAddGuideBtn").addEventListener("click", () => $("#addGuideModal").classList.remove("open"));
    $("#addGuideModal").addEventListener("click", e => {{ if (e.target.id === "addGuideModal") $("#addGuideModal").classList.remove("open"); }});

    // Command Search
    $("#openCmdBtn").addEventListener("click", () => openCmdModal(""));
    $("#closeCmdBtn").addEventListener("click", closeCmdModal);
    $("#cmdModal").addEventListener("click", e => {{ if (e.target.id === "cmdModal") closeCmdModal(); }});
    $("#cmdInput").addEventListener("input", e => renderCmdResults(e.target.value));
    $("#cmdInput").addEventListener("keydown", e => {{
      if (!cmdMatches.length) return;
      if (e.key === "ArrowDown") {{
        e.preventDefault(); cmdActiveIdx = (cmdActiveIdx + 1) % cmdMatches.length;
        $$(".cmd-item", $("#cmdResults")).forEach((el, i) => el.classList.toggle("is-active", i === cmdActiveIdx));
      }} else if (e.key === "ArrowUp") {{
        e.preventDefault(); cmdActiveIdx = (cmdActiveIdx - 1 + cmdMatches.length) % cmdMatches.length;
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
      renderDeskWidgets(); renderShelf();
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

    // Keyboard shortcuts
    document.addEventListener("keydown", e => {{
      if ((e.ctrlKey || e.metaKey) && e.shiftKey && e.key.toLowerCase() === "d") {{ e.preventDefault(); $("#adminModal").classList.toggle("open"); }}
      else if ((e.ctrlKey || e.metaKey) && e.key.toLowerCase() === "k") {{ e.preventDefault(); openCmdModal(); }}
      else if (e.key === "/" && !["INPUT", "TEXTAREA"].includes((e.target && e.target.tagName) || "")) {{ e.preventDefault(); openCmdModal(); }}
      else if (e.key === "Escape") {{
        closeBookSpread(); closeCmdModal();
        $("#backupModal").classList.remove("open");
        $("#examModal").classList.remove("open");
        $("#addGuideModal").classList.remove("open");
        $("#adminModal").classList.remove("open");
      }}
    }});

    // Backup & Exam Calendar
    $("#openBackupBtn").addEventListener("click", () => {{ renderBackupSummary(); $("#backupModal").classList.add("open"); }});
    $("#closeBackupBtn").addEventListener("click", () => $("#backupModal").classList.remove("open"));
    $("#backupModal").addEventListener("click", e => {{ if (e.target.id === "backupModal") $("#backupModal").classList.remove("open"); }});
    $("#exportAllBtn").addEventListener("click", exportAllBackup);
    $("#importAllBtn").addEventListener("click", () => $("#importAllInput").click());
    $("#importAllInput").addEventListener("change", e => {{ importAllBackup(e.target.files[0]); e.target.value = ""; }});

    const openEx = () => {{ renderExamManageList(); $("#examModal").classList.add("open"); }};
    $("#flipCalendar").addEventListener("click", openEx);
    $("#flipCalendar").addEventListener("keydown", e => {{ if (e.key === "Enter" || e.key === " ") {{ e.preventDefault(); openEx(); }} }});
    $("#closeExamBtn").addEventListener("click", () => $("#examModal").classList.remove("open"));
    $("#examModal").addEventListener("click", e => {{ if (e.target.id === "examModal") $("#examModal").classList.remove("open"); }});
    $("#examForm").addEventListener("submit", e => {{
      e.preventDefault();
      const name = $("#examNameInput").value.trim(), date = $("#examDateInput").value.trim(), note = $("#examNoteInput").value.trim();
      if (!name || !date) return;
      pState.exams.push({{ id: "ex-" + Date.now(), name, date, note }});
      savePortalState(); $("#examForm").reset();
      renderExamManageList(); renderDeskWidgets();
      showToast("已更新考试倒计时台历！");
    }});
    $("#examManageList").addEventListener("click", e => {{
      const d = e.target.closest("[data-del-exam]"); if (!d) return;
      pState.exams = pState.exams.filter(x => x.id !== d.dataset.delExam);
      savePortalState(); renderExamManageList(); renderDeskWidgets();
    }});

    window.addEventListener("storage", () => {{ renderDeskWidgets(); renderShelf(); }});
  }}

  loadPortalState();
  applyMode(pState.mode);
  renderDeskWidgets();
  renderShelf();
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
