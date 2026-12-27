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
  <title>TGU 自动化 · 科学抱佛脚 | TGU Automation Cram Studio</title>
  <style>
    :root {{
      --font-sans: -apple-system, BlinkMacSystemFont, "Segoe UI", "PingFang SC", "Hiragino Sans GB", "Microsoft YaHei", sans-serif;
      --font-serif: "Noto Serif SC", "Songti SC", "STSong", "PMingLiU", Georgia, serif;
      --font-mono: ui-monospace, SFMono-Regular, Menlo, Monaco, Consolas, monospace;

      /* Warm Sunlit Paper, Cream Linen & Birch Wood (Default Light) */
      --wall-bg: #f5efe4;
      --wall-light: rgba(255, 251, 240, 0.78);
      --wall-shade: rgba(164, 140, 108, 0.14);
      --linen-dot: rgba(138, 114, 86, 0.06);
      --topbar-bg: rgba(252, 248, 241, 0.88);
      --paper: #fffcf6;
      --paper-2: #f4eee3;
      --paper-edge: #e7ddd0;
      --border: #dfd3c0;
      --border-strong: #c8b69d;
      --ink: #2c231c;
      --ink-2: #615245;
      --ink-3: #8c7b6c;
      --accent: #3d5a80;
      --accent-soft: #e8eef5;
      --accent-warm: #b5654d;
      --accent-warm-soft: #f7eae4;
      --ok: #3a7d5c;
      --ok-soft: #e5f3ec;
      --err: #b8423f;
      --err-soft: #fae8e7;

      /* Birch Desk Surface */
      --desk-wood-1: #efe2cd;
      --desk-wood-2: #e4d1b4;
      --desk-wood-grain: rgba(136, 104, 68, 0.065);
      --desk-linen: #faf4e8;
      --desk-linen-edge: rgba(182, 162, 134, 0.35);

      /* Oak Floating Shelf */
      --wood-top: #ead4b3;
      --wood-front: #cfa97a;
      --wood-front-2: #b88f5e;
      --wood-edge: #8f6b41;
      --wood-shadow: 0 24px 28px -14px rgba(64, 44, 24, 0.38), 0 8px 14px -6px rgba(64, 44, 24, 0.24);

      --shadow-sm: 0 3px 10px rgba(60, 44, 28, 0.08);
      --shadow-md: 0 12px 26px rgba(56, 40, 24, 0.14);
      --shadow-lg: 0 26px 56px rgba(42, 30, 18, 0.24);
      --washi: rgba(180, 209, 191, 0.68);
      --washi-warm: rgba(232, 208, 170, 0.70);
      --sticky-bg: #fff5c8;
      --sticky-border: #ead991;
      --sticky-ink: #4a3d24;
      --lamp-glow: rgba(255, 224, 150, 0);
    }}

    [data-mode="dark"] {{
      --wall-bg: #1a1613;
      --wall-light: rgba(255, 218, 166, 0.06);
      --wall-shade: rgba(0, 0, 0, 0.36);
      --linen-dot: rgba(255, 240, 218, 0.032);
      --topbar-bg: rgba(31, 26, 22, 0.88);
      --paper: #2a2420;
      --paper-2: #342c26;
      --paper-edge: #463b33;
      --border: #443931;
      --border-strong: #5e4f43;
      --ink: #f0e8dd;
      --ink-2: #c8baaa;
      --ink-3: #998978;
      --accent: #82a4cf;
      --accent-soft: rgba(130, 164, 207, 0.18);
      --accent-warm: #e0987e;
      --accent-warm-soft: rgba(224, 152, 126, 0.18);
      --ok: #7dc09d;
      --ok-soft: rgba(125, 192, 157, 0.16);
      --err: #e88985;
      --err-soft: rgba(232, 137, 133, 0.16);

      --desk-wood-1: #30251e;
      --desk-wood-2: #241b15;
      --desk-wood-grain: rgba(255, 222, 182, 0.035);
      --desk-linen: #2b2622;
      --desk-linen-edge: rgba(16, 12, 8, 0.55);

      --wood-top: #5a4433;
      --wood-front: #433124;
      --wood-front-2: #34251a;
      --wood-edge: #21170f;
      --wood-shadow: 0 24px 32px -12px rgba(0, 0, 0, 0.68), 0 8px 14px -4px rgba(0, 0, 0, 0.48);

      --shadow-sm: 0 4px 12px rgba(0, 0, 0, 0.34);
      --shadow-md: 0 12px 28px rgba(0, 0, 0, 0.46);
      --shadow-lg: 0 28px 66px rgba(0, 0, 0, 0.72);
      --washi: rgba(134, 168, 150, 0.42);
      --washi-warm: rgba(196, 166, 122, 0.40);
      --sticky-bg: #453c28;
      --sticky-border: #665836;
      --sticky-ink: #f3e8c8;
      --lamp-glow: rgba(255, 208, 122, 0.32);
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
      line-height: 1.56;
      -webkit-font-smoothing: antialiased;
    }}

    /* Sunlit Linen Studio Backdrop */
    .sunlit-backdrop {{
      position: fixed; inset: 0; z-index: 0; pointer-events: none; overflow: hidden; contain: strict;
      background-color: var(--wall-bg);
      background-image:
        radial-gradient(var(--linen-dot) 1px, transparent 1px),
        linear-gradient(122deg, var(--wall-light) 0%, transparent 34%, var(--wall-shade) 56%, var(--wall-light) 80%, transparent 100%);
      background-size: 18px 18px, 100% 100%;
    }}
    .window-shadow {{
      position: absolute; top: -12%; right: -8%; width: 58vw; height: 92vh;
      background: repeating-linear-gradient(
        -18deg, transparent 0px, transparent 74px, var(--wall-shade) 74px, var(--wall-shade) 88px
      );
      filter: blur(18px); opacity: 0.48;
      transform: translate3d(var(--px, 0px), var(--py, 0px), 0) skewX(-12deg);
      will-change: transform;
    }}
    .cursor-sunbeam {{
      position: fixed; left: 0; top: 0; width: 520px; height: 520px;
      border-radius: 50%; pointer-events: none; z-index: 0;
      will-change: transform;
      transform: translate3d(-999px, -999px, 0);
      background: radial-gradient(circle, rgba(255, 244, 214, 0.52) 0%, rgba(246, 224, 178, 0.16) 45%, transparent 72%);
      transition: opacity 0.3s ease;
    }}
    [data-mode="dark"] .cursor-sunbeam {{
      background: radial-gradient(circle, rgba(255, 206, 128, 0.16) 0%, rgba(255, 188, 96, 0.05) 45%, transparent 72%);
    }}
    .ambient-canvas {{
      position: fixed; inset: 0; width: 100%; height: 100%;
      pointer-events: none; z-index: 0;
    }}

    /* ===== Top Studio Header ===== */
    .topbar {{
      position: sticky; top: 0; z-index: 50;
      background: var(--topbar-bg);
      backdrop-filter: blur(14px); -webkit-backdrop-filter: blur(14px);
      border-bottom: 1px solid var(--border);
    }}
    .topbar-inner {{
      max-width: 1280px; margin: 0 auto; padding: 10px 22px;
      display: grid;
      grid-template-columns: auto auto minmax(180px, 1fr) auto;
      align-items: center; gap: 14px;
    }}
    .brand {{
      display: inline-flex; align-items: center; gap: 10px;
      text-decoration: none; color: var(--ink); flex-shrink: 0;
    }}
    .brand-icon {{
      width: 38px; height: 38px; border-radius: 10px;
      background: var(--paper); border: 1px solid var(--border-strong);
      display: grid; place-items: center; box-shadow: var(--shadow-sm);
      color: var(--accent-warm); flex-shrink: 0;
    }}
    .brand-text {{ display: flex; flex-direction: column; line-height: 1.15; }}
    .brand-title {{ font-family: var(--font-serif); font-size: 17.5px; font-weight: 800; letter-spacing: 0.4px; white-space: nowrap; }}
    .brand-sub {{ font-size: 9.2px; font-weight: 700; letter-spacing: 1.1px; color: var(--ink-3); text-transform: uppercase; margin-top: 2px; white-space: nowrap; }}

    /* 2-Scene Switcher */
    .scene-switch {{
      display: inline-flex; padding: 3px; border-radius: 999px;
      background: var(--paper-2); border: 1px solid var(--border-strong);
      box-shadow: inset 0 1px 2px rgba(0,0,0,0.04);
      flex-shrink: 0;
    }}
    .scene-switch button {{
      border: none; background: transparent; color: var(--ink-2);
      font-family: inherit; font-size: 12.6px; font-weight: 800;
      padding: 6px 13px; border-radius: 999px; cursor: pointer;
      display: inline-flex; align-items: center; gap: 5px;
      white-space: nowrap; transition: all 0.18s ease;
    }}
    .scene-switch button:hover {{ color: var(--ink); }}
    .scene-switch button.active {{
      background: var(--paper); color: var(--ink);
      box-shadow: 0 2px 6px rgba(56, 40, 24, 0.12), 0 0 0 1px var(--border);
    }}

    .cmd-trigger {{
      justify-self: center; width: 100%; max-width: 340px; height: 37px;
      display: flex; align-items: center; justify-content: space-between; gap: 8px;
      padding: 0 10px 0 13px; border-radius: 999px;
      border: 1px solid var(--border-strong); background: var(--paper);
      color: var(--ink-3); font-family: inherit; font-size: 12.6px; cursor: pointer;
      box-shadow: inset 0 1px 2px rgba(0,0,0,0.03);
      transition: border-color 0.16s, box-shadow 0.16s, color 0.16s;
    }}
    .cmd-trigger:hover {{ border-color: var(--accent); color: var(--ink); box-shadow: 0 0 0 3px var(--accent-soft); }}
    .cmd-trigger-left {{ display: inline-flex; align-items: center; gap: 6px; min-width: 0; overflow: hidden; text-overflow: ellipsis; white-space: nowrap; }}
    .kbd {{
      font-family: var(--font-mono); font-size: 10.5px; font-weight: 700;
      padding: 2px 6px; border-radius: 6px; background: var(--paper-2);
      border: 1px solid var(--border); color: var(--ink-2); flex-shrink: 0;
    }}
    .top-actions {{ display: inline-flex; align-items: center; gap: 6px; flex-shrink: 0; }}

    .btn {{
      appearance: none; border: 1px solid var(--border-strong); background: var(--paper); color: var(--ink);
      font-family: inherit; font-size: 12.5px; font-weight: 700; padding: 6px 12px;
      border-radius: 999px; cursor: pointer; text-decoration: none;
      display: inline-flex; align-items: center; justify-content: center; gap: 5px;
      white-space: nowrap; transition: all 0.15s ease;
      box-shadow: 0 1px 3px rgba(0,0,0,0.04);
    }}
    .btn:hover {{ border-color: var(--ink); background: var(--paper-2); }}
    .btn-espresso {{ background: var(--ink); color: var(--paper); border-color: var(--ink); }}
    .btn-espresso:hover {{ opacity: 0.9; background: var(--ink); color: var(--paper); }}
    .btn-warm {{ background: var(--accent-warm); color: #fff; border-color: var(--accent-warm); }}
    .btn-warm:hover {{ filter: brightness(1.06); background: var(--accent-warm); color: #fff; }}
    .btn-ghost {{ background: transparent; border-color: transparent; box-shadow: none; color: var(--ink-2); }}
    .btn-ghost:hover {{ background: var(--paper-2); border-color: var(--border); color: var(--ink); }}
    .btn-icon {{ width: 34px; height: 34px; padding: 0; font-size: 15px; }}
    .btn-sm {{ padding: 4px 10px; font-size: 12px; }}

    /* ===== Main Stage Wrapper ===== */
    .stage-wrap {{
      position: relative; z-index: 1;
      max-width: 1280px; margin: 0 auto; padding: 18px 22px 46px;
    }}
    .scene-view {{ display: none; }}
    .scene-view.active {{ display: block; animation: sceneFade 0.28s ease; }}
    @keyframes sceneFade {{
      from {{ opacity: 0; transform: translateY(6px); }}
      to {{ opacity: 1; transform: translateY(0); }}
    }}

    /* Preview Mode Banner */
    .preview-banner {{
      display: none; align-items: center; justify-content: space-between; gap: 10px; flex-wrap: wrap;
      padding: 9px 15px; margin-bottom: 14px; border-radius: 13px;
      background: #fef6e4; border: 1.5px dashed #b45309; color: var(--ink);
      font-size: 12.8px; font-weight: 700;
    }}
    [data-mode="dark"] .preview-banner {{ background: rgba(224, 175, 104, 0.14); border-color: #e0af68; }}
    .preview-banner.open {{ display: flex; }}

    /* =====================================================================
       SCENE 1: COZY STUDY DESK COVER (SCHEME 3) — EVERYTHING DRAGGABLE
       ===================================================================== */
    .desk-toolbar {{
      display: flex; align-items: center; justify-content: space-between; gap: 10px; flex-wrap: wrap;
      margin-bottom: 12px; padding: 0 2px;
    }}
    .desk-hint {{
      font-size: 12.4px; color: var(--ink-2); font-weight: 600;
      display: inline-flex; align-items: center; gap: 7px;
      background: color-mix(in srgb, var(--paper) 72%, transparent);
      border: 1px solid var(--border); padding: 5px 12px; border-radius: 999px;
      backdrop-filter: blur(6px);
    }}
    .desk-tb-actions {{ display: inline-flex; align-items: center; gap: 8px; flex-wrap: wrap; }}

    .desk-canvas {{
      position: relative;
      width: 100%;
      min-height: 684px;
      border-radius: 24px;
      border: 1px solid var(--border-strong);
      overflow: hidden;
      background:
        repeating-linear-gradient(
          91deg,
          transparent 0px,
          transparent 26px,
          var(--desk-wood-grain) 26px,
          var(--desk-wood-grain) 28px
        ),
        linear-gradient(118deg, var(--desk-wood-1) 0%, var(--desk-wood-2) 100%);
      box-shadow:
        inset 0 2px 0 rgba(255, 252, 244, 0.55),
        inset 0 -16px 32px rgba(72, 48, 24, 0.08),
        var(--shadow-md);
      touch-action: none;
    }}
    /* Folded cream linen runner on the right 62% of the desk */
    .desk-linen-runner {{
      position: absolute; top: -4%; bottom: -4%; right: -3%; width: 64%;
      background:
        radial-gradient(var(--linen-dot) 1px, transparent 1px),
        linear-gradient(135deg, var(--desk-linen) 0%, color-mix(in srgb, var(--desk-linen) 92%, var(--desk-wood-2)) 100%);
      background-size: 16px 16px, 100% 100%;
      transform: rotate(3.5deg);
      border-left: 2px solid var(--desk-linen-edge);
      box-shadow: -18px 0 36px rgba(68, 48, 24, 0.09), inset 14px 0 26px rgba(255, 255, 255, 0.25);
      pointer-events: none;
    }}
    /* Subtle window sunlight leaf shadow over desk */
    .desk-sun-shafts {{
      position: absolute; inset: -16px; pointer-events: none; z-index: 1;
      background:
        linear-gradient(126deg, rgba(255, 251, 236, 0.34) 0%, transparent 36%, rgba(86, 62, 34, 0.06) 52%, rgba(255, 248, 226, 0.16) 72%, transparent 100%);
      transform: translate3d(var(--dx-sun, 0px), var(--dy-sun, 0px), 0);
      will-change: transform;
    }}
    [data-mode="dark"] .desk-sun-shafts {{
      background: radial-gradient(circle at 22% 18%, rgba(255, 206, 128, 0.14), transparent 52%);
    }}

    /* Generic Draggable Item Wrapper */
    .desk-item {{
      position: absolute;
      left: 0; top: 0;
      user-select: none; -webkit-user-select: none;
      cursor: grab;
      z-index: 3;
      transform: translate3d(var(--dx, 0px), var(--dy, 0px), 0) rotate(var(--rot, 0deg));
      transition: box-shadow 0.2s ease, filter 0.2s ease, transform 0.26s cubic-bezier(0.22, 0.92, 0.28, 1);
      will-change: transform;
    }}
    .desk-item:hover {{ filter: brightness(1.015); }}
    .desk-item.is-dragging {{
      cursor: grabbing;
      transition: none !important;
      z-index: 90 !important;
      transform: translate3d(var(--dx, 0px), var(--dy, 0px), 0) rotate(0deg) scale(1.04);
      filter: drop-shadow(0 24px 30px rgba(42, 28, 14, 0.28));
    }}
    .desk-item.is-book-lifted,
    .shelf-draggable.is-book-lifted {{
      opacity: 0 !important;
      pointer-events: none !important;
      transition: opacity 0.16s ease !important;
    }}

    /* Tiny Hero Title Plate resting naturally on desk upper-left */
    .desk-brand-stamp {{
      position: absolute; left: 34px; top: 22px; z-index: 2; pointer-events: none;
      color: var(--ink);
    }}
    .desk-brand-stamp .dbs-kicker {{
      font-family: var(--font-mono); font-size: 10.5px; font-weight: 800; letter-spacing: 1.5px;
      color: var(--ink-3); text-transform: uppercase;
    }}
    .desk-brand-stamp h1 {{
      margin: 2px 0 0; font-family: var(--font-serif); font-size: 25px; font-weight: 900;
      letter-spacing: 0.6px; color: var(--ink); line-height: 1.2;
    }}

    /* Desk Item: Flip-Card Exam Countdown Calendar */
    .flip-cal {{
      position: relative;
      width: 214px;
      background: var(--paper);
      border: 1px solid var(--border-strong);
      border-radius: 15px;
      padding: 18px 14px 12px;
      box-shadow:
        0 6px 0 -2px var(--paper-edge),
        0 7px 0 -1px var(--border-strong),
        0 18px 28px -8px rgba(54, 38, 22, 0.24);
      text-align: center;
    }}
    .cal-rings {{
      position: absolute; top: -9px; left: 0; right: 0;
      display: flex; justify-content: center; gap: 46px; pointer-events: none;
    }}
    .cal-ring {{
      width: 11px; height: 22px; border-radius: 999px;
      background: linear-gradient(90deg, #b59058, #e9d4a6 48%, #916d3b);
      box-shadow: 0 2px 4px rgba(0,0,0,0.24);
      border: 1px solid rgba(86, 58, 24, 0.35);
    }}
    .cal-kicker {{ font-size: 11px; font-weight: 800; letter-spacing: 1px; color: var(--accent-warm); margin-bottom: 8px; }}
    .cal-tiles {{ display: flex; align-items: center; justify-content: center; gap: 5px; }}
    .cal-label {{ font-size: 12.5px; font-weight: 800; color: var(--ink-2); }}
    .cal-digit {{
      position: relative; min-width: 32px; height: 46px; padding: 0 5px;
      display: grid; place-items: center; border-radius: 8px;
      background: linear-gradient(180deg, var(--paper-2) 0%, var(--paper) 50%, var(--paper-2) 100%);
      border: 1px solid var(--border-strong);
      font-family: var(--font-mono); font-size: 24px; font-weight: 900; color: var(--ink);
      box-shadow: 0 2px 4px rgba(0,0,0,0.08);
    }}
    .cal-digit::after {{
      content: ""; position: absolute; left: 0; right: 0; top: 50%; height: 1px;
      background: var(--border-strong); opacity: 0.7;
    }}
    .cal-digit.is-urgent {{ color: var(--err); border-color: var(--err); background: var(--err-soft); }}
    .cal-sub {{ margin-top: 9px; font-size: 11.2px; color: var(--ink-3); font-weight: 600; }}
    .cal-expand-btn {{
      position: absolute; top: -11px; right: 12px; z-index: 3;
      border: 1px solid var(--border-strong); background: var(--paper); color: var(--ink-2);
      font-family: inherit; font-size: 10px; font-weight: 800; line-height: 1;
      padding: 4px 8px; border-radius: 999px; cursor: pointer;
      box-shadow: 0 2px 6px rgba(54, 38, 22, 0.14);
      transition: all 0.15s ease;
    }}
    .cal-expand-btn:hover {{ border-color: var(--accent-warm); color: var(--accent-warm); background: var(--paper); }}
    .cal-extra-strip {{
      margin-top: 7px; padding-top: 6px; border-top: 1px dashed var(--border-strong);
      font-size: 10.2px; font-weight: 700; color: var(--ink-2); line-height: 1.4;
      display: flex; flex-wrap: wrap; justify-content: center; gap: 4px 8px;
    }}
    .cal-extra-chip {{ white-space: nowrap; }}
    .cal-extra-chip b {{ font-family: var(--font-mono); color: var(--accent-warm); font-weight: 800; margin-left: 2px; }}
    /* Mini Expandable Flip-Calendar for Exams #2..#4 */
    .flip-cal-mini {{
      position: relative; width: 178px;
      background: var(--paper); border: 1px solid var(--border-strong);
      border-top: 4px solid var(--mini-c, var(--accent));
      border-radius: 13px; padding: 15px 12px 10px;
      box-shadow:
        0 4px 0 -2px var(--paper-edge),
        0 5px 0 -1px var(--border-strong),
        0 14px 22px -6px rgba(54, 38, 22, 0.22);
      text-align: center;
    }}
    .flip-cal-mini .cal-rings {{ top: -8px; gap: 38px; }}
    .flip-cal-mini .cal-ring {{ width: 9px; height: 18px; }}
    .flip-cal-mini .cal-kicker {{ font-size: 10.5px; margin-bottom: 6px; color: var(--mini-c, var(--accent)); white-space: nowrap; overflow: hidden; text-overflow: ellipsis; }}
    .flip-cal-mini .cal-digit {{ min-width: 26px; height: 34px; font-size: 18px; border-radius: 6px; }}
    .flip-cal-mini .cal-label {{ font-size: 11px; }}
    .flip-cal-mini .cal-sub {{ margin-top: 6px; font-size: 10px; }}

    /* Desk Item: Draggable Offline Electronic Wooden Fish (Muyu) */
    .desk-muyu {{
      position: relative; width: 164px;
      display: flex; flex-direction: column; align-items: center; gap: 6px;
    }}
    .muyu-stage {{
      position: relative; width: 144px; height: 118px;
      display: grid; place-items: center;
    }}
    .muyu-cushion {{
      position: absolute; bottom: 4px; width: 128px; height: 52px; border-radius: 50%;
      background:
        radial-gradient(ellipse at 42% 35%, #d99474 0%, #b5654d 58%, #854330 100%);
      box-shadow:
        inset 0 2px 5px rgba(255, 232, 212, 0.35),
        inset 0 -4px 8px rgba(48, 20, 12, 0.35),
        0 12px 18px -4px rgba(52, 32, 18, 0.34);
    }}
    .muyu-cushion::after {{
      content: ""; position: absolute; inset: 7px 10px; border-radius: 50%;
      border: 1.4px dashed rgba(255, 232, 200, 0.48);
      pointer-events: none;
    }}
    .muyu-ripple {{
      position: absolute; left: 50%; top: 52%; width: 78px; height: 52px;
      transform: translate(-50%, -50%) scale(0.75);
      border-radius: 50%; border: 2px solid rgba(214, 158, 76, 0.78);
      opacity: 0; pointer-events: none;
    }}
    .muyu-fish-svg {{
      position: relative; z-index: 2; width: 112px; height: 86px;
      margin-top: -10px;
      transform-origin: 50% 78%;
      filter: drop-shadow(0 8px 10px rgba(44, 24, 12, 0.32));
      transition: transform 0.14s cubic-bezier(0.22, 0.9, 0.32, 1.3);
    }}
    .muyu-mallet {{
      position: absolute; right: 2px; top: 4px; width: 62px; height: 52px; z-index: 4;
      transform-origin: 86% 24%;
      transform: rotate(10deg);
      pointer-events: none;
      filter: drop-shadow(0 4px 6px rgba(40, 24, 12, 0.28));
    }}
    .muyu-stage.is-knocking .muyu-fish-svg {{
      animation: muyuSquish 0.24s cubic-bezier(0.22, 0.9, 0.34, 1.35);
    }}
    .muyu-stage.is-knocking .muyu-mallet {{
      animation: muyuMalletHit 0.26s cubic-bezier(0.28, 0.92, 0.36, 1);
    }}
    .muyu-stage.is-knocking .muyu-ripple {{
      animation: muyuRippleOut 0.56s ease-out;
    }}
    @keyframes muyuSquish {{
      0% {{ transform: scale(1, 1); }}
      35% {{ transform: scale(1.05, 0.86) translateY(4px); }}
      70% {{ transform: scale(0.97, 1.04) translateY(-1px); }}
      100% {{ transform: scale(1, 1); }}
    }}
    @keyframes muyuMalletHit {{
      0% {{ transform: rotate(10deg); }}
      30% {{ transform: rotate(-28deg) translate(-4px, 6px); }}
      100% {{ transform: rotate(10deg); }}
    }}
    @keyframes muyuRippleOut {{
      0% {{ opacity: 0.9; transform: translate(-50%, -50%) scale(0.75); }}
      100% {{ opacity: 0; transform: translate(-50%, -50%) scale(1.95); }}
    }}
    .muyu-float {{
      position: absolute; left: 50%; top: 8px; z-index: 12;
      transform: translateX(-50%);
      white-space: nowrap; font-family: var(--font-serif);
      font-size: 13px; font-weight: 900; color: #b56522;
      text-shadow: 0 1px 0 rgba(255, 250, 238, 0.95);
      pointer-events: none;
      animation: muyuFloatUp 0.85s ease-out forwards;
    }}
    [data-mode="dark"] .muyu-float {{ color: #f6cf7f; text-shadow: 0 2px 6px rgba(0,0,0,0.7); }}
    @keyframes muyuFloatUp {{
      0% {{ opacity: 0; transform: translate(-50%, 6px) scale(0.9); }}
      18% {{ opacity: 1; transform: translate(-50%, -4px) scale(1.06); }}
      100% {{ opacity: 0; transform: translate(-50%, -48px) scale(1); }}
    }}
    .muyu-bar {{
      display: inline-flex; align-items: center; gap: 4px;
      padding: 3px 6px; border-radius: 999px;
      background: color-mix(in srgb, var(--paper) 92%, transparent);
      border: 1px solid var(--border-strong);
      box-shadow: var(--shadow-sm);
      font-size: 10.8px; font-weight: 800; color: var(--ink);
    }}
    .muyu-count {{ padding: 0 5px; font-family: var(--font-mono); white-space: nowrap; }}
    .muyu-ctrl {{
      border: 1px solid transparent; background: var(--paper-2); color: var(--ink-2);
      font-family: inherit; font-size: 10px; font-weight: 800; line-height: 1;
      padding: 4px 6px; border-radius: 999px; cursor: pointer;
      transition: all 0.14s ease;
    }}
    .muyu-ctrl:hover {{ border-color: var(--accent-warm); color: var(--accent-warm); }}
    .muyu-ctrl.active {{ background: var(--accent-warm); color: #fff; border-color: var(--accent-warm); }}

    /* Desk Item: Round Birch-Wood Mastery Coaster */
    .desk-coaster {{
      width: 176px; display: flex; flex-direction: column; align-items: center; gap: 8px;
    }}
    .wood-coaster {{
      width: 146px; height: 146px; border-radius: 50%; padding: 11px;
      background:
        repeating-radial-gradient(circle at 46% 42%, rgba(162, 126, 84, 0.16) 0px, rgba(162, 126, 84, 0.16) 2px, transparent 2px, transparent 7px),
        linear-gradient(145deg, var(--wood-top), var(--wood-front) 70%, var(--wood-edge));
      box-shadow:
        inset 0 2px 4px rgba(255,255,255,0.48),
        inset 0 -3px 6px rgba(60,40,20,0.24),
        0 14px 24px -6px rgba(56, 38, 20, 0.28);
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
    .coaster-center {{ text-align: center; line-height: 1.15; z-index: 1; }}
    .coaster-lbl {{ font-size: 10.5px; font-weight: 700; color: var(--ink-3); }}
    .coaster-pct {{ font-family: var(--font-serif); font-size: 26px; font-weight: 800; color: var(--ink); font-variant-numeric: tabular-nums; }}
    .coaster-sub-pill {{
      font-size: 11px; font-weight: 700; color: var(--ink-2);
      background: color-mix(in srgb, var(--paper) 90%, transparent);
      border: 1px solid var(--border); border-radius: 999px;
      padding: 2px 10px; box-shadow: var(--shadow-sm); white-space: nowrap;
    }}
    .desk-cont-btn {{
      padding: 5px 12px; font-size: 11.6px; box-shadow: var(--shadow-sm);
    }}

    /* Desk Item: 3D Ceramic Coffee / Matcha Mug with Steam */
    .desk-cup {{
      width: 112px; height: 112px; position: relative;
      display: grid; place-items: center;
    }}
    .cup-saucer {{
      position: relative; width: 106px; height: 106px; border-radius: 50%;
      background: radial-gradient(circle at 38% 34%, #ffffff 0%, #f1eadf 58%, #d9cec0 100%);
      box-shadow:
        inset 0 2px 6px rgba(255,255,255,0.9),
        inset 0 -4px 8px rgba(84, 64, 44, 0.14),
        0 14px 24px -4px rgba(56, 40, 22, 0.28);
      display: grid; place-items: center;
    }}
    [data-mode="dark"] .cup-saucer {{
      background: radial-gradient(circle at 38% 34%, #4f463f 0%, #3a322c 62%, #241e1a 100%);
    }}
    .cup-body {{
      position: relative; width: 66px; height: 66px; border-radius: 50%;
      background: radial-gradient(circle at 35% 30%, #fffdf8 0%, #ece3d5 76%, #d8ccb8 100%);
      box-shadow:
        inset 0 0 0 4px #f7f1e6,
        0 6px 12px rgba(48, 34, 18, 0.24);
      display: grid; place-items: center;
    }}
    [data-mode="dark"] .cup-body {{
      background: radial-gradient(circle at 35% 30%, #63584f 0%, #443b35 80%, #2d2622 100%);
      box-shadow: inset 0 0 0 4px #544a42, 0 6px 12px rgba(0, 0, 0, 0.45);
    }}
    .cup-handle {{
      position: absolute; right: -15px; top: 50%; transform: translateY(-50%) rotate(-12deg);
      width: 22px; height: 14px; border-radius: 999px;
      background: linear-gradient(180deg, #fffdf8, #dfd4c2);
      box-shadow: 2px 3px 6px rgba(50, 34, 18, 0.22);
      z-index: -1;
    }}
    .cup-liquid {{
      width: 52px; height: 52px; border-radius: 50%;
      background: radial-gradient(circle at 42% 38%, #c79a6d 0%, #8b5a34 55%, #5c361d 100%);
      position: relative; overflow: hidden;
      box-shadow: inset 0 3px 7px rgba(0,0,0,0.34);
    }}
    /* Subtle latte heart/swirl */
    .cup-liquid::after {{
      content: ""; position: absolute; left: 14px; top: 13px; width: 22px; height: 22px;
      border-radius: 50%;
      background: radial-gradient(circle, rgba(255, 245, 228, 0.78) 0%, rgba(255, 245, 228, 0.24) 55%, transparent 72%);
      transform: skewX(-12deg);
    }}
    .steam-wrap {{
      position: absolute; top: -18px; left: 50%; transform: translateX(-50%);
      width: 44px; height: 34px; pointer-events: none;
    }}
    .steam {{
      position: absolute; bottom: 0; width: 8px; height: 22px; border-radius: 50%;
      border: 2px solid rgba(255, 252, 245, 0.55); border-color: rgba(255,252,245,0.6) transparent transparent transparent;
      filter: blur(1px);
      animation: steamRise 3.2s ease-in-out infinite;
    }}
    .steam.s1 {{ left: 8px; animation-delay: 0s; }}
    .steam.s2 {{ left: 19px; animation-delay: 1.1s; height: 26px; }}
    .steam.s3 {{ left: 29px; animation-delay: 2.1s; }}
    @keyframes steamRise {{
      0% {{ opacity: 0; transform: translateY(6px) translateX(0) scaleX(1); }}
      40% {{ opacity: 0.72; }}
      100% {{ opacity: 0; transform: translateY(-20px) translateX(5px) scaleX(1.3); }}
    }}

    /* Desk Item: Washi-Taped Editable Sticky Note */
    .desk-sticky {{
      position: relative; width: 178px;
      background: var(--sticky-bg);
      border: 1px solid var(--sticky-border);
      border-radius: 4px 4px 12px 4px;
      padding: 20px 13px 11px;
      box-shadow: 0 12px 22px -6px rgba(64, 48, 22, 0.22), 0 1px 0 rgba(255,255,255,0.5) inset;
      color: var(--sticky-ink);
    }}
    .desk-sticky::before {{
      content: ""; position: absolute; top: -10px; left: 50%; transform: translateX(-50%) rotate(-3deg);
      width: 68px; height: 19px; background: var(--washi);
      border-left: 1px dashed rgba(255,255,255,0.55); border-right: 1px dashed rgba(255,255,255,0.55);
      box-shadow: 0 1px 3px rgba(0,0,0,0.08);
    }}
    .sticky-head {{
      font-size: 10.5px; font-weight: 800; letter-spacing: 0.6px; opacity: 0.72;
      margin-bottom: 4px; display: flex; justify-content: space-between; align-items: center;
    }}
    .sticky-textarea {{
      width: 100%; min-height: 76px; resize: none; border: none; outline: none;
      background: transparent; color: var(--sticky-ink);
      font-family: var(--font-sans); font-size: 12px; line-height: 1.55; font-weight: 600;
      cursor: text;
    }}

    /* Desk Item: Idle Cream Dashed Sketchbook (+ Add New Note) */
    .desk-idle-pad {{
      position: relative; width: 158px; height: 206px;
      border-radius: 6px 14px 14px 6px;
      background: linear-gradient(145deg, var(--paper) 0%, var(--paper-2) 100%);
      border: 1.5px dashed var(--border-strong);
      box-shadow:
        6px 6px 0 -2px var(--paper-edge),
        7px 7px 0 -1px var(--border-strong),
        0 18px 28px -8px rgba(54, 38, 22, 0.22);
      display: flex; flex-direction: column; align-items: center; justify-content: center; gap: 10px;
      color: var(--ink-3); text-align: center; padding: 14px;
    }}
    .desk-idle-pad::before {{
      content: ""; position: absolute; left: 10px; top: 10px; bottom: 10px; width: 1px;
      border-left: 1px dashed var(--border-strong); opacity: 0.65;
    }}
    .idle-pad-tape {{
      background: var(--washi-warm); padding: 4px 12px; border-radius: 2px;
      font-family: var(--font-serif); font-size: 13px; font-weight: 800; color: var(--ink-2);
      box-shadow: 0 1px 3px rgba(0,0,0,0.08);
      transform: rotate(-1.5deg);
    }}
    .desk-idle-pad:hover {{ border-color: var(--accent-warm); color: var(--accent-warm); }}

    /* Desk Item: 3D Tilted Course Hardcover / Spiral Notebook */
    .desk-notebook {{
      --nb-c: #58728a;
      --nb-w: 194px;
      --nb-h: 256px;
      position: relative;
      width: var(--nb-w); height: var(--nb-h);
      border-radius: 7px 14px 14px 7px;
      background:
        radial-gradient(rgba(255,255,255,0.12) 1px, transparent 1px),
        linear-gradient(150deg, rgba(255,252,244,0.18) 0%, transparent 45%, rgba(0,0,0,0.18) 100%),
        var(--nb-c);
      background-size: 6px 6px, 100% 100%, 100% 100%;
      box-shadow:
        /* Right & bottom stacked cream pages thickness */
        4px 4px 0 0 #efe7d8,
        5px 5px 0 0 #d5c7b2,
        8px 8px 0 0 #f6efe2,
        9px 9px 0 0 #cfc0a8,
        11px 11px 0 0 #ebe2d3,
        /* Soft desk contact drop shadow */
        16px 22px 32px -6px rgba(42, 28, 14, 0.34);
      padding: 20px 16px 16px 24px;
      display: flex; flex-direction: column; justify-content: space-between;
      color: #fffaf0;
      backface-visibility: hidden;
    }}
    /* Subtle cloth texture softening */
    .desk-notebook::before {{
      content: ""; position: absolute; inset: 0; border-radius: inherit;
      box-shadow: inset 10px 0 18px rgba(0,0,0,0.16), inset 0 1px 0 rgba(255,255,255,0.28);
      pointer-events: none;
    }}
    /* Spiral Brass Wire Rings (variant A) */
    .desk-notebook.style-spiral .nb-spiral {{
      position: absolute; left: -11px; top: 18px; bottom: 18px; width: 22px;
      display: flex; flex-direction: column; justify-content: space-between; pointer-events: none; z-index: 3;
    }}
    .nb-coil {{
      height: 8px; width: 22px; border-radius: 999px;
      background: linear-gradient(90deg, #9a7442 0%, #ebd5a8 44%, #7a582c 88%);
      box-shadow: 0 2px 3px rgba(0,0,0,0.28);
    }}
    /* Cloth Stitched Spine + Elastic Strap (variant B) */
    .desk-notebook.style-cloth .nb-cloth-spine {{
      position: absolute; left: 0; top: 0; bottom: 0; width: 20px;
      border-radius: 7px 0 0 7px;
      background: linear-gradient(90deg, rgba(0,0,0,0.24), rgba(255,255,255,0.12) 45%, rgba(0,0,0,0.14));
      border-right: 1px dashed rgba(255, 248, 232, 0.3);
      pointer-events: none;
    }}
    .desk-notebook.style-cloth .nb-elastic {{
      position: absolute; right: 16px; top: 0; bottom: 0; width: 10px;
      background: linear-gradient(90deg, rgba(0,0,0,0.20), rgba(255,255,255,0.12), rgba(0,0,0,0.24));
      box-shadow: 0 0 4px rgba(0,0,0,0.25); pointer-events: none;
    }}
    /* Satin ribbon bookmark poking out bottom */
    .nb-ribbon {{
      position: absolute; bottom: -18px; left: 38px; width: 12px; height: 26px;
      background: linear-gradient(180deg, #b55a44, #934432);
      clip-path: polygon(0 0, 100% 0, 100% 100%, 50% 78%, 0 100%);
      box-shadow: 0 3px 5px rgba(0,0,0,0.24);
      pointer-events: none;
    }}
    .nb-top-row {{
      position: relative; z-index: 2;
      display: flex; align-items: center; justify-content: space-between; gap: 6px;
      font-family: var(--font-mono); font-size: 10px; font-weight: 800; letter-spacing: 0.6px;
      color: rgba(255, 248, 232, 0.85);
    }}
    .nb-label-tape {{
      position: relative; z-index: 2;
      align-self: center; width: 100%; margin: auto 0;
      background: #fbf5e8;
      color: #2c231c;
      padding: 12px 10px;
      text-align: center;
      border-radius: 2px;
      box-shadow: 0 3px 8px rgba(32, 20, 10, 0.22), inset 0 0 0 1px rgba(176, 152, 120, 0.22);
      clip-path: polygon(0 4%, 3% 0, 97% 2%, 100% 6%, 98% 96%, 95% 100%, 2% 98%, 0 92%);
      transform: rotate(-1.2deg);
    }}
    .nb-label-title {{
      font-family: var(--font-serif); font-size: 17.5px; font-weight: 900;
      letter-spacing: 0.6px; line-height: 1.28; color: #2a211a;
    }}
    .nb-label-sub {{
      margin-top: 3px; font-size: 10px; font-weight: 700; color: #7b6959;
      font-family: var(--font-mono);
    }}
    .nb-foot {{
      position: relative; z-index: 2; display: flex; flex-direction: column; gap: 5px;
    }}
    .nb-foot-row {{
      display: flex; align-items: center; justify-content: space-between;
      font-size: 11.2px; font-weight: 700; color: #fffaf0;
      text-shadow: 0 1px 2px rgba(0,0,0,0.28);
    }}
    .nb-prog-bar {{
      height: 5px; border-radius: 999px; background: rgba(255,255,255,0.24); overflow: hidden;
    }}
    .nb-prog-bar i {{
      display: block; height: 100%; background: #f8e5b6; border-radius: 999px; transition: width 0.4s ease;
    }}
    .nb-preview-badge {{
      padding: 1px 6px; border-radius: 4px; background: rgba(246, 226, 179, 0.94);
      color: #5c3a00; font-size: 9.5px; font-weight: 800; border: 1px dashed #9a6400;
    }}
    .desk-notebook.is-preview {{
      outline: 2px dashed rgba(246, 226, 179, 0.85); outline-offset: -6px;
    }}
    .desk-mini-open-hint {{
      position: absolute; bottom: -26px; left: 50%; transform: translateX(-50%);
      white-space: nowrap; font-size: 10.5px; font-weight: 800;
      padding: 2px 9px; border-radius: 999px;
      background: var(--ink); color: var(--paper);
      opacity: 0; pointer-events: none; transition: opacity 0.16s;
      box-shadow: var(--shadow-sm);
    }}
    .desk-item:hover .desk-mini-open-hint {{ opacity: 1; }}

    /* =====================================================================
       SCENE 2: STUDY ROOM — TRULY-3D DRAGGABLE OAK BOOKSHELF
       ===================================================================== */
    .lib-layout {{
      display: grid;
      grid-template-columns: 266px minmax(0, 1fr);
      gap: 28px;
      align-items: start;
    }}
    .lib-aside {{ display: flex; flex-direction: column; gap: 18px; }}
    .lib-card {{
      background: var(--paper); border: 1px solid var(--border); border-radius: 16px;
      padding: 16px 16px; box-shadow: var(--shadow-sm);
    }}
    .lib-stats-grid {{ display: grid; grid-template-columns: repeat(2, 1fr); gap: 8px; margin-top: 8px; }}
    .dn-item {{ background: var(--paper-2); border-radius: 9px; padding: 7px 9px; }}
    .dn-num {{ font-size: 16.5px; font-weight: 800; color: var(--ink); font-variant-numeric: tabular-nums; line-height: 1.2; }}
    .dn-lbl {{ font-size: 10.5px; color: var(--ink-3); }}

    .shelf-stage {{ min-width: 0; }}
    .shelf-toolbar {{
      display: flex; flex-wrap: wrap; align-items: center; justify-content: space-between;
      gap: 10px; margin-bottom: 14px;
    }}
    .cat-pills {{ display: flex; flex-wrap: wrap; align-items: center; gap: 6px; }}
    .chip {{
      border: 1px solid var(--border-strong); background: var(--paper); color: var(--ink-2);
      font-family: inherit; font-size: 12.2px; font-weight: 700; padding: 5px 11px;
      border-radius: 999px; cursor: pointer; transition: all 0.15s;
    }}
    .chip:hover {{ border-color: var(--ink); color: var(--ink); }}
    .chip.active {{ background: var(--ink); color: var(--paper); border-color: var(--ink); }}
    .shelf-tb-right {{ display: flex; align-items: center; gap: 7px; flex-wrap: wrap; }}
    .filter-input {{
      height: 32px; border: 1px solid var(--border-strong); background: var(--paper); color: var(--ink);
      border-radius: 999px; padding: 0 12px; font-family: inherit; font-size: 12.3px; outline: none; width: 158px;
    }}
    .filter-input:focus {{ border-color: var(--accent); box-shadow: 0 0 0 3px var(--accent-soft); }}
    .view-switch {{
      display: inline-flex; padding: 2px; border-radius: 999px;
      border: 1px solid var(--border-strong); background: var(--paper);
    }}
    .view-switch button {{
      border: none; background: transparent; color: var(--ink-2); font-family: inherit;
      font-size: 11.8px; font-weight: 700; padding: 4px 10px; border-radius: 999px; cursor: pointer;
    }}
    .view-switch button.active {{ background: var(--accent-warm-soft); color: var(--accent-warm); }}

    /* Multi-Tier Truly-3D Oak Bookshelves */
    .bookshelf-stack {{
      display: flex; flex-direction: column; gap: 36px;
      padding: 6px 4px 18px;
    }}
    .shelf-unit {{
      position: relative;
      display: flex; flex-direction: column;
    }}
    .shelf-books-row {{
      position: relative; z-index: 2;
      display: flex; align-items: flex-end; justify-content: flex-start;
      gap: 20px;
      min-height: 254px;
      padding: 48px 28px 0;
      perspective: 1150px;
      perspective-origin: 42% -8%;
      overflow-x: visible;
    }}
    .shelf-unit.is-drop-target .shelf-plank {{
      box-shadow: 0 0 0 2px var(--accent-warm), var(--wood-shadow);
    }}
    .shelf-plank {{
      position: relative; z-index: 1; margin-top: -1px;
      height: 24px; border-radius: 4px 4px 7px 7px;
      background:
        repeating-linear-gradient(90deg, rgba(130, 96, 58, 0.065) 0px, rgba(130, 96, 58, 0.065) 2px, transparent 2px, transparent 16px),
        linear-gradient(180deg, var(--wood-top) 0%, var(--wood-top) 26%, var(--wood-front) 26%, var(--wood-front-2) 86%, var(--wood-edge) 100%);
      box-shadow: var(--wood-shadow);
      transition: box-shadow 0.16s ease;
    }}
    .shelf-plank::before {{
      content: ""; position: absolute; left: 10px; right: 10px; top: 0; height: 2px;
      background: rgba(255, 250, 238, 0.42); pointer-events: none;
    }}
    /* Drop Slot Indicator Bar */
    .drop-slot-indicator {{
      flex: 0 0 5px; height: 196px; border-radius: 999px;
      background: var(--accent-warm);
      box-shadow: 0 0 12px var(--accent-warm);
      align-self: flex-end; margin-bottom: 4px;
      pointer-events: none;
    }}

    /* Generic Draggable Shelf Slot Item */
    .shelf-draggable {{
      position: relative;
      display: flex; align-items: flex-end;
      cursor: grab;
      user-select: none; -webkit-user-select: none;
      touch-action: none;
      flex-shrink: 0;
      transition: transform 0.28s cubic-bezier(0.22, 0.92, 0.28, 1), opacity 0.18s ease;
    }}
    .shelf-draggable.is-drag-src {{ opacity: 0.28; transform: scale(0.96); }}

    /* Floating Ghost Clone while dragging on shelf */
    .shelf-drag-ghost {{
      position: fixed; z-index: 200; pointer-events: none;
      transform: translate(-50%, -58%) scale(1.06) rotate(-4deg);
      filter: drop-shadow(0 26px 32px rgba(36, 24, 12, 0.36));
      opacity: 0.94;
    }}

    /* ===== TRULY 3D Multi-Face Upright Book (Spine + Right Side + Top Pages + Contact Shadow) ===== */
    .book-3d {{
      --book-c: #3d5a80;
      --book-h: 206px;
      --book-w: 62px;
      --book-d: 28px;
      position: relative;
      width: var(--book-w);
      height: var(--book-h);
      margin-right: 22px;
      border: none; padding: 0; background: transparent;
      cursor: grab;
      transform-style: preserve-3d;
      transform-origin: bottom center;
      transform: rotateY(-25deg) rotateX(-5deg);
      transition: transform 0.32s cubic-bezier(0.22, 0.92, 0.28, 1), filter 0.24s ease;
      outline: none;
    }}
    /* Grounded contact shadow on oak plank */
    .book-3d::after {{
      content: ""; position: absolute; left: -4px; right: -26px; bottom: -5px; height: 11px;
      background: radial-gradient(ellipse at 46% 50%, rgba(44, 28, 14, 0.46) 0%, rgba(44, 28, 14, 0.16) 55%, transparent 82%);
      transform: translateZ(-12px);
      pointer-events: none;
    }}
    .shelf-draggable:hover .book-3d,
    .book-3d:focus-visible {{
      transform: translateY(-12px) translateZ(24px) rotateY(-34deg) rotateX(-7deg) rotateZ(-1deg);
    }}
    .book-3d.is-pulled {{
      transform: translateY(-20px) translateZ(36px) rotateY(-38deg) rotateX(-7deg) scale(1.04);
    }}
    /* Face 1: Rounded Morandi Cloth Spine */
    .book-spine {{
      position: relative;
      width: 100%; height: 100%;
      border-radius: 5px 2px 2px 4px;
      background:
        linear-gradient(90deg, rgba(255,250,240,0.28) 0%, rgba(255,250,240,0.08) 20%, rgba(240,232,216,0.06) 48%, rgba(0,0,0,0.26) 100%),
        var(--book-c);
      filter: saturate(0.80) brightness(0.97);
      color: #fdf9f2;
      box-shadow:
        -3px 4px 10px rgba(36, 24, 14, 0.20),
        inset 0 1px 0 rgba(255,255,255,0.28);
      display: flex; flex-direction: column; align-items: center; justify-content: space-between;
      padding: 13px 6px 11px;
      backface-visibility: hidden;
    }}
    /* Gold foil raised bands */
    .book-spine::before, .book-spine::after {{
      content: ""; width: 74%; height: 2px;
      background: linear-gradient(90deg, rgba(247,229,188,0.35), rgba(252,238,200,0.78), rgba(247,229,188,0.35));
      border-radius: 2px; flex-shrink: 0;
    }}
    /* Face 2: Angled Right Side Cover + Cream Page Edges (ALWAYS VISIBLE AT REST!) */
    .book-side {{
      position: absolute;
      top: 0; left: calc(100% - 1px);
      width: var(--book-d); height: 100%;
      transform-origin: left center;
      transform: rotateY(90deg);
      border-radius: 0 3px 3px 0;
      /* Hardcover darker top/bottom/front lip framing cream ruled page edges */
      background:
        linear-gradient(90deg, rgba(0,0,0,0.16) 0%, rgba(255,252,244,0) 22%, rgba(0,0,0,0.08) 100%),
        repeating-linear-gradient(90deg, #f8f2e6 0px, #f8f2e6 2px, #dfd2be 2px, #dfd2be 3.2px);
      border-top: 4px solid color-mix(in srgb, var(--book-c) 72%, #1a1410);
      border-bottom: 4px solid color-mix(in srgb, var(--book-c) 72%, #1a1410);
      border-right: 3px solid color-mix(in srgb, var(--book-c) 68%, #1a1410);
      box-shadow: inset 2px 0 5px rgba(0,0,0,0.22);
      pointer-events: none;
    }}
    /* Face 3: Skewed Top Page Block */
    .book-top-pages {{
      position: absolute;
      left: 2px; top: calc(var(--book-d) * -1 + 1px);
      width: calc(100% - 2px); height: var(--book-d);
      transform-origin: bottom center;
      transform: rotateX(90deg);
      background:
        linear-gradient(180deg, rgba(0,0,0,0.14) 0%, transparent 45%),
        repeating-linear-gradient(0deg, #f9f4ea 0px, #f9f4ea 2px, #e3d7c4 2px, #e3d7c4 3px);
      border-left: 3px solid color-mix(in srgb, var(--book-c) 75%, #2a2018);
      border-right: 3px solid color-mix(in srgb, var(--book-c) 75%, #2a2018);
      border-top: 2px solid color-mix(in srgb, var(--book-c) 70%, #2a2018);
      box-shadow: inset 0 0 4px rgba(0,0,0,0.12);
      pointer-events: none;
    }}
    .book-spine-code {{
      font-family: var(--font-mono); font-size: 9.5px; font-weight: 800; letter-spacing: 0.6px;
      color: rgba(255, 248, 232, 0.88); margin-top: 2px;
    }}
    .book-spine-title {{
      writing-mode: vertical-rl; text-orientation: mixed;
      font-family: var(--font-serif); font-size: 14.5px; font-weight: 700; letter-spacing: 2.2px;
      color: #fffaf0; text-shadow: 0 1px 2px rgba(0,0,0,0.3);
      max-height: 118px; overflow: hidden; flex: 1;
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
    .book-prog-strip i {{ display: block; height: 100%; border-radius: 999px; background: #f6e2b3; transition: width 0.4s ease; }}
    .book-caption {{
      position: absolute; left: 50%; top: -36px; transform: translateX(-50%);
      white-space: nowrap; font-size: 11px; font-weight: 800;
      padding: 3px 9px; border-radius: 999px;
      background: var(--ink); color: var(--paper);
      opacity: 0; pointer-events: none; transition: opacity 0.16s, transform 0.16s;
      box-shadow: var(--shadow-sm); z-index: 20;
    }}
    .shelf-draggable:hover .book-caption {{ opacity: 1; transform: translateX(-50%) translateY(-2px); }}
    .book-3d.is-preview .book-spine {{ outline: 1.5px dashed #f6e2b3; outline-offset: -4px; }}
    .book-preview-tag {{
      font-size: 9px; font-weight: 800; padding: 1px 4px; border-radius: 4px;
      background: rgba(246, 226, 179, 0.94); color: #5c3a00; margin-bottom: 2px;
    }}

    /* ===== Interactive Draggable Shelf Props (Truly 3D!) ===== */
    .prop-book {{
      --book-c: #8d9f87;
      --book-h: 164px;
      --book-w: 36px;
      --book-d: 24px;
      position: relative; width: var(--book-w); height: var(--book-h); margin-right: 14px;
      transform-style: preserve-3d; transform: rotateY(-24deg) rotateX(-5deg);
      transition: transform 0.28s ease;
    }}
    .shelf-draggable:hover .prop-book {{ transform: translateY(-6px) rotateY(-32deg) rotateX(-6deg); }}
    .prop-book.is-leaning {{ transform: rotateZ(8deg) rotateY(-24deg) rotateX(-5deg); transform-origin: bottom left; margin-right: 22px; }}
    .shelf-draggable:hover .prop-book.is-leaning {{ transform: translateY(-4px) rotateZ(4deg) rotateY(-32deg) rotateX(-6deg); }}
    .prop-book .book-spine {{ padding: 10px 3px; }}
    .prop-book .book-spine-title {{ font-size: 11px; letter-spacing: 1.5px; opacity: 0.85; }}

    /* Horizontal Stacked Resting Notebooks Prop */
    .prop-stack {{
      position: relative; width: 108px; height: 56px;
      display: flex; flex-direction: column; justify-content: flex-end; align-items: center;
      filter: drop-shadow(0 6px 8px rgba(46, 30, 14, 0.24));
    }}
    .h-book {{
      position: relative; height: 22px; border-radius: 4px 2px 2px 4px;
      display: flex; align-items: center; justify-content: center;
      font-family: var(--font-serif); font-size: 10px; font-weight: 700; color: #fffaf0;
      letter-spacing: 1px;
      box-shadow: inset 0 2px 0 rgba(255,255,255,0.22), inset 0 -2px 0 rgba(0,0,0,0.18);
    }}
    .h-book::after {{
      content: ""; position: absolute; right: 2px; top: 3px; bottom: 3px; width: 8px;
      background: repeating-linear-gradient(180deg, #f8f2e6 0px, #f8f2e6 2px, #dfd2be 2px, #dfd2be 3.2px);
      border-radius: 1px;
    }}
    .h-book.hb1 {{ width: 102px; background: linear-gradient(180deg, #98a993, #778a72); }}
    .h-book.hb2 {{ width: 88px; background: linear-gradient(180deg, #cfa988, #a98260); margin-bottom: -1px; transform: translateX(-4px); }}

    /* Mini Terracotta Succulent Plant Prop */
    .prop-plant {{
      position: relative; width: 68px; height: 92px; display: flex; align-items: flex-end; justify-content: center;
      filter: drop-shadow(0 7px 10px rgba(44, 28, 14, 0.22));
    }}
    /* Flippable Wooden Hourglass Prop */
    .prop-hourglass {{
      position: relative; width: 54px; height: 94px; display: flex; align-items: flex-end; justify-content: center;
      filter: drop-shadow(0 7px 10px rgba(44, 28, 14, 0.24));
    }}
    .prop-hourglass svg {{ transition: transform 0.65s cubic-bezier(0.32, 0.9, 0.3, 1.15); transform-origin: center 50%; }}
    .prop-hourglass.is-flipped svg {{ transform: rotate(180deg); }}
    /* Clickable Mini Shelf Lamp Prop (toggles dark/light mode!) */
    .prop-lamp {{
      position: relative; width: 76px; height: 118px; display: flex; align-items: flex-end; justify-content: center;
      filter: drop-shadow(0 8px 12px rgba(44, 28, 14, 0.26));
    }}
    /* Smooth circular halo that travels WITH the lamp wherever it is dragged */
    .prop-lamp::before {{
      content: ""; position: absolute; left: 50%; top: 34px; width: 220px; height: 220px;
      transform: translate(-50%, -50%); border-radius: 50%; pointer-events: none; z-index: -1;
      background: radial-gradient(circle, rgba(255, 212, 126, 0.42) 0%, rgba(255, 198, 102, 0.14) 38%, transparent 72%);
      opacity: 0; transition: opacity 0.3s ease;
    }}
    [data-mode="dark"] .prop-lamp::before {{ opacity: 1; }}
    .lamp-shade-glow {{ opacity: 0; transition: opacity 0.25s ease; }}
    [data-mode="dark"] .lamp-shade-glow {{ opacity: 1; }}
    [data-mode="dark"] .lamp-shade-body {{ fill: #f5cf82; }}

    /* + Add New Notebook Slot on Shelf */
    .add-book-slot {{
      flex: 0 0 112px; height: 168px; margin-left: auto;
      border: 1.8px dashed var(--border-strong); border-radius: 10px 10px 3px 3px;
      background: color-mix(in srgb, var(--paper) 64%, transparent);
      color: var(--ink-3); font-family: inherit; font-size: 12px; font-weight: 700;
      display: flex; flex-direction: column; align-items: center; justify-content: center; gap: 6px;
      cursor: pointer; transition: all 0.16s;
    }}
    .add-book-slot:hover {{
      border-color: var(--accent-warm); color: var(--accent-warm);
      background: var(--paper); transform: translateY(-4px);
    }}
    .shelf-hint {{ margin-top: 6px; font-size: 12px; color: var(--ink-3); text-align: center; }}

    /* Optional Compact List View */
    .course-list {{ display: flex; flex-direction: column; gap: 10px; }}
    .list-row {{
      background: var(--paper); border: 1px solid var(--border);
      border-left: 5px solid var(--row-c, var(--accent));
      border-radius: 13px; padding: 13px 16px; box-shadow: var(--shadow-sm);
      display: flex; align-items: center; justify-content: space-between; gap: 14px; flex-wrap: wrap;
    }}
    .list-row.is-preview {{ border-style: dashed; border-color: #b45309; border-left-style: solid; }}
    .list-main {{ flex: 1 1 260px; min-width: 0; }}
    .list-title {{ font-family: var(--font-serif); font-size: 16.5px; font-weight: 800; color: var(--ink); margin: 0 0 3px; }}
    .list-meta {{ font-size: 12px; color: var(--ink-3); display: flex; gap: 8px; flex-wrap: wrap; }}
    .list-prog {{ flex: 0 0 150px; }}
    .lp-track {{ height: 6px; background: var(--paper-edge); border-radius: 999px; overflow: hidden; margin-top: 4px; }}
    .lp-fill {{ height: 100%; background: var(--row-c, var(--accent)); border-radius: 999px; }}
    .list-actions {{ display: inline-flex; gap: 7px; flex-wrap: wrap; }}
    .c-preview-badge {{
      font-size: 11px; font-weight: 800; padding: 1px 7px; border-radius: 999px;
      background: #fef6e4; color: #b45309; border: 1px dashed #b45309;
    }}
    [data-mode="dark"] .c-preview-badge {{ background: rgba(224, 175, 104, 0.16); color: #f6d594; border-color: #e0af68; }}

    /* ===== Scheme 5 Bi-Fold Minimalist Open Book Spread Modal (FLIP + Real 3D Cover Hinge) ===== */
    .modal-backdrop {{
      display: none; position: fixed; inset: 0; z-index: 120;
      background: rgba(38, 30, 22, 0.44); backdrop-filter: blur(5px);
      align-items: center; justify-content: center; padding: 20px 14px;
    }}
    .modal-backdrop.open {{ display: flex; }}
    .modal-backdrop.align-top {{ align-items: flex-start; padding-top: 10vh; }}

    .modal-backdrop.book-modal-bg {{
      display: flex;
      visibility: hidden; opacity: 0; pointer-events: none;
      transition: opacity 0.34s ease, visibility 0.34s ease;
    }}
    .modal-backdrop.book-modal-bg.open {{
      visibility: visible; opacity: 1; pointer-events: auto;
    }}
    .modal-backdrop.book-modal-bg.is-closing {{
      opacity: 0; pointer-events: none;
    }}
    .folio-stage {{
      perspective: 1600px;
      display: flex; align-items: center; justify-content: center;
      width: 100%; height: 100%; pointer-events: none;
    }}
    .folio-book {{
      position: relative; pointer-events: auto;
      width: min(830px, 96vw); max-height: 86vh;
      display: grid; grid-template-columns: 1fr 1fr;
      background: var(--paper); border: 1px solid var(--border-strong); border-radius: 14px;
      box-shadow: 0 32px 72px rgba(30, 20, 12, 0.30), 0 0 0 1px rgba(255,255,255,0.4) inset;
      transform-style: preserve-3d;
      transform-origin: center center;
      will-change: transform, opacity;
      transition: transform 0.44s cubic-bezier(0.22, 1, 0.36, 1), opacity 0.30s ease;
    }}
    .folio-book.no-trans {{ transition: none !important; }}
    .folio-book.no-trans .folio-cover-leaf {{ transition: none !important; }}
    .folio-cover-leaf {{
      position: absolute; top: 0; right: 0; width: 50%; height: 100%;
      z-index: 6; pointer-events: none;
      border-radius: 0 14px 14px 0;
      transform-origin: left center;
      transform: rotateY(0deg);
      backface-visibility: hidden;
      background:
        radial-gradient(rgba(255,255,255,0.12) 1px, transparent 1px),
        linear-gradient(148deg, rgba(255,252,244,0.16) 0%, transparent 45%, rgba(0,0,0,0.22) 100%),
        var(--book-accent, #4d6b8a);
      background-size: 7px 7px, 100% 100%, 100% 100%;
      box-shadow: inset 12px 0 22px rgba(0,0,0,0.22), 0 10px 26px rgba(0,0,0,0.26);
      display: flex; flex-direction: column; align-items: center; justify-content: center; gap: 14px;
      padding: 28px; color: #fffaf0; opacity: 1;
      transition: transform 0.50s cubic-bezier(0.22, 0.96, 0.32, 1), opacity 0.24s ease 0.18s;
    }}
    .folio-cover-kicker {{ font-family: var(--font-mono); font-size: 11px; font-weight: 800; letter-spacing: 1px; opacity: 0.85; }}
    .folio-cover-label {{
      background: #fbf5e8; color: #2a211a; padding: 18px 22px; border-radius: 3px;
      text-align: center; box-shadow: 0 4px 12px rgba(0,0,0,0.22);
      transform: rotate(-1.2deg);
    }}
    .folio-cover-label h3 {{ margin: 0; font-family: var(--font-serif); font-size: 22px; font-weight: 900; }}
    .folio-cover-label span {{ display: block; margin-top: 5px; font-family: var(--font-mono); font-size: 11px; color: #7a6856; font-weight: 700; }}
    .folio-book.is-unfolded .folio-cover-leaf {{
      transform: rotateY(-176deg);
      opacity: 0;
    }}
    .folio-book.is-folding .folio-cover-leaf {{
      transform: rotateY(0deg);
      opacity: 1;
      transition: transform 0.36s cubic-bezier(0.4, 0, 0.2, 1), opacity 0.16s ease;
    }}
    .folio-book .folio-page {{
      transition: opacity 0.26s ease;
    }}
    .folio-book.is-folding .folio-page {{
      opacity: 0.22;
    }}
    .folio-book::before {{
      content: ""; position: absolute; top: 0; bottom: 0; left: 50%; width: 32px;
      transform: translateX(-50%); pointer-events: none; z-index: 2;
      background: linear-gradient(90deg, transparent, rgba(50, 36, 22, 0.08) 46%, rgba(50, 36, 22, 0.14) 50%, rgba(50, 36, 22, 0.06) 56%, transparent);
    }}
    .washi-tape {{
      position: absolute; top: 8px; right: -12px; width: 78px; height: 20px; z-index: 5;
      background: var(--washi); transform: rotate(34deg); pointer-events: none;
      box-shadow: 0 1px 3px rgba(0,0,0,0.08);
      border-left: 1px dashed rgba(255,255,255,0.5); border-right: 1px dashed rgba(255,255,255,0.5);
    }}
    .folio-page {{ padding: 28px 30px; overflow-y: auto; max-height: 86vh; display: flex; flex-direction: column; gap: 14px; border-radius: 14px; }}
    .folio-left {{ background: var(--paper); border-top-right-radius: 0; border-bottom-right-radius: 0; }}
    .folio-right {{ background: linear-gradient(135deg, var(--paper) 0%, var(--paper-2) 100%); border-top-left-radius: 0; border-bottom-left-radius: 0; }}
    .folio-kicker-row {{
      display: flex; align-items: center; justify-content: space-between; gap: 8px;
      font-family: var(--font-mono); font-size: 11px; font-weight: 700; color: var(--ink-3);
    }}
    .folio-title {{ margin: 0; font-family: var(--font-serif); font-size: 23px; font-weight: 800; line-height: 1.3; color: var(--ink); }}
    .folio-chapters {{ display: flex; flex-direction: column; gap: 5px; }}
    .folio-ch-link {{
      display: flex; align-items: center; gap: 8px; padding: 6px 8px;
      border-radius: 7px; border-bottom: 1px solid var(--border);
      text-decoration: none; color: var(--ink-2); font-size: 12.8px; font-weight: 600;
      transition: background 0.14s, color 0.14s, padding-left 0.14s;
    }}
    .folio-ch-link:hover {{ background: var(--paper-2); color: var(--ink); padding-left: 12px; }}
    .folio-ch-idx {{ font-family: var(--font-mono); font-size: 11px; font-weight: 800; color: var(--book-accent, var(--accent)); flex-shrink: 0; }}
    .folio-ring-row {{ display: flex; align-items: center; gap: 12px; margin-top: auto; padding-top: 8px; }}
    .folio-ring-wrap {{ position: relative; width: 64px; height: 64px; flex-shrink: 0; display: grid; place-items: center; }}
    .folio-ring-svg {{ width: 64px; height: 64px; transform: rotate(-90deg); }}
    .f-ring-bg {{ fill: none; stroke: var(--paper-edge); stroke-width: 6; }}
    .f-ring-fg {{ fill: none; stroke: var(--book-accent, var(--ok)); stroke-width: 6; stroke-linecap: round; }}
    .folio-ring-pct {{ position: absolute; font-size: 13px; font-weight: 800; color: var(--ink); }}
    .folio-section-label {{ font-size: 11.5px; font-weight: 800; letter-spacing: 0.8px; color: var(--ink-3); text-transform: uppercase; }}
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
    .folio-branch-link {{ text-align: center; font-size: 12px; color: var(--ink-3); text-decoration: underline; text-underline-offset: 2px; margin-top: 2px; }}

    /* Standard Modals */
    .modal-box {{
      width: min(600px, 100%); max-height: 82vh; overflow-y: auto;
      background: var(--paper); border: 1px solid var(--border-strong);
      border-radius: 16px; box-shadow: var(--shadow-lg); padding: 20px 22px;
    }}
    .cmd-box {{ padding: 0; overflow: hidden; display: flex; flex-direction: column; }}
    .cmd-input-row {{ display: flex; align-items: center; gap: 10px; padding: 13px 16px; border-bottom: 1px solid var(--border); }}
    .cmd-input {{ flex: 1; border: none; background: transparent; color: var(--ink); outline: none; font-family: inherit; font-size: 15px; font-weight: 600; }}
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
    .admin-mode-grid {{ display: grid; grid-template-columns: repeat(2, minmax(0, 1fr)); gap: 10px; margin-top: 10px; }}
    .admin-mode-card {{
      border: 1.5px solid var(--border-strong); background: var(--paper-2); border-radius: 12px;
      padding: 12px; cursor: pointer; text-align: left; font-family: inherit; color: var(--ink);
    }}
    .admin-mode-card.active {{ border-color: var(--accent); background: var(--accent-soft); }}
    .admin-mode-card strong {{ display: block; font-size: 14px; margin-bottom: 4px; }}
    .admin-mode-card span {{ font-size: 12px; color: var(--ink-2); line-height: 1.45; }}

    footer {{
      margin-top: 26px; border-top: 1px solid var(--border); padding-top: 15px;
      color: var(--ink-3); font-size: 12px; display: flex; justify-content: space-between; flex-wrap: wrap; gap: 8px;
    }}
    footer a {{ color: var(--ink-2); text-decoration: underline; text-underline-offset: 2px; }}

    .toast {{
      position: fixed; left: 50%; bottom: 26px; transform: translateX(-50%) translateY(16px);
      z-index: 220; background: var(--ink); color: var(--paper);
      padding: 9px 18px; border-radius: 999px; font-size: 13px; font-weight: 700;
      opacity: 0; pointer-events: none; transition: opacity 0.2s, transform 0.2s;
      box-shadow: var(--shadow-lg);
    }}
    .toast.show {{ opacity: 1; transform: translateX(-50%) translateY(0); }}

    /* Responsive Mobile/Tablet Adjustments */
    @media (max-width: 1020px) {{
      .topbar-inner {{ grid-template-columns: auto auto auto; row-gap: 8px; padding: 10px 14px; }}
      .cmd-trigger {{ grid-column: 1 / -1; max-width: none; order: 3; }}
      .lib-layout {{ grid-template-columns: 1fr; gap: 18px; }}
      .lib-aside {{ display: grid; grid-template-columns: repeat(auto-fit, minmax(220px, 1fr)); gap: 12px; }}
    }}
    @media (max-width: 860px) {{
      .hide-xs {{ display: none; }}
      .brand-title {{ font-size: 15.5px; }}
      .brand-sub {{ display: none; }}
      .scene-switch button {{ padding: 5px 10px; font-size: 12px; }}
      .desk-canvas {{
        min-height: 0; padding: 66px 14px 26px;
        display: flex; flex-wrap: wrap; justify-content: center; gap: 22px; align-items: center;
      }}
      .desk-item {{ position: relative; left: auto; top: auto; transform: rotate(var(--rot, 0deg)) !important; }}
      .desk-brand-stamp {{ left: 16px; top: 14px; }}
      .desk-brand-stamp h1 {{ font-size: 20px; }}
      .shelf-books-row {{ overflow-x: auto; padding: 44px 18px 0; }}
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
  <div class="sunlit-backdrop" aria-hidden="true">
    <div class="window-shadow" id="windowShadow"></div>
    <div class="cursor-sunbeam" id="cursorSunbeam"></div>
    <canvas class="ambient-canvas" id="ambientCanvas"></canvas>
  </div>

  <header class="topbar">
    <div class="topbar-inner">
      <a class="brand" href="./">
        <span class="brand-icon" aria-hidden="true">
          <svg width="22" height="22" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.9" stroke-linecap="round" stroke-linejoin="round">
            <path d="M2 5.5A2.5 2.5 0 0 1 4.5 3H12v17H4.5A2.5 2.5 0 0 0 2 22z"/>
            <path d="M22 5.5A2.5 2.5 0 0 0 19.5 3H12v17h7.5A2.5 2.5 0 0 1 22 22z"/>
          </svg>
        </span>
        <span class="brand-text">
          <span class="brand-title">TGU 自动化 · 科学抱佛脚</span>
          <span class="brand-sub">TGU Automation · Cram Studio</span>
        </span>
      </a>

      <nav class="scene-switch" id="sceneSwitch" aria-label="场景切换">
        <button type="button" data-scene="desk" class="active">🛋️ 书桌封面</button>
        <button type="button" data-scene="library">📚 藏书书房</button>
      </nav>

      <button type="button" class="cmd-trigger" id="openCmdBtn" aria-label="搜索全站知识点">
        <span class="cmd-trigger-left">🔍 <span id="cmdPlaceholder">搜索书桌、书架或全站知识点...</span></span>
        <span class="kbd">Ctrl K</span>
      </button>

      <div class="top-actions">
        <button type="button" class="btn" id="openBackupBtn" title="一键导出或恢复全站本地笔记">📦 <span class="hide-xs">全站备份</span></button>
        <button type="button" class="btn btn-icon" id="dayNightBtn" title="切换日间暖光 / 夜间胡桃木模式">🌙</button>
        <a class="btn btn-ghost hide-xs" href="{REPO_URL}" target="_blank" rel="noopener">GitHub ↗</a>
      </div>
    </div>
  </header>

  <main class="stage-wrap">
    <!-- Admin Testing Preview Mode Banner -->
    <div class="preview-banner" id="previewBanner">
      <span>🧪 当前为管理员测试预览模式（包含尚未公开的测试课程，普通访客仅可见已公开课程）</span>
      <div style="display:inline-flex;gap:8px;flex-wrap:wrap;">
        <button type="button" class="btn btn-sm" id="copyPreviewUrlBtn">🔗 复制测试链接</button>
        <button type="button" class="btn btn-sm" id="exitPreviewBtn">🌐 退出预览</button>
      </div>
    </div>

    <!-- ===============================================================
         SCENE 1: COZY STUDY DESK COVER (SCHEME 3)
         =============================================================== -->
    <section class="scene-view active" id="viewDesk" aria-label="书桌封面">
      <div class="desk-toolbar">
        <span class="desk-hint">🖱️ 书本、木鱼、便利贴与多场倒计时均可拖拽 · 点击木鱼攒功德 · 鼠标移动背景灵动响应</span>
        <div class="desk-tb-actions">
          <button type="button" class="btn btn-sm" id="resetDeskBtn">↺ 整理桌面</button>
          <button type="button" class="btn btn-sm btn-espresso" data-goto-scene="library">📚 走进藏书书房 →</button>
        </div>
      </div>
      <div class="desk-canvas" id="deskCanvas">
        <div class="desk-linen-runner" aria-hidden="true"></div>
        <div class="desk-sun-shafts" aria-hidden="true"></div>
        <div class="desk-brand-stamp" aria-hidden="true">
          <div class="dbs-kicker">TGU AUTOMATION · CRAM STUDIO</div>
          <h1>科学抱佛脚 · 考前书桌</h1>
        </div>
        <div id="deskItemsMount"></div>
      </div>
    </section>

    <!-- ===============================================================
         SCENE 2: STUDY ROOM — TRULY-3D DRAGGABLE BOOKSHELF
         =============================================================== -->
    <section class="scene-view" id="viewLibrary" aria-label="藏书书房">
      <div class="lib-layout">
        <aside class="lib-aside" aria-label="书房侧边概览">
          <div class="lib-card" id="libSummaryCard">
            <div style="display:flex;align-items:center;justify-content:space-between;gap:8px;">
              <strong style="font-family:var(--font-serif);font-size:15px;">书房藏书概览</strong>
              <a href="{SKILL_URL}" target="_blank" rel="noopener" style="font-size:11px;color:var(--accent);text-decoration:none;">Skill 规范 ↗</a>
            </div>
            <div class="lib-stats-grid">
              <div class="dn-item"><div class="dn-num" id="kpiCourses">0</div><div class="dn-lbl">科目 / 专题</div></div>
              <div class="dn-item"><div class="dn-num" id="kpiCards">0</div><div class="dn-lbl">考点卡片</div></div>
              <div class="dn-item"><div class="dn-num" id="kpiQuizzes">0</div><div class="dn-lbl">题库题目</div></div>
              <div class="dn-item"><div class="dn-num" id="kpiFlash">0</div><div class="dn-lbl">3D 闪卡</div></div>
            </div>
          </div>

          <div class="lib-card" style="display:flex;flex-direction:column;gap:10px;">
            <div style="display:flex;align-items:center;justify-content:space-between;">
              <strong style="font-family:var(--font-serif);font-size:15px;">复习进度速览</strong>
              <span class="kbd" id="libPctBadge">0%</span>
            </div>
            <div style="height:8px;border-radius:999px;background:var(--paper-edge);overflow:hidden;">
              <div id="libProgBar" style="height:100%;width:0%;background:var(--accent-warm);border-radius:999px;transition:width 0.4s ease;"></div>
            </div>
            <div id="libMasteredText" style="font-size:12px;color:var(--ink-2);font-weight:600;">已掌握 0 / 0 张考点</div>
            <div style="display:flex;gap:6px;flex-wrap:wrap;font-size:11.5px;font-weight:700;color:var(--ink-2);">
              <span style="background:var(--paper-2);border:1px solid var(--border);border-radius:999px;padding:2px 9px;" id="libWrongPill">📕 错题 0</span>
              <span style="background:var(--paper-2);border:1px solid var(--border);border-radius:999px;padding:2px 9px;" id="libStarPill">⭐ 收藏 0</span>
            </div>
            <a class="btn btn-espresso" id="libContinueBtn" href="./" style="width:100%;">▶ 继续上次复习</a>
            <button type="button" class="btn btn-sm" id="libOpenExamBtn" style="width:100%;">⏳ 管理考试倒计时</button>
          </div>

          <div class="lib-card" style="font-size:12px;color:var(--ink-2);line-height:1.6;">
            <div style="font-weight:800;color:var(--ink);margin-bottom:4px;">✨ 书架小彩蛋</div>
            <div>· 任意书本或摆件均可<strong>按住拖拽</strong>跨层摆放，位置自动保存</div>
            <div>· 点击<strong>沙漏</strong>可翻转开启 25 分钟专注提示</div>
            <div>· 点击<strong>小台灯</strong>一键切换日间暖光 / 夜间胡桃木模式</div>
          </div>
        </aside>

        <div class="shelf-stage">
          <div class="shelf-toolbar">
            <div class="cat-pills" id="catPills"></div>
            <div class="shelf-tb-right">
              <input type="search" class="filter-input" id="courseFilterInput" placeholder="筛书名 / 关键词..." />
              <div class="view-switch" role="group" aria-label="陈列方式">
                <button type="button" data-view="shelf" class="active">📚 书架</button>
                <button type="button" data-view="list">☰ 清单</button>
              </div>
              <button type="button" class="btn btn-sm" id="resetShelfBtn" title="恢复默认两层书架摆放">↺ 重置书架</button>
            </div>
          </div>

          <div id="bookshelfMount"></div>
          <div class="shelf-hint" id="shelfHint">按住任意立体书本或摆件可跨层拖拽摆放 · 单击书本摊开折页查看章节与进度</div>
        </div>
      </div>
    </section>

    <footer>
      <div style="display:flex;align-items:center;gap:10px;flex-wrap:wrap;">
        <span>📦 <a href="{REPO_URL}" target="_blank" rel="noopener">Luminescence114/TGU_AUTOMATION_Speedrun</a> · 免登录公开访问 · 单文件离线可用</span>
        <button type="button" class="btn btn-sm btn-ghost" id="openAdminModalBtn" title="切换公开视角 / 管理员测试预览（Ctrl+Shift+D）">🔒 管理员预览</button>
      </div>
      <div>💡 微信 / QQ 内打开时建议「在浏览器中打开」，以免内置 WebView 清理缓存丢失本地进度</div>
    </footer>
  </main>

  <!-- Scheme 5 Bi-Fold Minimalist Open Book Spread Modal -->
  <div class="modal-backdrop book-modal-bg" id="bookModal" role="dialog" aria-modal="true" aria-label="课程笔记预览折页">
    <div class="folio-stage" id="folioStage">
      <div class="folio-book" id="folioBook">
        <div class="washi-tape" aria-hidden="true"></div>
        <div class="folio-page folio-left" id="folioLeft"></div>
        <div class="folio-page folio-right" id="folioRight"></div>
        <div class="folio-cover-leaf" id="folioCoverLeaf" aria-hidden="true"></div>
      </div>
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
      <p style="margin:0 0 12px;font-size:13px;color:var(--ink-2);">同域名下每本笔记的进度、高亮、批注、错题本，以及你的<strong>书桌布局、便签内容、书架摆放与考试日程</strong>可一键导出为单个 <code>.json</code>。</p>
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
      <p style="margin:0 0 10px;font-size:12.2px;color:var(--ink-2);background:var(--paper-2);border:1px solid var(--border);border-radius:9px;padding:7px 10px;">💡 提示：添加多场考试后，考前书桌会自动<strong>展开多个可拖拽的迷你倒计时台历</strong>（也可在主台历右上角一键收合 / 展开）。</p>
      <div id="examManageList"></div>
    </div>
  </div>

  <!-- Add New Note Guide Modal -->
  <div class="modal-backdrop align-top" id="addGuideModal" role="dialog" aria-modal="true" aria-label="放入新笔记指南">
    <div class="modal-box">
      <div class="modal-head">
        <h3>＋ 在书桌 / 书架放入一本新笔记</h3>
        <button type="button" class="btn btn-sm" id="closeAddGuideBtn">✕</button>
      </div>
      <p style="margin:0 0 10px;font-size:13.2px;color:var(--ink-2);">只需在仓库 <code>main</code> 分支的 <code>courses.json</code> 追加一条配置并推送，GitHub Actions 就会自动把新书摆上书桌与立体书架，并纳入全站跨课搜索：</p>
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
        标记为 <code>preview</code> 的课程默认对普通访客<strong>隐藏</strong>（书桌、书架、统计、备份与公开 <code>SEARCH_INDEX</code> 均不含其明文内容），并支持本地口令 <strong>AES-256-GCM 加密托管</strong>（口令仅存本地，永不上传至 GitHub）。
      </p>
      <div class="admin-mode-grid">
        <button type="button" class="admin-mode-card" id="modePublicBtn">
          <strong>🌐 公开模式（默认）</strong>
          <span>普通访客视角，仅展示已完成验收的公开课程。</span>
        </button>
        <button type="button" class="admin-mode-card" id="modePreviewBtn">
          <strong>🧪 测试预览模式</strong>
          <span>包含所有 <code>preview</code> 阶段的新课程（书脊/封面虚线标注测试中）。</span>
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
  const MORANDI_FALLBACKS = ["#4e6a87", "#9a5458", "#5f7a61", "#b08952", "#6b6e8a", "#527c7a", "#8e6c62"];
  const DEFAULT_STICKY = "考前抱佛脚清单：\\n· 先过高频必考卡片\\n· 错题本清零再上场\\n· 拖拽书本定制你的书桌";
  const CHEER_QUOTES = [
    "☕ 续杯成功！科学抱佛脚，稳住必过～",
    "🍵 小抿一口，公式和定义全都进脑子啦！",
    "✨ 效率 +10%，今天又是稳过的一天！",
    "💡 记得偶尔站起来活动一下肩颈哦～"
  ];
  const SHELF_PROPS = ["prop:idle-sage", "prop:idle-rose", "prop:idle-stack", "prop:plant", "prop:hourglass", "prop:lamp"];
  const MUYU_BLESSINGS = ["功德 +1", "稳过 +1", "绩点 +0.01", "考点全会 +1", "不挂科 +1", "期末高分 +1"];
  const MINI_CAL_COLORS = ["#4d6b8a", "#5f7a61", "#b07d4f", "#7a6386"];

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
    showToast._t = setTimeout(() => el.classList.remove("show"), 2500);
  }}

  let pState = {{
    mode: "light",
    previewMode: false,
    scene: "desk",
    viewMode: "shelf",
    pinned: [],
    lastVisited: null,
    exams: [],
    deskPositions: {{}},
    deskZ: {{}},
    shelfLayout: null,
    stickyNote: DEFAULT_STICKY,
    meritCount: 0,
    muyuMuted: false,
    muyuAuto: false,
    calExpanded: true
  }};

  let topZ = 10;
  let pulledSlug = null;
  let activeCategory = "all";
  let filterText = "";
  let hourglassFlipped = false;
  let cupQuoteIdx = 0;
  let muyuAudioCtx = null;
  let muyuAutoTimer = null;
  let muyuBlessIdx = 0;
  let activeBookSourceEl = null;
  let bookCloseTimer = null;
  let isClosingBook = false;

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
        if (!["desk", "library"].includes(pState.scene)) pState.scene = "desk";
        if (!["shelf", "list"].includes(pState.viewMode)) pState.viewMode = "shelf";
      }}
    }} catch (e) {{}}
    try {{
      const sp = new URLSearchParams(window.location.search);
      if (sp.get("preview") === "1") {{ pState.previewMode = true; savePortalState(); }}
      else if (sp.get("preview") === "0") {{ pState.previewMode = false; savePortalState(); }}
      if (sp.get("scene") === "library" || sp.get("scene") === "desk") {{ pState.scene = sp.get("scene"); }}
    }} catch (e) {{}}
    if (!Array.isArray(pState.pinned)) pState.pinned = [];
    if (!Array.isArray(pState.exams)) pState.exams = [];
    if (!pState.deskPositions || typeof pState.deskPositions !== "object") pState.deskPositions = {{}};
    if (!pState.deskZ || typeof pState.deskZ !== "object") pState.deskZ = {{}};
    if (typeof pState.stickyNote !== "string") pState.stickyNote = DEFAULT_STICKY;
    pState.meritCount = Math.max(0, Number(pState.meritCount) || 0);
    pState.muyuMuted = !!pState.muyuMuted;
    pState.muyuAuto = !!pState.muyuAuto;
    if (typeof pState.calExpanded !== "boolean") pState.calExpanded = true;
    Object.values(pState.deskZ).forEach(z => {{ if (Number(z) > topZ) topZ = Number(z); }});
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
  function bookColor(c, idx) {{
    // Slightly soften vibrant colors into warm studio Morandi tones
    const preset = {{ icn: "#4d6b8a", xigai: "#9c4e54", ict: "#4c7d78" }};
    if (c.slug && preset[c.slug]) return preset[c.slug];
    return c.accent || MORANDI_FALLBACKS[idx % MORANDI_FALLBACKS.length];
  }}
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

  function applyScene(scene) {{
    const sc = scene === "library" ? "library" : "desk";
    pState.scene = sc;
    $$("#sceneSwitch button").forEach(b => b.classList.toggle("active", b.dataset.scene === sc));
    $("#viewDesk").classList.toggle("active", sc === "desk");
    $("#viewLibrary").classList.toggle("active", sc === "library");
    if (sc === "library") renderShelf();
  }}

  function getSortedExams() {{
    const enriched = pState.exams.map(ex => Object.assign({{}}, ex, {{ d: daysUntil(ex.date) }}));
    const upcoming = enriched.filter(x => x.d !== null && x.d >= 0).sort((a, b) => a.d - b.d);
    const past = enriched.filter(x => x.d === null || x.d < 0).sort((a, b) => String(b.date).localeCompare(String(a.date)));
    return upcoming.concat(past);
  }}
  function getExamSummary() {{
    return getSortedExams()[0] || null;
  }}

  /* =====================================================================
     OFFLINE ELECTRONIC WOODEN FISH (Web Audio API Synth + Merit Counter)
     Inspired by open-source huhao121/cyber-muyu & TongY1n/ui-muyu
     ===================================================================== */
  function playMuyuSound() {{
    if (pState.muyuMuted) return;
    const AC = window.AudioContext || window.webkitAudioContext;
    if (!AC) return;
    try {{
      if (!muyuAudioCtx) muyuAudioCtx = new AC();
      if (muyuAudioCtx.state === "suspended") muyuAudioCtx.resume().catch(() => {{}});
      const ctx = muyuAudioCtx;
      const now = ctx.currentTime;

      // Primary hollow wood resonant knock
      const osc = ctx.createOscillator();
      const bodyFilter = ctx.createBiquadFilter();
      const gain = ctx.createGain();
      osc.type = "sine";
      osc.frequency.setValueAtTime(440, now);
      osc.frequency.exponentialRampToValueAtTime(295, now + 0.075);
      bodyFilter.type = "bandpass";
      bodyFilter.frequency.setValueAtTime(520, now);
      bodyFilter.Q.setValueAtTime(3.2, now);
      gain.gain.setValueAtTime(0.001, now);
      gain.gain.linearRampToValueAtTime(0.55, now + 0.004);
      gain.gain.exponentialRampToValueAtTime(0.001, now + 0.175);
      osc.connect(bodyFilter);
      bodyFilter.connect(gain);
      gain.connect(ctx.destination);
      osc.start(now);
      osc.stop(now + 0.185);

      // Woody overtone ping
      const over = ctx.createOscillator();
      const overGain = ctx.createGain();
      over.type = "triangle";
      over.frequency.setValueAtTime(890, now);
      over.frequency.exponentialRampToValueAtTime(620, now + 0.05);
      overGain.gain.setValueAtTime(0.001, now);
      overGain.gain.linearRampToValueAtTime(0.18, now + 0.003);
      overGain.gain.exponentialRampToValueAtTime(0.001, now + 0.092);
      over.connect(overGain);
      overGain.connect(ctx.destination);
      over.start(now);
      over.stop(now + 0.1);

      // Brief mallet impact transient (16ms filtered noise burst)
      const len = Math.max(1, Math.floor(ctx.sampleRate * 0.016));
      const buf = ctx.createBuffer(1, len, ctx.sampleRate);
      const data = buf.getChannelData(0);
      for (let i = 0; i < len; i++) data[i] = (Math.random() * 2 - 1) * (1 - i / len);
      const noise = ctx.createBufferSource();
      noise.buffer = buf;
      const nFilter = ctx.createBiquadFilter();
      nFilter.type = "bandpass";
      nFilter.frequency.setValueAtTime(1750, now);
      nFilter.Q.setValueAtTime(2.0, now);
      const nGain = ctx.createGain();
      nGain.gain.setValueAtTime(0.28, now);
      nGain.gain.exponentialRampToValueAtTime(0.001, now + 0.016);
      noise.connect(nFilter);
      nFilter.connect(nGain);
      nGain.connect(ctx.destination);
      noise.start(now);
    }} catch (e) {{}}
  }}

  function knockMuyu() {{
    const stage = $("#muyuStage");
    pState.meritCount = (Number(pState.meritCount) || 0) + 1;
    savePortalState();
    const cntEl = $("#muyuCountText");
    if (cntEl) cntEl.textContent = `佛脚 +${{pState.meritCount}}`;
    playMuyuSound();
    if (stage) {{
      stage.classList.remove("is-knocking");
      void stage.offsetWidth;
      stage.classList.add("is-knocking");
      const pop = document.createElement("span");
      pop.className = "muyu-float";
      pop.textContent = MUYU_BLESSINGS[muyuBlessIdx % MUYU_BLESSINGS.length];
      muyuBlessIdx++;
      const jitter = Math.round((Math.random() - 0.5) * 28);
      pop.style.marginLeft = jitter + "px";
      stage.appendChild(pop);
      setTimeout(() => pop.remove(), 860);
    }}
  }}

  function syncMuyuAutoTimer() {{
    if (muyuAutoTimer) {{ clearInterval(muyuAutoTimer); muyuAutoTimer = null; }}
    const ab = $("#muyuAutoBtn");
    if (ab) ab.classList.toggle("active", !!pState.muyuAuto);
    if (pState.muyuAuto) {{
      muyuAutoTimer = setInterval(() => {{
        if (!document.hidden && pState.scene === "desk") knockMuyu();
      }}, 880);
    }}
  }}

  function renderGlobalStats() {{
    const visibleCourses = getVisibleCourses();
    const visibleIndex = getVisibleIndex();
    const pb = $("#previewBanner");
    if (pb) pb.classList.toggle("open", isPreviewMode());
    const mbPub = $("#modePublicBtn"), mbPre = $("#modePreviewBtn");
    if (mbPub) mbPub.classList.toggle("active", !isPreviewMode());
    if (mbPre) mbPre.classList.toggle("active", isPreviewMode());

    const cp = $("#cmdPlaceholder");
    if (cp) cp.textContent = `搜索书桌、书架或全站 ${{visibleIndex.length}} 条知识点...`;

    let totalDone = 0, totalCards = 0, totalWrong = 0, totalStar = 0, totalQuizzes = 0, totalFlash = 0;
    visibleCourses.forEach(c => {{
      const p = readCourseProgress(c);
      totalDone += p.done; totalCards += p.total; totalWrong += p.wrong; totalStar += p.starred;
      totalQuizzes += (c.stats && c.stats.quizzes) || 0;
      totalFlash += (c.stats && c.stats.flashcards) || 0;
    }});
    const pct = totalCards > 0 ? Math.min(100, Math.round((totalDone / totalCards) * 100)) : 0;

    $("#kpiCourses").textContent = String(visibleCourses.length);
    $("#kpiCards").textContent = String(totalCards);
    $("#kpiQuizzes").textContent = String(totalQuizzes);
    $("#kpiFlash").textContent = String(totalFlash);
    $("#libPctBadge").textContent = pct + "%";
    $("#libProgBar").style.width = pct + "%";
    $("#libMasteredText").textContent = `已掌握 ${{totalDone}} / ${{totalCards}} 张考点`;
    $("#libWrongPill").textContent = `📕 错题 ${{totalWrong}}`;
    $("#libStarPill").textContent = `⭐ 收藏 ${{totalStar}}`;

    const lastCourse = visibleCourses.find(c => c.slug === pState.lastVisited) || visibleCourses[0];
    const libCont = $("#libContinueBtn");
    if (libCont && lastCourse) {{
      libCont.href = courseHref(lastCourse);
      libCont.dataset.visitSlug = lastCourse.slug;
      libCont.textContent = `▶ 继续：${{shortSpineTitle(lastCourse.title)}}`;
    }}
    return {{ totalDone, totalCards, totalWrong, totalStar, pct, lastCourse }};
  }}

  /* =====================================================================
     SCENE 1: STUDY DESK RENDER & POINTER DRAG ENGINE
     ===================================================================== */
  function defaultDeskPositions(visibleCourses) {{
    const canvas = $("#deskCanvas");
    const cw = Math.max(920, (canvas && canvas.clientWidth) || 1180);
    const pos = {{
      "widget:cal": {{ x: 34, y: 96, rot: -4 }},
      "widget:cal:1": {{ x: 36, y: 522, rot: -2 }},
      "widget:cal:2": {{ x: 240, y: 366, rot: 3 }},
      "widget:cal:3": {{ x: 660, y: 366, rot: -3 }},
      "widget:coaster": {{ x: 50, y: (pState.exams.length > 1 && !pState.calExpanded) ? 292 : 260, rot: 0 }},
      "widget:cup": {{ x: 246, y: 518, rot: -6 }},
      "widget:sticky": {{ x: 442, y: 466, rot: -3 }},
      "widget:muyu": {{ x: 716, y: 488, rot: -2 }},
      "widget:idle-pad": {{ x: Math.min(cw - 208, 976), y: 392, rot: 7 }}
    }};
    const bookSpots = [
      {{ x: 316, y: 78, rot: -6 }},
      {{ x: 582, y: 86, rot: 5 }},
      {{ x: 852, y: 76, rot: -3 }},
      {{ x: 392, y: 368, rot: 4 }},
      {{ x: 742, y: 368, rot: -5 }}
    ];
    visibleCourses.forEach((c, i) => {{
      const sp = bookSpots[i] || {{ x: 320 + (i % 4) * 195, y: 96 + Math.floor(i / 4) * 268, rot: (i % 2 === 0 ? -4 : 5) }};
      pos["course:" + c.slug] = {{ x: Math.min(cw - 220, sp.x), y: sp.y, rot: sp.rot }};
    }});
    return pos;
  }}

  function renderDesk() {{
    const stats = renderGlobalStats();
    const visibleCourses = getVisibleCourses();
    const defaults = defaultDeskPositions(visibleCourses);
    const sortedExams = getSortedExams();
    const nextEx = sortedExams[0] || null;
    const extraExams = sortedExams.slice(1);
    const circ = 326.7;
    const dashOff = (circ * (1 - stats.pct / 100)).toFixed(1);

    const buildCalTiles = ex => {{
      if (!ex) return `<span class="cal-label">距期末</span><span class="cal-digit">—</span><span class="cal-digit">—</span><span class="cal-label">天</span>`;
      if (ex.d === 0) return `<span class="cal-digit is-urgent" style="width:auto;padding:0 12px;font-size:18px;">今天</span>`;
      if (ex.d > 0) {{
        const s = String(ex.d).padStart(2, "0");
        const urg = ex.d <= 7 ? "is-urgent" : "";
        return `<span class="cal-label">还剩</span>` + s.split("").map(ch => `<span class="cal-digit ${{urg}}">${{ch}}</span>`).join("") + `<span class="cal-label">天</span>`;
      }}
      return `<span class="cal-label">已考完</span><span class="cal-digit" style="font-size:16px;">✓</span>`;
    }};

    let calKicker = "考试日程台历";
    let calSub = "点击设定考试日期 ✎";
    if (nextEx) {{
      calKicker = nextEx.d > 0 ? `冲刺 · ${{nextEx.name}}` : nextEx.name;
      if (nextEx.d === 0) calSub = `${{nextEx.date}}${{nextEx.note ? " · " + nextEx.note : ""}} · 稳住必过`;
      else if (nextEx.d > 0) calSub = `${{nextEx.date}}${{nextEx.note ? " · " + nextEx.note : ""}} · 点击管理`;
      else calSub = "点击添加下一门考试 ✎";
    }}
    if (extraExams.length > 3 && pState.calExpanded) {{
      calSub += ` · +${{extraExams.length - 3}}场更多`;
    }}
    const calExpandBtnHtml = extraExams.length > 0
      ? `<button type="button" class="cal-expand-btn no-drag" id="calExpandToggleBtn" title="${{pState.calExpanded ? "收合多余倒计时" : "展开多个可拖拽倒计时"}}">${{pState.calExpanded ? "⊟ 收合" : "⊞ +" + extraExams.length + "场"}}</button>`
      : "";
    const calCollapsedExtraHtml = (extraExams.length > 0 && !pState.calExpanded)
      ? `<div class="cal-extra-strip">` + extraExams.slice(0, 2).map(ex => {{
          const dTxt = ex.d === 0 ? "今天" : (ex.d > 0 ? `${{ex.d}}天` : "完");
          const sName = String(ex.name || "").slice(0, 4);
          return `<span class="cal-extra-chip">${{escHtml(sName)}}<b>${{dTxt}}</b></span>`;
        }}).join("") + (extraExams.length > 2 ? `<span class="cal-extra-chip" style="color:var(--ink-3);">+${{extraExams.length - 2}}场</span>` : "") + `</div>`
      : "";

    const extraMiniCalsHtml = (pState.calExpanded && extraExams.length > 0)
      ? extraExams.slice(0, 3).map((ex, idx) => {{
          const wid = "widget:cal:" + (idx + 1);
          const col = MINI_CAL_COLORS[idx % MINI_CAL_COLORS.length];
          const sub = `${{ex.date}}${{ex.note ? " · " + ex.note : ""}}`;
          return `
            <div class="desk-item" data-desk-id="${{wid}}" data-mini-cal="1" role="button" tabindex="0" aria-label="${{escHtml(ex.name)}}倒计时">
              <div class="flip-cal-mini" style="--mini-c:${{col}};">
                <div class="cal-rings" aria-hidden="true"><span class="cal-ring"></span><span class="cal-ring"></span></div>
                <div class="cal-kicker">${{escHtml(ex.name)}}</div>
                <div class="cal-tiles">${{buildCalTiles(ex)}}</div>
                <div class="cal-sub">${{escHtml(sub)}}</div>
              </div>
            </div>
          `;
        }}).join("")
      : "";

    const contHtml = stats.lastCourse
      ? `<a class="btn btn-espresso desk-cont-btn no-drag" href="${{escHtml(courseHref(stats.lastCourse))}}" data-visit-slug="${{escHtml(stats.lastCourse.slug)}}">▶ 继续：${{escHtml(shortSpineTitle(stats.lastCourse.title).slice(0, 6))}}</a>`
      : "";

    const widgetsHtml = `
      <div class="desk-item" data-desk-id="widget:cal" id="deskCal" role="button" tabindex="0" aria-label="考试倒计时台历">
        <div class="flip-cal">
          <div class="cal-rings" aria-hidden="true"><span class="cal-ring"></span><span class="cal-ring"></span></div>
          ${{calExpandBtnHtml}}
          <div class="cal-kicker">${{escHtml(calKicker)}}</div>
          <div class="cal-tiles">${{buildCalTiles(nextEx)}}</div>
          <div class="cal-sub">${{escHtml(calSub)}}</div>
          ${{calCollapsedExtraHtml}}
        </div>
      </div>

      ${{extraMiniCalsHtml}}

      <div class="desk-item" data-desk-id="widget:coaster" id="deskCoaster" aria-label="总掌握进度杯垫">
        <div class="desk-coaster">
          <div class="wood-coaster">
            <div class="coaster-inner">
              <svg class="coaster-ring-svg" viewBox="0 0 120 120" aria-hidden="true">
                <circle class="c-ring-bg" cx="60" cy="60" r="52"></circle>
                <circle class="c-ring-fg" cx="60" cy="60" r="52" stroke-dasharray="326.7" stroke-dashoffset="${{dashOff}}"></circle>
              </svg>
              <div class="coaster-center">
                <div class="coaster-lbl">总进度</div>
                <div class="coaster-pct">${{stats.pct}}%</div>
              </div>
            </div>
          </div>
          <div class="coaster-sub-pill">掌握 ${{stats.totalDone}}/${{stats.totalCards}} · 错题 ${{stats.totalWrong}}</div>
          ${{contHtml}}
        </div>
      </div>

      <div class="desk-item" data-desk-id="widget:cup" id="deskCup" role="button" tabindex="0" aria-label="咖啡杯（点击续杯打气）" title="点击续杯打气">
        <div class="desk-cup">
          <div class="steam-wrap" aria-hidden="true"><span class="steam s1"></span><span class="steam s2"></span><span class="steam s3"></span></div>
          <div class="cup-saucer">
            <div class="cup-body">
              <div class="cup-handle"></div>
              <div class="cup-liquid"></div>
            </div>
          </div>
        </div>
        <span class="desk-mini-open-hint">☕ 点击续杯打气</span>
      </div>

      <div class="desk-item" data-desk-id="widget:sticky" id="deskSticky" aria-label="可编辑桌面便签">
        <div class="desk-sticky">
          <div class="sticky-head"><span>📌 考前便签</span><span>自动保存</span></div>
          <textarea class="sticky-textarea no-drag" id="deskStickyInput" rows="4" aria-label="编辑考前便签">${{escHtml(pState.stickyNote)}}</textarea>
        </div>
      </div>

      <div class="desk-item" data-desk-id="widget:muyu" id="deskMuyu" role="button" tabindex="0" aria-label="电子木鱼（点击攒功德 / 拖拽摆放）" title="点击敲击电子木鱼攒功德，按住拖拽摆放">
        <div class="desk-muyu">
          <div class="muyu-stage" id="muyuStage">
            <div class="muyu-cushion" aria-hidden="true"></div>
            <div class="muyu-ripple" aria-hidden="true"></div>
            <svg class="muyu-fish-svg" viewBox="0 0 140 106" fill="none" aria-hidden="true">
              <defs>
                <radialGradient id="muyuWood" cx="40%" cy="32%" r="72%">
                  <stop offset="0%" stop-color="#c9935b"/>
                  <stop offset="52%" stop-color="#8b542b"/>
                  <stop offset="100%" stop-color="#532d14"/>
                </radialGradient>
                <linearGradient id="muyuRim" x1="0%" y1="0%" x2="100%" y2="100%">
                  <stop offset="0%" stop-color="#ebd1a2" stop-opacity="0.72"/>
                  <stop offset="100%" stop-color="#5e3214" stop-opacity="0.2"/>
                </linearGradient>
              </defs>
              <path d="M18 60C18 28 42 12 76 14C108 16 126 36 126 59C126 78 106 94 74 96C42 98 18 82 18 60Z" fill="url(#muyuWood)" stroke="#472610" stroke-width="2"/>
              <path d="M36 28C54 18 82 18 102 28" stroke="url(#muyuRim)" stroke-width="4.5" stroke-linecap="round"/>
              <ellipse cx="48" cy="36" rx="14" ry="6" fill="rgba(255,236,204,0.22)" transform="rotate(-14 48 36)"/>
              <path d="M30 62C48 67 84 68 114 60" stroke="#2c1507" stroke-width="7.5" stroke-linecap="round"/>
              <circle cx="96" cy="48" r="7.5" fill="#2c1507"/>
              <path d="M88 53C92 50 98 50 102 53" stroke="#d5a368" stroke-width="1.6" stroke-linecap="round" opacity="0.6"/>
              <path d="M22 60C22 72 34 84 54 88" stroke="#6c3e1d" stroke-width="2" stroke-linecap="round" opacity="0.6"/>
            </svg>
            <svg class="muyu-mallet" viewBox="0 0 80 64" fill="none" aria-hidden="true">
              <line x1="16" y1="42" x2="72" y2="14" stroke="#7c4b26" stroke-width="6.5" stroke-linecap="round"/>
              <line x1="16" y1="42" x2="72" y2="14" stroke="#b9834f" stroke-width="2" stroke-linecap="round" opacity="0.7"/>
              <ellipse cx="15" cy="43" rx="12" ry="9" transform="rotate(-24 15 43)" fill="#d8a872" stroke="#5b3416" stroke-width="1.8"/>
              <ellipse cx="12" cy="40" rx="5" ry="3" transform="rotate(-24 12 40)" fill="rgba(255,244,224,0.55)"/>
            </svg>
          </div>
          <div class="muyu-bar no-drag">
            <span class="muyu-count" id="muyuCountText">佛脚 +${{pState.meritCount}}</span>
            <button type="button" class="muyu-ctrl" id="muyuMuteBtn" title="${{pState.muyuMuted ? "开启木鱼音效" : "静音"}}">${{pState.muyuMuted ? "🔇" : "🔊"}}</button>
            <button type="button" class="muyu-ctrl ${{pState.muyuAuto ? "active" : ""}}" id="muyuAutoBtn" title="自动敲击攒功德">自动</button>
          </div>
        </div>
      </div>

      <div class="desk-item" data-desk-id="widget:idle-pad" id="deskIdlePad" role="button" tabindex="0" aria-label="放入新笔记">
        <div class="desk-idle-pad">
          <span style="font-size:28px;opacity:0.7;">＋</span>
          <span class="idle-pad-tape">放入新笔记</span>
          <span style="font-size:11px;line-height:1.4;">往书桌与书架<br/>添加下一门课</span>
        </div>
      </div>
    `;

    const booksHtml = visibleCourses.map((c, idx) => {{
      const p = readCourseProgress(c);
      const col = bookColor(c, idx);
      const isSpiral = idx % 2 === 0;
      const isPinned = pState.pinned.includes(c.slug);
      const isPrev = c.visibility === "preview";
      const noStr = String(idx + 1).padStart(2, "0");
      const coils = isSpiral ? `<div class="nb-spiral" aria-hidden="true">${{Array.from({{ length: 10 }}).map(() => '<span class="nb-coil"></span>').join("")}}</div>` : `<div class="nb-cloth-spine" aria-hidden="true"></div><div class="nb-elastic" aria-hidden="true"></div>`;
      const dispTitle = shortSpineTitle(c.title);
      return `
        <div class="desk-item" data-desk-id="course:${{escHtml(c.slug)}}" data-desk-book="${{escHtml(c.slug)}}" role="button" tabindex="0" aria-label="打开《${{escHtml(c.title)}}》">
          <div class="desk-notebook ${{isSpiral ? "style-spiral" : "style-cloth"}} ${{isPrev ? "is-preview" : ""}}" style="--nb-c:${{escHtml(col)}};">
            ${{coils}}
            <div class="nb-ribbon" aria-hidden="true"></div>
            <div class="nb-top-row">
              <span>NO.${{noStr}} · ${{escHtml(c.category || c.tag || "课程")}}</span>
              <span>${{isPrev ? '<span class="nb-preview-badge">测试</span>' : (isPinned ? '★' : escHtml(c.version || ""))}}</span>
            </div>
            <div class="nb-label-tape">
              <div class="nb-label-title">${{escHtml(dispTitle)}}</div>
              <div class="nb-label-sub">${{(c.stats && c.stats.cards) || 0}} 卡 · ${{(c.stats && c.stats.quizzes) || 0}} 题</div>
            </div>
            <div class="nb-foot">
              <div class="nb-foot-row"><span>掌握进度</span><span>${{p.pct}}%</span></div>
              <div class="nb-prog-bar"><i style="width:${{p.pct}}%;"></i></div>
            </div>
          </div>
          <span class="desk-mini-open-hint">点击摊开 · 按住拖拽</span>
        </div>
      `;
    }}).join("");

    $("#deskItemsMount").innerHTML = widgetsHtml + booksHtml;

    // Bind sticky note live autosave
    const stInp = $("#deskStickyInput");
    if (stInp) {{
      stInp.addEventListener("input", () => {{
        pState.stickyNote = stInp.value;
        savePortalState();
      }});
    }}
    // Bind calendar expand/collapse toggle
    const calExpBtn = $("#calExpandToggleBtn");
    if (calExpBtn) {{
      calExpBtn.addEventListener("click", e => {{
        e.stopPropagation();
        pState.calExpanded = !pState.calExpanded;
        savePortalState();
        renderDesk();
      }});
    }}
    // Bind wooden fish controls
    const muyuMute = $("#muyuMuteBtn");
    if (muyuMute) {{
      muyuMute.addEventListener("click", e => {{
        e.stopPropagation();
        pState.muyuMuted = !pState.muyuMuted;
        savePortalState();
        muyuMute.textContent = pState.muyuMuted ? "🔇" : "🔊";
        muyuMute.title = pState.muyuMuted ? "开启木鱼音效" : "静音";
        showToast(pState.muyuMuted ? "🔇 木鱼已静音" : "🔊 木鱼音效已开启");
      }});
    }}
    const muyuAuto = $("#muyuAutoBtn");
    if (muyuAuto) {{
      muyuAuto.addEventListener("click", e => {{
        e.stopPropagation();
        pState.muyuAuto = !pState.muyuAuto;
        savePortalState();
        syncMuyuAutoTimer();
        showToast(pState.muyuAuto ? "🙏 已开启自动敲击攒功德" : "已暂停自动敲击");
      }});
      muyuAuto.classList.toggle("active", !!pState.muyuAuto);
    }}
    const muyuCnt = $("#muyuCountText");
    if (muyuCnt) {{
      muyuCnt.style.cursor = "pointer";
      muyuCnt.addEventListener("click", e => {{ e.stopPropagation(); knockMuyu(); }});
    }}

    // Position and wire pointer dragging on every desk item
    $$(".desk-item", $("#deskItemsMount")).forEach(el => {{
      const id = el.dataset.deskId;
      const saved = pState.deskPositions[id];
      const pos = saved && Number.isFinite(saved.x) && Number.isFinite(saved.y) ? saved : (defaults[id] || {{ x: 60, y: 80, rot: 0 }});
      el.style.setProperty("--dx", pos.x + "px");
      el.style.setProperty("--dy", pos.y + "px");
      el.style.setProperty("--rot", (pos.rot || 0) + "deg");
      if (pState.deskZ[id]) el.style.zIndex = String(pState.deskZ[id]);

      const onTap = () => {{
        if (id === "widget:cal" || el.dataset.miniCal === "1") {{ renderExamManageList(); $("#examModal").classList.add("open"); }}
        else if (id === "widget:idle-pad") {{ $("#addGuideModal").classList.add("open"); }}
        else if (id === "widget:muyu") {{ knockMuyu(); }}
        else if (id === "widget:cup") {{
          showToast(CHEER_QUOTES[cupQuoteIdx % CHEER_QUOTES.length]);
          cupQuoteIdx++;
        }} else if (id === "widget:coaster") {{
          showToast(`当前总掌握 ${{stats.totalDone}}/${{stats.totalCards}}（${{stats.pct}}%），错题 ${{stats.totalWrong}} 道`);
        }} else if (el.dataset.deskBook) {{
          const slug = el.dataset.deskBook;
          topZ++; pState.deskZ[id] = topZ; el.style.zIndex = String(topZ); savePortalState();
          openBookSpread(slug, el);
        }}
      }};
      makeDeskDraggable(el, id, defaults[id], onTap);
    }});
  }}

  function makeDeskDraggable(el, itemId, fallbackPos, onClick) {{
    let dragging = false, moved = false, startX = 0, startY = 0, origX = 0, origY = 0;

    const readXY = () => {{
      const s = pState.deskPositions[itemId] || fallbackPos || {{ x: 40, y: 40, rot: 0 }};
      return {{ x: Number(s.x) || 0, y: Number(s.y) || 0, rot: Number(s.rot) || 0 }};
    }};

    el.addEventListener("pointerdown", e => {{
      if (e.button !== 0 && e.pointerType === "mouse") return;
      if (e.target.closest(".no-drag") || e.target.closest("textarea") || e.target.closest("a")) return;
      // On narrow mobile stacked layout, tap opens without fixed-coordinate dragging
      if (window.innerWidth <= 860) {{ return; }}
      dragging = true; moved = false;
      startX = e.clientX; startY = e.clientY;
      const cur = readXY();
      origX = cur.x; origY = cur.y;
      try {{ el.setPointerCapture(e.pointerId); }} catch (err) {{}}
    }});

    el.addEventListener("pointermove", e => {{
      if (!dragging) return;
      const dx = e.clientX - startX, dy = e.clientY - startY;
      if (!moved && Math.hypot(dx, dy) > 6) {{
        moved = true;
        topZ++;
        pState.deskZ[itemId] = topZ;
        el.style.zIndex = String(topZ);
        el.classList.add("is-dragging");
      }}
      if (!moved) return;
      const canvas = $("#deskCanvas");
      const maxX = Math.max(0, canvas.clientWidth - el.offsetWidth - 6);
      const maxY = Math.max(0, canvas.clientHeight - el.offsetHeight - 6);
      const nx = Math.max(6, Math.min(maxX, Math.round(origX + dx)));
      const ny = Math.max(6, Math.min(maxY, Math.round(origY + dy)));
      el.style.setProperty("--dx", nx + "px");
      el.style.setProperty("--dy", ny + "px");
      pState.deskPositions[itemId] = {{ x: nx, y: ny, rot: (readXY().rot) }};
    }});

    const endDrag = e => {{
      if (!dragging) return;
      dragging = false;
      el.classList.remove("is-dragging");
      try {{ el.releasePointerCapture(e.pointerId); }} catch (err) {{}}
      if (moved) {{
        savePortalState();
      }} else if (onClick) {{
        onClick();
      }}
    }};
    el.addEventListener("pointerup", endDrag);
    el.addEventListener("pointercancel", endDrag);
    // Mobile click fallback
    el.addEventListener("click", e => {{
      if (window.innerWidth > 860) return;
      if (e.target.closest(".no-drag") || e.target.closest("textarea") || e.target.closest("a")) return;
      if (onClick) onClick();
    }});
    el.addEventListener("keydown", e => {{
      if (e.target.closest("textarea") || e.target.closest("a")) return;
      if (e.key === "Enter" || e.key === " ") {{ e.preventDefault(); if (onClick) onClick(); }}
    }});
  }}

  /* =====================================================================
     SCENE 2: STUDY ROOM — TRULY-3D DRAGGABLE BOOKSHELF LAYOUT
     ===================================================================== */
  function defaultShelfLayout(allCourses) {{
    const shelf0 = allCourses.slice(0, 2).map(c => "course:" + c.slug);
    shelf0.push("prop:idle-sage", "prop:idle-rose", "prop:plant");
    const shelf1 = allCourses.slice(2).map(c => "course:" + c.slug);
    shelf1.push("prop:idle-stack", "prop:hourglass", "prop:lamp");
    return [shelf0, shelf1];
  }}

  function syncShelfLayout(visibleCourses) {{
    const validIds = new Set(SHELF_PROPS);
    COURSES.forEach(c => validIds.add("course:" + c.slug));
    if (!Array.isArray(pState.shelfLayout) || pState.shelfLayout.length < 2) {{
      pState.shelfLayout = defaultShelfLayout(COURSES);
    }}
    const seen = new Set();
    const cleaned = pState.shelfLayout.map(row =>
      (Array.isArray(row) ? row : []).filter(id => {{
        if (!validIds.has(id) || seen.has(id)) return false;
        seen.add(id); return true;
      }})
    );
    while (cleaned.length < 2) cleaned.push([]);
    COURSES.forEach(c => {{
      const cid = "course:" + c.slug;
      if (!seen.has(cid)) {{ cleaned[cleaned.length - 1].push(cid); seen.add(cid); }}
    }});
    SHELF_PROPS.forEach(pid => {{
      if (!seen.has(pid)) {{ cleaned[cleaned.length - 1].push(pid); seen.add(pid); }}
    }});
    pState.shelfLayout = cleaned;

    // Return display-filtered rows (hides preview courses when not in previewMode)
    const visSet = new Set(visibleCourses.map(c => "course:" + c.slug));
    return cleaned.map(row => row.filter(id => id.startsWith("prop:") || visSet.has(id)));
  }}

  function build3dBookHtml(c, globalIdx) {{
    const prog = readCourseProgress(c);
    const col = bookColor(c, globalIdx);
    const isPinned = pState.pinned.includes(c.slug);
    const isPulled = pulledSlug === c.slug;
    const cardCnt = (c.stats && c.stats.cards) || 30;
    const w = Math.max(58, Math.min(72, Math.round(54 + Math.min(18, cardCnt / 8))));
    const h = 194 + (globalIdx % 3) * 10;
    const d = Math.max(24, Math.min(34, Math.round(24 + Math.min(10, cardCnt / 15))));
    const noStr = String(globalIdx + 1).padStart(2, "0");
    const spineTitle = shortSpineTitle(c.title);
    const isPrev = c.visibility === "preview";
    return `
      <div class="shelf-draggable" data-shelf-id="course:${{escHtml(c.slug)}}" data-shelf-book="${{escHtml(c.slug)}}" tabindex="0" role="button" aria-label="取出或拖动《${{escHtml(c.title)}}》">
        <span class="book-caption">${{escHtml(c.title)}}${{isPrev ? "（测试中）" : ""}} · ${{prog.pct}}%</span>
        <div class="book-3d ${{isPulled ? "is-pulled" : ""}} ${{isPrev ? "is-preview" : ""}}" style="--book-c:${{escHtml(col)}};--book-w:${{w}}px;--book-h:${{h}}px;--book-d:${{d}}px;">
          <div class="book-top-pages" aria-hidden="true"></div>
          <div class="book-spine">
            ${{isPinned ? '<span class="book-pin-dot" title="已置顶">★</span>' : ""}}
            <span class="book-spine-code">${{noStr}}</span>
            <span class="book-spine-title">${{escHtml(spineTitle)}}</span>
            ${{isPrev ? '<span class="book-preview-tag">测试</span>' : ""}}
            <span class="book-prog-strip" title="掌握度 ${{prog.pct}}%"><i style="width:${{prog.pct}}%;"></i></span>
          </div>
          <div class="book-side" aria-hidden="true"></div>
        </div>
      </div>
    `;
  }}

  function buildPropHtml(propId) {{
    if (propId === "prop:idle-sage") {{
      return `<div class="shelf-draggable" data-shelf-id="${{propId}}" data-shelf-prop="idle" title="空闲笔记本（可拖拽摆放）">
        <span class="book-caption">空闲草稿本 · 可拖拽</span>
        <div class="prop-book" style="--book-c:#8d9f87;--book-h:168px;--book-w:36px;--book-d:22px;">
          <div class="book-top-pages"></div>
          <div class="book-spine"><span class="book-spine-title">随手记</span></div>
          <div class="book-side"></div>
        </div>
      </div>`;
    }}
    if (propId === "prop:idle-rose") {{
      return `<div class="shelf-draggable" data-shelf-id="${{propId}}" data-shelf-prop="idle" title="空闲笔记本（可拖拽摆放）">
        <span class="book-caption">错题摘抄册 · 可拖拽</span>
        <div class="prop-book is-leaning" style="--book-c:#c5a0a0;--book-h:152px;--book-w:34px;--book-d:20px;">
          <div class="book-top-pages"></div>
          <div class="book-spine"><span class="book-spine-title">摘抄册</span></div>
          <div class="book-side"></div>
        </div>
      </div>`;
    }}
    if (propId === "prop:idle-stack") {{
      return `<div class="shelf-draggable" data-shelf-id="${{propId}}" data-shelf-prop="stack" title="平放备用手账叠（可拖拽摆放）">
        <span class="book-caption">备用笔记叠 · 可拖拽</span>
        <div class="prop-stack">
          <div class="h-book hb2">公式小抄</div>
          <div class="h-book hb1">历年真题</div>
        </div>
      </div>`;
    }}
    if (propId === "prop:plant") {{
      return `<div class="shelf-draggable" data-shelf-id="${{propId}}" data-shelf-prop="plant" title="书房小多肉（可拖拽摆放）">
        <span class="book-caption">🌿 书房绿植 · 可拖拽</span>
        <div class="prop-plant">
          <svg width="64" height="86" viewBox="0 0 64 86" fill="none" aria-hidden="true">
            <ellipse cx="32" cy="40" rx="10" ry="18" fill="#6f9476" transform="rotate(-24 22 44)"/>
            <ellipse cx="32" cy="40" rx="10" ry="18" fill="#6f9476" transform="rotate(24 42 44)"/>
            <ellipse cx="32" cy="34" rx="9" ry="17" fill="#82a889"/>
            <ellipse cx="25" cy="46" rx="8" ry="13" fill="#5e8064" transform="rotate(-48 25 46)"/>
            <ellipse cx="39" cy="46" rx="8" ry="13" fill="#5e8064" transform="rotate(48 39 46)"/>
            <path d="M14 54h36l-4 28a3 3 0 0 1-3 2.5H21a3 3 0 0 1-3-2.5L14 54Z" fill="#c9805b"/>
            <rect x="11" y="48" width="42" height="8" rx="3" fill="#d9946f"/>
            <rect x="14" y="56" width="36" height="3" fill="#a86342" opacity="0.5"/>
          </svg>
        </div>
      </div>`;
    }}
    if (propId === "prop:hourglass") {{
      return `<div class="shelf-draggable" data-shelf-id="${{propId}}" data-shelf-prop="hourglass" role="button" tabindex="0" title="点击翻转沙漏 / 拖拽摆放">
        <span class="book-caption">⏳ 点击翻转沙漏 · 专注25分</span>
        <div class="prop-hourglass ${{hourglassFlipped ? "is-flipped" : ""}}">
          <svg width="52" height="88" viewBox="0 0 52 88" fill="none" aria-hidden="true">
            <rect x="6" y="4" width="40" height="7" rx="3" fill="#9b7247"/>
            <rect x="6" y="77" width="40" height="7" rx="3" fill="#825c35"/>
            <rect x="10" y="11" width="3" height="66" fill="#c8a879"/>
            <rect x="39" y="11" width="3" height="66" fill="#c8a879"/>
            <path d="M15 11h22c0 16-7 25-11 33 4 8 11 17 11 33H15c0-16 7-25 11-33-4-8-11-17-11-33Z" fill="rgba(232,244,248,0.68)" stroke="#d5c6ad" stroke-width="1.4"/>
            <path d="M19 25h14c-1.5 8-4.5 13-7 17-2.5-4-5.5-9-7-17Z" fill="#dfbe8b"/>
            <path d="M17 75h18c-.5-7-4-12-9-15-5 3-8.5 8-9 15Z" fill="#d9b277"/>
          </svg>
        </div>
      </div>`;
    }}
    if (propId === "prop:lamp") {{
      return `<div class="shelf-draggable" data-shelf-id="${{propId}}" data-shelf-prop="lamp" role="button" tabindex="0" title="点击开关书房小台灯（切换日夜模式）">
        <span class="book-caption">${{pState.mode === "dark" ? "💡 关灯切回日间" : "🌙 开灯进入夜间"}}</span>
        <div class="prop-lamp">
          <svg width="72" height="112" viewBox="0 0 72 112" fill="none" aria-hidden="true">
            <polygon class="lamp-shade-glow" points="18,46 54,46 68,108 4,108" fill="url(#lampBeam)"/>
            <defs><linearGradient id="lampBeam" x1="36" y1="46" x2="36" y2="108" gradientUnits="userSpaceOnUse"><stop offset="0%" stop-color="#ffd584" stop-opacity="0.48"/><stop offset="100%" stop-color="#ffd584" stop-opacity="0"/></linearGradient></defs>
            <ellipse cx="36" cy="102" rx="18" ry="5" fill="#9c7a49"/>
            <rect x="33" y="42" width="6" height="58" rx="3" fill="#c7a069"/>
            <path class="lamp-shade-body" d="M22 18h28l10 28H12L22 18Z" fill="#e8dcc6" stroke="#b99c72" stroke-width="1.5"/>
            <ellipse cx="36" cy="18" rx="14" ry="3.5" fill="#d9c6a6"/>
          </svg>
        </div>
      </div>`;
    }}
    return "";
  }}

  function renderShelf() {{
    renderGlobalStats();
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
    }});

    const mount = $("#bookshelfMount");
    const hint = $("#shelfHint");

    if (pState.viewMode === "list") {{
      hint.style.display = "none";
      if (!filtered.length) {{
        mount.innerHTML = `<div class="lib-card" style="text-align:center;padding:28px;color:var(--ink-3);">书架上暂未找到匹配的笔记，试试 Ctrl+K 全站检索。</div>`;
        return;
      }}
      const sorted = filtered.slice().sort((a, b) => Number(pState.pinned.includes(b.slug)) - Number(pState.pinned.includes(a.slug)));
      mount.innerHTML = `<div class="course-list">` + sorted.map((c, idx) => {{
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
    const allowedFiltered = new Set(filtered.map(c => "course:" + c.slug));
    const displayRows = syncShelfLayout(visibleCourses);
    const courseMap = {{}};
    COURSES.forEach((c, idx) => {{ courseMap["course:" + c.slug] = {{ c, idx }}; }});

    mount.innerHTML = `<div class="bookshelf-stack" id="shelfStack">` + displayRows.map((rowIds, ri) => {{
      const isLast = ri === displayRows.length - 1;
      const shownIds = (activeCategory === "all" && !filterText.trim())
        ? rowIds
        : rowIds.filter(id => id.startsWith("prop:") || allowedFiltered.has(id));
      const itemsHtml = shownIds.map(id => {{
        if (id.startsWith("course:") && courseMap[id]) {{
          return build3dBookHtml(courseMap[id].c, courseMap[id].idx);
        }}
        return buildPropHtml(id);
      }}).join("");
      const hasLamp = shownIds.includes("prop:lamp");
      const addSlot = isLast ? `<button type="button" class="add-book-slot" id="addBookSlotBtn"><span style="font-size:20px;">＋</span><span>放入新笔记</span></button>` : "";
      return `
        <div class="shelf-unit ${{hasLamp ? "has-lit-lamp" : ""}}" data-shelf-row="${{ri}}">
          <div class="shelf-books-row" data-shelf-drop="${{ri}}">${{itemsHtml}}${{addSlot}}</div>
          <div class="shelf-plank" aria-hidden="true"></div>
        </div>
      `;
    }}).join("") + `</div>`;

    bindShelfDraggables();
  }}

  function bindShelfDraggables() {{
    const isFiltering = !(activeCategory === "all" && !filterText.trim());
    $$(".shelf-draggable", $("#bookshelfMount")).forEach(el => {{
      let active = false, moved = false, startX = 0, startY = 0;
      let ghost = null, indicator = null, targetRow = -1, targetIndex = -1;
      const id = el.dataset.shelfId;

      const handleTap = () => {{
        if (el.dataset.shelfBook) {{
          openBookSpread(el.dataset.shelfBook, el);
        }} else if (el.dataset.shelfProp === "lamp") {{
          applyMode(pState.mode === "dark" ? "light" : "dark");
          savePortalState();
          renderShelf();
          showToast(pState.mode === "dark" ? "💡 台灯已亮起，切换至夜间胡桃木模式" : "☀️ 台灯已关闭，切换至日间暖光模式");
        }} else if (el.dataset.shelfProp === "hourglass") {{
          hourglassFlipped = !hourglassFlipped;
          const hg = $(".prop-hourglass", el);
          if (hg) hg.classList.toggle("is-flipped", hourglassFlipped);
          showToast("⏳ 沙漏已翻转！来一轮 25 分钟科学抱佛脚专注吧～");
        }} else if (el.dataset.shelfProp === "plant") {{
          showToast("🌿 小多肉为你加油！按住可拖动到任意书架层～");
        }} else {{
          showToast("📘 空闲装饰笔记，按住可拖拽调整书架排版～");
        }}
      }};

      const cleanup = () => {{
        if (ghost) {{ ghost.remove(); ghost = null; }}
        if (indicator) {{ indicator.remove(); indicator = null; }}
        el.classList.remove("is-drag-src");
        $$(".shelf-unit.is-drop-target").forEach(u => u.classList.remove("is-drop-target"));
      }};

      el.addEventListener("pointerdown", e => {{
        if (e.button !== 0 && e.pointerType === "mouse") return;
        active = true; moved = false; startX = e.clientX; startY = e.clientY;
        try {{ el.setPointerCapture(e.pointerId); }} catch (err) {{}}
      }});

      el.addEventListener("pointermove", e => {{
        if (!active) return;
        if (!moved && Math.hypot(e.clientX - startX, e.clientY - startY) > 6) {{
          if (isFiltering) return;
          moved = true;
          el.classList.add("is-drag-src");
          ghost = el.cloneNode(true);
          ghost.classList.remove("is-drag-src");
          ghost.classList.add("shelf-drag-ghost");
          const cap = $(".book-caption", ghost);
          if (cap) cap.remove();
          document.body.appendChild(ghost);
          indicator = document.createElement("div");
          indicator.className = "drop-slot-indicator";
        }}
        if (!moved || !ghost) return;
        ghost.style.left = e.clientX + "px";
        ghost.style.top = e.clientY + "px";

        // Find nearest shelf unit by Y distance
        const units = $$(".shelf-unit", $("#bookshelfMount"));
        let bestUnit = units[0], bestDist = Infinity;
        units.forEach(u => {{
          const r = u.getBoundingClientRect();
          const cy = r.top + r.height / 2;
          const dist = Math.abs(e.clientY - cy);
          if (dist < bestDist) {{ bestDist = dist; bestUnit = u; }}
        }});
        units.forEach(u => u.classList.toggle("is-drop-target", u === bestUnit));
        if (!bestUnit) return;
        targetRow = Number(bestUnit.dataset.shelfRow);
        const dropZone = $(".shelf-books-row", bestUnit);
        const siblings = $$(".shelf-draggable", dropZone).filter(s => s !== el);
        let insertBeforeEl = null;
        let idx = siblings.length;
        for (let i = 0; i < siblings.length; i++) {{
          const sr = siblings[i].getBoundingClientRect();
          if (e.clientX < sr.left + sr.width / 2) {{
            insertBeforeEl = siblings[i]; idx = i; break;
          }}
        }}
        targetIndex = idx;
        if (insertBeforeEl) dropZone.insertBefore(indicator, insertBeforeEl);
        else {{
          const addBtn = $(".add-book-slot", dropZone);
          if (addBtn) dropZone.insertBefore(indicator, addBtn);
          else dropZone.appendChild(indicator);
        }}
      }});

      const finish = e => {{
        if (!active) return;
        active = false;
        try {{ el.releasePointerCapture(e.pointerId); }} catch (err) {{}}
        if (moved && targetRow >= 0) {{
          // Apply drop to canonical pState.shelfLayout while preserving hidden preview course positions
          const layout = pState.shelfLayout;
          const targetRowArr = layout[targetRow];
          // Identify visible element ID currently at targetIndex before splicing
          const dropZone = $(`.shelf-books-row[data-shelf-drop="${{targetRow}}"]`);
          const visSibs = dropZone ? $$(".shelf-draggable", dropZone).filter(s => s !== el) : [];
          const beforeId = targetIndex < visSibs.length ? visSibs[targetIndex].dataset.shelfId : null;
          // Remove dragged id from all rows
          layout.forEach(r => {{
            const k = r.indexOf(id);
            if (k >= 0) r.splice(k, 1);
          }});
          if (beforeId) {{
            const bi = targetRowArr.indexOf(beforeId);
            if (bi >= 0) targetRowArr.splice(bi, 0, id);
            else targetRowArr.push(id);
          }} else {{
            targetRowArr.push(id);
          }}
          cleanup();
          savePortalState();
          renderShelf();
          showToast("已保存你的自定义书架摆放！");
        }} else if (moved) {{
          cleanup();
        }} else {{
          handleTap();
        }}
      }};
      el.addEventListener("pointerup", finish);
      el.addEventListener("pointercancel", finish);
      el.addEventListener("keydown", e => {{
        if (e.key === "Enter" || e.key === " ") {{ e.preventDefault(); handleTap(); }}
      }});
    }});
  }}

  /* =====================================================================
     SCHEME 5: BI-FOLD OPEN BOOK SPREAD MODAL (FLIP + 3D COVER HINGE)
     ===================================================================== */
  function computeBookFlipTransform(sourceEl, dstEl) {{
    if (!sourceEl || !sourceEl.isConnected || !dstEl) {{
      return "translate3d(0px, 26px, 0px) scale(0.84, 0.84) rotateX(10deg)";
    }}
    const sr = sourceEl.getBoundingClientRect();
    const dr = dstEl.getBoundingClientRect();
    if (sr.width < 10 || sr.height < 10 || dr.width < 10 || dr.height < 10) {{
      return "translate3d(0px, 26px, 0px) scale(0.84, 0.84) rotateX(10deg)";
    }}
    const tx = Math.round((sr.left + sr.width / 2) - (dr.left + dr.width / 2));
    const ty = Math.round((sr.top + sr.height / 2) - (dr.top + dr.height / 2));
    const sx = Math.max(0.18, Math.min(0.65, sr.width / dr.width));
    const sy = Math.max(0.30, Math.min(0.78, sr.height / dr.height));
    return `translate3d(${{tx}}px, ${{ty}}px, 0px) scale(${{sx.toFixed(3)}}, ${{sy.toFixed(3)}}) rotate(-4deg)`;
  }}

  function openBookSpread(slug, sourceEl) {{
    const idx = COURSES.findIndex(c => c.slug === slug);
    if (idx < 0) return;
    if (bookCloseTimer) {{ clearTimeout(bookCloseTimer); bookCloseTimer = null; }}
    isClosingBook = false;
    if (activeBookSourceEl && activeBookSourceEl !== sourceEl) {{
      activeBookSourceEl.classList.remove("is-book-lifted");
    }}
    const resolvedSrc = sourceEl || (pState.scene === "desk"
      ? $(`[data-desk-book="${{slug}}"]`)
      : $(`[data-shelf-book="${{slug}}"]`)) || null;
    activeBookSourceEl = resolvedSrc;

    const c = COURSES[idx];
    pulledSlug = slug;
    $$(".book-3d").forEach(el => {{
      const pEl = el.closest("[data-shelf-book]");
      el.classList.toggle("is-pulled", !!pEl && pEl.dataset.shelfBook === slug);
    }});

    const p = readCourseProgress(c);
    const col = bookColor(c, idx);
    const isPinned = pState.pinned.includes(c.slug);
    const noStr = String(idx + 1).padStart(2, "0");
    const href = courseHref(c);
    const chItems = SEARCH_INDEX.filter(it => it.slug === c.slug && it.kind === "chapter");
    const isPreviewOrEnc = c.visibility === "preview" || !!c._encrypted;
    const shownChs = chItems.slice(0, 6);
    const chHtml = shownChs.length
      ? shownChs.map(ch => `<a class="folio-ch-link" href="${{escHtml(href)}}#${{encodeURIComponent(ch.anchor)}}" data-visit-slug="${{escHtml(c.slug)}}"><span class="folio-ch-idx">▸</span><span style="overflow:hidden;text-overflow:ellipsis;white-space:nowrap;">${{escHtml(ch.title)}}</span></a>`).join("") +
        (chItems.length > 6 ? `<div style="font-size:11.5px;color:var(--ink-3);padding:3px 8px;">… 共 ${{chItems.length}} 章，进入后可完整浏览</div>` : "")
      : (isPreviewOrEnc
          ? `<div style="font-size:12.6px;color:var(--ink-2);padding:10px 12px;border-radius:10px;border:1px dashed var(--border-strong);background:var(--paper-2);line-height:1.55;">🔒 本课程为加密预览版，目录已隐藏；点击右侧「进入学科复习」并输入本地口令解锁</div>`
          : `<div style="font-size:12.8px;color:var(--ink-3);padding:8px 0;">点击右侧「进入学科复习」开始阅读</div>`);

    const circ = 163.4;
    const dashOff = (circ * (1 - p.pct / 100)).toFixed(1);

    const modal = $("#bookModal");
    const folio = $("#folioBook");
    folio.style.setProperty("--book-accent", col);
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

    const dlBtn = isPreviewOrEnc
      ? `<span class="btn btn-ghost" style="cursor:default;opacity:.75;">🔒 加密预览（不提供明文下载）</span>`
      : (!c.url ? `<a class="btn" href="./${{escHtml(c.slug)}}/index.html" download="${{escHtml(c.downloadName || (c.slug + ".html"))}}">⬇️ 下载离线单文件版</a>` : "");
    const brLink = c.branch
      ? `<a class="folio-branch-link" href="${{REPO_URL}}/tree/${{encodeURIComponent(c.branch)}}" target="_blank" rel="noopener">${{c._encrypted ? "查看分支（仅托管密文）↗" : `查看 GitHub 分支源码（${{escHtml(c.branch)}}）↗`}}</a>`
      : "";

    $("#folioRight").innerHTML = `
      <div class="folio-section-label">重点知识模块 · KEY TOPICS</div>
      <div class="folio-topics">${{kwHtml || `<span style="font-size:12px;color:var(--ink-3);">综合考纲精背</span>`}}</div>
      <p class="folio-desc">${{escHtml(c.subtitle)}}</p>
      <div class="folio-meta">${{escHtml(metaParts.join(" · "))}}</div>
      <div class="folio-actions">
        <a class="btn btn-espresso" href="${{escHtml(href)}}" data-visit-slug="${{escHtml(c.slug)}}">进入学科复习 →</a>
        ${{dlBtn}}
        <button type="button" class="btn btn-ghost" id="closeBookBtn">合上书本，放回原处</button>
        ${{brLink}}
      </div>
    `;

    $("#folioCoverLeaf").innerHTML = `
      <div class="folio-cover-kicker">NO. ${{noStr}} · ${{escHtml(c.category || c.tag || "课程")}}</div>
      <div class="folio-cover-label">
        <h3>${{escHtml(shortSpineTitle(c.title))}}</h3>
        <span>${{(c.stats && c.stats.cards) || 0}} 卡 · ${{(c.stats && c.stats.quizzes) || 0}} 题</span>
      </div>
    `;

    // FLIP start frame: book begins closed over source spot
    folio.classList.add("no-trans");
    folio.classList.remove("is-unfolded", "is-folding");
    folio.style.transform = "none";
    modal.classList.remove("is-closing");
    modal.classList.add("open");
    const startTx = computeBookFlipTransform(resolvedSrc, folio);
    folio.style.transform = startTx;
    if (resolvedSrc) resolvedSrc.classList.add("is-book-lifted");
    void folio.offsetWidth;

    requestAnimationFrame(() => {{
      folio.classList.remove("no-trans");
      folio.style.transform = "translate3d(0px, 0px, 0px) scale(1, 1) rotate(0deg)";
      folio.classList.add("is-unfolded");
    }});
  }}

  function closeBookSpread() {{
    const modal = $("#bookModal");
    const folio = $("#folioBook");
    if (!modal || !modal.classList.contains("open") || isClosingBook) return;
    isClosingBook = true;
    const endTx = computeBookFlipTransform(activeBookSourceEl, folio);
    folio.classList.remove("is-unfolded");
    folio.classList.add("is-folding");
    modal.classList.add("is-closing");
    folio.style.transform = endTx;

    bookCloseTimer = setTimeout(() => {{
      modal.classList.remove("open", "is-closing");
      folio.classList.remove("is-folding");
      folio.style.transform = "";
      if (activeBookSourceEl) {{
        activeBookSourceEl.classList.remove("is-book-lifted");
        activeBookSourceEl = null;
      }}
      pulledSlug = null;
      $$(".book-3d.is-pulled").forEach(el => el.classList.remove("is-pulled"));
      isClosingBook = false;
      bookCloseTimer = null;
    }}, 370);
  }}

  /* =====================================================================
     MOUSE-REACTIVE SUNLIT BACKDROP (Dust Motes Canvas + Parallax Sunbeams)
     ===================================================================== */
  function initInteractiveBackdrop() {{
    const canvas = $("#ambientCanvas");
    const sunbeam = $("#cursorSunbeam");
    const winShadow = $("#windowShadow");
    const deskSun = $(".desk-sun-shafts");
    if (!canvas) return;
    const ctx = canvas.getContext("2d");
    if (!ctx) return;

    const reduceMotion = window.matchMedia && window.matchMedia("(prefers-reduced-motion: reduce)").matches;
    let vw = window.innerWidth, vh = window.innerHeight;
    let dpr = Math.min(window.devicePixelRatio || 1, 1.5);
    const resize = () => {{
      vw = window.innerWidth; vh = window.innerHeight;
      dpr = Math.min(window.devicePixelRatio || 1, 1.5);
      canvas.width = Math.max(1, Math.floor(vw * dpr));
      canvas.height = Math.max(1, Math.floor(vh * dpr));
      ctx.setTransform(dpr, 0, 0, dpr, 0, 0);
    }};
    resize();
    window.addEventListener("resize", resize);

    const MOTE_COUNT = 34;
    const motes = Array.from({{ length: MOTE_COUNT }}, (_, i) => ({{
      x: Math.random() * vw,
      y: Math.random() * vh,
      r: 1.6 + Math.random() * 2.8,
      vx: (Math.random() - 0.5) * 0.22,
      vy: -0.08 - Math.random() * 0.18,
      sway: Math.random() * Math.PI * 2,
      alpha: 0.24 + (i % 5) * 0.08
    }}));

    let targetX = vw * 0.55, targetY = vh * 0.35;
    let curX = targetX, curY = targetY;
    let pointerActive = false;
    let rafId = 0;

    if (!reduceMotion) {{
      window.addEventListener("pointermove", e => {{
        targetX = e.clientX;
        targetY = e.clientY;
        pointerActive = true;
      }}, {{ passive: true }});
    }}

    const drawFrame = t => {{
      const isDark = pState.mode === "dark";
      ctx.clearRect(0, 0, vw, vh);

      curX += (targetX - curX) * 0.08;
      curY += (targetY - curY) * 0.08;
      const nx = (curX / Math.max(1, vw) - 0.5) * 2;
      const ny = (curY / Math.max(1, vh) - 0.5) * 2;

      if (!reduceMotion) {{
        if (winShadow) {{
          winShadow.style.setProperty("--px", (-18 * nx).toFixed(1) + "px");
          winShadow.style.setProperty("--py", (-12 * ny).toFixed(1) + "px");
        }}
        if (sunbeam && pointerActive) {{
          sunbeam.style.transform = `translate3d(${{(curX - 260).toFixed(1)}}px, ${{(curY - 260).toFixed(1)}}px, 0)`;
        }}
        if (deskSun) {{
          deskSun.style.setProperty("--dx-sun", (14 * nx).toFixed(1) + "px");
          deskSun.style.setProperty("--dy-sun", (9 * ny).toFixed(1) + "px");
        }}
      }}

      for (let i = 0; i < motes.length; i++) {{
        const m = motes[i];
        let glowBoost = 0;
        if (!reduceMotion) {{
          m.sway += 0.008;
          m.x += m.vx + Math.sin(m.sway) * 0.14;
          m.y += m.vy;
          if (pointerActive) {{
            const dx = m.x - curX;
            const dy = m.y - curY;
            const dist = Math.hypot(dx, dy);
            if (dist > 1 && dist < 155) {{
              const force = (1 - dist / 155) * 0.52;
              m.x += (dx / dist) * force - (dy / dist) * force * 0.42;
              m.y += (dy / dist) * force + (dx / dist) * force * 0.42;
              glowBoost = (1 - dist / 155) * 0.35;
            }}
          }}
          if (m.y < -12) {{ m.y = vh + 12; m.x = Math.random() * vw; }}
          if (m.x < -12) m.x = vw + 12;
          if (m.x > vw + 12) m.x = -12;
        }}
        const pulse = reduceMotion ? 0 : Math.sin((t || 0) * 0.0012 + m.sway) * 0.08;
        const a = Math.max(0.08, Math.min(0.78, m.alpha + pulse + glowBoost));
        ctx.beginPath();
        ctx.arc(m.x, m.y, m.r + glowBoost * 2.1, 0, Math.PI * 2);
        ctx.fillStyle = isDark
          ? `rgba(255, 214, 134, ${{a.toFixed(3)}})`
          : `rgba(218, 178, 108, ${{(a * 0.72).toFixed(3)}})`;
        ctx.fill();
      }}
    }};

    const tick = t => {{
      rafId = 0;
      if (document.hidden) return;
      drawFrame(t);
      if (!reduceMotion) rafId = requestAnimationFrame(tick);
    }};

    if (reduceMotion) {{
      drawFrame(0);
    }} else {{
      rafId = requestAnimationFrame(tick);
      document.addEventListener("visibilitychange", () => {{
        if (!document.hidden && !rafId) rafId = requestAnimationFrame(tick);
      }});
    }}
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
    const a = document.createElement("a"); a.href = url; a.download = `TGU自动化_科学抱佛脚_全站备份_${{new Date().toISOString().slice(0, 10)}}.json`;
    document.body.appendChild(a); a.click(); a.remove();
    setTimeout(() => URL.revokeObjectURL(url), 1500);
    showToast("✅ 已导出全站笔记、书桌布局与书架排版！");
  }}
  function importAllBackup(file) {{
    if (!file) return;
    const reader = new FileReader();
    reader.onload = () => {{
      try {{
        const data = JSON.parse(String(reader.result || ""));
        if (data.format !== "tgu_portal_all_backup_v1") {{ showToast("备份格式不匹配，请选择全站备份 .json"); return; }}
        let restored = 0;
        if (data.portalState) {{ pState = Object.assign(pState, data.portalState); savePortalState(); applyMode(pState.mode); applyScene(pState.scene); }}
        if (data.courses && typeof data.courses === "object") {{
          Object.keys(data.courses).forEach(k => {{ try {{ localStorage.setItem(k, JSON.stringify(data.courses[k])); restored++; }} catch (e) {{}} }});
        }}
        renderDesk(); renderShelf(); renderBackupSummary(); syncMuyuAutoTimer();
        showToast(`✅ 已恢复 ${{restored}} 本笔记及自定义书桌/书架布局！`);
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
    $$("#sceneSwitch button").forEach(b => b.addEventListener("click", () => {{
      applyScene(b.dataset.scene);
      savePortalState();
    }}));
    document.addEventListener("click", e => {{
      const gs = e.target.closest("[data-goto-scene]");
      if (gs) {{ applyScene(gs.dataset.gotoScene); savePortalState(); return; }}
      const ob = e.target.closest("[data-open-book]");
      if (ob) {{ openBookSpread(ob.dataset.openBook); return; }}
      if (e.target.closest("#closeBookBtn")) {{ closeBookSpread(); return; }}
      if (e.target.closest("#addBookSlotBtn")) {{ $("#addGuideModal").classList.add("open"); return; }}
      const pin = e.target.closest("[data-pin]");
      if (pin) {{
        const slug = pin.dataset.pin;
        if (pState.pinned.includes(slug)) pState.pinned = pState.pinned.filter(x => x !== slug);
        else pState.pinned.push(slug);
        savePortalState(); renderDesk(); renderShelf();
        const fpb = $("#folioPinBtn");
        if (fpb) fpb.textContent = pState.pinned.includes(slug) ? "📌 已置顶" : "☆ 置顶";
        return;
      }}
      const kw = e.target.closest("[data-open-kw]");
      if (kw) {{ openCmdModal(kw.dataset.openKw); return; }}
      const vis = e.target.closest("[data-visit-slug]");
      if (vis) {{ pState.lastVisited = vis.dataset.visitSlug; savePortalState(); }}
    }});

    $("#resetDeskBtn").addEventListener("click", () => {{
      pState.deskPositions = {{}}; pState.deskZ = {{}}; topZ = 10;
      savePortalState(); renderDesk();
      showToast("✨ 书桌已整理回默认布局！");
    }});
    $("#resetShelfBtn").addEventListener("click", () => {{
      pState.shelfLayout = defaultShelfLayout(COURSES);
      savePortalState(); renderShelf();
      showToast("✨ 书架已恢复默认两层摆放！");
    }});

    $("#dayNightBtn").addEventListener("click", () => {{
      applyMode(pState.mode === "dark" ? "light" : "dark");
      savePortalState();
      if (pState.scene === "library") renderShelf();
    }});
    $("#catPills").addEventListener("click", e => {{
      const b = e.target.closest("[data-cat]");
      if (b) {{ activeCategory = b.dataset.cat; renderShelf(); }}
    }});
    $("#courseFilterInput").addEventListener("input", e => {{ filterText = e.target.value; renderShelf(); }});
    $$(".view-switch button").forEach(b => b.addEventListener("click", () => {{
      pState.viewMode = b.dataset.view; savePortalState(); renderShelf();
    }}));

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
      renderDesk(); renderShelf();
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

    $("#libOpenExamBtn").addEventListener("click", () => {{ renderExamManageList(); $("#examModal").classList.add("open"); }});
    $("#closeExamBtn").addEventListener("click", () => $("#examModal").classList.remove("open"));
    $("#examModal").addEventListener("click", e => {{ if (e.target.id === "examModal") $("#examModal").classList.remove("open"); }});
    $("#examForm").addEventListener("submit", e => {{
      e.preventDefault();
      const name = $("#examNameInput").value.trim(), date = $("#examDateInput").value.trim(), note = $("#examNoteInput").value.trim();
      if (!name || !date) return;
      pState.exams.push({{ id: "ex-" + Date.now(), name, date, note }});
      savePortalState(); $("#examForm").reset();
      renderExamManageList(); renderDesk();
      showToast("已更新考试倒计时台历！");
    }});
    $("#examManageList").addEventListener("click", e => {{
      const d = e.target.closest("[data-del-exam]"); if (!d) return;
      pState.exams = pState.exams.filter(x => x.id !== d.dataset.delExam);
      savePortalState(); renderExamManageList(); renderDesk();
    }});

    window.addEventListener("storage", () => {{ renderDesk(); if (pState.scene === "library") renderShelf(); }});
  }}

  loadPortalState();
  applyMode(pState.mode);
  renderDesk();
  applyScene(pState.scene);
  bindEvents();
  syncMuyuAutoTimer();
  initInteractiveBackdrop();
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
        is_encrypted = 'name="tgu-preview-encrypted"' in html_text
        course["_encrypted"] = is_encrypted
        if course.get("visibility") == "preview" or is_encrypted:
            c_items = []
        else:
            detected_key, c_items = extract_course_index(html_text, slug)
            if detected_key:
                course.setdefault("storage", {})
                course["storage"].setdefault("key", detected_key)
        search_index.extend(c_items)

        sha, date = git_meta(src_dir)
        course["_sha"] = sha
        course["_date"] = date
        course["_size"] = format_size(src_html.stat().st_size)
        print(
            f"Packed {slug} (branch={branch}, sha={sha}, date={date}, size={course['_size']}, "
            f"encrypted={is_encrypted}, index_items={len(c_items)})"
        )

    (out_dir / "index.html").write_text(render_portal(courses, search_index), encoding="utf-8")
    print(f"Portal written to {out_dir / 'index.html'} ({len(search_index)} total searchable items)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
