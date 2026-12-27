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


def render_gated_course_shell(title: str, slug: str, target_rel: str, admin_auth: dict) -> str:
    safe_title = html.escape(title or slug)
    slug_json = safe_json_for_script(slug)
    target_json = safe_json_for_script(target_rel)
    auth_json = safe_json_for_script(admin_auth or {})

    return f"""<!DOCTYPE html>
<html lang="zh-CN">
<head>
  <meta charset="UTF-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1.0" />
  <meta name="robots" content="noindex,nofollow,noarchive" />
  <meta name="tgu-preview-gated" content="pbkdf2-sha256" />
  <title>{safe_title} · 管理员口令锁</title>
  <style>
    :root {{
      --bg: #f5efe4;
      --card: #fffcf6;
      --card-2: #f4eee3;
      --border: #dfd3c0;
      --border-strong: #c8b69d;
      --ink: #2c231c;
      --ink-2: #615245;
      --ink-3: #8c7b6c;
      --accent: #3d5a80;
      --err: #b8423f;
      --err-soft: #fae8e7;
    }}
    * {{ box-sizing: border-box; }}
    body {{
      margin: 0; min-height: 100vh; display: flex; align-items: center; justify-content: center;
      padding: 24px 16px; background: var(--bg); color: var(--ink);
      font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", "PingFang SC", "Microsoft YaHei", sans-serif;
    }}
    .card {{
      width: 100%; max-width: 420px; background: var(--card); border: 1px solid var(--border-strong);
      border-radius: 18px; padding: 26px 24px 22px; box-shadow: 0 22px 54px rgba(56, 40, 24, 0.14);
    }}
    .badge {{
      display: inline-block; font-size: 12px; font-weight: 700; padding: 4px 10px;
      border-radius: 999px; background: #fbf0df; color: #a05a17; border: 1px dashed var(--border-strong);
    }}
    h1 {{ margin: 14px 0 6px; font-size: 21px; }}
    p {{ margin: 0 0 18px; font-size: 13.5px; color: var(--ink-2); line-height: 1.58; }}
    .pw-wrap {{
      display: flex; border: 1.5px solid var(--border-strong); border-radius: 11px;
      background: var(--card-2); overflow: hidden;
    }}
    input {{
      flex: 1; min-width: 0; border: 0; outline: 0; background: transparent;
      color: var(--ink); font-size: 15px; padding: 11px 12px; font-family: inherit;
    }}
    .toggle {{
      border: 0; background: transparent; color: var(--ink-2); font-size: 12.5px;
      font-weight: 700; padding: 0 12px; cursor: pointer;
    }}
    .submit {{
      width: 100%; margin-top: 14px; border: 0; border-radius: 11px; padding: 12px;
      background: var(--ink); color: var(--card); font-size: 14.5px; font-weight: 700; cursor: pointer;
    }}
    .msg {{
      margin-top: 12px; padding: 8px 11px; border-radius: 9px; font-size: 12.6px; display: none;
      background: var(--err-soft); color: var(--err);
    }}
    .msg.show {{ display: block; }}
    .foot {{ margin-top: 16px; display: flex; justify-content: space-between; font-size: 12px; color: var(--ink-3); }}
    .foot a {{ color: var(--accent); text-decoration: none; font-weight: 700; }}
  </style>
</head>
<body>
  <main class="card">
    <span class="badge">🔒 下架预览 · 需管理员口令</span>
    <h1>{safe_title}</h1>
    <p>该课程当前已设为下架预览状态，请输入管理员口令验证身份后访问。</p>
    <form id="f" autocomplete="off">
      <div class="pw-wrap">
        <input id="pw" type="password" placeholder="请输入管理员口令" required autofocus />
        <button type="button" class="toggle" id="tg">显示</button>
      </div>
      <button type="submit" class="submit" id="btn">验证并打开</button>
      <div id="msg" class="msg" role="status"></div>
    </form>
    <div class="foot">
      <a href="../">← 返回书桌门户</a>
      <span>TGU 自动化 · 科学抱佛脚</span>
    </div>
  </main>
  <script>
    (function () {{
      "use strict";
      const SLUG = {slug_json};
      const TARGET = {target_json};
      const BASE_AUTH = {auth_json};
      const ADMIN_SESSION = "tgu_admin_session_v1";
      const ADMIN_OVERRIDE = "tgu_admin_auth_override_v1";

      function getAuth() {{
        try {{
          const raw = localStorage.getItem(ADMIN_OVERRIDE);
          if (raw) {{
            const parsed = JSON.parse(raw);
            if (parsed && parsed.salt && parsed.hash && parsed.iter) return parsed;
          }}
        }} catch (e) {{}}
        return BASE_AUTH;
      }}
      function b64ToBytes(b64) {{
        const bin = atob(b64);
        const out = new Uint8Array(bin.length);
        for (let i = 0; i < bin.length; i++) out[i] = bin.charCodeAt(i);
        return out;
      }}
      async function verify(pw) {{
        const auth = getAuth();
        if (!auth || !auth.salt || !auth.hash || !window.crypto || !window.crypto.subtle) return false;
        const base = await window.crypto.subtle.importKey("raw", new TextEncoder().encode(pw), "PBKDF2", false, ["deriveBits"]);
        const bits = await window.crypto.subtle.deriveBits({{ name: "PBKDF2", salt: b64ToBytes(auth.salt), iterations: auth.iter || 200000, hash: "SHA-256" }}, base, 256);
        const got = new Uint8Array(bits);
        const exp = b64ToBytes(auth.hash);
        if (got.length !== exp.length) return false;
        let diff = 0;
        for (let i = 0; i < got.length; i++) diff |= got[i] ^ exp[i];
        return diff === 0;
      }}
      async function openTarget() {{
        try {{
          const res = await fetch(TARGET, {{ cache: "no-store" }});
          if (!res.ok) throw new Error("fetch");
          const doc = await res.text();
          document.open(); document.write(doc); document.close();
        }} catch (e) {{
          window.location.replace(TARGET);
        }}
      }}
      if (sessionStorage.getItem(ADMIN_SESSION) === "1") {{ openTarget(); return; }}
      const pw = document.getElementById("pw");
      const msg = document.getElementById("msg");
      const btn = document.getElementById("btn");
      document.getElementById("tg").addEventListener("click", () => {{
        const show = pw.type === "password";
        pw.type = show ? "text" : "password";
        document.getElementById("tg").textContent = show ? "隐藏" : "显示";
      }});
      document.getElementById("f").addEventListener("submit", async e => {{
        e.preventDefault();
        msg.classList.remove("show");
        btn.disabled = true; btn.textContent = "验证中…";
        try {{
          const ok = await verify(pw.value.trim());
          if (!ok) {{
            msg.textContent = "口令不正确，请重试。";
            msg.classList.add("show");
            btn.disabled = false; btn.textContent = "验证并打开";
            pw.select();
            return;
          }}
          sessionStorage.setItem(ADMIN_SESSION, "1");
          try {{ sessionStorage.setItem("tgu_preview_pass_" + SLUG, pw.value.trim()); }} catch (err) {{}}
          await openTarget();
        }} catch (err) {{
          msg.textContent = "当前环境不支持 Web Crypto API，请在 HTTPS 或 localhost 下访问。";
          msg.classList.add("show");
          btn.disabled = false; btn.textContent = "验证并打开";
        }}
      }});
    }})();
  </script>
</body>
</html>
"""


def render_portal(courses: list[dict], search_index: list[dict], admin_auth: dict | None = None) -> str:
    courses_json = safe_json_for_script(courses)
    index_json = safe_json_for_script(search_index)
    repo_url_json = safe_json_for_script(REPO_URL)
    admin_auth_json = safe_json_for_script(admin_auth or {})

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
      --wall-light: rgba(255, 251, 240, 0.80);
      --wall-shade: rgba(164, 140, 108, 0.16);
      --linen-dot: rgba(138, 114, 86, 0.06);
      --topbar-bg: rgba(252, 248, 241, 0.84);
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
      --desk-wood-2: #e3cfa8;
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
    }}

    [data-mode="dark"] {{
      --wall-bg: #181411;
      --wall-light: rgba(255, 214, 152, 0.07);
      --wall-shade: rgba(0, 0, 0, 0.40);
      --linen-dot: rgba(255, 240, 218, 0.032);
      --topbar-bg: rgba(28, 24, 20, 0.84);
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

      --desk-wood-1: #30251d;
      --desk-wood-2: #221913;
      --desk-wood-grain: rgba(255, 222, 182, 0.036);
      --desk-linen: #2b2520;
      --desk-linen-edge: rgba(14, 10, 6, 0.58);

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
    }}

    * {{ box-sizing: border-box; }}
    html {{ background: var(--wall-bg); scroll-behavior: smooth; }}
    body {{
      margin: 0; min-height: 100vh; position: relative; overflow-x: clip;
      font-family: var(--font-sans); color: var(--ink); background: var(--wall-bg);
      line-height: 1.56; -webkit-font-smoothing: antialiased;
      transition: background-color 0.38s ease, color 0.3s ease;
    }}

    /* Fluid Living Sunlit Backdrop */
    .sunlit-backdrop {{
      position: fixed; inset: 0; z-index: 0; pointer-events: none; overflow: hidden; contain: strict;
      background-color: var(--wall-bg);
      background-image:
        radial-gradient(var(--linen-dot) 1px, transparent 1px),
        linear-gradient(122deg, var(--wall-light) 0%, transparent 34%, var(--wall-shade) 56%, var(--wall-light) 80%, transparent 100%);
      background-size: 18px 18px, 100% 100%;
    }}
    .window-shadow {{
      position: absolute; top: -14%; right: -10%; width: 64vw; height: 100vh;
      background: repeating-linear-gradient(
        -18deg, transparent 0px, transparent 70px, var(--wall-shade) 70px, var(--wall-shade) 88px
      );
      filter: blur(16px); opacity: 0.56;
      transform: translate3d(var(--px, 0px), var(--py, 0px), 0) skewX(calc(-12deg + var(--pt, 0deg)));
      will-change: transform;
    }}
    .cursor-sunbeam {{
      position: fixed; left: 0; top: 0; width: 580px; height: 580px;
      border-radius: 50%; pointer-events: none; z-index: 0;
      will-change: transform;
      transform: translate3d(-999px, -999px, 0);
      background: radial-gradient(circle, rgba(255, 244, 210, 0.58) 0%, rgba(244, 216, 162, 0.22) 42%, transparent 72%);
    }}
    [data-mode="dark"] .cursor-sunbeam {{
      background: radial-gradient(circle, rgba(255, 206, 128, 0.22) 0%, rgba(255, 184, 92, 0.08) 44%, transparent 72%);
    }}
    .ambient-canvas {{
      position: fixed; inset: 0; width: 100%; height: 100%;
      pointer-events: none; z-index: 0;
    }}

    /* ===== Minimalist Scenic Topbar (3 Columns Only) ===== */
    .topbar {{
      position: sticky; top: 0; z-index: 50;
      background: var(--topbar-bg);
      backdrop-filter: blur(14px); -webkit-backdrop-filter: blur(14px);
      border-bottom: 1px solid var(--border);
    }}
    .topbar-inner {{
      max-width: 1280px; margin: 0 auto; padding: 9px 22px;
      display: grid; grid-template-columns: auto minmax(180px, 1fr) auto;
      align-items: center; gap: 16px;
    }}
    .brand {{
      display: inline-flex; align-items: center; gap: 10px;
      text-decoration: none; color: var(--ink); flex-shrink: 0;
      cursor: pointer; user-select: none; -webkit-user-select: none;
    }}
    .brand-icon {{
      width: 36px; height: 36px; border-radius: 10px;
      background: var(--paper); border: 1px solid var(--border-strong);
      display: grid; place-items: center; box-shadow: var(--shadow-sm);
      color: var(--accent-warm); flex-shrink: 0;
    }}
    .brand-text {{ display: flex; flex-direction: column; line-height: 1.15; }}
    .brand-title {{ font-family: var(--font-serif); font-size: 17.5px; font-weight: 800; letter-spacing: 0.4px; white-space: nowrap; }}
    .brand-sub {{ font-size: 9px; font-weight: 700; letter-spacing: 1.1px; color: var(--ink-3); text-transform: uppercase; margin-top: 2px; white-space: nowrap; }}

    .cmd-trigger {{
      justify-self: center; width: 100%; max-width: 380px; height: 36px;
      display: flex; align-items: center; justify-content: space-between; gap: 8px;
      padding: 0 10px 0 13px; border-radius: 999px;
      border: 1px solid var(--border-strong); background: var(--paper);
      color: var(--ink-3); font-family: inherit; font-size: 12.6px; cursor: pointer;
      transition: border-color 0.16s, box-shadow 0.16s, color 0.16s;
    }}
    .cmd-trigger:hover {{ border-color: var(--accent); color: var(--ink); box-shadow: 0 0 0 3px var(--accent-soft); }}
    .cmd-trigger-left {{ display: inline-flex; align-items: center; gap: 6px; min-width: 0; overflow: hidden; text-overflow: ellipsis; white-space: nowrap; }}
    .kbd {{
      font-family: var(--font-mono); font-size: 10.5px; font-weight: 700;
      padding: 2px 6px; border-radius: 6px; background: var(--paper-2);
      border: 1px solid var(--border); color: var(--ink-2); flex-shrink: 0;
    }}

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
    .btn-sm {{ padding: 4px 10px; font-size: 12px; }}

    /* ===== Stage Wrapper ===== */
    .stage-wrap {{
      position: relative; z-index: 1;
      max-width: 1280px; margin: 0 auto; padding: 18px 22px 42px;
    }}
    .scene-view {{ display: none; }}
    .scene-view.active {{ display: block; animation: sceneFade 0.28s ease; }}
    @keyframes sceneFade {{
      from {{ opacity: 0; transform: translateY(6px); }}
      to {{ opacity: 1; transform: translateY(0); }}
    }}

    /* Discreet Floating Admin Pill (ONLY visible after password login) */
    .admin-float-pill {{
      display: none; position: fixed; right: 18px; bottom: 18px; z-index: 95;
      align-items: center; gap: 8px; padding: 7px 10px 7px 13px;
      border-radius: 999px; background: var(--ink); color: var(--paper);
      font-size: 12px; font-weight: 800; box-shadow: var(--shadow-lg);
      border: 1px solid rgba(255, 224, 166, 0.35);
    }}
    .admin-float-pill.open {{ display: inline-flex; }}
    .admin-float-pill button {{
      border: none; border-radius: 999px; padding: 3px 9px; cursor: pointer;
      font-family: inherit; font-size: 11px; font-weight: 800;
      background: rgba(255,255,255,0.16); color: inherit;
    }}
    .admin-float-pill button:hover {{ background: rgba(255,255,255,0.28); }}

    /* =====================================================================
       SCENE 1: SCENIC COZY STUDY DESK + ARCHITECTURAL WOODEN DOOR
       ===================================================================== */
    .desk-canvas {{
      position: relative;
      width: 100%;
      min-height: 690px;
      border-radius: 26px;
      border: 1px solid var(--border-strong);
      overflow: hidden;
      background:
        repeating-linear-gradient(
          91deg, transparent 0px, transparent 26px,
          var(--desk-wood-grain) 26px, var(--desk-wood-grain) 28px
        ),
        linear-gradient(118deg, var(--desk-wood-1) 0%, var(--desk-wood-2) 100%);
      box-shadow:
        inset 0 2px 0 rgba(255, 252, 244, 0.55),
        inset 0 -16px 32px rgba(72, 48, 24, 0.08),
        var(--shadow-md);
      touch-action: none;
      transition: background 0.4s ease;
    }}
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
    .desk-sun-shafts {{
      position: absolute; inset: -24px; pointer-events: none; z-index: 1;
      background:
        linear-gradient(126deg, rgba(255, 251, 236, 0.40) 0%, transparent 34%, rgba(86, 62, 34, 0.07) 52%, rgba(255, 248, 226, 0.22) 74%, transparent 100%);
      transform: translate3d(var(--dx-sun, 0px), var(--dy-sun, 0px), 0);
      will-change: transform;
    }}
    [data-mode="dark"] .desk-sun-shafts {{
      background: radial-gradient(circle at 24% 20%, rgba(255, 206, 128, 0.16), transparent 54%);
    }}

    /* Low-profile Reset Desk Pill inside canvas top-right */
    .desk-reset-float {{
      position: absolute; top: 16px; right: 18px; z-index: 8;
      opacity: 0.56; transition: opacity 0.2s ease, transform 0.16s ease;
      backdrop-filter: blur(8px);
      background: color-mix(in srgb, var(--paper) 82%, transparent);
    }}
    .desk-reset-float:hover {{ opacity: 1; transform: translateY(-1px); }}

    .desk-brand-stamp {{
      position: absolute; left: 34px; top: 22px; z-index: 2; pointer-events: none;
    }}
    .desk-brand-stamp .dbs-kicker {{
      font-family: var(--font-mono); font-size: 10.5px; font-weight: 800; letter-spacing: 1.5px;
      color: var(--ink-3); text-transform: uppercase;
    }}
    .desk-brand-stamp h1 {{
      margin: 2px 0 0; font-family: var(--font-serif); font-size: 25px; font-weight: 900;
      letter-spacing: 0.6px; color: var(--ink); line-height: 1.2;
    }}

    /* Empty Desk Handwritten Prompt */
    .desk-empty-note {{
      position: absolute; left: 48%; top: 44%; transform: translate(-50%, -50%) rotate(-1.5deg);
      z-index: 2; pointer-events: none; text-align: center;
      font-family: var(--font-serif); font-size: 18px; font-weight: 700; color: var(--ink-3);
      padding: 18px 26px; border: 1.5px dashed var(--border-strong); border-radius: 16px;
      background: color-mix(in srgb, var(--paper) 68%, transparent);
      backdrop-filter: blur(4px);
    }}

    /* ===== Architectural Fixed Wooden Study-Room Door (#deskDoor) ===== */
    .desk-door {{
      position: absolute; right: 26px; top: 186px; z-index: 5;
      width: 146px; height: 274px;
      border: none; padding: 0; background: transparent;
      cursor: pointer; outline: none;
      perspective: 900px;
    }}
    .door-casing {{
      position: relative; width: 100%; height: 100%;
      border-radius: 74px 74px 8px 8px;
      padding: 10px 10px 0;
      background:
        linear-gradient(135deg, #c9a474 0%, #9b7347 55%, #75522e 100%);
      box-shadow:
        0 18px 34px -8px rgba(42, 26, 12, 0.36),
        inset 0 2px 4px rgba(255, 240, 210, 0.35),
        inset 0 -4px 8px rgba(32, 18, 8, 0.35);
      transition: box-shadow 0.25s ease, transform 0.22s ease;
    }}
    .desk-door.is-drop-ready .door-casing {{
      box-shadow: 0 0 0 3px rgba(214, 152, 74, 0.85), 0 0 32px rgba(226, 168, 88, 0.55), 0 18px 34px -8px rgba(42, 26, 12, 0.36);
    }}
    .desk-door.is-drop-open .door-casing {{
      transform: scale(1.03);
      box-shadow: 0 0 0 4px #d9823c, 0 0 42px rgba(235, 160, 72, 0.72), 0 20px 38px -8px rgba(42, 26, 12, 0.42);
    }}
    /* Recessed Warm Interior Glow behind Door */
    .door-void {{
      position: relative; width: 100%; height: 100%;
      border-radius: 64px 64px 3px 3px;
      overflow: visible;
      background:
        radial-gradient(circle at 50% 62%, #f8d89b 0%, #d49b57 42%, #6d4724 100%);
      box-shadow: inset 0 6px 18px rgba(34, 20, 8, 0.55);
      perspective: 750px;
    }}
    /* Tiny shelf silhouettes visible inside doorway when door swings ajar */
    .door-void::before {{
      content: ""; position: absolute; inset: 34px 18px 18px; border-radius: 36px 36px 0 0;
      background: repeating-linear-gradient(180deg, transparent 0px, transparent 36px, rgba(72, 42, 18, 0.42) 36px, rgba(72, 42, 18, 0.42) 42px);
      pointer-events: none;
    }}
    /* Hinged 3D Wooden Door Leaf */
    .door-leaf {{
      position: relative; width: 100%; height: 100%;
      border-radius: 64px 64px 3px 3px;
      background:
        repeating-linear-gradient(90deg, rgba(255,236,204,0.05) 0px, rgba(255,236,204,0.05) 2px, transparent 2px, transparent 10px),
        linear-gradient(155deg, #b88a59 0%, #8f6239 58%, #6d4626 100%);
      border: 1.5px solid #59381c;
      box-shadow: inset 2px 2px 6px rgba(255,234,200,0.22), inset -4px -4px 10px rgba(32,16,6,0.35);
      transform-origin: left center;
      transform: rotateY(0deg);
      transition: transform 0.34s cubic-bezier(0.24, 0.92, 0.32, 1);
      display: flex; flex-direction: column; align-items: center; padding: 28px 16px 18px; gap: 14px;
    }}
    .desk-door:hover .door-leaf {{ transform: rotateY(-18deg); }}
    .desk-door.is-drop-open .door-leaf {{ transform: rotateY(-38deg); }}
    .desk-door.is-entering .door-leaf {{ transform: rotateY(-64deg); }}
    /* 4 Warm Frosted Window Panes */
    .door-window {{
      width: 100%; height: 86px; border-radius: 36px 36px 6px 6px;
      padding: 6px; background: #5a381b;
      display: grid; grid-template-columns: 1fr 1fr; grid-template-rows: 1fr 1fr; gap: 5px;
      box-shadow: inset 0 2px 6px rgba(0,0,0,0.4);
    }}
    .door-pane {{
      background: linear-gradient(145deg, #fdf0cc 0%, #e5be7e 100%);
      border-radius: 3px; opacity: 0.9;
      box-shadow: inset 0 1px 4px rgba(255,255,255,0.65);
    }}
    [data-mode="dark"] .door-pane {{
      background: linear-gradient(145deg, #ffe299 0%, #d49642 100%);
      box-shadow: 0 0 12px rgba(255, 206, 120, 0.45);
    }}
    .door-panel-lower {{
      flex: 1; width: 100%; border-radius: 6px;
      border: 2px solid rgba(64, 36, 14, 0.45);
      box-shadow: inset 0 2px 5px rgba(255,232,198,0.12), inset 0 -3px 6px rgba(24,12,4,0.28);
      position: relative;
    }}
    .door-knob {{
      position: absolute; right: 9px; top: 52%; transform: translateY(-50%);
      width: 14px; height: 14px; border-radius: 50%;
      background: radial-gradient(circle at 35% 32%, #f8e5b4 0%, #c89d58 56%, #7d5726 100%);
      box-shadow: 0 2px 4px rgba(0,0,0,0.38);
    }}
    /* Hanging Wooden Sign Plaque */
    .door-plaque {{
      position: absolute; left: 50%; top: -22px; transform: translateX(-50%);
      white-space: nowrap;
      padding: 4px 12px; border-radius: 8px;
      background: #fff7e6; color: #3c2918;
      border: 1.5px solid #9d7648;
      font-family: var(--font-serif); font-size: 12.5px; font-weight: 900; letter-spacing: 1px;
      box-shadow: 0 4px 10px rgba(48, 30, 14, 0.2);
    }}
    .door-count-pill {{
      position: absolute; left: 50%; bottom: -26px; transform: translateX(-50%);
      white-space: nowrap; font-size: 11px; font-weight: 800;
      padding: 3px 10px; border-radius: 999px;
      background: var(--paper); color: var(--ink-2);
      border: 1px solid var(--border-strong);
      box-shadow: var(--shadow-sm);
      transition: all 0.16s ease;
    }}
    .desk-door.is-drop-ready .door-count-pill,
    .desk-door.is-drop-open .door-count-pill {{
      background: var(--accent-warm); color: #fff; border-color: var(--accent-warm);
    }}

    /* Generic Draggable Desk Item */
    .desk-item {{
      position: absolute; left: 0; top: 0;
      user-select: none; -webkit-user-select: none;
      cursor: grab; z-index: 3;
      transform: translate3d(var(--dx, 0px), var(--dy, 0px), 0) rotate(var(--rot, 0deg));
      transition: box-shadow 0.2s ease, filter 0.2s ease, transform 0.26s cubic-bezier(0.22, 0.92, 0.28, 1);
      will-change: transform;
    }}
    .desk-item:hover {{ filter: brightness(1.015); }}
    .desk-item.is-dragging {{
      cursor: grabbing; transition: none !important; z-index: 90 !important;
      transform: translate3d(var(--dx, 0px), var(--dy, 0px), 0) rotate(0deg) scale(1.04);
      filter: drop-shadow(0 24px 30px rgba(42, 28, 14, 0.28));
    }}
    .desk-item.is-book-lifted,
    .shelf-draggable.is-book-lifted {{
      opacity: 0 !important; pointer-events: none !important; transition: opacity 0.16s ease !important;
    }}

    /* ===== Handcrafted Scenic Oak & Brass Day/Night Sky-Dial Switch (#deskThemeSwitch) ===== */
    .theme-dial-wrap {{
      position: relative; width: 152px; display: flex; flex-direction: column; align-items: center; gap: 6px;
    }}
    .theme-dial {{
      position: relative; width: 146px; height: 66px; border-radius: 999px;
      padding: 5px;
      background: linear-gradient(145deg, #c9a678, #8c653b);
      box-shadow:
        0 12px 24px -6px rgba(44, 28, 12, 0.34),
        inset 0 2px 3px rgba(255, 240, 206, 0.42),
        inset 0 -2px 4px rgba(44, 24, 8, 0.38);
      cursor: pointer;
    }}
    .theme-dial-track {{
      position: relative; width: 100%; height: 100%; border-radius: 999px; overflow: hidden;
      background: linear-gradient(180deg, #8ec5ea 0%, #c8e3f2 58%, #f8e4bc 100%);
      box-shadow: inset 0 4px 10px rgba(32, 48, 68, 0.26);
      transition: background 0.45s ease;
    }}
    [data-mode="dark"] .theme-dial-track {{
      background: linear-gradient(180deg, #1b2238 0%, #2d3252 62%, #4a3f58 100%);
      box-shadow: inset 0 4px 12px rgba(0, 0, 0, 0.56);
    }}
    /* Fluffy clouds visible in Day mode */
    .td-cloud {{
      position: absolute; border-radius: 999px; background: rgba(255, 252, 244, 0.92);
      transition: transform 0.45s ease, opacity 0.35s ease;
    }}
    .td-cloud.c1 {{ right: 16px; top: 18px; width: 32px; height: 12px; }}
    .td-cloud.c1::before {{ content: ""; position: absolute; left: 6px; top: -6px; width: 14px; height: 14px; border-radius: 50%; background: inherit; }}
    .td-cloud.c2 {{ right: 32px; bottom: 10px; width: 24px; height: 9px; opacity: 0.78; }}
    [data-mode="dark"] .td-cloud {{ transform: translateX(26px); opacity: 0; }}
    /* Twinkling stars visible in Night mode */
    .td-star {{
      position: absolute; border-radius: 50%; background: #fff4c8;
      opacity: 0; transform: scale(0.4);
      transition: opacity 0.4s ease, transform 0.45s ease;
      box-shadow: 0 0 6px #ffe69a;
    }}
    .td-star.s1 {{ left: 20px; top: 16px; width: 4px; height: 4px; }}
    .td-star.s2 {{ left: 42px; top: 28px; width: 3px; height: 3px; }}
    .td-star.s3 {{ left: 28px; bottom: 14px; width: 3.5px; height: 3.5px; }}
    .td-star.s4 {{ left: 56px; top: 14px; width: 2.5px; height: 2.5px; }}
    [data-mode="dark"] .td-star {{ opacity: 1; transform: scale(1); }}
    /* 3D Sun / Crescent Moon Knob */
    .td-knob {{
      position: absolute; left: 6px; top: 6px; width: 44px; height: 44px; border-radius: 50%;
      background: radial-gradient(circle at 34% 30%, #fff7cf 0%, #f5c654 55%, #cf8d29 100%);
      box-shadow:
        0 0 18px rgba(255, 206, 92, 0.72),
        0 3px 8px rgba(48, 30, 8, 0.34),
        inset 0 2px 4px rgba(255,255,255,0.65);
      transition: transform 0.48s cubic-bezier(0.34, 1.4, 0.64, 1), background 0.35s ease, box-shadow 0.35s ease;
    }}
    .td-knob::after {{
      content: ""; position: absolute; right: 4px; top: 4px; width: 30px; height: 30px;
      border-radius: 50%; background: #262c48;
      transform: scale(0) translate(10px, -10px); opacity: 0;
      transition: transform 0.4s ease, opacity 0.35s ease;
    }}
    [data-mode="dark"] .td-knob {{
      transform: translateX(80px);
      background: radial-gradient(circle at 36% 32%, #fffcf0 0%, #efe2bd 68%, #c9b587 100%);
      box-shadow:
        0 0 16px rgba(255, 232, 168, 0.48),
        0 3px 8px rgba(0, 0, 0, 0.5);
    }}
    [data-mode="dark"] .td-knob::after {{
      transform: scale(1) translate(2px, -2px); opacity: 1;
    }}
    .theme-dial-lbl {{
      font-size: 10.5px; font-weight: 800; letter-spacing: 0.4px;
      color: var(--ink-2);
      background: color-mix(in srgb, var(--paper) 88%, transparent);
      border: 1px solid var(--border); border-radius: 999px;
      padding: 2px 10px; box-shadow: var(--shadow-sm);
    }}

    /* Desk Item: Flip-Card Exam Countdown Calendar */
    .flip-cal {{
      position: relative; width: 214px;
      background: var(--paper); border: 1px solid var(--border-strong); border-radius: 15px;
      padding: 18px 14px 12px;
      box-shadow: 0 6px 0 -2px var(--paper-edge), 0 7px 0 -1px var(--border-strong), 0 18px 28px -8px rgba(54, 38, 22, 0.24);
      text-align: center;
    }}
    .cal-rings {{ position: absolute; top: -9px; left: 0; right: 0; display: flex; justify-content: center; gap: 46px; pointer-events: none; }}
    .cal-ring {{
      width: 11px; height: 22px; border-radius: 999px;
      background: linear-gradient(90deg, #b59058, #e9d4a6 48%, #916d3b);
      box-shadow: 0 2px 4px rgba(0,0,0,0.24); border: 1px solid rgba(86, 58, 24, 0.35);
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
    .cal-digit::after {{ content: ""; position: absolute; left: 0; right: 0; top: 50%; height: 1px; background: var(--border-strong); opacity: 0.7; }}
    .cal-digit.is-urgent {{ color: var(--err); border-color: var(--err); background: var(--err-soft); }}
    .cal-sub {{ margin-top: 9px; font-size: 11.2px; color: var(--ink-3); font-weight: 600; }}
    .cal-expand-btn {{
      position: absolute; top: -11px; right: 12px; z-index: 3;
      border: 1px solid var(--border-strong); background: var(--paper); color: var(--ink-2);
      font-family: inherit; font-size: 10px; font-weight: 800; line-height: 1;
      padding: 4px 8px; border-radius: 999px; cursor: pointer;
      box-shadow: 0 2px 6px rgba(54, 38, 22, 0.14); transition: all 0.15s ease;
    }}
    .cal-expand-btn:hover {{ border-color: var(--accent-warm); color: var(--accent-warm); }}
    .cal-extra-strip {{
      margin-top: 7px; padding-top: 6px; border-top: 1px dashed var(--border-strong);
      font-size: 10.2px; font-weight: 700; color: var(--ink-2); line-height: 1.4;
      display: flex; flex-wrap: wrap; justify-content: center; gap: 4px 8px;
    }}
    .cal-extra-chip {{ white-space: nowrap; }}
    .cal-extra-chip b {{ font-family: var(--font-mono); color: var(--accent-warm); font-weight: 800; margin-left: 2px; }}
    .flip-cal-mini {{
      position: relative; width: 178px;
      background: var(--paper); border: 1px solid var(--border-strong);
      border-top: 4px solid var(--mini-c, var(--accent)); border-radius: 13px; padding: 15px 12px 10px;
      box-shadow: 0 4px 0 -2px var(--paper-edge), 0 5px 0 -1px var(--border-strong), 0 14px 22px -6px rgba(54, 38, 22, 0.22);
      text-align: center;
    }}
    .flip-cal-mini .cal-rings {{ top: -8px; gap: 38px; }}
    .flip-cal-mini .cal-ring {{ width: 9px; height: 18px; }}
    .flip-cal-mini .cal-kicker {{ font-size: 10.5px; margin-bottom: 6px; color: var(--mini-c, var(--accent)); white-space: nowrap; overflow: hidden; text-overflow: ellipsis; }}
    .flip-cal-mini .cal-digit {{ min-width: 26px; height: 34px; font-size: 18px; border-radius: 6px; }}
    .flip-cal-mini .cal-label {{ font-size: 11px; }}
    .flip-cal-mini .cal-sub {{ margin-top: 6px; font-size: 10px; }}

    /* Desk Item: Round Birch-Wood Mastery Coaster */
    .desk-coaster {{ width: 176px; display: flex; flex-direction: column; align-items: center; gap: 8px; }}
    .wood-coaster {{
      width: 146px; height: 146px; border-radius: 50%; padding: 11px;
      background:
        repeating-radial-gradient(circle at 46% 42%, rgba(162, 126, 84, 0.16) 0px, rgba(162, 126, 84, 0.16) 2px, transparent 2px, transparent 7px),
        linear-gradient(145deg, var(--wood-top), var(--wood-front) 70%, var(--wood-edge));
      box-shadow: inset 0 2px 4px rgba(255,255,255,0.48), inset 0 -3px 6px rgba(60,40,20,0.24), 0 14px 24px -6px rgba(56, 38, 20, 0.28);
      display: grid; place-items: center;
    }}
    .coaster-inner {{
      width: 100%; height: 100%; border-radius: 50%; background: var(--paper); border: 1px solid var(--border);
      box-shadow: inset 0 2px 6px rgba(0,0,0,0.06); position: relative; display: grid; place-items: center;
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
    .desk-cont-btn {{ padding: 5px 12px; font-size: 11.6px; box-shadow: var(--shadow-sm); }}

    /* Desk Item: Washi-Taped Editable Sticky Note */
    .desk-sticky {{
      position: relative; width: 178px;
      background: var(--sticky-bg); border: 1px solid var(--sticky-border);
      border-radius: 4px 4px 12px 4px; padding: 20px 13px 11px;
      box-shadow: 0 12px 22px -6px rgba(64, 48, 22, 0.22), 0 1px 0 rgba(255,255,255,0.5) inset;
      color: var(--sticky-ink);
    }}
    .desk-sticky::before {{
      content: ""; position: absolute; top: -10px; left: 50%; transform: translateX(-50%) rotate(-3deg);
      width: 68px; height: 19px; background: var(--washi);
      border-left: 1px dashed rgba(255,255,255,0.55); border-right: 1px dashed rgba(255,255,255,0.55);
      box-shadow: 0 1px 3px rgba(0,0,0,0.08);
    }}
    .sticky-head {{ font-size: 10.5px; font-weight: 800; letter-spacing: 0.6px; opacity: 0.72; margin-bottom: 4px; display: flex; justify-content: space-between; }}
    .sticky-textarea {{
      width: 100%; min-height: 76px; resize: none; border: none; outline: none; background: transparent;
      color: var(--sticky-ink); font-family: var(--font-sans); font-size: 12px; line-height: 1.55; font-weight: 600; cursor: text;
    }}

    /* Desk Item: Offline Electronic Wooden Fish */
    .desk-muyu {{ position: relative; width: 164px; display: flex; flex-direction: column; align-items: center; gap: 6px; }}
    .muyu-stage {{ position: relative; width: 144px; height: 118px; display: grid; place-items: center; }}
    .muyu-cushion {{
      position: absolute; bottom: 4px; width: 128px; height: 52px; border-radius: 50%;
      background: radial-gradient(ellipse at 42% 35%, #d99474 0%, #b5654d 58%, #854330 100%);
      box-shadow: inset 0 2px 5px rgba(255, 232, 212, 0.35), inset 0 -4px 8px rgba(48, 20, 12, 0.35), 0 12px 18px -4px rgba(52, 32, 18, 0.34);
    }}
    .muyu-cushion::after {{ content: ""; position: absolute; inset: 7px 10px; border-radius: 50%; border: 1.4px dashed rgba(255, 232, 200, 0.48); pointer-events: none; }}
    .muyu-ripple {{
      position: absolute; left: 50%; top: 52%; width: 78px; height: 52px;
      transform: translate(-50%, -50%) scale(0.75);
      border-radius: 50%; border: 2px solid rgba(214, 158, 76, 0.78); opacity: 0; pointer-events: none;
    }}
    .muyu-fish-svg {{
      position: relative; z-index: 2; width: 112px; height: 86px; margin-top: -10px;
      transform-origin: 50% 78%; filter: drop-shadow(0 8px 10px rgba(44, 24, 12, 0.32));
    }}
    .muyu-mallet {{
      position: absolute; right: 2px; top: 4px; width: 62px; height: 52px; z-index: 4;
      transform-origin: 86% 24%; transform: rotate(10deg); pointer-events: none;
      filter: drop-shadow(0 4px 6px rgba(40, 24, 12, 0.28));
    }}
    .muyu-stage.is-knocking .muyu-fish-svg {{ animation: muyuSquish 0.24s cubic-bezier(0.22, 0.9, 0.34, 1.35); }}
    .muyu-stage.is-knocking .muyu-mallet {{ animation: muyuMalletHit 0.26s cubic-bezier(0.28, 0.92, 0.36, 1); }}
    .muyu-stage.is-knocking .muyu-ripple {{ animation: muyuRippleOut 0.56s ease-out; }}
    @keyframes muyuSquish {{ 0% {{ transform: scale(1, 1); }} 35% {{ transform: scale(1.05, 0.86) translateY(4px); }} 70% {{ transform: scale(0.97, 1.04) translateY(-1px); }} 100% {{ transform: scale(1, 1); }} }}
    @keyframes muyuMalletHit {{ 0% {{ transform: rotate(10deg); }} 30% {{ transform: rotate(-28deg) translate(-4px, 6px); }} 100% {{ transform: rotate(10deg); }} }}
    @keyframes muyuRippleOut {{ 0% {{ opacity: 0.9; transform: translate(-50%, -50%) scale(0.75); }} 100% {{ opacity: 0; transform: translate(-50%, -50%) scale(1.95); }} }}
    .muyu-float {{
      position: absolute; left: 50%; top: 8px; z-index: 12; transform: translateX(-50%);
      white-space: nowrap; font-family: var(--font-serif); font-size: 13px; font-weight: 900;
      color: #b56522; text-shadow: 0 1px 0 rgba(255, 250, 238, 0.95); pointer-events: none;
      animation: muyuFloatUp 0.85s ease-out forwards;
    }}
    [data-mode="dark"] .muyu-float {{ color: #f6cf7f; text-shadow: 0 2px 6px rgba(0,0,0,0.7); }}
    @keyframes muyuFloatUp {{ 0% {{ opacity: 0; transform: translate(-50%, 6px) scale(0.9); }} 18% {{ opacity: 1; transform: translate(-50%, -4px) scale(1.06); }} 100% {{ opacity: 0; transform: translate(-50%, -48px) scale(1); }} }}
    .muyu-bar {{
      display: inline-flex; align-items: center; gap: 4px; padding: 3px 6px; border-radius: 999px;
      background: color-mix(in srgb, var(--paper) 92%, transparent);
      border: 1px solid var(--border-strong); box-shadow: var(--shadow-sm);
      font-size: 10.8px; font-weight: 800; color: var(--ink);
    }}
    .muyu-count {{ padding: 0 5px; font-family: var(--font-mono); white-space: nowrap; }}
    .muyu-ctrl {{
      border: 1px solid transparent; background: var(--paper-2); color: var(--ink-2);
      font-family: inherit; font-size: 10px; font-weight: 800; line-height: 1;
      padding: 4px 6px; border-radius: 999px; cursor: pointer; transition: all 0.14s ease;
    }}
    .muyu-ctrl:hover {{ border-color: var(--accent-warm); color: var(--accent-warm); }}
    .muyu-ctrl.active {{ background: var(--accent-warm); color: #fff; border-color: var(--accent-warm); }}

    /* Desk Item: 3D Tilted Hardcover / Spiral Course Notebook */
    .desk-notebook {{
      --nb-c: #58728a;
      position: relative; width: 192px; height: 254px;
      border-radius: 7px 14px 14px 7px;
      background:
        radial-gradient(rgba(255,255,255,0.12) 1px, transparent 1px),
        linear-gradient(150deg, rgba(255,252,244,0.18) 0%, transparent 45%, rgba(0,0,0,0.18) 100%),
        var(--nb-c);
      background-size: 6px 6px, 100% 100%, 100% 100%;
      box-shadow:
        4px 4px 0 0 #efe7d8, 5px 5px 0 0 #d5c7b2, 8px 8px 0 0 #f6efe2,
        9px 9px 0 0 #cfc0a8, 11px 11px 0 0 #ebe2d3,
        16px 22px 32px -6px rgba(42, 28, 14, 0.34);
      padding: 20px 16px 16px 24px;
      display: flex; flex-direction: column; justify-content: space-between;
      color: #fffaf0; backface-visibility: hidden;
    }}
    .desk-notebook::before {{
      content: ""; position: absolute; inset: 0; border-radius: inherit;
      box-shadow: inset 10px 0 18px rgba(0,0,0,0.16), inset 0 1px 0 rgba(255,255,255,0.28); pointer-events: none;
    }}
    .desk-notebook.style-spiral .nb-spiral {{
      position: absolute; left: -11px; top: 18px; bottom: 18px; width: 22px;
      display: flex; flex-direction: column; justify-content: space-between; pointer-events: none; z-index: 3;
    }}
    .nb-coil {{
      height: 8px; width: 22px; border-radius: 999px;
      background: linear-gradient(90deg, #9a7442 0%, #ebd5a8 44%, #7a582c 88%);
      box-shadow: 0 2px 3px rgba(0,0,0,0.28);
    }}
    .desk-notebook.style-cloth .nb-cloth-spine {{
      position: absolute; left: 0; top: 0; bottom: 0; width: 20px; border-radius: 7px 0 0 7px;
      background: linear-gradient(90deg, rgba(0,0,0,0.24), rgba(255,255,255,0.12) 45%, rgba(0,0,0,0.14));
      border-right: 1px dashed rgba(255, 248, 232, 0.3); pointer-events: none;
    }}
    .desk-notebook.style-cloth .nb-elastic {{
      position: absolute; right: 16px; top: 0; bottom: 0; width: 10px;
      background: linear-gradient(90deg, rgba(0,0,0,0.20), rgba(255,255,255,0.12), rgba(0,0,0,0.24));
      box-shadow: 0 0 4px rgba(0,0,0,0.25); pointer-events: none;
    }}
    .nb-ribbon {{
      position: absolute; bottom: -18px; left: 38px; width: 12px; height: 26px;
      background: linear-gradient(180deg, #b55a44, #934432);
      clip-path: polygon(0 0, 100% 0, 100% 100%, 50% 78%, 0 100%);
      box-shadow: 0 3px 5px rgba(0,0,0,0.24); pointer-events: none;
    }}
    .nb-top-row {{
      position: relative; z-index: 2; display: flex; align-items: center; justify-content: space-between;
      font-family: var(--font-mono); font-size: 10px; font-weight: 800; letter-spacing: 0.6px; color: rgba(255, 248, 232, 0.85);
    }}
    .nb-label-tape {{
      position: relative; z-index: 2; align-self: center; width: 100%; margin: auto 0;
      background: #fbf5e8; color: #2c231c; padding: 12px 10px; text-align: center; border-radius: 2px;
      box-shadow: 0 3px 8px rgba(32, 20, 10, 0.22), inset 0 0 0 1px rgba(176, 152, 120, 0.22);
      clip-path: polygon(0 4%, 3% 0, 97% 2%, 100% 6%, 98% 96%, 95% 100%, 2% 98%, 0 92%);
      transform: rotate(-1.2deg);
    }}
    .nb-label-title {{ font-family: var(--font-serif); font-size: 17.5px; font-weight: 900; letter-spacing: 0.6px; line-height: 1.28; color: #2a211a; }}
    .nb-label-sub {{ margin-top: 3px; font-size: 10px; font-weight: 700; color: #7b6959; font-family: var(--font-mono); }}
    .nb-foot {{ position: relative; z-index: 2; display: flex; flex-direction: column; gap: 5px; }}
    .nb-foot-row {{ display: flex; align-items: center; justify-content: space-between; font-size: 11.2px; font-weight: 700; color: #fffaf0; text-shadow: 0 1px 2px rgba(0,0,0,0.28); }}
    .nb-prog-bar {{ height: 5px; border-radius: 999px; background: rgba(255,255,255,0.24); overflow: hidden; }}
    .nb-prog-bar i {{ display: block; height: 100%; background: #f8e5b6; border-radius: 999px; transition: width 0.4s ease; }}
    .nb-preview-badge {{ padding: 1px 6px; border-radius: 4px; background: rgba(246, 226, 179, 0.94); color: #5c3a00; font-size: 9.5px; font-weight: 800; border: 1px dashed #9a6400; }}
    .desk-notebook.is-preview {{ outline: 2px dashed rgba(246, 226, 179, 0.85); outline-offset: -6px; }}
    .desk-mini-open-hint {{
      position: absolute; bottom: -26px; left: 50%; transform: translateX(-50%);
      white-space: nowrap; font-size: 10.5px; font-weight: 800; padding: 2px 9px; border-radius: 999px;
      background: var(--ink); color: var(--paper); opacity: 0; pointer-events: none; transition: opacity 0.16s; box-shadow: var(--shadow-sm);
    }}
    .desk-item:hover .desk-mini-open-hint {{ opacity: 1; }}

    /* =====================================================================
       SCENE 2: STUDY ROOM — RETURN DOOR + TRULY-3D DRAGGABLE BOOKSHELF
       ===================================================================== */
    .lib-layout {{ display: grid; grid-template-columns: 266px minmax(0, 1fr); gap: 28px; align-items: start; }}
    .lib-aside {{ display: flex; flex-direction: column; gap: 16px; }}
    .lib-card {{ background: var(--paper); border: 1px solid var(--border); border-radius: 16px; padding: 15px 16px; box-shadow: var(--shadow-sm); }}
    .lib-stats-grid {{ display: grid; grid-template-columns: repeat(2, 1fr); gap: 8px; margin-top: 8px; }}
    .dn-item {{ background: var(--paper-2); border-radius: 9px; padding: 7px 9px; }}
    .dn-num {{ font-size: 16.5px; font-weight: 800; color: var(--ink); font-variant-numeric: tabular-nums; line-height: 1.2; }}
    .dn-lbl {{ font-size: 10.5px; color: var(--ink-3); }}

    /* Scenic Return Door Card inside Library Sidebar (#libReturnDoor) */
    .lib-return-door {{
      width: 100%; border: 1.5px solid var(--border-strong); border-radius: 18px;
      background: linear-gradient(155deg, var(--paper) 0%, var(--paper-2) 100%);
      padding: 14px 14px; cursor: pointer; text-align: left; color: var(--ink);
      display: flex; align-items: center; gap: 12px;
      box-shadow: var(--shadow-sm);
      transition: transform 0.18s ease, box-shadow 0.2s ease, border-color 0.18s ease;
    }}
    .lib-return-door:hover {{ border-color: var(--accent-warm); transform: translateY(-2px); box-shadow: var(--shadow-md); }}
    .lib-return-door.is-drop-ready {{ border-style: dashed; border-color: var(--accent-warm); box-shadow: 0 0 0 3px rgba(181, 101, 77, 0.2); }}
    .lib-return-door.is-drop-open {{
      border-color: var(--accent-warm); background: var(--accent-warm-soft);
      transform: scale(1.03); box-shadow: 0 0 0 4px rgba(181, 101, 77, 0.35), var(--shadow-md);
    }}
    .mini-door-icon {{
      width: 48px; height: 64px; flex-shrink: 0; border-radius: 26px 26px 4px 4px;
      background: linear-gradient(145deg, #c69f6f, #8f6239);
      padding: 4px 4px 0; perspective: 400px; box-shadow: inset 0 2px 4px rgba(0,0,0,0.28);
    }}
    .mini-door-leaf {{
      width: 100%; height: 100%; border-radius: 22px 22px 2px 2px;
      background: linear-gradient(160deg, #a67849, #724a28);
      transform-origin: left center; transition: transform 0.28s ease;
      display: flex; align-items: center; justify-content: center; font-size: 16px;
      position: relative;
    }}
    .mini-door-leaf::after {{ content: ""; position: absolute; right: 5px; top: 56%; width: 5px; height: 5px; border-radius: 50%; background: #f2d89f; }}
    .lib-return-door:hover .mini-door-leaf,
    .lib-return-door.is-drop-open .mini-door-leaf {{ transform: rotateY(-36deg); }}

    /* Compact Library Theme Toggle Row */
    .lib-theme-row {{ display: flex; align-items: center; justify-content: space-between; gap: 8px; }}

    .shelf-stage {{ min-width: 0; }}
    .shelf-toolbar {{ display: flex; flex-wrap: wrap; align-items: center; justify-content: space-between; gap: 10px; margin-bottom: 14px; }}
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
    .view-switch {{ display: inline-flex; padding: 2px; border-radius: 999px; border: 1px solid var(--border-strong); background: var(--paper); }}
    .view-switch button {{ border: none; background: transparent; color: var(--ink-2); font-family: inherit; font-size: 11.8px; font-weight: 700; padding: 4px 10px; border-radius: 999px; cursor: pointer; }}
    .view-switch button.active {{ background: var(--accent-warm-soft); color: var(--accent-warm); }}

    .bookshelf-stack {{ display: flex; flex-direction: column; gap: 36px; padding: 6px 4px 18px; }}
    .shelf-unit {{ position: relative; display: flex; flex-direction: column; }}
    .shelf-books-row {{
      position: relative; z-index: 2; display: flex; align-items: flex-end; justify-content: flex-start;
      gap: 20px; min-height: 254px; padding: 48px 28px 0;
      perspective: 1150px; perspective-origin: 42% -8%; overflow-x: visible;
    }}
    .shelf-unit.is-drop-target .shelf-plank {{ box-shadow: 0 0 0 2px var(--accent-warm), var(--wood-shadow); }}
    .shelf-plank {{
      position: relative; z-index: 1; margin-top: -1px; height: 24px; border-radius: 4px 4px 7px 7px;
      background:
        repeating-linear-gradient(90deg, rgba(130, 96, 58, 0.065) 0px, rgba(130, 96, 58, 0.065) 2px, transparent 2px, transparent 16px),
        linear-gradient(180deg, var(--wood-top) 0%, var(--wood-top) 26%, var(--wood-front) 26%, var(--wood-front-2) 86%, var(--wood-edge) 100%);
      box-shadow: var(--wood-shadow);
    }}
    .shelf-plank::before {{ content: ""; position: absolute; left: 10px; right: 10px; top: 0; height: 2px; background: rgba(255, 250, 238, 0.42); pointer-events: none; }}
    .drop-slot-indicator {{ flex: 0 0 5px; height: 196px; border-radius: 999px; background: var(--accent-warm); box-shadow: 0 0 12px var(--accent-warm); align-self: flex-end; margin-bottom: 4px; pointer-events: none; }}

    .shelf-draggable {{
      position: relative; display: flex; align-items: flex-end; cursor: grab;
      user-select: none; -webkit-user-select: none; touch-action: none; flex-shrink: 0;
      transition: transform 0.28s cubic-bezier(0.22, 0.92, 0.28, 1), opacity 0.18s ease;
    }}
    .shelf-draggable.is-drag-src {{ opacity: 0.28; transform: scale(0.96); }}
    .shelf-drag-ghost {{
      position: fixed; z-index: 200; pointer-events: none;
      transform: translate(-50%, -58%) scale(1.06) rotate(-4deg);
      filter: drop-shadow(0 26px 32px rgba(36, 24, 12, 0.36)); opacity: 0.94;
    }}

    /* Ghost Recessed Slot for Books Currently Out on the Desk */
    .book-on-desk-slot {{
      position: relative; width: 62px; height: 194px; margin-right: 12px;
      border-radius: 6px 6px 2px 2px;
      border: 1.8px dashed var(--border-strong);
      background: color-mix(in srgb, var(--paper) 46%, transparent);
      color: var(--ink-3);
      display: flex; flex-direction: column; align-items: center; justify-content: space-between;
      padding: 10px 4px 8px;
      transition: border-color 0.16s ease, background 0.16s ease;
    }}
    .book-on-desk-slot:hover {{ border-color: var(--accent-warm); background: color-mix(in srgb, var(--paper) 82%, transparent); }}
    .bods-tag {{ font-size: 9px; font-weight: 800; padding: 1px 5px; border-radius: 4px; background: var(--accent-warm-soft); color: var(--accent-warm); }}
    .bods-title {{ writing-mode: vertical-rl; font-family: var(--font-serif); font-size: 13px; font-weight: 700; letter-spacing: 2px; opacity: 0.72; max-height: 112px; overflow: hidden; }}
    .bods-recall {{
      border: 1px solid var(--border-strong); background: var(--paper); color: var(--ink-2);
      font-family: inherit; font-size: 9.5px; font-weight: 800; padding: 2px 6px; border-radius: 999px; cursor: pointer;
    }}
    .bods-recall:hover {{ border-color: var(--accent-warm); color: var(--accent-warm); }}

    /* Truly-3D Multi-Face Upright Book */
    .book-3d {{
      --book-c: #3d5a80; --book-h: 206px; --book-w: 62px; --book-d: 28px;
      position: relative; width: var(--book-w); height: var(--book-h); margin-right: 22px;
      border: none; padding: 0; background: transparent; cursor: grab;
      transform-style: preserve-3d; transform-origin: bottom center;
      transform: rotateY(-25deg) rotateX(-5deg);
      transition: transform 0.32s cubic-bezier(0.22, 0.92, 0.28, 1);
    }}
    .book-3d::after {{
      content: ""; position: absolute; left: -4px; right: -26px; bottom: -5px; height: 11px;
      background: radial-gradient(ellipse at 46% 50%, rgba(44, 28, 14, 0.46) 0%, rgba(44, 28, 14, 0.16) 55%, transparent 82%);
      transform: translateZ(-12px); pointer-events: none;
    }}
    .shelf-draggable:hover .book-3d {{ transform: translateY(-12px) translateZ(24px) rotateY(-34deg) rotateX(-7deg) rotateZ(-1deg); }}
    .book-3d.is-pulled {{ transform: translateY(-20px) translateZ(36px) rotateY(-38deg) rotateX(-7deg) scale(1.04); }}
    .book-spine {{
      position: relative; width: 100%; height: 100%; border-radius: 5px 2px 2px 4px;
      background:
        linear-gradient(90deg, rgba(255,250,240,0.28) 0%, rgba(255,250,240,0.08) 20%, rgba(240,232,216,0.06) 48%, rgba(0,0,0,0.26) 100%),
        var(--book-c);
      filter: saturate(0.80) brightness(0.97); color: #fdf9f2;
      box-shadow: -3px 4px 10px rgba(36, 24, 14, 0.20), inset 0 1px 0 rgba(255,255,255,0.28);
      display: flex; flex-direction: column; align-items: center; justify-content: space-between;
      padding: 13px 6px 11px; backface-visibility: hidden;
    }}
    .book-spine::before, .book-spine::after {{ content: ""; width: 74%; height: 2px; background: linear-gradient(90deg, rgba(247,229,188,0.35), rgba(252,238,200,0.78), rgba(247,229,188,0.35)); border-radius: 2px; flex-shrink: 0; }}
    .book-side {{
      position: absolute; top: 0; left: calc(100% - 1px); width: var(--book-d); height: 100%;
      transform-origin: left center; transform: rotateY(90deg); border-radius: 0 3px 3px 0;
      background:
        linear-gradient(90deg, rgba(0,0,0,0.16) 0%, rgba(255,252,244,0) 22%, rgba(0,0,0,0.08) 100%),
        repeating-linear-gradient(90deg, #f8f2e6 0px, #f8f2e6 2px, #dfd2be 2px, #dfd2be 3.2px);
      border-top: 4px solid color-mix(in srgb, var(--book-c) 72%, #1a1410);
      border-bottom: 4px solid color-mix(in srgb, var(--book-c) 72%, #1a1410);
      border-right: 3px solid color-mix(in srgb, var(--book-c) 68%, #1a1410);
      box-shadow: inset 2px 0 5px rgba(0,0,0,0.22); pointer-events: none;
    }}
    .book-top-pages {{
      position: absolute; left: 2px; top: calc(var(--book-d) * -1 + 1px); width: calc(100% - 2px); height: var(--book-d);
      transform-origin: bottom center; transform: rotateX(90deg);
      background:
        linear-gradient(180deg, rgba(0,0,0,0.14) 0%, transparent 45%),
        repeating-linear-gradient(0deg, #f9f4ea 0px, #f9f4ea 2px, #e3d7c4 2px, #e3d7c4 3px);
      border-left: 3px solid color-mix(in srgb, var(--book-c) 75%, #2a2018);
      border-right: 3px solid color-mix(in srgb, var(--book-c) 75%, #2a2018);
      border-top: 2px solid color-mix(in srgb, var(--book-c) 70%, #2a2018); pointer-events: none;
    }}
    .book-spine-code {{ font-family: var(--font-mono); font-size: 9.5px; font-weight: 800; color: rgba(255, 248, 232, 0.88); margin-top: 2px; }}
    .book-spine-title {{ writing-mode: vertical-rl; font-family: var(--font-serif); font-size: 14.5px; font-weight: 700; letter-spacing: 2.2px; color: #fffaf0; text-shadow: 0 1px 2px rgba(0,0,0,0.3); max-height: 118px; overflow: hidden; flex: 1; display: flex; align-items: center; justify-content: center; }}
    .book-pin-dot {{ position: absolute; top: 6px; right: 6px; font-size: 10px; line-height: 1; }}
    .book-prog-strip {{ width: 72%; height: 4px; border-radius: 999px; background: rgba(255,255,255,0.24); overflow: hidden; margin-bottom: 2px; flex-shrink: 0; }}
    .book-prog-strip i {{ display: block; height: 100%; border-radius: 999px; background: #f6e2b3; }}
    .book-caption {{
      position: absolute; left: 50%; top: -36px; transform: translateX(-50%);
      white-space: nowrap; font-size: 11px; font-weight: 800; padding: 3px 9px; border-radius: 999px;
      background: var(--ink); color: var(--paper); opacity: 0; pointer-events: none; transition: opacity 0.16s, transform 0.16s; box-shadow: var(--shadow-sm); z-index: 20;
    }}
    .shelf-draggable:hover .book-caption {{ opacity: 1; transform: translateX(-50%) translateY(-2px); }}
    .book-3d.is-preview .book-spine {{ outline: 1.5px dashed #f6e2b3; outline-offset: -4px; }}
    .book-preview-tag {{ font-size: 9px; font-weight: 800; padding: 1px 4px; border-radius: 4px; background: rgba(246, 226, 179, 0.94); color: #5c3a00; margin-bottom: 2px; }}

    /* Shelf Props */
    .prop-book {{ --book-c: #8d9f87; --book-h: 164px; --book-w: 36px; --book-d: 24px; position: relative; width: var(--book-w); height: var(--book-h); margin-right: 14px; transform-style: preserve-3d; transform: rotateY(-24deg) rotateX(-5deg); transition: transform 0.28s ease; }}
    .shelf-draggable:hover .prop-book {{ transform: translateY(-6px) rotateY(-32deg) rotateX(-6deg); }}
    .prop-book.is-leaning {{ transform: rotateZ(8deg) rotateY(-24deg) rotateX(-5deg); transform-origin: bottom left; margin-right: 22px; }}
    .shelf-draggable:hover .prop-book.is-leaning {{ transform: translateY(-4px) rotateZ(4deg) rotateY(-32deg) rotateX(-6deg); }}
    .prop-book .book-spine {{ padding: 10px 3px; }}
    .prop-book .book-spine-title {{ font-size: 11px; letter-spacing: 1.5px; opacity: 0.85; }}
    .prop-stack {{ position: relative; width: 108px; height: 56px; display: flex; flex-direction: column; justify-content: flex-end; align-items: center; filter: drop-shadow(0 6px 8px rgba(46, 30, 14, 0.24)); }}
    .h-book {{ position: relative; height: 22px; border-radius: 4px 2px 2px 4px; display: flex; align-items: center; justify-content: center; font-family: var(--font-serif); font-size: 10px; font-weight: 700; color: #fffaf0; letter-spacing: 1px; box-shadow: inset 0 2px 0 rgba(255,255,255,0.22), inset 0 -2px 0 rgba(0,0,0,0.18); }}
    .h-book::after {{ content: ""; position: absolute; right: 2px; top: 3px; bottom: 3px; width: 8px; background: repeating-linear-gradient(180deg, #f8f2e6 0px, #f8f2e6 2px, #dfd2be 2px, #dfd2be 3.2px); border-radius: 1px; }}
    .h-book.hb1 {{ width: 102px; background: linear-gradient(180deg, #98a993, #778a72); }}
    .h-book.hb2 {{ width: 88px; background: linear-gradient(180deg, #cfa988, #a98260); margin-bottom: -1px; transform: translateX(-4px); }}
    .prop-plant {{ position: relative; width: 68px; height: 92px; display: flex; align-items: flex-end; justify-content: center; filter: drop-shadow(0 7px 10px rgba(44, 28, 14, 0.22)); }}
    .prop-hourglass {{ position: relative; width: 54px; height: 94px; display: flex; align-items: flex-end; justify-content: center; filter: drop-shadow(0 7px 10px rgba(44, 28, 14, 0.24)); }}
    .prop-hourglass svg {{ transition: transform 0.65s cubic-bezier(0.32, 0.9, 0.3, 1.15); transform-origin: center 50%; }}
    .prop-hourglass.is-flipped svg {{ transform: rotate(180deg); }}
    .prop-lamp {{ position: relative; width: 76px; height: 118px; display: flex; align-items: flex-end; justify-content: center; filter: drop-shadow(0 8px 12px rgba(44, 28, 14, 0.26)); }}
    .prop-lamp::before {{ content: ""; position: absolute; left: 50%; top: 34px; width: 220px; height: 220px; transform: translate(-50%, -50%); border-radius: 50%; pointer-events: none; z-index: -1; background: radial-gradient(circle, rgba(255, 212, 126, 0.42) 0%, rgba(255, 198, 102, 0.14) 38%, transparent 72%); opacity: 0; transition: opacity 0.3s ease; }}
    [data-mode="dark"] .prop-lamp::before {{ opacity: 1; }}
    .lamp-shade-glow {{ opacity: 0; transition: opacity 0.25s ease; }}
    [data-mode="dark"] .lamp-shade-glow {{ opacity: 1; }}
    [data-mode="dark"] .lamp-shade-body {{ fill: #f5cf82; }}
    .shelf-hint {{ margin-top: 6px; font-size: 12px; color: var(--ink-3); text-align: center; }}

    /* Compact List View */
    .course-list {{ display: flex; flex-direction: column; gap: 10px; }}
    .list-row {{ background: var(--paper); border: 1px solid var(--border); border-left: 5px solid var(--row-c, var(--accent)); border-radius: 13px; padding: 13px 16px; box-shadow: var(--shadow-sm); display: flex; align-items: center; justify-content: space-between; gap: 14px; flex-wrap: wrap; }}
    .list-row.is-preview {{ border-style: dashed; border-color: #b45309; border-left-style: solid; }}
    .list-main {{ flex: 1 1 260px; min-width: 0; }}
    .list-title {{ font-family: var(--font-serif); font-size: 16.5px; font-weight: 800; color: var(--ink); margin: 0 0 3px; }}
    .list-meta {{ font-size: 12px; color: var(--ink-3); display: flex; gap: 8px; flex-wrap: wrap; }}
    .list-prog {{ flex: 0 0 150px; }}
    .lp-track {{ height: 6px; background: var(--paper-edge); border-radius: 999px; overflow: hidden; margin-top: 4px; }}
    .lp-fill {{ height: 100%; background: var(--row-c, var(--accent)); border-radius: 999px; }}
    .list-actions {{ display: inline-flex; gap: 7px; flex-wrap: wrap; }}
    .c-preview-badge {{ font-size: 11px; font-weight: 800; padding: 1px 7px; border-radius: 999px; background: #fef6e4; color: #b45309; border: 1px dashed #b45309; }}
    [data-mode="dark"] .c-preview-badge {{ background: rgba(224, 175, 104, 0.16); color: #f6d594; border-color: #e0af68; }}

    /* ===== Bi-Fold Book Spread Modal (FLIP + 3D Cover Hinge) ===== */
    .modal-backdrop {{
      display: none; position: fixed; inset: 0; z-index: 120;
      background: rgba(38, 30, 22, 0.44); backdrop-filter: blur(5px);
      align-items: center; justify-content: center; padding: 20px 14px;
    }}
    .modal-backdrop.open {{ display: flex; }}
    .modal-backdrop.align-top {{ align-items: flex-start; padding-top: 8vh; }}
    .modal-backdrop.book-modal-bg {{ display: flex; visibility: hidden; opacity: 0; pointer-events: none; transition: opacity 0.34s ease, visibility 0.34s ease; }}
    .modal-backdrop.book-modal-bg.open {{ visibility: visible; opacity: 1; pointer-events: auto; }}
    .modal-backdrop.book-modal-bg.is-closing {{ opacity: 0; pointer-events: none; }}
    .folio-stage {{ perspective: 1600px; display: flex; align-items: center; justify-content: center; width: 100%; height: 100%; pointer-events: none; }}
    .folio-book {{
      position: relative; pointer-events: auto; width: min(830px, 96vw); max-height: 86vh;
      display: grid; grid-template-columns: 1fr 1fr;
      background: var(--paper); border: 1px solid var(--border-strong); border-radius: 14px;
      box-shadow: 0 32px 72px rgba(30, 20, 12, 0.30), 0 0 0 1px rgba(255,255,255,0.4) inset;
      transform-style: preserve-3d; transform-origin: center center; will-change: transform, opacity;
      transition: transform 0.44s cubic-bezier(0.22, 1, 0.36, 1), opacity 0.30s ease;
    }}
    .folio-book.no-trans {{ transition: none !important; }}
    .folio-book.no-trans .folio-cover-leaf {{ transition: none !important; }}
    .folio-cover-leaf {{
      position: absolute; top: 0; right: 0; width: 50%; height: 100%; z-index: 6; pointer-events: none;
      border-radius: 0 14px 14px 0; transform-origin: left center; transform: rotateY(0deg); backface-visibility: hidden;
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
    .folio-cover-label {{ background: #fbf5e8; color: #2a211a; padding: 18px 22px; border-radius: 3px; text-align: center; box-shadow: 0 4px 12px rgba(0,0,0,0.22); transform: rotate(-1.2deg); }}
    .folio-cover-label h3 {{ margin: 0; font-family: var(--font-serif); font-size: 22px; font-weight: 900; }}
    .folio-cover-label span {{ display: block; margin-top: 5px; font-family: var(--font-mono); font-size: 11px; color: #7a6856; font-weight: 700; }}
    .folio-book.is-unfolded .folio-cover-leaf {{ transform: rotateY(-176deg); opacity: 0; }}
    .folio-book.is-folding .folio-cover-leaf {{ transform: rotateY(0deg); opacity: 1; transition: transform 0.36s cubic-bezier(0.4, 0, 0.2, 1), opacity 0.16s ease; }}
    .folio-book .folio-page {{ transition: opacity 0.26s ease; }}
    .folio-book.is-folding .folio-page {{ opacity: 0.22; }}
    .folio-book::before {{ content: ""; position: absolute; top: 0; bottom: 0; left: 50%; width: 32px; transform: translateX(-50%); pointer-events: none; z-index: 2; background: linear-gradient(90deg, transparent, rgba(50, 36, 22, 0.08) 46%, rgba(50, 36, 22, 0.14) 50%, rgba(50, 36, 22, 0.06) 56%, transparent); }}
    .washi-tape {{ position: absolute; top: 8px; right: -12px; width: 78px; height: 20px; z-index: 5; background: var(--washi); transform: rotate(34deg); pointer-events: none; box-shadow: 0 1px 3px rgba(0,0,0,0.08); border-left: 1px dashed rgba(255,255,255,0.5); border-right: 1px dashed rgba(255,255,255,0.5); }}
    .folio-page {{ padding: 28px 30px; overflow-y: auto; max-height: 86vh; display: flex; flex-direction: column; gap: 14px; border-radius: 14px; }}
    .folio-left {{ background: var(--paper); border-top-right-radius: 0; border-bottom-right-radius: 0; }}
    .folio-right {{ background: linear-gradient(135deg, var(--paper) 0%, var(--paper-2) 100%); border-top-left-radius: 0; border-bottom-left-radius: 0; }}
    .folio-kicker-row {{ display: flex; align-items: center; justify-content: space-between; gap: 8px; font-family: var(--font-mono); font-size: 11px; font-weight: 700; color: var(--ink-3); }}
    .folio-title {{ margin: 0; font-family: var(--font-serif); font-size: 23px; font-weight: 800; line-height: 1.3; color: var(--ink); }}
    .folio-chapters {{ display: flex; flex-direction: column; gap: 5px; }}
    .folio-ch-link {{ display: flex; align-items: center; gap: 8px; padding: 6px 8px; border-radius: 7px; border-bottom: 1px solid var(--border); text-decoration: none; color: var(--ink-2); font-size: 12.8px; font-weight: 600; transition: background 0.14s, padding-left 0.14s; }}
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
    .topic-chip {{ border: 1px solid var(--border-strong); background: var(--paper); color: var(--ink-2); font-family: inherit; font-size: 12px; font-weight: 600; padding: 4px 10px; border-radius: 999px; cursor: pointer; }}
    .topic-chip:hover {{ border-color: var(--book-accent, var(--accent)); color: var(--book-accent, var(--accent)); }}
    .folio-desc {{ margin: 0; font-size: 13px; color: var(--ink-2); line-height: 1.6; }}
    .folio-meta {{ font-size: 12px; color: var(--ink-3); padding: 8px 11px; border-radius: 9px; background: var(--paper); border: 1px solid var(--border); }}
    .folio-actions {{ display: flex; flex-direction: column; gap: 8px; margin-top: auto; padding-top: 6px; }}
    .folio-actions .btn {{ width: 100%; height: 39px; font-size: 13.2px; }}
    .folio-branch-link {{ text-align: center; font-size: 12px; color: var(--ink-3); text-decoration: underline; text-underline-offset: 2px; margin-top: 2px; }}

    /* Standard Modals & Password-Gated Admin Console */
    .modal-box {{ width: min(640px, 100%); max-height: 84vh; overflow-y: auto; background: var(--paper); border: 1px solid var(--border-strong); border-radius: 16px; box-shadow: var(--shadow-lg); padding: 20px 22px; }}
    .cmd-box {{ padding: 0; overflow: hidden; display: flex; flex-direction: column; width: min(600px, 100%); }}
    .cmd-input-row {{ display: flex; align-items: center; gap: 10px; padding: 13px 16px; border-bottom: 1px solid var(--border); }}
    .cmd-input {{ flex: 1; border: none; background: transparent; color: var(--ink); outline: none; font-family: inherit; font-size: 15px; font-weight: 600; }}
    .cmd-results {{ overflow-y: auto; max-height: 55vh; padding: 8px; }}
    .cmd-item {{ display: flex; align-items: center; justify-content: space-between; gap: 10px; padding: 9px 11px; border-radius: 10px; text-decoration: none; color: var(--ink); cursor: pointer; border: 1px solid transparent; }}
    .cmd-item:hover, .cmd-item.is-active {{ background: var(--accent-soft); border-color: var(--accent); }}
    .cmd-item-left {{ min-width: 0; flex: 1; }}
    .cmd-item-title {{ font-size: 13.5px; font-weight: 700; white-space: nowrap; overflow: hidden; text-overflow: ellipsis; }}
    .cmd-item-meta {{ font-size: 11.5px; color: var(--ink-3); }}
    .cmd-course-pill {{ font-size: 11px; font-weight: 800; padding: 2px 8px; border-radius: 999px; background: color-mix(in srgb, var(--pill-c, var(--accent)) 16%, transparent); color: var(--pill-c, var(--accent)); flex-shrink: 0; }}
    mark.p-hl {{ background: #fef08a; color: #422006; border-radius: 3px; padding: 0 2px; font-weight: 800; }}
    [data-mode="dark"] mark.p-hl {{ background: rgba(250, 204, 21, 0.28); color: #fef08a; }}
    .cmd-foot {{ padding: 8px 14px; border-top: 1px solid var(--border); font-size: 11.5px; color: var(--ink-3); display: flex; justify-content: space-between; gap: 8px; flex-wrap: wrap; }}
    .modal-head {{ display: flex; align-items: center; justify-content: space-between; margin-bottom: 12px; gap: 8px; }}
    .modal-head h3 {{ margin: 0; font-family: var(--font-serif); font-size: 17px; font-weight: 800; }}
    .backup-row {{ display: flex; align-items: center; justify-content: space-between; gap: 10px; padding: 10px 12px; border-radius: 10px; background: var(--paper-2); border: 1px solid var(--border); font-size: 13px; margin-bottom: 8px; flex-wrap: wrap; }}
    .exam-form {{ display: grid; grid-template-columns: 1.2fr 1fr 1fr auto; gap: 7px; margin-bottom: 12px; }}
    .form-input {{ border: 1px solid var(--border-strong); background: var(--wall-bg); color: var(--ink); font-family: inherit; font-size: 12.8px; padding: 8px 10px; border-radius: 8px; width: 100%; }}
    .pw-row {{ display: flex; gap: 6px; align-items: center; }}
    .admin-tabs {{ display: flex; gap: 6px; border-bottom: 1px solid var(--border); padding-bottom: 10px; margin-bottom: 14px; flex-wrap: wrap; }}
    .admin-tab {{ border: 1px solid var(--border-strong); background: var(--paper-2); color: var(--ink-2); font-family: inherit; font-size: 12.4px; font-weight: 700; padding: 5px 12px; border-radius: 999px; cursor: pointer; }}
    .admin-tab.active {{ background: var(--ink); color: var(--paper); border-color: var(--ink); }}
    .admin-pane {{ display: none; }}
    .admin-pane.active {{ display: block; }}
    .vis-toggle {{ display: inline-flex; padding: 2px; border-radius: 999px; border: 1px solid var(--border-strong); background: var(--paper); }}
    .vis-toggle button {{ border: none; background: transparent; color: var(--ink-2); font-family: inherit; font-size: 11.4px; font-weight: 800; padding: 4px 10px; border-radius: 999px; cursor: pointer; }}
    .vis-toggle button.is-pub {{ background: var(--ok-soft); color: var(--ok); }}
    .vis-toggle button.is-pre {{ background: #fef3c7; color: #92400e; }}
    .admin-err {{ margin-top: 8px; padding: 8px 11px; border-radius: 8px; font-size: 12.4px; font-weight: 700; background: var(--err-soft); color: var(--err); display: none; }}
    .admin-err.show {{ display: block; }}
    .admin-ok {{ margin-top: 8px; padding: 8px 11px; border-radius: 8px; font-size: 12.4px; font-weight: 700; background: var(--ok-soft); color: var(--ok); display: none; }}
    .admin-ok.show {{ display: block; }}
    .field-grp {{ margin-bottom: 10px; }}
    .field-grp label {{ display: block; font-size: 12px; font-weight: 700; color: var(--ink-2); margin-bottom: 4px; }}

    footer {{
      margin-top: 22px; border-top: 1px solid var(--border); padding-top: 14px;
      color: var(--ink-3); font-size: 12px; display: flex; justify-content: space-between; flex-wrap: wrap; gap: 8px;
    }}
    footer a {{ color: var(--ink-2); text-decoration: underline; text-underline-offset: 2px; }}

    .toast {{
      position: fixed; left: 50%; bottom: 26px; transform: translateX(-50%) translateY(16px);
      z-index: 220; background: var(--ink); color: var(--paper);
      padding: 9px 18px; border-radius: 999px; font-size: 13px; font-weight: 700;
      opacity: 0; pointer-events: none; transition: opacity 0.2s, transform 0.2s; box-shadow: var(--shadow-lg);
    }}
    .toast.show {{ opacity: 1; transform: translateX(-50%) translateY(0); }}

    @media (max-width: 1020px) {{
      .lib-layout {{ grid-template-columns: 1fr; gap: 18px; }}
      .lib-aside {{ display: grid; grid-template-columns: repeat(auto-fit, minmax(220px, 1fr)); gap: 12px; }}
    }}
    @media (max-width: 860px) {{
      .topbar-inner {{ grid-template-columns: auto auto; row-gap: 8px; padding: 10px 14px; }}
      .cmd-trigger {{ grid-column: 1 / -1; max-width: none; order: 3; }}
      .brand-title {{ font-size: 15.5px; }}
      .brand-sub {{ display: none; }}
      .desk-canvas {{ min-height: 0; padding: 68px 14px 28px; display: flex; flex-wrap: wrap; justify-content: center; gap: 22px; align-items: center; }}
      .desk-item {{ position: relative; left: auto; top: auto; transform: rotate(var(--rot, 0deg)) !important; }}
      .desk-door {{ position: relative; right: auto; top: auto; margin: 12px auto 26px; }}
      .desk-brand-stamp {{ left: 16px; top: 14px; }}
      .desk-brand-stamp h1 {{ font-size: 20px; }}
      .shelf-books-row {{ overflow-x: auto; padding: 44px 18px 0; }}
    }}
    @media (max-width: 680px) {{
      .folio-book {{ grid-template-columns: 1fr; max-height: 90vh; }}
      .folio-book::before {{ display: none; }}
      .folio-cover-leaf {{ display: none; }}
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
      <div class="brand" id="brandTrigger" role="banner">
        <span class="brand-icon" aria-hidden="true">
          <svg width="21" height="21" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.9" stroke-linecap="round" stroke-linejoin="round">
            <path d="M2 5.5A2.5 2.5 0 0 1 4.5 3H12v17H4.5A2.5 2.5 0 0 0 2 22z"/>
            <path d="M22 5.5A2.5 2.5 0 0 0 19.5 3H12v17h7.5A2.5 2.5 0 0 1 22 22z"/>
          </svg>
        </span>
        <span class="brand-text">
          <span class="brand-title">TGU 自动化 · 科学抱佛脚</span>
          <span class="brand-sub">TGU Automation · Cram Studio</span>
        </span>
      </div>

      <button type="button" class="cmd-trigger" id="openCmdBtn" aria-label="搜索全站知识点">
        <span class="cmd-trigger-left">🔍 <span id="cmdPlaceholder">搜索知识点…</span></span>
        <span class="kbd">Ctrl K</span>
      </button>

      <button type="button" class="btn" id="openBackupBtn" title="导出或恢复本地学习进度与桌面布局">📦 备份</button>
    </div>
  </header>

  <main class="stage-wrap">
    <!-- SCENE 1: SCENIC STUDY DESK COVER -->
    <section class="scene-view active" id="viewDesk" aria-label="书桌封面">
      <div class="desk-canvas" id="deskCanvas">
        <div class="desk-linen-runner" aria-hidden="true"></div>
        <div class="desk-sun-shafts" aria-hidden="true"></div>
        <div class="desk-brand-stamp" aria-hidden="true">
          <div class="dbs-kicker">TGU AUTOMATION · CRAM STUDIO</div>
          <h1>科学抱佛脚 · 考前书桌</h1>
        </div>

        <button type="button" class="btn btn-sm desk-reset-float" id="resetDeskBtn" title="将书本与桌面小物恢复默认位置">↺ 整理桌面</button>

        <div id="deskItemsMount"></div>

        <!-- Fixed Architectural Wooden Study-Room Door -->
        <button type="button" class="desk-door" id="deskDoor" aria-label="推门进入藏书书房">
          <span class="door-plaque">藏书书房</span>
          <div class="door-casing">
            <div class="door-void">
              <div class="door-leaf">
                <div class="door-window" aria-hidden="true">
                  <span class="door-pane"></span><span class="door-pane"></span>
                  <span class="door-pane"></span><span class="door-pane"></span>
                </div>
                <div class="door-panel-lower" aria-hidden="true">
                  <span class="door-knob"></span>
                </div>
              </div>
            </div>
          </div>
          <span class="door-count-pill" id="doorStatusPill">推门进书房 →</span>
        </button>
      </div>
    </section>

    <!-- SCENE 2: STUDY ROOM — RETURN DOOR + TRULY-3D DRAGGABLE BOOKSHELF -->
    <section class="scene-view" id="viewLibrary" aria-label="藏书书房">
      <div class="lib-layout">
        <aside class="lib-aside" aria-label="书房侧边概览">
          <button type="button" class="lib-return-door" id="libReturnDoor" aria-label="推门回到书桌（或把书拖到这里拿到书桌）">
            <span class="mini-door-icon" aria-hidden="true"><span class="mini-door-leaf">←</span></span>
            <span style="min-width:0;">
              <strong style="display:block;font-family:var(--font-serif);font-size:15px;">回到考前书桌</strong>
              <span id="libReturnHint" style="font-size:11.5px;color:var(--ink-2);">点击返回 · 或拖书到此上桌</span>
            </span>
          </button>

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
            <div class="lib-theme-row">
              <button type="button" class="btn btn-sm" id="libOpenExamBtn" style="flex:1;">⏳ 考试倒计时</button>
              <button type="button" class="btn btn-sm" id="libThemeBtn" title="切换日间 / 夜间">🌙 夜间</button>
            </div>
          </div>

          <div class="lib-card" style="font-size:12px;color:var(--ink-2);line-height:1.6;">
            <div style="font-weight:800;color:var(--ink);margin-bottom:4px;">✨ 书架交互</div>
            <div>· 拖拽任意立体书到左侧「<strong>回到考前书桌</strong>」门上即可放到桌上</div>
            <div>· 在书桌上把书拖到「<strong>藏书书房</strong>」门上即可放回书架</div>
            <div>· 点击<strong>沙漏</strong>翻转专注 · 点击<strong>小台灯</strong>切换日夜</div>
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
              <button type="button" class="btn btn-sm" id="resetShelfBtn">↺ 重置书架</button>
            </div>
          </div>

          <div id="bookshelfMount"></div>
          <div class="shelf-hint" id="shelfHint">按住书本可跨层调整顺序，或拖到左侧门上拿到书桌 · 单击书本展开折页预览</div>
        </div>
      </div>
    </section>

    <footer>
      <div>📦 <a href="{REPO_URL}" target="_blank" rel="noopener">Luminescence114/TGU_AUTOMATION_Speedrun</a> · 免登录公开访问 · 单文件离线可用</div>
      <div>💡 微信 / QQ 内打开时建议「在浏览器中打开」，以免内置 WebView 清理缓存丢失本地进度</div>
    </footer>
  </main>

  <!-- Discreet Floating Admin Pill (ONLY shown when authenticated) -->
  <div class="admin-float-pill" id="adminFloatPill">
    <span>🧪 管理模式</span>
    <button type="button" id="openAdminPanelBtn">管理</button>
    <button type="button" id="quickAdminLogoutBtn">退出</button>
  </div>

  <!-- Bi-Fold Book Spread Modal (FLIP + 3D Cover Hinge) -->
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

  <!-- All-in-One Backup Modal -->
  <div class="modal-backdrop align-top" id="backupModal" role="dialog" aria-modal="true" aria-label="全站学习数据备份">
    <div class="modal-box">
      <div class="modal-head">
        <h3>📦 全站笔记与进度打包备份</h3>
        <button type="button" class="btn btn-sm" id="closeBackupBtn">✕</button>
      </div>
      <p style="margin:0 0 12px;font-size:13px;color:var(--ink-2);">同域名下每本笔记的进度、高亮、批注、错题本，以及你的<strong>书桌布局、木鱼功德、便签、书架摆放与考试日程</strong>可一键导出为单个 <code>.json</code>。</p>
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

  <!-- Hidden Password-Gated Admin Console Modal -->
  <div class="modal-backdrop align-top" id="adminModal" role="dialog" aria-modal="true" aria-label="管理员控制台">
    <div class="modal-box">
      <div class="modal-head">
        <h3 id="adminModalTitle">🔐 管理员验证</h3>
        <button type="button" class="btn btn-sm" id="closeAdminModalBtn">✕</button>
      </div>

      <!-- STEP A: Strict Password Gate -->
      <div id="adminAuthGate">
        <p style="margin:0 0 14px;font-size:13px;color:var(--ink-2);line-height:1.58;">请输入管理员口令以进入控制台。本地 <code>PBKDF2-SHA256</code> 校验，口令永不上传至任何服务器。</p>
        <form id="adminLoginForm" autocomplete="off">
          <div class="field-grp">
            <label for="adminPwInput">管理员口令</label>
            <div class="pw-row">
              <input type="password" class="form-input" id="adminPwInput" placeholder="请输入管理员口令" required />
              <button type="button" class="btn btn-sm" id="toggleAdminPwBtn">显示</button>
            </div>
          </div>
          <button type="submit" class="btn btn-espresso" id="adminLoginSubmitBtn" style="width:100%;height:40px;">验证并进入控制台</button>
          <div class="admin-err" id="adminLoginErr"></div>
        </form>
      </div>

      <!-- STEP B: Authenticated Control Panel -->
      <div id="adminPanel" style="display:none;">
        <div class="admin-tabs" role="tablist">
          <button type="button" class="admin-tab active" data-atab="shelf">📚 书目上下架 &amp; 缓冲库</button>
          <button type="button" class="admin-tab" data-atab="password">🔐 密码管理</button>
          <button type="button" class="admin-tab" data-atab="sync">☁️ 私有库与同步</button>
        </div>

        <!-- Tab 1: Published Courses + Private Vault Unpublished Courses -->
        <div class="admin-pane active" data-apane="shelf">
          <div style="display:flex;align-items:center;justify-content:space-between;gap:8px;flex-wrap:wrap;padding:8px 11px;margin-bottom:12px;border-radius:11px;background:var(--paper-2);border:1px solid var(--border);">
            <span id="adminSyncStateBadge" style="font-size:12px;font-weight:700;color:var(--ink-2);">⚪ 等待读取云端状态…</span>
            <div style="display:inline-flex;gap:6px;flex-wrap:wrap;align-items:center;">
              <button type="button" class="btn btn-sm" id="reloadPageSyncBtn" style="display:none;color:var(--ok);border-color:var(--ok);">↻ 刷新页面生效</button>
              <button type="button" class="btn btn-sm btn-espresso" id="refreshAllStatusBtn">🔄 刷新当前状态</button>
            </div>
          </div>

          <div style="display:flex;align-items:center;justify-content:space-between;gap:8px;margin-bottom:8px;">
            <strong style="font-size:13px;">🟢 已上架书目（公开仓库 · 访客可见）</strong>
            <span class="kbd" id="adminPubCount">0 本</span>
          </div>
          <div id="adminCourseList"></div>

          <hr style="border:none;border-top:1px dashed var(--border);margin:14px 0;" />

          <div style="display:flex;align-items:center;justify-content:space-between;gap:8px;margin-bottom:8px;flex-wrap:wrap;">
            <strong style="font-size:13px;">🔒 私有缓冲库 · 未上架书目（不展示在书桌/书架）</strong>
            <span class="kbd" id="adminVaultCount">—</span>
          </div>
          <div id="adminVaultList"></div>

          <div id="adminWorkflowStatus" style="display:none;margin-top:12px;padding:9px 12px;border-radius:10px;border:1px solid var(--border-strong);background:var(--paper-2);font-size:12.2px;line-height:1.5;"></div>
          <div class="admin-ok" id="adminShelfOk"></div>
          <div class="admin-err" id="adminShelfErr"></div>
        </div>

        <!-- Tab 2: Admin Password Management -->
        <div class="admin-pane" data-apane="password">
          <p style="margin:0 0 10px;font-size:12.4px;color:var(--ink-2);">可随时修改管理员口令。系统仅生成随机盐 <code>PBKDF2-SHA256</code> 校验摘要，<strong>绝不保存或上传明文口令</strong>。</p>
          <form id="adminChangePwForm" autocomplete="off">
            <div class="field-grp"><label for="curPwInput">当前口令</label><input type="password" class="form-input" id="curPwInput" required /></div>
            <div class="field-grp"><label for="newPwInput">新口令（至少 6 位）</label><input type="password" class="form-input" id="newPwInput" minlength="6" required /></div>
            <div class="field-grp"><label for="confirmPwInput">确认新口令</label><input type="password" class="form-input" id="confirmPwInput" minlength="6" required /></div>
            <div style="display:flex;flex-wrap:wrap;gap:8px;">
              <button type="submit" class="btn btn-espresso btn-sm">💾 生成并应用新口令</button>
              <button type="button" class="btn btn-sm" id="syncAuthBtn">🚀 同步新密码到全站 (admin_auth.json)</button>
              <button type="button" class="btn btn-sm" id="copyAuthJsonBtn">📋 复制 admin_auth.json</button>
              <button type="button" class="btn btn-sm btn-ghost" id="resetAuthOverrideBtn">↺ 恢复默认密码</button>
            </div>
          </form>
          <div class="admin-ok" id="adminPwOk"></div>
          <div class="admin-err" id="adminPwErr"></div>
        </div>

        <!-- Tab 3: Private Vault Repo, GitHub Token & Logout -->
        <div class="admin-pane" data-apane="sync">
          <p style="margin:0 0 10px;font-size:12.4px;color:var(--ink-2);line-height:1.58;">连接一枚仅限 <code>TGU_AUTOMATION_Speedrun</code> 与私有缓冲库两个仓库、具备 <code>Contents: Read and write</code> 及 <code>Actions: Read and write</code> 权限的 GitHub Fine-Grained Token（仅保存在当前浏览器，绝不会写入仓库或备份文件）。</p>
          <div class="field-grp">
            <label for="vaultRepoInput">私有缓冲仓库（owner/repo）</label>
            <input type="text" class="form-input" id="vaultRepoInput" placeholder="Luminescence114/TGU_AUTOMATION_Vault" />
          </div>
          <div class="field-grp">
            <label for="ghTokenInput">GitHub Fine-Grained Token</label>
            <input type="password" class="form-input" id="ghTokenInput" placeholder="github_pat_..." />
          </div>
          <label style="display:flex;align-items:center;gap:7px;font-size:12.2px;color:var(--ink-2);margin-bottom:12px;cursor:pointer;">
            <input type="checkbox" id="ghTokenPersistChk" />
            <span>在本设备浏览器记住此 Token（不勾选则仅当前标签页有效）</span>
          </label>
          <div style="display:flex;flex-wrap:wrap;gap:8px;">
            <button type="button" class="btn btn-espresso btn-sm" id="saveGhTokenBtn">💾 保存设置</button>
            <button type="button" class="btn btn-sm" id="testConnBtn">🔍 测试连接</button>
            <button type="button" class="btn btn-sm btn-ghost" id="clearGhTokenBtn">清除 Token</button>
          </div>
          <p style="margin:10px 0 0;font-size:11.6px;color:var(--ink-3);line-height:1.55;">云端一键上架/下架需在公开仓库 <strong>Settings → Secrets and variables → Actions</strong> 添加同名 Secret：<code>VAULT_SYNC_TOKEN</code>（值填同一枚 Token）。</p>
          <div class="admin-ok" id="adminSyncOk"></div>
          <div class="admin-err" id="adminSyncErr"></div>
          <hr style="border:none;border-top:1px dashed var(--border);margin:16px 0;" />
          <button type="button" class="btn btn-warm" id="adminLogoutBtn" style="width:100%;">🔒 锁定并退出管理员模式</button>
        </div>
      </div>
    </div>
  </div>

  <div class="toast" id="portalToast" role="status" aria-live="polite"></div>

  <script>
const COURSES = {courses_json};
const SEARCH_INDEX = {index_json};
const REPO_URL = {repo_url_json};
const ADMIN_AUTH = {admin_auth_json};

(function () {{
  "use strict";

  const PORTAL_KEY = "tgu_portal_v1_state";
  const ADMIN_SESSION_KEY = "tgu_admin_session_v1";
  const ADMIN_AUTH_OVERRIDE_KEY = "tgu_admin_auth_override_v1";
  const GH_TOKEN_LOCAL_KEY = "tgu_admin_gh_pat_v1";
  const GH_TOKEN_SESSION_KEY = "tgu_admin_gh_pat_sess_v1";
  const VAULT_REPO_KEY = "tgu_admin_vault_repo_v1";
  const DEFAULT_VAULT_REPO = "Luminescence114/TGU_AUTOMATION_Vault";
  const REPO_SLUG = "Luminescence114/TGU_AUTOMATION_Speedrun";

  const MORANDI_FALLBACKS = ["#4e6a87", "#9a5458", "#5f7a61", "#b08952", "#6b6e8a", "#527c7a", "#8e6c62"];
  const DEFAULT_STICKY = "考前抱佛脚清单：\\n· 先过高频必考卡片\\n· 拖书到右侧门放回书架\\n· 敲敲木鱼稳住心态";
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
    showToast._t = setTimeout(() => el.classList.remove("show"), 2600);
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
    deskBooks: null,
    shelfLayout: null,
    stickyNote: DEFAULT_STICKY,
    meritCount: 0,
    muyuMuted: false,
    muyuAuto: false,
    calExpanded: true,
    visibilityOverrides: {{}}
  }};

  let topZ = 10;
  let pulledSlug = null;
  let activeCategory = "all";
  let filterText = "";
  let hourglassFlipped = false;
  let muyuAudioCtx = null;
  let muyuAutoTimer = null;
  let muyuBlessIdx = 0;
  let activeBookSourceEl = null;
  let bookCloseTimer = null;
  let isClosingBook = false;
  let brandClicks = [];

  /* ===== Strict Password Auth (PBKDF2-SHA256) ===== */
  function isAdminAuthenticated() {{
    try {{ return sessionStorage.getItem(ADMIN_SESSION_KEY) === "1"; }} catch (e) {{ return false; }}
  }}
  function getEffectiveAdminAuth() {{
    try {{
      const raw = localStorage.getItem(ADMIN_AUTH_OVERRIDE_KEY);
      if (raw) {{
        const parsed = JSON.parse(raw);
        if (parsed && parsed.salt && parsed.hash && parsed.iter) return parsed;
      }}
    }} catch (e) {{}}
    return ADMIN_AUTH;
  }}
  function b64ToBytes(b64) {{
    const bin = atob(b64);
    const out = new Uint8Array(bin.length);
    for (let i = 0; i < bin.length; i++) out[i] = bin.charCodeAt(i);
    return out;
  }}
  function bytesToB64(bytes) {{
    let bin = "";
    for (let i = 0; i < bytes.length; i++) bin += String.fromCharCode(bytes[i]);
    return btoa(bin);
  }}
  async function deriveAdminAuth(password) {{
    if (!window.crypto || !window.crypto.subtle) throw new Error("NO_SUBTLE");
    const salt = new Uint8Array(16);
    window.crypto.getRandomValues(salt);
    const iter = 200000;
    const base = await window.crypto.subtle.importKey("raw", new TextEncoder().encode(password), "PBKDF2", false, ["deriveBits"]);
    const bits = await window.crypto.subtle.deriveBits({{ name: "PBKDF2", salt, iterations: iter, hash: "SHA-256" }}, base, 256);
    return {{ v: 1, kdf: "PBKDF2-SHA256", iter, salt: bytesToB64(salt), hash: bytesToB64(new Uint8Array(bits)) }};
  }}
  async function verifyAdminPassword(password) {{
    const auth = getEffectiveAdminAuth();
    if (!auth || !auth.salt || !auth.hash || !window.crypto || !window.crypto.subtle) return false;
    const base = await window.crypto.subtle.importKey("raw", new TextEncoder().encode(password), "PBKDF2", false, ["deriveBits"]);
    const bits = await window.crypto.subtle.deriveBits({{ name: "PBKDF2", salt: b64ToBytes(auth.salt), iterations: auth.iter || 200000, hash: "SHA-256" }}, base, 256);
    const got = new Uint8Array(bits);
    const exp = b64ToBytes(auth.hash);
    if (got.length !== exp.length) return false;
    let diff = 0;
    for (let i = 0; i < got.length; i++) diff |= got[i] ^ exp[i];
    return diff === 0;
  }}

  function getEffectiveVisibility(course) {{
    return (course.visibility || "public") === "preview" ? "preview" : "public";
  }}
  function isPreviewActive() {{
    return isAdminAuthenticated();
  }}
  function getVisibleCourses() {{
    // Desk & 3D Bookshelf ALWAYS show published courses ONLY; unshelved courses live inside Private Vault
    return COURSES.filter(c => getEffectiveVisibility(c) === "public");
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
    // Enforce auth: unauthenticated URLs never gain preview access
    if (!isAdminAuthenticated()) pState.previewMode = false;
    try {{
      const sp = new URLSearchParams(window.location.search);
      if (sp.get("scene") === "library" || sp.get("scene") === "desk") pState.scene = sp.get("scene");
      if (sp.get("preview") === "0" && isAdminAuthenticated()) {{ pState.previewMode = false; savePortalState(); }}
    }} catch (e) {{}}
    if (!Array.isArray(pState.pinned)) pState.pinned = [];
    if (!Array.isArray(pState.exams)) pState.exams = [];
    if (!pState.deskPositions || typeof pState.deskPositions !== "object") pState.deskPositions = {{}};
    if (!pState.deskZ || typeof pState.deskZ !== "object") pState.deskZ = {{}};
    if (!pState.visibilityOverrides || typeof pState.visibilityOverrides !== "object") pState.visibilityOverrides = {{}};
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

  function ensureDeskBooks() {{
    const allSlugs = COURSES.map(c => c.slug);
    const validSet = new Set(allSlugs);
    if (!Array.isArray(pState.deskBooks)) {{
      pState.deskBooks = allSlugs.slice();
      pState.seenPublishedSlugs = allSlugs.slice();
    }} else {{
      if (!Array.isArray(pState.seenPublishedSlugs)) {{
        pState.seenPublishedSlugs = Array.from(new Set(pState.deskBooks.slice()));
      }}
      const seenSet = new Set(pState.seenPublishedSlugs);
      pState.deskBooks = Array.from(new Set(pState.deskBooks.filter(s => validSet.has(s))));
      // Auto-place newly published courses onto the desk once; respect books manually returned to shelf
      let changed = false;
      allSlugs.forEach(s => {{
        if (!seenSet.has(s)) {{
          seenSet.add(s);
          if (!pState.deskBooks.includes(s)) pState.deskBooks.push(s);
          changed = true;
        }}
      }});
      pState.seenPublishedSlugs = Array.from(seenSet).filter(s => validSet.has(s));
      if (changed) savePortalState();
    }}
    return pState.deskBooks;
  }}
  function isBookOnDesk(slug) {{ return ensureDeskBooks().includes(slug); }}
  function moveBookToShelf(slug) {{
    ensureDeskBooks();
    pState.deskBooks = pState.deskBooks.filter(s => s !== slug);
    savePortalState();
    const c = COURSES.find(x => x.slug === slug);
    renderDesk(); renderShelf();
    showToast(`📚 已将《${{c ? shortSpineTitle(c.title) : slug}}》放回藏书书房`);
  }}
  function moveBookToDesk(slug) {{
    ensureDeskBooks();
    if (!pState.deskBooks.includes(slug)) pState.deskBooks.push(slug);
    savePortalState();
    const c = COURSES.find(x => x.slug === slug);
    renderDesk(); renderShelf();
    showToast(`🛋️ 已将《${{c ? shortSpineTitle(c.title) : slug}}》拿到考前书桌`);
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
    if (tokens.length > 1 && tokens.every(tok => all.includes(tok))) return 1800 + tokens.filter(tok => t.includes(tok)).length * 400;
    let i = 0;
    for (let k = 0; k < t.length && i < q.length; k++) if (t[k] === q[i]) i++;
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
    const dialLbl = $("#themeDialLbl");
    if (dialLbl) dialLbl.textContent = m === "dark" ? "夜间胡桃木 · 点击切日间" : "日间暖光 · 点击切夜间";
    const libBtn = $("#libThemeBtn");
    if (libBtn) libBtn.textContent = m === "dark" ? "☀️ 日间" : "🌙 夜间";
  }}
  function applyScene(scene) {{
    const sc = scene === "library" ? "library" : "desk";
    pState.scene = sc;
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

  /* ===== Offline Wooden Fish (Web Audio API Synth) ===== */
  function playMuyuSound() {{
    if (pState.muyuMuted) return;
    const AC = window.AudioContext || window.webkitAudioContext;
    if (!AC) return;
    try {{
      if (!muyuAudioCtx) muyuAudioCtx = new AC();
      if (muyuAudioCtx.state === "suspended") muyuAudioCtx.resume().catch(() => {{}});
      const ctx = muyuAudioCtx, now = ctx.currentTime;
      const osc = ctx.createOscillator(), bf = ctx.createBiquadFilter(), gain = ctx.createGain();
      osc.type = "sine"; osc.frequency.setValueAtTime(440, now); osc.frequency.exponentialRampToValueAtTime(295, now + 0.075);
      bf.type = "bandpass"; bf.frequency.setValueAtTime(520, now); bf.Q.setValueAtTime(3.2, now);
      gain.gain.setValueAtTime(0.001, now); gain.gain.linearRampToValueAtTime(0.55, now + 0.004); gain.gain.exponentialRampToValueAtTime(0.001, now + 0.175);
      osc.connect(bf); bf.connect(gain); gain.connect(ctx.destination); osc.start(now); osc.stop(now + 0.185);

      const over = ctx.createOscillator(), og = ctx.createGain();
      over.type = "triangle"; over.frequency.setValueAtTime(890, now); over.frequency.exponentialRampToValueAtTime(620, now + 0.05);
      og.gain.setValueAtTime(0.001, now); og.gain.linearRampToValueAtTime(0.18, now + 0.003); og.gain.exponentialRampToValueAtTime(0.001, now + 0.092);
      over.connect(og); og.connect(ctx.destination); over.start(now); over.stop(now + 0.1);

      const len = Math.max(1, Math.floor(ctx.sampleRate * 0.016));
      const buf = ctx.createBuffer(1, len, ctx.sampleRate), data = buf.getChannelData(0);
      for (let i = 0; i < len; i++) data[i] = (Math.random() * 2 - 1) * (1 - i / len);
      const ns = ctx.createBufferSource(); ns.buffer = buf;
      const nf = ctx.createBiquadFilter(); nf.type = "bandpass"; nf.frequency.setValueAtTime(1750, now); nf.Q.setValueAtTime(2.0, now);
      const ng = ctx.createGain(); ng.gain.setValueAtTime(0.28, now); ng.gain.exponentialRampToValueAtTime(0.001, now + 0.016);
      ns.connect(nf); nf.connect(ng); ng.connect(ctx.destination); ns.start(now);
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
      stage.classList.remove("is-knocking"); void stage.offsetWidth; stage.classList.add("is-knocking");
      const pop = document.createElement("span"); pop.className = "muyu-float";
      pop.textContent = MUYU_BLESSINGS[muyuBlessIdx % MUYU_BLESSINGS.length]; muyuBlessIdx++;
      pop.style.marginLeft = Math.round((Math.random() - 0.5) * 28) + "px";
      stage.appendChild(pop); setTimeout(() => pop.remove(), 860);
    }}
  }}
  function syncMuyuAutoTimer() {{
    if (muyuAutoTimer) {{ clearInterval(muyuAutoTimer); muyuAutoTimer = null; }}
    const ab = $("#muyuAutoBtn"); if (ab) ab.classList.toggle("active", !!pState.muyuAuto);
    if (pState.muyuAuto) muyuAutoTimer = setInterval(() => {{ if (!document.hidden && pState.scene === "desk") knockMuyu(); }}, 880);
  }}

  function renderGlobalStats() {{
    const visibleCourses = getVisibleCourses();
    const visibleIndex = getVisibleIndex();
    const adminPill = $("#adminFloatPill");
    if (adminPill) adminPill.classList.toggle("open", isAdminAuthenticated());
    const cp = $("#cmdPlaceholder");
    if (cp) cp.textContent = `搜索全站 ${{visibleIndex.length}} 条知识点…`;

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
     SCENE 1: STUDY DESK RENDER + DRAG-TO-DOOR BOOK RETURN
     ===================================================================== */
  function defaultDeskPositions(visibleDeskCourses) {{
    const pos = {{
      "widget:cal": {{ x: 34, y: 96, rot: -4 }},
      "widget:cal:1": {{ x: 36, y: 522, rot: -2 }},
      "widget:cal:2": {{ x: 240, y: 366, rot: 3 }},
      "widget:cal:3": {{ x: 654, y: 366, rot: -3 }},
      "widget:coaster": {{ x: 50, y: (pState.exams.length > 1 && !pState.calExpanded) ? 294 : 260, rot: 0 }},
      "widget:theme-switch": {{ x: 248, y: 536, rot: -4 }},
      "widget:sticky": {{ x: 442, y: 468, rot: -3 }},
      "widget:muyu": {{ x: 724, y: 492, rot: -2 }}
    }};
    const bookSpots = [
      {{ x: 312, y: 78, rot: -6 }},
      {{ x: 564, y: 86, rot: 5 }},
      {{ x: 816, y: 76, rot: -3 }},
      {{ x: 382, y: 360, rot: 4 }},
      {{ x: 642, y: 356, rot: -5 }}
    ];
    visibleDeskCourses.forEach((c, i) => {{
      const sp = bookSpots[i] || {{ x: 312 + (i % 3) * 240, y: 86 + Math.floor(i / 3) * 268, rot: (i % 2 === 0 ? -4 : 5) }};
      pos["course:" + c.slug] = {{ x: sp.x, y: sp.y, rot: sp.rot }};
    }});
    return pos;
  }}

  function renderDesk() {{
    const stats = renderGlobalStats();
    const visibleCourses = getVisibleCourses();
    ensureDeskBooks();
    const deskCourses = visibleCourses.filter(c => pState.deskBooks.includes(c.slug));
    const shelfBookCount = visibleCourses.length - deskCourses.length;
    const doorPill = $("#doorStatusPill");
    if (doorPill) {{
      doorPill.textContent = shelfBookCount > 0 ? `书架 ${{shelfBookCount}} 本 · 推门进 →` : "推门进书房 →";
    }}

    const defaults = defaultDeskPositions(deskCourses);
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

    let calKicker = "考试日程台历", calSub = "点击设定考试日期 ✎";
    if (nextEx) {{
      calKicker = nextEx.d > 0 ? `冲刺 · ${{nextEx.name}}` : nextEx.name;
      if (nextEx.d === 0) calSub = `${{nextEx.date}}${{nextEx.note ? " · " + nextEx.note : ""}} · 稳住必过`;
      else if (nextEx.d > 0) calSub = `${{nextEx.date}}${{nextEx.note ? " · " + nextEx.note : ""}} · 点击管理`;
      else calSub = "点击添加下一门考试 ✎";
    }}
    if (extraExams.length > 3 && pState.calExpanded) calSub += ` · +${{extraExams.length - 3}}场更多`;
    const calExpandBtnHtml = extraExams.length > 0
      ? `<button type="button" class="cal-expand-btn no-drag" id="calExpandToggleBtn">${{pState.calExpanded ? "⊟ 收合" : "⊞ +" + extraExams.length + "场"}}</button>`
      : "";
    const calCollapsedExtraHtml = (extraExams.length > 0 && !pState.calExpanded)
      ? `<div class="cal-extra-strip">` + extraExams.slice(0, 2).map(ex => {{
          const dTxt = ex.d === 0 ? "今天" : (ex.d > 0 ? `${{ex.d}}天` : "完");
          return `<span class="cal-extra-chip">${{escHtml(String(ex.name || "").slice(0, 4))}}<b>${{dTxt}}</b></span>`;
        }}).join("") + (extraExams.length > 2 ? `<span class="cal-extra-chip" style="color:var(--ink-3);">+${{extraExams.length - 2}}场</span>` : "") + `</div>`
      : "";
    const extraMiniCalsHtml = (pState.calExpanded && extraExams.length > 0)
      ? extraExams.slice(0, 3).map((ex, idx) => {{
          const wid = "widget:cal:" + (idx + 1);
          return `<div class="desk-item" data-desk-id="${{wid}}" data-mini-cal="1" role="button" tabindex="0">
            <div class="flip-cal-mini" style="--mini-c:${{MINI_CAL_COLORS[idx % MINI_CAL_COLORS.length]}};">
              <div class="cal-rings" aria-hidden="true"><span class="cal-ring"></span><span class="cal-ring"></span></div>
              <div class="cal-kicker">${{escHtml(ex.name)}}</div>
              <div class="cal-tiles">${{buildCalTiles(ex)}}</div>
              <div class="cal-sub">${{escHtml(`${{ex.date}}${{ex.note ? " · " + ex.note : ""}}`)}}</div>
            </div>
          </div>`;
        }}).join("")
      : "";

    const contHtml = stats.lastCourse
      ? `<a class="btn btn-espresso desk-cont-btn no-drag" href="${{escHtml(courseHref(stats.lastCourse))}}" data-visit-slug="${{escHtml(stats.lastCourse.slug)}}">▶ 继续：${{escHtml(shortSpineTitle(stats.lastCourse.title).slice(0, 6))}}</a>`
      : "";

    const emptyDeskHtml = deskCourses.length === 0
      ? `<div class="desk-empty-note">书桌已清空 ✨<br/>推开右侧「藏书书房」木门，挑几本书拿到桌上吧 →</div>`
      : "";

    const widgetsHtml = `
      ${{emptyDeskHtml}}
      <div class="desk-item" data-desk-id="widget:cal" id="deskCal" role="button" tabindex="0">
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
      <div class="desk-item" data-desk-id="widget:coaster" id="deskCoaster">
        <div class="desk-coaster">
          <div class="wood-coaster">
            <div class="coaster-inner">
              <svg class="coaster-ring-svg" viewBox="0 0 120 120" aria-hidden="true">
                <circle class="c-ring-bg" cx="60" cy="60" r="52"></circle>
                <circle class="c-ring-fg" cx="60" cy="60" r="52" stroke-dasharray="326.7" stroke-dashoffset="${{dashOff}}"></circle>
              </svg>
              <div class="coaster-center"><div class="coaster-lbl">总进度</div><div class="coaster-pct">${{stats.pct}}%</div></div>
            </div>
          </div>
          <div class="coaster-sub-pill">掌握 ${{stats.totalDone}}/${{stats.totalCards}} · 错题 ${{stats.totalWrong}}</div>
          ${{contHtml}}
        </div>
      </div>
      <div class="desk-item" data-desk-id="widget:theme-switch" id="deskThemeSwitch" role="button" tabindex="0" aria-label="切换日间与夜间模式">
        <div class="theme-dial-wrap">
          <div class="theme-dial">
            <div class="theme-dial-track">
              <span class="td-cloud c1"></span><span class="td-cloud c2"></span>
              <span class="td-star s1"></span><span class="td-star s2"></span><span class="td-star s3"></span><span class="td-star s4"></span>
              <span class="td-knob"></span>
            </div>
          </div>
          <span class="theme-dial-lbl" id="themeDialLbl">${{pState.mode === "dark" ? "夜间胡桃木 · 点击切日间" : "日间暖光 · 点击切夜间"}}</span>
        </div>
      </div>
      <div class="desk-item" data-desk-id="widget:sticky" id="deskSticky">
        <div class="desk-sticky">
          <div class="sticky-head"><span>📌 考前便签</span><span>自动保存</span></div>
          <textarea class="sticky-textarea no-drag" id="deskStickyInput" rows="4" aria-label="编辑考前便签">${{escHtml(pState.stickyNote)}}</textarea>
        </div>
      </div>
      <div class="desk-item" data-desk-id="widget:muyu" id="deskMuyu" role="button" tabindex="0" aria-label="电子木鱼">
        <div class="desk-muyu">
          <div class="muyu-stage" id="muyuStage">
            <div class="muyu-cushion" aria-hidden="true"></div>
            <div class="muyu-ripple" aria-hidden="true"></div>
            <svg class="muyu-fish-svg" viewBox="0 0 140 106" fill="none" aria-hidden="true">
              <defs>
                <radialGradient id="muyuWood" cx="40%" cy="32%" r="72%"><stop offset="0%" stop-color="#c9935b"/><stop offset="52%" stop-color="#8b542b"/><stop offset="100%" stop-color="#532d14"/></radialGradient>
                <linearGradient id="muyuRim" x1="0%" y1="0%" x2="100%" y2="100%"><stop offset="0%" stop-color="#ebd1a2" stop-opacity="0.72"/><stop offset="100%" stop-color="#5e3214" stop-opacity="0.2"/></linearGradient>
              </defs>
              <path d="M18 60C18 28 42 12 76 14C108 16 126 36 126 59C126 78 106 94 74 96C42 98 18 82 18 60Z" fill="url(#muyuWood)" stroke="#472610" stroke-width="2"/>
              <path d="M36 28C54 18 82 18 102 28" stroke="url(#muyuRim)" stroke-width="4.5" stroke-linecap="round"/>
              <ellipse cx="48" cy="36" rx="14" ry="6" fill="rgba(255,236,204,0.22)" transform="rotate(-14 48 36)"/>
              <path d="M30 62C48 67 84 68 114 60" stroke="#2c1507" stroke-width="7.5" stroke-linecap="round"/>
              <circle cx="96" cy="48" r="7.5" fill="#2c1507"/>
              <path d="M88 53C92 50 98 50 102 53" stroke="#d5a368" stroke-width="1.6" stroke-linecap="round" opacity="0.6"/>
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
            <button type="button" class="muyu-ctrl" id="muyuMuteBtn">${{pState.muyuMuted ? "🔇" : "🔊"}}</button>
            <button type="button" class="muyu-ctrl ${{pState.muyuAuto ? "active" : ""}}" id="muyuAutoBtn">自动</button>
          </div>
        </div>
      </div>
    `;

    const booksHtml = deskCourses.map(c => {{
      const globalIdx = COURSES.indexOf(c);
      const p = readCourseProgress(c);
      const col = bookColor(c, globalIdx);
      const isSpiral = globalIdx % 2 === 0;
      const isPinned = pState.pinned.includes(c.slug);
      const isPrev = getEffectiveVisibility(c) === "preview";
      const noStr = String(globalIdx + 1).padStart(2, "0");
      const coils = isSpiral ? `<div class="nb-spiral" aria-hidden="true">${{Array.from({{ length: 10 }}).map(() => '<span class="nb-coil"></span>').join("")}}</div>` : `<div class="nb-cloth-spine" aria-hidden="true"></div><div class="nb-elastic" aria-hidden="true"></div>`;
      return `
        <div class="desk-item" data-desk-id="course:${{escHtml(c.slug)}}" data-desk-book="${{escHtml(c.slug)}}" role="button" tabindex="0">
          <div class="desk-notebook ${{isSpiral ? "style-spiral" : "style-cloth"}} ${{isPrev ? "is-preview" : ""}}" style="--nb-c:${{escHtml(col)}};">
            ${{coils}}<div class="nb-ribbon" aria-hidden="true"></div>
            <div class="nb-top-row">
              <span>NO.${{noStr}} · ${{escHtml(c.category || c.tag || "课程")}}</span>
              <span>${{isPrev ? '<span class="nb-preview-badge">下架</span>' : (isPinned ? '★' : escHtml(c.version || ""))}}</span>
            </div>
            <div class="nb-label-tape">
              <div class="nb-label-title">${{escHtml(shortSpineTitle(c.title))}}</div>
              <div class="nb-label-sub">${{(c.stats && c.stats.cards) || 0}} 卡 · ${{(c.stats && c.stats.quizzes) || 0}} 题</div>
            </div>
            <div class="nb-foot">
              <div class="nb-foot-row"><span>掌握进度</span><span>${{p.pct}}%</span></div>
              <div class="nb-prog-bar"><i style="width:${{p.pct}}%;"></i></div>
            </div>
          </div>
          <span class="desk-mini-open-hint">点击摊开 · 拖到右侧门放回书架</span>
        </div>
      `;
    }}).join("");

    $("#deskItemsMount").innerHTML = widgetsHtml + booksHtml;

    const stInp = $("#deskStickyInput");
    if (stInp) stInp.addEventListener("input", () => {{ pState.stickyNote = stInp.value; savePortalState(); }});
    const calExpBtn = $("#calExpandToggleBtn");
    if (calExpBtn) calExpBtn.addEventListener("click", e => {{ e.stopPropagation(); pState.calExpanded = !pState.calExpanded; savePortalState(); renderDesk(); }});
    const muyuMute = $("#muyuMuteBtn");
    if (muyuMute) muyuMute.addEventListener("click", e => {{
      e.stopPropagation(); pState.muyuMuted = !pState.muyuMuted; savePortalState();
      muyuMute.textContent = pState.muyuMuted ? "🔇" : "🔊";
      showToast(pState.muyuMuted ? "🔇 木鱼已静音" : "🔊 木鱼音效已开启");
    }});
    const muyuAuto = $("#muyuAutoBtn");
    if (muyuAuto) {{
      muyuAuto.addEventListener("click", e => {{
        e.stopPropagation(); pState.muyuAuto = !pState.muyuAuto; savePortalState(); syncMuyuAutoTimer();
        showToast(pState.muyuAuto ? "🙏 已开启自动敲击攒功德" : "已暂停自动敲击");
      }});
      muyuAuto.classList.toggle("active", !!pState.muyuAuto);
    }}
    const muyuCnt = $("#muyuCountText");
    if (muyuCnt) {{ muyuCnt.style.cursor = "pointer"; muyuCnt.addEventListener("click", e => {{ e.stopPropagation(); knockMuyu(); }}); }}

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
        else if (id === "widget:theme-switch") {{
          applyMode(pState.mode === "dark" ? "light" : "dark");
          savePortalState();
        }} else if (id === "widget:muyu") {{ knockMuyu(); }}
        else if (id === "widget:coaster") {{ showToast(`当前总掌握 ${{stats.totalDone}}/${{stats.totalCards}}（${{stats.pct}}%），错题 ${{stats.totalWrong}} 道`); }}
        else if (el.dataset.deskBook) {{
          topZ++; pState.deskZ[id] = topZ; el.style.zIndex = String(topZ); savePortalState();
          openBookSpread(el.dataset.deskBook, el);
        }}
      }};
      makeDeskDraggable(el, id, defaults[id], onTap);
    }});
  }}

  function makeDeskDraggable(el, itemId, fallbackPos, onClick) {{
    let dragging = false, moved = false, startX = 0, startY = 0, origX = 0, origY = 0;
    const isCourse = itemId.startsWith("course:");
    const readXY = () => {{
      const s = pState.deskPositions[itemId] || fallbackPos || {{ x: 40, y: 40, rot: 0 }};
      return {{ x: Number(s.x) || 0, y: Number(s.y) || 0, rot: Number(s.rot) || 0 }};
    }};
    const overDoor = (cx, cy) => {{
      const door = $("#deskDoor");
      if (!door) return false;
      const r = door.getBoundingClientRect();
      return cx >= r.left - 18 && cx <= r.right + 18 && cy >= r.top - 18 && cy <= r.bottom + 18;
    }};

    el.addEventListener("pointerdown", e => {{
      if (e.button !== 0 && e.pointerType === "mouse") return;
      if (e.target.closest(".no-drag") || e.target.closest("textarea") || e.target.closest("a")) return;
      if (window.innerWidth <= 860) return;
      dragging = true; moved = false; startX = e.clientX; startY = e.clientY;
      const cur = readXY(); origX = cur.x; origY = cur.y;
      try {{ el.setPointerCapture(e.pointerId); }} catch (err) {{}}
    }});

    el.addEventListener("pointermove", e => {{
      if (!dragging) return;
      const dx = e.clientX - startX, dy = e.clientY - startY;
      if (!moved && Math.hypot(dx, dy) > 6) {{
        moved = true; topZ++; pState.deskZ[itemId] = topZ; el.style.zIndex = String(topZ);
        el.classList.add("is-dragging");
        if (isCourse) {{
          const door = $("#deskDoor");
          if (door) door.classList.add("is-drop-ready");
          const pill = $("#doorStatusPill");
          if (pill) pill.textContent = "📥 松开放回书架";
        }}
      }}
      if (!moved) return;
      const canvas = $("#deskCanvas");
      const maxX = Math.max(0, canvas.clientWidth - el.offsetWidth - 6);
      const maxY = Math.max(0, canvas.clientHeight - el.offsetHeight - 6);
      const nx = Math.max(6, Math.min(maxX, Math.round(origX + dx)));
      const ny = Math.max(6, Math.min(maxY, Math.round(origY + dy)));
      el.style.setProperty("--dx", nx + "px");
      el.style.setProperty("--dy", ny + "px");
      pState.deskPositions[itemId] = {{ x: nx, y: ny, rot: readXY().rot }};
      if (isCourse) {{
        const door = $("#deskDoor");
        if (door) door.classList.toggle("is-drop-open", overDoor(e.clientX, e.clientY));
      }}
    }});

    const endDrag = e => {{
      if (!dragging) return;
      dragging = false;
      el.classList.remove("is-dragging");
      try {{ el.releasePointerCapture(e.pointerId); }} catch (err) {{}}
      const door = $("#deskDoor");
      const droppedOnDoor = moved && isCourse && overDoor(e.clientX, e.clientY);
      if (door) door.classList.remove("is-drop-ready", "is-drop-open");
      if (droppedOnDoor) {{
        moveBookToShelf(itemId.slice(7));
        return;
      }}
      if (moved) {{
        savePortalState();
        if (isCourse) renderDesk();
      }} else if (onClick) onClick();
    }};
    el.addEventListener("pointerup", endDrag);
    el.addEventListener("pointercancel", endDrag);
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
     SCENE 2: STUDY ROOM — 3D BOOKSHELF + DRAG-TO-DOOR TO DESK
     ===================================================================== */
  function defaultShelfLayout(allCourses) {{
    const s0 = allCourses.slice(0, 2).map(c => "course:" + c.slug);
    s0.push("prop:idle-sage", "prop:idle-rose", "prop:plant");
    const s1 = allCourses.slice(2).map(c => "course:" + c.slug);
    s1.push("prop:idle-stack", "prop:hourglass", "prop:lamp");
    return [s0, s1];
  }}
  function syncShelfLayout(visibleCourses) {{
    const validIds = new Set(SHELF_PROPS);
    COURSES.forEach(c => validIds.add("course:" + c.slug));
    if (!Array.isArray(pState.shelfLayout) || pState.shelfLayout.length < 2) pState.shelfLayout = defaultShelfLayout(COURSES);
    const seen = new Set();
    const cleaned = pState.shelfLayout.map(row => (Array.isArray(row) ? row : []).filter(id => {{
      if (!validIds.has(id) || seen.has(id)) return false; seen.add(id); return true;
    }}));
    while (cleaned.length < 2) cleaned.push([]);
    COURSES.forEach(c => {{ const cid = "course:" + c.slug; if (!seen.has(cid)) {{ cleaned[cleaned.length - 1].push(cid); seen.add(cid); }} }});
    SHELF_PROPS.forEach(pid => {{ if (!seen.has(pid)) {{ cleaned[cleaned.length - 1].push(pid); seen.add(pid); }} }});
    pState.shelfLayout = cleaned;
    const visSet = new Set(visibleCourses.map(c => "course:" + c.slug));
    return cleaned.map(row => row.filter(id => id.startsWith("prop:") || visSet.has(id)));
  }}

  function build3dBookHtml(c, globalIdx) {{
    const onDesk = isBookOnDesk(c.slug);
    if (onDesk) {{
      return `
        <div class="shelf-draggable" data-shelf-id="course:${{escHtml(c.slug)}}" data-shelf-book="${{escHtml(c.slug)}}" data-on-desk="1" tabindex="0" role="button">
          <span class="book-caption">《${{escHtml(shortSpineTitle(c.title))}}》正在书桌上</span>
          <div class="book-on-desk-slot">
            <span class="bods-tag">在桌上</span>
            <span class="bods-title">${{escHtml(shortSpineTitle(c.title))}}</span>
            <button type="button" class="bods-recall" data-recall-shelf="${{escHtml(c.slug)}}">↩ 收回</button>
          </div>
        </div>
      `;
    }}
    const prog = readCourseProgress(c);
    const col = bookColor(c, globalIdx);
    const isPinned = pState.pinned.includes(c.slug);
    const cardCnt = (c.stats && c.stats.cards) || 30;
    const w = Math.max(58, Math.min(72, Math.round(54 + Math.min(18, cardCnt / 8))));
    const h = 194 + (globalIdx % 3) * 10;
    const d = Math.max(24, Math.min(34, Math.round(24 + Math.min(10, cardCnt / 15))));
    const noStr = String(globalIdx + 1).padStart(2, "0");
    const isPrev = getEffectiveVisibility(c) === "preview";
    return `
      <div class="shelf-draggable" data-shelf-id="course:${{escHtml(c.slug)}}" data-shelf-book="${{escHtml(c.slug)}}" tabindex="0" role="button">
        <span class="book-caption">${{escHtml(c.title)}}${{isPrev ? "（下架）" : ""}} · ${{prog.pct}}%</span>
        <div class="book-3d ${{pulledSlug === c.slug ? "is-pulled" : ""}} ${{isPrev ? "is-preview" : ""}}" style="--book-c:${{escHtml(col)}};--book-w:${{w}}px;--book-h:${{h}}px;--book-d:${{d}}px;">
          <div class="book-top-pages" aria-hidden="true"></div>
          <div class="book-spine">
            ${{isPinned ? '<span class="book-pin-dot">★</span>' : ""}}
            <span class="book-spine-code">${{noStr}}</span>
            <span class="book-spine-title">${{escHtml(shortSpineTitle(c.title))}}</span>
            ${{isPrev ? '<span class="book-preview-tag">下架</span>' : ""}}
            <span class="book-prog-strip"><i style="width:${{prog.pct}}%;"></i></span>
          </div>
          <div class="book-side" aria-hidden="true"></div>
        </div>
      </div>
    `;
  }}

  function buildPropHtml(propId) {{
    if (propId === "prop:idle-sage") return `<div class="shelf-draggable" data-shelf-id="${{propId}}" data-shelf-prop="idle"><span class="book-caption">随手记 · 可拖拽</span><div class="prop-book" style="--book-c:#8d9f87;--book-h:168px;--book-w:36px;--book-d:22px;"><div class="book-top-pages"></div><div class="book-spine"><span class="book-spine-title">随手记</span></div><div class="book-side"></div></div></div>`;
    if (propId === "prop:idle-rose") return `<div class="shelf-draggable" data-shelf-id="${{propId}}" data-shelf-prop="idle"><span class="book-caption">摘抄册 · 可拖拽</span><div class="prop-book is-leaning" style="--book-c:#c5a0a0;--book-h:152px;--book-w:34px;--book-d:20px;"><div class="book-top-pages"></div><div class="book-spine"><span class="book-spine-title">摘抄册</span></div><div class="book-side"></div></div></div>`;
    if (propId === "prop:idle-stack") return `<div class="shelf-draggable" data-shelf-id="${{propId}}" data-shelf-prop="stack"><span class="book-caption">备用笔记叠 · 可拖拽</span><div class="prop-stack"><div class="h-book hb2">公式小抄</div><div class="h-book hb1">历年真题</div></div></div>`;
    if (propId === "prop:plant") return `<div class="shelf-draggable" data-shelf-id="${{propId}}" data-shelf-prop="plant"><span class="book-caption">🌿 小多肉 · 可拖拽</span><div class="prop-plant"><svg width="64" height="86" viewBox="0 0 64 86" fill="none"><ellipse cx="32" cy="40" rx="10" ry="18" fill="#6f9476" transform="rotate(-24 22 44)"/><ellipse cx="32" cy="40" rx="10" ry="18" fill="#6f9476" transform="rotate(24 42 44)"/><ellipse cx="32" cy="34" rx="9" ry="17" fill="#82a889"/><ellipse cx="25" cy="46" rx="8" ry="13" fill="#5e8064" transform="rotate(-48 25 46)"/><ellipse cx="39" cy="46" rx="8" ry="13" fill="#5e8064" transform="rotate(48 39 46)"/><path d="M14 54h36l-4 28a3 3 0 0 1-3 2.5H21a3 3 0 0 1-3-2.5L14 54Z" fill="#c9805b"/><rect x="11" y="48" width="42" height="8" rx="3" fill="#d9946f"/></svg></div></div>`;
    if (propId === "prop:hourglass") return `<div class="shelf-draggable" data-shelf-id="${{propId}}" data-shelf-prop="hourglass" role="button" tabindex="0"><span class="book-caption">⏳ 点击翻转沙漏 · 专注25分</span><div class="prop-hourglass ${{hourglassFlipped ? "is-flipped" : ""}}"><svg width="52" height="88" viewBox="0 0 52 88" fill="none"><rect x="6" y="4" width="40" height="7" rx="3" fill="#9b7247"/><rect x="6" y="77" width="40" height="7" rx="3" fill="#825c35"/><rect x="10" y="11" width="3" height="66" fill="#c8a879"/><rect x="39" y="11" width="3" height="66" fill="#c8a879"/><path d="M15 11h22c0 16-7 25-11 33 4 8 11 17 11 33H15c0-16 7-25 11-33-4-8-11-17-11-33Z" fill="rgba(232,244,248,0.68)" stroke="#d5c6ad" stroke-width="1.4"/><path d="M19 25h14c-1.5 8-4.5 13-7 17-2.5-4-5.5-9-7-17Z" fill="#dfbe8b"/><path d="M17 75h18c-.5-7-4-12-9-15-5 3-8.5 8-9 15Z" fill="#d9b277"/></svg></div></div>`;
    if (propId === "prop:lamp") return `<div class="shelf-draggable" data-shelf-id="${{propId}}" data-shelf-prop="lamp" role="button" tabindex="0"><span class="book-caption">${{pState.mode === "dark" ? "💡 关灯切日间" : "🌙 开灯切夜间"}}</span><div class="prop-lamp"><svg width="72" height="112" viewBox="0 0 72 112" fill="none"><polygon class="lamp-shade-glow" points="18,46 54,46 68,108 4,108" fill="url(#lampBeam)"/><defs><linearGradient id="lampBeam" x1="36" y1="46" x2="36" y2="108" gradientUnits="userSpaceOnUse"><stop offset="0%" stop-color="#ffd584" stop-opacity="0.48"/><stop offset="100%" stop-color="#ffd584" stop-opacity="0"/></linearGradient></defs><ellipse cx="36" cy="102" rx="18" ry="5" fill="#9c7a49"/><rect x="33" y="42" width="6" height="58" rx="3" fill="#c7a069"/><path class="lamp-shade-body" d="M22 18h28l10 28H12L22 18Z" fill="#e8dcc6" stroke="#b99c72" stroke-width="1.5"/><ellipse cx="36" cy="18" rx="14" ry="3.5" fill="#d9c6a6"/></svg></div></div>`;
    return "";
  }}

  function renderShelf() {{
    renderGlobalStats();
    const visibleCourses = getVisibleCourses();
    ensureDeskBooks();
    const previewCnt = visibleCourses.filter(c => getEffectiveVisibility(c) === "preview").length;
    const cats = ["all", "__pinned__"].concat(Array.from(new Set(visibleCourses.map(c => c.category || c.tag || "课程"))));
    if (isPreviewActive() && previewCnt > 0) cats.push("__preview__");
    $("#catPills").innerHTML = cats.map(cat => {{
      const lbl = cat === "all" ? `全部 (${{visibleCourses.length}})` : (cat === "__pinned__" ? `📌 置顶 (${{pState.pinned.length}})` : (cat === "__preview__" ? `🧪 已下架 (${{previewCnt}})` : cat));
      return `<button type="button" class="chip ${{activeCategory === cat ? "active" : ""}}" data-cat="${{escHtml(cat)}}">${{escHtml(lbl)}}</button>`;
    }}).join("");
    $$(".view-switch button").forEach(b => b.classList.toggle("active", b.dataset.view === pState.viewMode));

    const filtered = visibleCourses.filter(c => {{
      const cat = c.category || c.tag || "课程";
      if (activeCategory === "__pinned__" && !pState.pinned.includes(c.slug)) return false;
      if (activeCategory === "__preview__" && getEffectiveVisibility(c) !== "preview") return false;
      if (activeCategory !== "all" && activeCategory !== "__pinned__" && activeCategory !== "__preview__" && cat !== activeCategory) return false;
      if (filterText.trim()) return scorePortalMatch(filterText, c.title, [c.title, c.subtitle, c.slug, cat, (c.keywords || []).join(" ")].join(" ")) > 0;
      return true;
    }});

    const mount = $("#bookshelfMount"), hint = $("#shelfHint");
    if (pState.viewMode === "list") {{
      hint.style.display = "none";
      mount.innerHTML = filtered.length ? `<div class="course-list">` + filtered.map((c, idx) => {{
        const p = readCourseProgress(c), col = bookColor(c, idx), onDesk = isBookOnDesk(c.slug);
        const dlBtn = (getEffectiveVisibility(c) === "preview" || c._encrypted) ? "" : (!c.url ? `<a class="btn btn-sm" href="./${{escHtml(c.slug)}}/index.html" download="${{escHtml(c.downloadName || (c.slug + ".html"))}}">⬇️ 离线版</a>` : "");
        return `<div class="list-row ${{getEffectiveVisibility(c) === "preview" ? "is-preview" : ""}}" style="--row-c:${{escHtml(col)}};">
          <div class="list-main">
            <h3 class="list-title">${{pState.pinned.includes(c.slug) ? "📌 " : ""}}${{escHtml(c.title)}} ${{getEffectiveVisibility(c) === "preview" ? '<span class="c-preview-badge">🔒 下架预览</span>' : ""}}</h3>
            <div class="list-meta"><span>${{escHtml(c.category || c.tag || "课程")}}</span><span>${{onDesk ? "🛋️ 在书桌上" : "📚 在书架上"}}</span>${{c.version ? `<span>${{escHtml(c.version)}}</span>` : ""}}</div>
          </div>
          <div class="list-prog"><div style="display:flex;justify-content:space-between;font-size:11.5px;font-weight:700;color:var(--ink-2);"><span>进度</span><span>${{p.done}}/${{p.total || "—"}} (${{p.pct}}%)</span></div><div class="lp-track"><div class="lp-fill" style="width:${{p.pct}}%;"></div></div></div>
          <div class="list-actions">
            <button type="button" class="btn btn-sm" data-toggle-desk="${{escHtml(c.slug)}}">${{onDesk ? "放回书架" : "拿到桌上"}}</button>
            <button type="button" class="btn btn-sm" data-open-book="${{escHtml(c.slug)}}">翻开</button>
            <a class="btn btn-sm btn-espresso" href="${{escHtml(courseHref(c))}}" data-visit-slug="${{escHtml(c.slug)}}">进入 →</a>
            ${{dlBtn}}
          </div>
        </div>`;
      }}).join("") + `</div>` : `<div class="lib-card" style="text-align:center;padding:28px;color:var(--ink-3);">未找到匹配课程</div>`;
      return;
    }}

    hint.style.display = "block";
    const allowedFiltered = new Set(filtered.map(c => "course:" + c.slug));
    const displayRows = syncShelfLayout(visibleCourses);
    const courseMap = {{}}; COURSES.forEach((c, idx) => {{ courseMap["course:" + c.slug] = {{ c, idx }}; }});

    mount.innerHTML = `<div class="bookshelf-stack">` + displayRows.map((rowIds, ri) => {{
      const shownIds = (activeCategory === "all" && !filterText.trim()) ? rowIds : rowIds.filter(id => id.startsWith("prop:") || allowedFiltered.has(id));
      const itemsHtml = shownIds.map(id => id.startsWith("course:") && courseMap[id] ? build3dBookHtml(courseMap[id].c, courseMap[id].idx) : buildPropHtml(id)).join("");
      return `<div class="shelf-unit" data-shelf-row="${{ri}}"><div class="shelf-books-row" data-shelf-drop="${{ri}}">${{itemsHtml}}</div><div class="shelf-plank" aria-hidden="true"></div></div>`;
    }}).join("") + `</div>`;
    bindShelfDraggables();
  }}

  function bindShelfDraggables() {{
    const isFiltering = !(activeCategory === "all" && !filterText.trim());
    const overRetDoor = (cx, cy) => {{
      const d = $("#libReturnDoor"); if (!d) return false;
      const r = d.getBoundingClientRect();
      return cx >= r.left - 18 && cx <= r.right + 18 && cy >= r.top - 18 && cy <= r.bottom + 18;
    }};

    $$(".shelf-draggable", $("#bookshelfMount")).forEach(el => {{
      let active = false, moved = false, startX = 0, startY = 0;
      let ghost = null, indicator = null, targetRow = -1, targetIndex = -1;
      const id = el.dataset.shelfId;
      const isBook = !!el.dataset.shelfBook && el.dataset.onDesk !== "1";

      const handleTap = () => {{
        if (el.dataset.shelfBook) openBookSpread(el.dataset.shelfBook, el);
        else if (el.dataset.shelfProp === "lamp") {{ applyMode(pState.mode === "dark" ? "light" : "dark"); savePortalState(); renderShelf(); }}
        else if (el.dataset.shelfProp === "hourglass") {{ hourglassFlipped = !hourglassFlipped; const hg = $(".prop-hourglass", el); if (hg) hg.classList.toggle("is-flipped", hourglassFlipped); showToast("⏳ 沙漏已翻转！专注 25 分钟～"); }}
        else if (el.dataset.shelfProp === "plant") showToast("🌿 小多肉为你加油！");
        else showToast("📘 空闲装饰笔记，按住可拖拽排版～");
      }};
      const cleanup = () => {{
        if (ghost) {{ ghost.remove(); ghost = null; }}
        if (indicator) {{ indicator.remove(); indicator = null; }}
        el.classList.remove("is-drag-src");
        $$(".shelf-unit.is-drop-target").forEach(u => u.classList.remove("is-drop-target"));
        const rd = $("#libReturnDoor"); if (rd) rd.classList.remove("is-drop-ready", "is-drop-open");
        const rh = $("#libReturnHint"); if (rh) rh.textContent = "点击推门返回 · 或拖书到此放到桌上";
      }};

      el.addEventListener("pointerdown", e => {{
        if (e.button !== 0 && e.pointerType === "mouse") return;
        if (e.target.closest("[data-recall-shelf]")) return;
        active = true; moved = false; startX = e.clientX; startY = e.clientY;
        try {{ el.setPointerCapture(e.pointerId); }} catch (err) {{}}
      }});
      el.addEventListener("pointermove", e => {{
        if (!active) return;
        if (!moved && Math.hypot(e.clientX - startX, e.clientY - startY) > 6) {{
          if (isFiltering || el.dataset.onDesk === "1") return;
          moved = true; el.classList.add("is-drag-src");
          ghost = el.cloneNode(true); ghost.classList.remove("is-drag-src"); ghost.classList.add("shelf-drag-ghost");
          const cap = $(".book-caption", ghost); if (cap) cap.remove();
          document.body.appendChild(ghost);
          indicator = document.createElement("div"); indicator.className = "drop-slot-indicator";
          if (isBook) {{
            const rd = $("#libReturnDoor"); if (rd) rd.classList.add("is-drop-ready");
            const rh = $("#libReturnHint"); if (rh) rh.textContent = "松开即可放到考前书桌！";
          }}
        }}
        if (!moved || !ghost) return;
        ghost.style.left = e.clientX + "px"; ghost.style.top = e.clientY + "px";
        if (isBook && overRetDoor(e.clientX, e.clientY)) {{
          $("#libReturnDoor").classList.add("is-drop-open");
          $$(".shelf-unit.is-drop-target").forEach(u => u.classList.remove("is-drop-target"));
          if (indicator.parentNode) indicator.remove();
          targetRow = -1; return;
        }}
        if (isBook) $("#libReturnDoor").classList.remove("is-drop-open");

        const units = $$(".shelf-unit", $("#bookshelfMount"));
        let bestUnit = units[0], bestDist = Infinity;
        units.forEach(u => {{ const r = u.getBoundingClientRect(); const d = Math.abs(e.clientY - (r.top + r.height / 2)); if (d < bestDist) {{ bestDist = d; bestUnit = u; }} }});
        units.forEach(u => u.classList.toggle("is-drop-target", u === bestUnit));
        if (!bestUnit) return;
        targetRow = Number(bestUnit.dataset.shelfRow);
        const dropZone = $(".shelf-books-row", bestUnit);
        const sibs = $$(".shelf-draggable", dropZone).filter(s => s !== el);
        let insertBeforeEl = null, idx = sibs.length;
        for (let i = 0; i < sibs.length; i++) {{ const sr = sibs[i].getBoundingClientRect(); if (e.clientX < sr.left + sr.width / 2) {{ insertBeforeEl = sibs[i]; idx = i; break; }} }}
        targetIndex = idx;
        if (insertBeforeEl) dropZone.insertBefore(indicator, insertBeforeEl); else dropZone.appendChild(indicator);
      }});
      const finish = e => {{
        if (!active) return; active = false;
        try {{ el.releasePointerCapture(e.pointerId); }} catch (err) {{}}
        if (moved && isBook && overRetDoor(e.clientX, e.clientY)) {{
          const slug = el.dataset.shelfBook;
          cleanup();
          moveBookToDesk(slug);
          return;
        }}
        if (moved && targetRow >= 0) {{
          const layout = pState.shelfLayout, targetRowArr = layout[targetRow];
          const dropZone = $(`.shelf-books-row[data-shelf-drop="${{targetRow}}"]`);
          const visSibs = dropZone ? $$(".shelf-draggable", dropZone).filter(s => s !== el) : [];
          const beforeId = targetIndex < visSibs.length ? visSibs[targetIndex].dataset.shelfId : null;
          layout.forEach(r => {{ const k = r.indexOf(id); if (k >= 0) r.splice(k, 1); }});
          if (beforeId) {{ const bi = targetRowArr.indexOf(beforeId); if (bi >= 0) targetRowArr.splice(bi, 0, id); else targetRowArr.push(id); }}
          else targetRowArr.push(id);
          cleanup(); savePortalState(); renderShelf();
        }} else if (moved) cleanup();
        else handleTap();
      }};
      el.addEventListener("pointerup", finish);
      el.addEventListener("pointercancel", finish);
      el.addEventListener("keydown", e => {{ if (e.key === "Enter" || e.key === " ") {{ e.preventDefault(); handleTap(); }} }});
    }});
  }}

  /* =====================================================================
     BI-FOLD BOOK SPREAD (FLIP + 3D COVER HINGE)
     ===================================================================== */
  function computeBookFlipTransform(sourceEl, dstEl) {{
    if (!sourceEl || !sourceEl.isConnected || !dstEl) return "translate3d(0px, 26px, 0px) scale(0.84, 0.84) rotateX(10deg)";
    const sr = sourceEl.getBoundingClientRect(), dr = dstEl.getBoundingClientRect();
    if (sr.width < 10 || sr.height < 10 || dr.width < 10 || dr.height < 10) return "translate3d(0px, 26px, 0px) scale(0.84, 0.84) rotateX(10deg)";
    const tx = Math.round((sr.left + sr.width / 2) - (dr.left + dr.width / 2));
    const ty = Math.round((sr.top + sr.height / 2) - (dr.top + dr.height / 2));
    const sx = Math.max(0.18, Math.min(0.65, sr.width / dr.width));
    const sy = Math.max(0.30, Math.min(0.78, sr.height / dr.height));
    return `translate3d(${{tx}}px, ${{ty}}px, 0px) scale(${{sx.toFixed(3)}}, ${{sy.toFixed(3)}}) rotate(-4deg)`;
  }}
  function openBookSpread(slug, sourceEl) {{
    const idx = COURSES.findIndex(c => c.slug === slug); if (idx < 0) return;
    if (bookCloseTimer) {{ clearTimeout(bookCloseTimer); bookCloseTimer = null; }}
    isClosingBook = false;
    if (activeBookSourceEl && activeBookSourceEl !== sourceEl) activeBookSourceEl.classList.remove("is-book-lifted");
    const resolvedSrc = sourceEl || (pState.scene === "desk" ? $(`[data-desk-book="${{slug}}"]`) : $(`[data-shelf-book="${{slug}}"]`)) || null;
    activeBookSourceEl = resolvedSrc;

    const c = COURSES[idx]; pulledSlug = slug;
    const p = readCourseProgress(c), col = bookColor(c, idx), isPinned = pState.pinned.includes(c.slug);
    const noStr = String(idx + 1).padStart(2, "0"), href = courseHref(c);
    const chItems = SEARCH_INDEX.filter(it => it.slug === c.slug && it.kind === "chapter");
    const isPreviewOrEnc = getEffectiveVisibility(c) === "preview" || !!c._encrypted;
    const shownChs = chItems.slice(0, 6);
    const chHtml = shownChs.length
      ? shownChs.map(ch => `<a class="folio-ch-link" href="${{escHtml(href)}}#${{encodeURIComponent(ch.anchor)}}" data-visit-slug="${{escHtml(c.slug)}}"><span class="folio-ch-idx">▸</span><span style="overflow:hidden;text-overflow:ellipsis;white-space:nowrap;">${{escHtml(ch.title)}}</span></a>`).join("") +
        (chItems.length > 6 ? `<div style="font-size:11.5px;color:var(--ink-3);padding:3px 8px;">… 共 ${{chItems.length}} 章，进入后可完整浏览</div>` : "")
      : (isPreviewOrEnc
          ? `<div style="font-size:12.6px;color:var(--ink-2);padding:10px 12px;border-radius:10px;border:1px dashed var(--border-strong);background:var(--paper-2);line-height:1.55;">🔒 本课程为受保护预览版，目录已隐藏；点击右侧「进入学科复习」验证口令解锁</div>`
          : `<div style="font-size:12.8px;color:var(--ink-3);padding:8px 0;">点击右侧「进入学科复习」开始阅读</div>`);

    const circ = 163.4, dashOff = (circ * (1 - p.pct / 100)).toFixed(1);
    const modal = $("#bookModal"), folio = $("#folioBook");
    folio.style.setProperty("--book-accent", col);
    $("#folioLeft").innerHTML = `
      <div class="folio-kicker-row"><span>No. ${{noStr}} · ${{escHtml(c.category || c.tag || "课程")}} · ${{escHtml(c.version || "v1.0")}}</span><button type="button" class="btn btn-sm" id="folioPinBtn" data-pin="${{escHtml(c.slug)}}">${{isPinned ? "📌 已置顶" : "☆ 置顶"}}</button></div>
      <h2 class="folio-title">${{escHtml(c.title)}}</h2>
      <div class="folio-chapters">${{chHtml}}</div>
      <div class="folio-ring-row">
        <div class="folio-ring-wrap"><svg class="folio-ring-svg" viewBox="0 0 64 64"><circle class="f-ring-bg" cx="32" cy="32" r="26"></circle><circle class="f-ring-fg" cx="32" cy="32" r="26" stroke-dasharray="${{circ}}" stroke-dashoffset="${{dashOff}}"></circle></svg><span class="folio-ring-pct">${{p.pct}}%</span></div>
        <div style="font-size:12.4px;color:var(--ink-2);"><div style="font-weight:800;color:var(--ink);">掌握进度</div><div>已掌握 ${{p.done}} / ${{p.total || "—"}} · 错题 ${{p.wrong}} · 收藏 ${{p.starred}}</div></div>
      </div>
    `;
    const kwHtml = (c.keywords || []).map(k => `<button type="button" class="topic-chip" data-open-kw="${{escHtml(k)}}">${{escHtml(k)}}</button>`).join("");
    const metaParts = [];
    if (c.stats && c.stats.cards) metaParts.push(`${{c.stats.cards}} 张考点`);
    if (c.stats && c.stats.quizzes) metaParts.push(`${{c.stats.quizzes}} 道题`);
    if (c.stats && c.stats.flashcards) metaParts.push(`${{c.stats.flashcards}} 张闪卡`);
    if (c._date) metaParts.push(`更新 ${{c._date}}`);
    if (c._size) metaParts.push(c._size);

    const onDesk = isBookOnDesk(c.slug);
    const moveBtn = `<button type="button" class="btn" id="folioMoveBtn" data-move-slug="${{escHtml(c.slug)}}">${{onDesk ? "📚 放回藏书书房" : "🛋️ 拿到考前书桌"}}</button>`;
    const dlBtn = isPreviewOrEnc ? `<span class="btn btn-ghost" style="cursor:default;opacity:.72;">🔒 加密预览（不提供明文下载）</span>` : (!c.url ? `<a class="btn" href="./${{escHtml(c.slug)}}/index.html" download="${{escHtml(c.downloadName || (c.slug + ".html"))}}">⬇️ 下载离线单文件版</a>` : "");
    const brLink = c.branch ? `<a class="folio-branch-link" href="${{REPO_URL}}/tree/${{encodeURIComponent(c.branch)}}" target="_blank" rel="noopener">${{c._encrypted ? "查看分支（仅托管密文）↗" : `查看分支源码（${{escHtml(c.branch)}}）↗`}}</a>` : "";

    $("#folioRight").innerHTML = `
      <div class="folio-section-label">重点知识模块 · KEY TOPICS</div>
      <div class="folio-topics">${{kwHtml}}</div>
      <p class="folio-desc">${{escHtml(c.subtitle)}}</p>
      <div class="folio-meta">${{escHtml(metaParts.join(" · "))}}</div>
      <div class="folio-actions">
        <a class="btn btn-espresso" href="${{escHtml(href)}}" data-visit-slug="${{escHtml(c.slug)}}">进入学科复习 →</a>
        ${{moveBtn}}
        ${{dlBtn}}
        <button type="button" class="btn btn-ghost" id="closeBookBtn">合上书本，放回原处</button>
        ${{brLink}}
      </div>
    `;
    $("#folioCoverLeaf").innerHTML = `<div class="folio-cover-kicker">NO. ${{noStr}} · ${{escHtml(c.category || c.tag || "课程")}}</div><div class="folio-cover-label"><h3>${{escHtml(shortSpineTitle(c.title))}}</h3><span>${{(c.stats && c.stats.cards) || 0}} 卡 · ${{(c.stats && c.stats.quizzes) || 0}} 题</span></div>`;

    folio.classList.add("no-trans"); folio.classList.remove("is-unfolded", "is-folding"); folio.style.transform = "none";
    modal.classList.remove("is-closing"); modal.classList.add("open");
    folio.style.transform = computeBookFlipTransform(resolvedSrc, folio);
    if (resolvedSrc) resolvedSrc.classList.add("is-book-lifted");
    void folio.offsetWidth;
    requestAnimationFrame(() => {{
      folio.classList.remove("no-trans");
      folio.style.transform = "translate3d(0px, 0px, 0px) scale(1, 1) rotate(0deg)";
      folio.classList.add("is-unfolded");
    }});
  }}
  function closeBookSpread(afterFn) {{
    const modal = $("#bookModal"), folio = $("#folioBook");
    if (!modal || !modal.classList.contains("open") || isClosingBook) {{ if (afterFn) afterFn(); return; }}
    isClosingBook = true;
    folio.classList.remove("is-unfolded"); folio.classList.add("is-folding"); modal.classList.add("is-closing");
    folio.style.transform = computeBookFlipTransform(activeBookSourceEl, folio);
    bookCloseTimer = setTimeout(() => {{
      modal.classList.remove("open", "is-closing"); folio.classList.remove("is-folding"); folio.style.transform = "";
      if (activeBookSourceEl) {{ activeBookSourceEl.classList.remove("is-book-lifted"); activeBookSourceEl = null; }}
      pulledSlug = null; isClosingBook = false; bookCloseTimer = null;
      if (afterFn) afterFn();
    }}, 370);
  }}

  /* =====================================================================
     ULTRA-FLUID MOUSE-REACTIVE SUNLIT BACKDROP (Ribbons + Motes + Wake)
     ===================================================================== */
  function initInteractiveBackdrop() {{
    const canvas = $("#ambientCanvas"), sunbeam = $("#cursorSunbeam"), winShadow = $("#windowShadow");
    if (!canvas) return;
    const ctx = canvas.getContext("2d"); if (!ctx) return;
    const reduceMotion = window.matchMedia && window.matchMedia("(prefers-reduced-motion: reduce)").matches;
    let vw = window.innerWidth, vh = window.innerHeight, dpr = Math.min(window.devicePixelRatio || 1, 1.5);
    const resize = () => {{
      vw = window.innerWidth; vh = window.innerHeight; dpr = Math.min(window.devicePixelRatio || 1, 1.5);
      canvas.width = Math.max(1, Math.floor(vw * dpr)); canvas.height = Math.max(1, Math.floor(vh * dpr));
      ctx.setTransform(dpr, 0, 0, dpr, 0, 0);
    }};
    resize(); window.addEventListener("resize", resize);

    const motes = Array.from({{ length: 54 }}, (_, i) => ({{
      x: Math.random() * vw, y: Math.random() * vh,
      r: 2.0 + Math.random() * 3.5,
      vx: (Math.random() - 0.5) * 0.34, vy: -0.14 - Math.random() * 0.24,
      sway: Math.random() * Math.PI * 2, alpha: 0.22 + (i % 5) * 0.08
    }}));
    const wake = [];
    let targetX = vw * 0.5, targetY = vh * 0.38, curX = targetX, curY = targetY;
    let lastWakeX = curX, lastWakeY = curY, pointerActive = false, rafId = 0;

    if (!reduceMotion) {{
      window.addEventListener("pointermove", e => {{
        targetX = e.clientX; targetY = e.clientY; pointerActive = true;
        if (Math.hypot(e.clientX - lastWakeX, e.clientY - lastWakeY) > 22) {{
          lastWakeX = e.clientX; lastWakeY = e.clientY;
          wake.push({{ x: e.clientX + (Math.random() - 0.5) * 14, y: e.clientY + (Math.random() - 0.5) * 14, r: 2.5 + Math.random() * 3.2, life: 1, vx: (Math.random() - 0.5) * 0.7, vy: -0.45 - Math.random() * 0.5 }});
          if (wake.length > 36) wake.shift();
        }}
      }}, {{ passive: true }});
    }}

    const drawRibbon = (t, baseFrac, amp, freq, phase, thickness, fillStyle, nx, ny) => {{
      const baseY = vh * baseFrac + ny * 38 * (baseFrac - 0.45);
      const bendX = curX, bendInfluence = pointerActive ? 1 : 0.25;
      ctx.beginPath();
      const steps = 16;
      for (let i = 0; i <= steps; i++) {{
        const px = (i / steps) * vw;
        const distFactor = Math.exp(-Math.pow((px - bendX) / (vw * 0.26), 2)) * bendInfluence;
        const wave = Math.sin(i * freq + t * 0.00055 + phase) * amp + Math.cos(i * freq * 0.55 - t * 0.0004) * (amp * 0.45);
        const py = baseY + wave + (curY - baseY) * 0.14 * distFactor;
        if (i === 0) ctx.moveTo(px, py); else ctx.lineTo(px, py);
      }}
      for (let i = steps; i >= 0; i--) {{
        const px = (i / steps) * vw;
        const distFactor = Math.exp(-Math.pow((px - bendX) / (vw * 0.26), 2)) * bendInfluence;
        const wave = Math.sin(i * freq + t * 0.00055 + phase) * amp + Math.cos(i * freq * 0.55 - t * 0.0004) * (amp * 0.45);
        const py = baseY + wave + (curY - baseY) * 0.14 * distFactor + thickness + Math.sin(i * 0.5 + t * 0.0007) * 14;
        ctx.lineTo(px, py);
      }}
      ctx.closePath(); ctx.fillStyle = fillStyle; ctx.fill();
    }};

    const drawFrame = t => {{
      const isDark = pState.mode === "dark";
      ctx.clearRect(0, 0, vw, vh);
      curX += (targetX - curX) * 0.11; curY += (targetY - curY) * 0.11;
      const nx = (curX / Math.max(1, vw) - 0.5) * 2, ny = (curY / Math.max(1, vh) - 0.5) * 2;
      const deskSun = $(".desk-sun-shafts");

      if (!reduceMotion) {{
        if (winShadow) {{
          winShadow.style.setProperty("--px", (-34 * nx).toFixed(1) + "px");
          winShadow.style.setProperty("--py", (-22 * ny).toFixed(1) + "px");
          winShadow.style.setProperty("--pt", (1.4 * nx).toFixed(2) + "deg");
        }}
        if (sunbeam && pointerActive) sunbeam.style.transform = `translate3d(${{(curX - 290).toFixed(1)}}px, ${{(curY - 290).toFixed(1)}}px, 0)`;
        if (deskSun) {{
          deskSun.style.setProperty("--dx-sun", (26 * nx).toFixed(1) + "px");
          deskSun.style.setProperty("--dy-sun", (18 * ny).toFixed(1) + "px");
        }}
      }}

      // Flowing translucent silk/watercolor sunlit ribbons reacting to cursor
      if (isDark) {{
        drawRibbon(t || 0, 0.24, 34, 0.48, 0.0, 96, "rgba(218, 162, 92, 0.055)", nx, ny);
        drawRibbon(t || 0, 0.56, 40, 0.42, 1.8, 118, "rgba(182, 116, 86, 0.05)", nx, ny);
        drawRibbon(t || 0, 0.80, 28, 0.55, 3.6, 84, "rgba(130, 152, 184, 0.045)", nx, ny);
      }} else {{
        drawRibbon(t || 0, 0.22, 36, 0.46, 0.0, 108, "rgba(232, 194, 130, 0.16)", nx, ny);
        drawRibbon(t || 0, 0.54, 44, 0.40, 1.7, 128, "rgba(222, 166, 138, 0.11)", nx, ny);
        drawRibbon(t || 0, 0.78, 30, 0.54, 3.5, 94, "rgba(168, 194, 174, 0.11)", nx, ny);
      }}

      // 54 floating luminous motes with responsive cursor swirl
      for (let i = 0; i < motes.length; i++) {{
        const m = motes[i]; let boost = 0;
        if (!reduceMotion) {{
          m.sway += 0.012; m.x += m.vx + Math.sin(m.sway) * 0.28; m.y += m.vy;
          if (pointerActive) {{
            const dx = m.x - curX, dy = m.y - curY, dist = Math.hypot(dx, dy);
            if (dist > 1 && dist < 210) {{
              const f = (1 - dist / 210) * 1.15;
              m.x += (dx / dist) * f - (dy / dist) * f * 0.55;
              m.y += (dy / dist) * f + (dx / dist) * f * 0.55;
              boost = (1 - dist / 210) * 0.45;
            }}
          }}
          if (m.y < -14) {{ m.y = vh + 14; m.x = Math.random() * vw; }}
          if (m.x < -14) m.x = vw + 14; if (m.x > vw + 14) m.x = -14;
        }}
        const a = Math.max(0.10, Math.min(0.85, m.alpha + boost + (reduceMotion ? 0 : Math.sin((t || 0) * 0.0016 + m.sway) * 0.09)));
        ctx.beginPath(); ctx.arc(m.x, m.y, m.r + boost * 2.6, 0, Math.PI * 2);
        ctx.fillStyle = isDark ? `rgba(255, 214, 134, ${{a.toFixed(3)}})` : `rgba(218, 172, 92, ${{(a * 0.65).toFixed(3)}})`;
        ctx.fill();
      }}

      // Cursor trail golden sparkles
      for (let i = wake.length - 1; i >= 0; i--) {{
        const s = wake[i]; s.x += s.vx; s.y += s.vy; s.life -= 0.022;
        if (s.life <= 0) {{ wake.splice(i, 1); continue; }}
        ctx.beginPath(); ctx.arc(s.x, s.y, s.r * s.life, 0, Math.PI * 2);
        ctx.fillStyle = isDark ? `rgba(255, 224, 148, ${{(s.life * 0.58).toFixed(3)}})` : `rgba(222, 168, 76, ${{(s.life * 0.42).toFixed(3)}})`;
        ctx.fill();
      }}
    }};

    const tick = t => {{ rafId = 0; if (document.hidden) return; drawFrame(t); if (!reduceMotion) rafId = requestAnimationFrame(tick); }};
    if (reduceMotion) drawFrame(0);
    else {{
      rafId = requestAnimationFrame(tick);
      document.addEventListener("visibilitychange", () => {{ if (!document.hidden && !rafId) rafId = requestAnimationFrame(tick); }});
    }}
  }}

  /* ===== Ctrl+K Cross-Course Search ===== */
  let cmdActiveIdx = 0, cmdMatches = [];
  function openCmdModal(q) {{
    closeBookSpread();
    $("#cmdModal").classList.add("open");
    const inp = $("#cmdInput"); if (typeof q === "string") inp.value = q;
    renderCmdResults(inp.value); setTimeout(() => inp.focus(), 20);
  }}
  function closeCmdModal() {{ $("#cmdModal").classList.remove("open"); }}
  function renderCmdResults(q) {{
    const visibleCourses = getVisibleCourses(), cMap = {{}}; visibleCourses.forEach(c => {{ cMap[c.slug] = c; }});
    const list = [];
    visibleCourses.forEach(c => {{
      const sc = scorePortalMatch(q, c.title, c.subtitle + " " + (c.keywords || []).join(" "));
      if (sc > 0) list.push({{ score: sc + (q.trim() ? 600 : 100), slug: c.slug, href: courseHref(c), title: c.title, meta: `${{c.category || c.tag || "课程"}} · ${{c.version || ""}}${{getEffectiveVisibility(c) === "preview" ? " · 下架" : ""}}`, course: c, badge: "打开笔记本" }});
    }});
    if (q.trim()) getVisibleIndex().forEach(it => {{
      const c = cMap[it.slug]; if (!c) return;
      const sc = scorePortalMatch(q, it.title, it.ch + " " + c.title);
      if (sc > 0) list.push({{ score: sc + (it.kind === "chapter" ? 120 : 0), slug: it.slug, href: `${{courseHref(c)}}#${{encodeURIComponent(it.anchor)}}`, title: it.title, meta: `${{it.ch}} · ${{it.kind === "chapter" ? "章节" : "考点卡片"}}`, course: c, badge: shortSpineTitle(c.title).slice(0, 5) }});
    }});
    list.sort((a, b) => b.score - a.score); cmdMatches = list.slice(0, 32); cmdActiveIdx = 0;
    $("#cmdCount").textContent = `找到 ${{list.length}} 条结果${{list.length > 32 ? "（展示前 32 条）" : ""}}`;
    $("#cmdResults").innerHTML = cmdMatches.length ? cmdMatches.map((m, idx) => `<a class="cmd-item ${{idx === 0 ? "is-active" : ""}}" href="${{escHtml(m.href)}}" data-visit-slug="${{escHtml(m.slug)}}"><div class="cmd-item-left"><div class="cmd-item-title">${{highlightHtml(m.title, q)}}</div><div class="cmd-item-meta">${{escHtml(m.meta)}}</div></div><span class="cmd-course-pill" style="--pill-c:${{escHtml(m.course.accent || "#3d5a80")}};">${{escHtml(m.badge)}}</span></a>`).join("") : `<div style="padding:26px;text-align:center;color:var(--ink-3);">未找到与「${{escHtml(q)}}」相关的内容。</div>`;
  }}

  /* ===== Admin Console (Password-Gated, Live Status Refresh, Private Vault Preview, Cloud Shelf/Unshelf) ===== */
  let vaultCatalog = [];
  let livePublicCourses = COURSES.slice();
  let wfPollTimer = null;
  let deployPollTimer = null;

  function getStoredGhToken() {{
    try {{ return sessionStorage.getItem(GH_TOKEN_SESSION_KEY) || localStorage.getItem(GH_TOKEN_LOCAL_KEY) || ""; }} catch (e) {{ return ""; }}
  }}
  function getVaultRepo() {{
    try {{
      const v = (localStorage.getItem(VAULT_REPO_KEY) || "").trim();
      return v || DEFAULT_VAULT_REPO;
    }} catch (e) {{ return DEFAULT_VAULT_REPO; }}
  }}
  function switchAdminTab(target) {{
    $$(".admin-tab").forEach(t => t.classList.toggle("active", t.dataset.atab === target));
    $$(".admin-pane").forEach(p => p.classList.toggle("active", p.dataset.apane === target));
  }}
  function b64DecodeUtf8(b64) {{
    const clean = String(b64 || "").replace(/\\s+/g, "");
    const bin = atob(clean);
    const bytes = new Uint8Array(bin.length);
    for (let i = 0; i < bin.length; i++) bytes[i] = bin.charCodeAt(i);
    return new TextDecoder("utf-8").decode(bytes);
  }}
  async function commitFileToGitHub(repoPath, jsonObj, commitMsg) {{
    const token = getStoredGhToken();
    if (!token) throw new Error("请先在「私有库与同步」标签页填写 GitHub Fine-Grained Token。");
    const apiUrl = `https://api.github.com/repos/${{REPO_SLUG}}/contents/${{repoPath}}`;
    const headers = {{ Authorization: `Bearer ${{token}}`, Accept: "application/vnd.github+json", "Content-Type": "application/json" }};
    let sha = undefined;
    const getRes = await fetch(apiUrl + "?ref=main", {{ headers }});
    if (getRes.ok) {{ const meta = await getRes.json(); sha = meta.sha; }}
    const text = JSON.stringify(jsonObj, null, 2) + "\\n";
    const b64 = bytesToB64(new TextEncoder().encode(text));
    const putRes = await fetch(apiUrl, {{ method: "PUT", headers, body: JSON.stringify({{ message: commitMsg, content: b64, branch: "main", sha }}) }});
    if (!putRes.ok) throw new Error(`GitHub 提交失败（HTTP ${{putRes.status}}），请检查 Token 权限。`);
    return true;
  }}
  function showAdminFeedback(okId, errId, okMsg, errMsg) {{
    const okEl = $(okId), errEl = $(errId);
    if (okEl) {{ okEl.textContent = okMsg || ""; okEl.classList.toggle("show", !!okMsg); }}
    if (errEl) {{ errEl.textContent = errMsg || ""; errEl.classList.toggle("show", !!errMsg); }}
  }}
  function showWorkflowStatus(htmlStr) {{
    const el = $("#adminWorkflowStatus");
    if (!el) return;
    if (!htmlStr) {{ el.style.display = "none"; el.innerHTML = ""; return; }}
    el.style.display = "block";
    el.innerHTML = htmlStr;
  }}
  function slugSetKey(arr) {{
    return (arr || []).map(c => c.slug).filter(Boolean).sort().join(",");
  }}

  function renderAdminCourseList() {{
    const list = livePublicCourses || COURSES;
    const builtSlugs = new Set(COURSES.map(c => c.slug));
    const cntEl = $("#adminPubCount");
    if (cntEl) cntEl.textContent = `${{list.length}} 本`;
    $("#adminCourseList").innerHTML = list.length ? list.map(c => {{
      const pendingReload = !builtSlugs.has(c.slug);
      return `
      <div class="backup-row">
        <div style="min-width:0;flex:1;">
          <strong>${{escHtml(c.title || c.slug)}}</strong>
          <div style="font-size:11.4px;color:var(--ink-3);margin-top:2px;display:flex;gap:6px;flex-wrap:wrap;align-items:center;"><code>${{escHtml(c.slug)}}</code> ${{c.version ? `<span>${{escHtml(c.version)}}</span>` : ""}} ${{pendingReload ? '<span class="kbd" style="color:var(--ok);">已上架·待刷新</span>' : '<span>访客可见</span>'}}</div>
        </div>
        <div style="display:inline-flex;gap:6px;flex-wrap:wrap;">
          <a class="btn btn-sm" href="${{escHtml(courseHref(c))}}" target="_blank" rel="noopener">👁️ 打开 ↗</a>
          <button type="button" class="btn btn-sm" style="color:var(--err);" data-unpublish-slug="${{escHtml(c.slug)}}">📦 下架</button>
        </div>
      </div>
    `;
    }}).join("") : `<div style="font-size:12.6px;color:var(--ink-3);padding:10px;text-align:center;">当前暂无已上架课程</div>`;
  }}

  function renderAdminVaultList(msgHtml) {{
    const mount = $("#adminVaultList");
    const cntEl = $("#adminVaultCount");
    if (!mount) return;
    if (msgHtml) {{ mount.innerHTML = msgHtml; return; }}
    const token = getStoredGhToken();
    if (!token) {{
      if (cntEl) cntEl.textContent = "未连接";
      mount.innerHTML = `<div style="padding:12px 14px;border-radius:11px;border:1.5px dashed var(--border-strong);background:var(--paper-2);font-size:12.4px;color:var(--ink-2);line-height:1.55;">
        未检测到本地 GitHub Token。连接私有缓冲库后，即可在这里<strong>直接预览未上架课程</strong>并一键上架 / 下架（未上架书目永远不会出现在书桌与书架）。
        <div style="margin-top:8px;"><button type="button" class="btn btn-sm btn-espresso" id="gotoSyncTabBtn">前往配置 Token →</button></div>
      </div>`;
      const btn = $("#gotoSyncTabBtn");
      if (btn) btn.addEventListener("click", () => switchAdminTab("sync"));
      return;
    }}
    const pubSlugs = new Set((livePublicCourses || COURSES).map(c => c.slug));
    const pending = (vaultCatalog || []).filter(c => c && c.slug && !pubSlugs.has(c.slug));
    if (cntEl) cntEl.textContent = `${{pending.length}} 本`;
    if (!pending.length) {{
      mount.innerHTML = `<div style="padding:12px;border-radius:10px;background:var(--paper-2);border:1px solid var(--border);font-size:12.4px;color:var(--ink-3);text-align:center;">缓冲库暂无未上架书目（所有已登记课程均已上架）。</div>`;
      return;
    }}
    mount.innerHTML = pending.map(c => `
      <div class="backup-row" style="border-style:dashed;border-color:#b45309;">
        <div style="min-width:0;flex:1;">
          <strong>${{escHtml(c.title || c.slug)}}</strong>
          <div style="font-size:11.4px;color:var(--ink-3);margin-top:2px;display:flex;gap:6px;flex-wrap:wrap;align-items:center;">
            <code>${{escHtml(c.slug)}}</code>
            <span class="kbd" style="color:var(--accent-warm);">PRIVATE 缓冲</span>
            ${{c.version ? `<span>${{escHtml(c.version)}}</span>` : ""}}
          </div>
        </div>
        <div style="display:inline-flex;gap:6px;flex-wrap:wrap;">
          <button type="button" class="btn btn-sm" data-vault-preview="${{escHtml(c.slug)}}">👁️ 预览</button>
          <button type="button" class="btn btn-sm btn-espresso" data-publish-slug="${{escHtml(c.slug)}}">🚀 上架</button>
        </div>
      </div>
    `).join("");
  }}

  async function refreshAllShelfStatus(manualBtn) {{
    const badge = $("#adminSyncStateBadge");
    const reloadBtn = $("#reloadPageSyncBtn");
    const btn = manualBtn || $("#refreshAllStatusBtn");
    const token = getStoredGhToken();
    const pubHeaders = token
      ? {{ Authorization: `Bearer ${{token}}`, Accept: "application/vnd.github.raw" }}
      : {{ Accept: "application/vnd.github.raw" }};
    const apiHeaders = token
      ? {{ Authorization: `Bearer ${{token}}`, Accept: "application/vnd.github+json" }}
      : {{ Accept: "application/vnd.github+json" }};

    if (btn) {{ btn.disabled = true; btn.textContent = "🔄 刷新中…"; }}
    if (badge) badge.textContent = "⏳ 正在拉取 GitHub 最新书目与部署状态…";
    if (token) renderAdminVaultList(`<div style="padding:12px;font-size:12.4px;color:var(--ink-3);text-align:center;">正在读取私有缓冲库 <code>${{escHtml(getVaultRepo())}}</code>…</div>`);

    const pubTask = fetch(`https://api.github.com/repos/${{REPO_SLUG}}/contents/courses.json?ref=main`, {{ headers: pubHeaders, cache: "no-store" }})
      .then(async r => {{ if (!r.ok) throw new Error(`courses.json HTTP ${{r.status}}`); return r.json(); }});

    const vaultTask = token
      ? fetch(`https://api.github.com/repos/${{getVaultRepo()}}/contents/vault_courses.json?ref=main`, {{ headers: {{ Authorization: `Bearer ${{token}}`, Accept: "application/vnd.github.raw" }}, cache: "no-store" }})
          .then(async r => {{ if (!r.ok) throw new Error(`缓冲库 HTTP ${{r.status}}`); return r.json(); }})
      : Promise.resolve(null);

    const pagesTask = fetch(`https://api.github.com/repos/${{REPO_SLUG}}/actions/workflows/deploy-pages.yml/runs?per_page=1`, {{ headers: apiHeaders, cache: "no-store" }})
      .then(async r => r.ok ? r.json() : null)
      .catch(() => null);

    const [pubRes, vaultRes, pagesRes] = await Promise.allSettled([pubTask, vaultTask, pagesTask]);
    const errs = [];
    if (pubRes.status === "fulfilled" && Array.isArray(pubRes.value)) {{
      livePublicCourses = pubRes.value;
    }} else if (pubRes.status === "rejected") {{
      errs.push(pubRes.reason.message);
    }}
    renderAdminCourseList();

    if (!token) {{
      renderAdminVaultList();
    }} else if (vaultRes.status === "fulfilled" && Array.isArray(vaultRes.value)) {{
      vaultCatalog = vaultRes.value;
      renderAdminVaultList();
    }} else if (vaultRes.status === "rejected") {{
      errs.push(vaultRes.reason.message);
      renderAdminVaultList(`<div class="admin-err show">${{escHtml(vaultRes.reason.message)}}</div>`);
    }}

    const latestRun = (pagesRes.status === "fulfilled" && pagesRes.value && pagesRes.value.workflow_runs) ? pagesRes.value.workflow_runs[0] : null;
    const isDiffFromPage = slugSetKey(livePublicCourses) !== slugSetKey(COURSES);
    if (reloadBtn) reloadBtn.style.display = isDiffFromPage ? "inline-flex" : "none";

    if (badge) {{
      if (errs.length) {{
        badge.textContent = `⚠️ 部分状态读取失败：${{errs[0]}}`;
      }} else if (latestRun && latestRun.status !== "completed") {{
        badge.textContent = `🟡 Pages 部署中（${{latestRun.status}}）· 书目已实时拉取`;
      }} else if (isDiffFromPage) {{
        badge.textContent = "✨ 仓库书目已更新，点击右侧「刷新页面生效」同步书桌/书架";
      }} else {{
        const nowStr = new Date().toTimeString().slice(0, 8);
        badge.textContent = `🟢 线上已同步（${{nowStr}}）`;
      }}
    }}
    if (btn) {{ btn.disabled = false; btn.textContent = "🔄 刷新当前状态"; }}
  }}

  async function previewVaultCourse(slug) {{
    const token = getStoredGhToken();
    if (!token) {{ switchAdminTab("sync"); return; }}
    const course = (vaultCatalog || []).find(c => c.slug === slug) || {{ slug, branch: slug, title: slug }};
    const branch = course.branch || slug;
    const win = window.open("", "_blank");
    if (win) {{
      win.document.write(`<!DOCTYPE html><html lang="zh-CN"><head><meta charset="UTF-8"><title>正在载入私有预览…</title><\\/head><body style="font-family:sans-serif;background:#f5efe4;color:#2c231c;display:grid;place-items:center;height:100vh;margin:0;"><div style="text-align:center;"><h3>🔒 正在从私有缓冲库载入《${{escHtml(course.title || slug)}}》…</h3><p style="color:#615245;font-size:13px;">通过你的本地 Token 拉取，仅在当前浏览器渲染</p></div><\\/body><\\/html>`);
    }}
    try {{
      const headers = {{ Authorization: `Bearer ${{token}}`, Accept: "application/vnd.github+json" }};
      const metaRes = await fetch(`https://api.github.com/repos/${{getVaultRepo()}}/contents/index.html?ref=${{encodeURIComponent(branch)}}`, {{ headers, cache: "no-store" }});
      if (!metaRes.ok) throw new Error(`读取私有分支 '${{branch}}' 的 index.html 失败（HTTP ${{metaRes.status}}）。`);
      const meta = await metaRes.json();
      let htmlText = "";
      if (meta.content && meta.encoding === "base64") {{
        htmlText = b64DecodeUtf8(meta.content);
      }} else if (meta.sha) {{
        const blobRes = await fetch(`https://api.github.com/repos/${{getVaultRepo()}}/git/blobs/${{meta.sha}}`, {{ headers, cache: "no-store" }});
        if (!blobRes.ok) throw new Error(`拉取大文件 Blob 失败（HTTP ${{blobRes.status}}）。`);
        const blobData = await blobRes.json();
        htmlText = b64DecodeUtf8(blobData.content);
      }} else {{
        throw new Error("未获取到有效的 index.html 内容。");
      }}
      const url = URL.createObjectURL(new Blob([htmlText], {{ type: "text/html;charset=utf-8" }}));
      if (win) win.location.replace(url);
      else showToast("浏览器拦截了新标签页，请允许弹窗后重试。");
      setTimeout(() => URL.revokeObjectURL(url), 60000);
    }} catch (err) {{
      if (win) win.document.body.innerHTML = `<div style="font-family:sans-serif;padding:32px;color:#b8423f;"><h3>载入失败</h3><p>${{escHtml(err.message)}}</p></div>`;
      showAdminFeedback("#adminShelfOk", "#adminShelfErr", "", err.message);
    }}
  }}

  async function dispatchShelfWorkflow(action, slug) {{
    const token = getStoredGhToken();
    if (!token) {{ switchAdminTab("sync"); showAdminFeedback("#adminSyncOk", "#adminSyncErr", "", "请先填写 GitHub Token 再执行上架 / 下架。"); return; }}
    showAdminFeedback("#adminShelfOk", "#adminShelfErr", "", "");
    if (wfPollTimer) {{ clearInterval(wfPollTimer); wfPollTimer = null; }}
    if (deployPollTimer) {{ clearInterval(deployPollTimer); deployPollTimer = null; }}

    const label = action === "publish" ? "上架" : "下架";
    showWorkflowStatus(`⏳ 正在准备「${{escHtml(slug)}}」${{label}}指令…`);
    try {{
      const headers = {{ Authorization: `Bearer ${{token}}`, Accept: "application/vnd.github+json", "Content-Type": "application/json" }};
      // Snapshot latest run IDs BEFORE dispatch to avoid mistaking an old run for the new one
      let prevRunId = 0, prevDeployId = 0;
      const [prevShelfRes, prevDepRes] = await Promise.all([
        fetch(`https://api.github.com/repos/${{REPO_SLUG}}/actions/workflows/shelf-manage.yml/runs?per_page=1`, {{ headers, cache: "no-store" }}),
        fetch(`https://api.github.com/repos/${{REPO_SLUG}}/actions/workflows/deploy-pages.yml/runs?per_page=1`, {{ headers, cache: "no-store" }})
      ]);
      if (prevShelfRes.ok) {{ const pj = await prevShelfRes.json(); prevRunId = (pj.workflow_runs && pj.workflow_runs[0] && pj.workflow_runs[0].id) || 0; }}
      if (prevDepRes.ok) {{ const pd = await prevDepRes.json(); prevDeployId = (pd.workflow_runs && pd.workflow_runs[0] && pd.workflow_runs[0].id) || 0; }}

      const dispRes = await fetch(`https://api.github.com/repos/${{REPO_SLUG}}/actions/workflows/shelf-manage.yml/dispatches`, {{
        method: "POST",
        headers,
        body: JSON.stringify({{ ref: "main", inputs: {{ action, slug, vault_repo: getVaultRepo() }} }})
      }});
      if (!dispRes.ok) throw new Error(`触发工作流失败（HTTP ${{dispRes.status}}），请确认 Token 含 Actions: Read and write 权限。`);
      showWorkflowStatus(`🚀 已触发「${{escHtml(slug)}}」${{label}}工作流，等待云端启动… <a href="${{REPO_URL}}/actions/workflows/shelf-manage.yml" target="_blank" rel="noopener" style="color:var(--accent);">查看 Actions ↗</a>`);

      const pollDeploy = () => {{
        let dTries = 0;
        const dTick = async () => {{
          dTries++;
          try {{
            const dr = await fetch(`https://api.github.com/repos/${{REPO_SLUG}}/actions/workflows/deploy-pages.yml/runs?per_page=1`, {{ headers, cache: "no-store" }});
            if (dr.ok) {{
              const dj = await dr.json();
              const dRun = dj.workflow_runs && dj.workflow_runs[0];
              if (dRun && dRun.id !== prevDeployId) {{
                if (dRun.status === "completed") {{
                  clearInterval(deployPollTimer); deployPollTimer = null;
                  await refreshAllShelfStatus();
                  if (dRun.conclusion === "success") {{
                    showWorkflowStatus(`✅ 「${{escHtml(slug)}}」${{label}}并完成全站 Pages 部署！ <button type="button" class="btn btn-sm btn-espresso" style="margin-left:6px;" onclick="location.reload()">↻ 刷新页面查看</button>`);
                  }} else {{
                    showWorkflowStatus(`⚠️ 书目已更新，但 Pages 部署状态为：${{escHtml(dRun.conclusion || "unknown")}}。<a href="${{escHtml(dRun.html_url)}}" target="_blank" rel="noopener" style="color:var(--err);">查看日志 ↗</a>`);
                  }}
                  return;
                }}
                showWorkflowStatus(`🌐 正在重新部署 GitHub Pages（${{escHtml(dRun.status)}}）… <a href="${{escHtml(dRun.html_url)}}" target="_blank" rel="noopener" style="color:var(--accent);">实时日志 ↗</a>`);
              }}
            }}
          }} catch (e) {{}}
          if (dTries >= 28) {{ clearInterval(deployPollTimer); deployPollTimer = null; }}
        }};
        deployPollTimer = setInterval(dTick, 4000);
        dTick();
      }};

      let tries = 0;
      const poll = async () => {{
        tries++;
        try {{
          const r = await fetch(`https://api.github.com/repos/${{REPO_SLUG}}/actions/workflows/shelf-manage.yml/runs?per_page=3`, {{ headers, cache: "no-store" }});
          if (r.ok) {{
            const j = await r.json();
            const run = (j.workflow_runs || []).find(item => item.id !== prevRunId);
            if (run) {{
              if (run.status === "completed") {{
                clearInterval(wfPollTimer); wfPollTimer = null;
                await refreshAllShelfStatus();
                if (run.conclusion === "success") {{
                  showWorkflowStatus(`✅ 「${{escHtml(slug)}}」${{label}}同步成功，正在等待 GitHub Pages 部署完成… <a href="${{escHtml(run.html_url)}}" target="_blank" rel="noopener" style="color:var(--accent);">查看记录 ↗</a>`);
                  pollDeploy();
                }} else {{
                  showWorkflowStatus(`❌ 「${{escHtml(slug)}}」${{label}}失败（${{escHtml(run.conclusion || "failed")}}）。<a href="${{escHtml(run.html_url)}}" target="_blank" rel="noopener" style="color:var(--err);">查看错误日志 ↗</a>`);
                }}
                return;
              }}
              showWorkflowStatus(`🔄 「${{escHtml(slug)}}」${{label}}执行中（${{escHtml(run.status)}}）… <a href="${{escHtml(run.html_url)}}" target="_blank" rel="noopener" style="color:var(--accent);">实时日志 ↗</a>`);
            }}
          }}
        }} catch (e) {{}}
        if (tries >= 28) {{ clearInterval(wfPollTimer); wfPollTimer = null; }}
      }};
      setTimeout(poll, 3000);
      wfPollTimer = setInterval(poll, 4000);
    }} catch (err) {{
      showWorkflowStatus("");
      showAdminFeedback("#adminShelfOk", "#adminShelfErr", "", err.message);
    }}
  }}

  function openAdminModal() {{
    const authed = isAdminAuthenticated();
    $("#adminAuthGate").style.display = authed ? "none" : "block";
    $("#adminPanel").style.display = authed ? "block" : "none";
    $("#adminModalTitle").textContent = authed ? "🧪 管理员控制台" : "🔐 管理员验证";
    $("#adminLoginErr").classList.remove("show");
    if (authed) {{
      renderAdminCourseList();
      refreshAllShelfStatus();
      $("#vaultRepoInput").value = getVaultRepo();
      $("#ghTokenInput").value = getStoredGhToken();
      try {{ $("#ghTokenPersistChk").checked = !!localStorage.getItem(GH_TOKEN_LOCAL_KEY); }} catch (e) {{}}
    }} else {{
      $("#adminPwInput").value = "";
      setTimeout(() => $("#adminPwInput").focus(), 30);
    }}
    $("#adminModal").classList.add("open");
  }}
  function adminLogout() {{
    if (wfPollTimer) {{ clearInterval(wfPollTimer); wfPollTimer = null; }}
    if (deployPollTimer) {{ clearInterval(deployPollTimer); deployPollTimer = null; }}
    try {{
      sessionStorage.removeItem(ADMIN_SESSION_KEY);
      COURSES.forEach(c => sessionStorage.removeItem("tgu_preview_pass_" + c.slug));
    }} catch (e) {{}}
    vaultCatalog = [];
    pState.previewMode = false;
    savePortalState();
    $("#adminModal").classList.remove("open");
    renderDesk(); renderShelf();
    showToast("🔒 已锁定并退出管理员模式");
  }}

  /* ===== Backup & Exam Calendar ===== */
  function renderBackupSummary() {{
    $("#backupSummary").innerHTML = getVisibleCourses().map(c => {{
      const p = readCourseProgress(c);
      return `<div class="backup-row"><div><strong>${{escHtml(c.title)}}</strong><div style="font-size:11.5px;color:var(--ink-3);">掌握 ${{p.done}}/${{p.total}} · 错题 ${{p.wrong}} · 收藏 ${{p.starred}}</div></div><span class="kbd">${{p.bytes ? (p.bytes / 1024).toFixed(1) + " KB" : "无本地记录"}}</span></div>`;
    }}).join("");
  }}
  function exportAllBackup() {{
    const coursesData = {{}};
    COURSES.forEach(c => {{
      const key = c.storage && c.storage.key; if (!key) return;
      try {{ const raw = localStorage.getItem(key); if (raw) coursesData[key] = JSON.parse(raw); }} catch (e) {{}}
    }});
    const payload = {{ format: "tgu_portal_all_backup_v1", exportedAt: new Date().toISOString(), portalState: pState, courses: coursesData }};
    const blob = new Blob([JSON.stringify(payload, null, 2)], {{ type: "application/json;charset=utf-8" }});
    const url = URL.createObjectURL(blob);
    const a = document.createElement("a"); a.href = url; a.download = `TGU自动化_科学抱佛脚_全站备份_${{new Date().toISOString().slice(0, 10)}}.json`;
    document.body.appendChild(a); a.click(); a.remove();
    setTimeout(() => URL.revokeObjectURL(url), 1500);
    showToast("✅ 已导出全站备份！");
  }}
  function importAllBackup(file) {{
    if (!file) return;
    const reader = new FileReader();
    reader.onload = () => {{
      try {{
        const data = JSON.parse(String(reader.result || ""));
        if (data.format !== "tgu_portal_all_backup_v1") {{ showToast("备份格式不匹配，请选择全站备份 .json"); return; }}
        let restored = 0;
        if (data.portalState) {{
          const keepPreview = isPreviewActive();
          pState = Object.assign(pState, data.portalState);
          if (!isAdminAuthenticated()) pState.previewMode = false;
          else pState.previewMode = keepPreview;
          savePortalState(); applyMode(pState.mode); applyScene(pState.scene);
        }}
        if (data.courses && typeof data.courses === "object") {{
          Object.keys(data.courses).forEach(k => {{ try {{ localStorage.setItem(k, JSON.stringify(data.courses[k])); restored++; }} catch (e) {{}} }});
        }}
        renderDesk(); renderShelf(); renderBackupSummary(); syncMuyuAutoTimer();
        showToast(`✅ 已恢复 ${{restored}} 本笔记及桌面/书架布局！`);
      }} catch (e) {{ showToast("解析备份文件失败，请确认文件完整。"); }}
    }};
    reader.readAsText(file, "utf-8");
  }}
  function renderExamManageList() {{
    const list = pState.exams.slice().sort((a, b) => String(a.date).localeCompare(String(b.date)));
    $("#examManageList").innerHTML = list.length ? list.map(ex => `<div class="backup-row"><div><strong>${{escHtml(ex.name)}}</strong><div style="font-size:11.5px;color:var(--ink-3);">${{escHtml(ex.date)}}${{ex.note ? " · " + escHtml(ex.note) : ""}}</div></div><button type="button" class="btn btn-sm" style="color:var(--err);" data-del-exam="${{escHtml(ex.id)}}">删除</button></div>`).join("") : `<div style="font-size:13px;color:var(--ink-3);text-align:center;padding:14px;">暂无考试日程</div>`;
  }}

  function bindEvents() {{
    // Secret 5-click trigger on Brand (no tooltip / visible hint)
    $("#brandTrigger").addEventListener("click", () => {{
      const now = Date.now();
      brandClicks = brandClicks.filter(t => now - t < 2500);
      brandClicks.push(now);
      if (brandClicks.length >= 5) {{
        brandClicks = [];
        openAdminModal();
      }}
    }});

    // Doors between Study Desk and Library
    $("#deskDoor").addEventListener("click", () => {{
      const door = $("#deskDoor");
      door.classList.add("is-entering");
      setTimeout(() => {{
        door.classList.remove("is-entering");
        applyScene("library"); savePortalState();
      }}, 250);
    }});
    $("#libReturnDoor").addEventListener("click", () => {{
      applyScene("desk"); savePortalState(); renderDesk();
    }});
    $("#libThemeBtn").addEventListener("click", () => {{
      applyMode(pState.mode === "dark" ? "light" : "dark"); savePortalState(); renderShelf();
    }});

    document.addEventListener("click", e => {{
      const ob = e.target.closest("[data-open-book]");
      if (ob) {{ openBookSpread(ob.dataset.openBook); return; }}
      if (e.target.closest("#closeBookBtn")) {{ closeBookSpread(); return; }}
      const mv = e.target.closest("[data-move-slug]");
      if (mv) {{
        const slug = mv.dataset.moveSlug;
        const onDesk = isBookOnDesk(slug);
        closeBookSpread(() => {{ if (onDesk) moveBookToShelf(slug); else moveBookToDesk(slug); }});
        return;
      }}
      const rec = e.target.closest("[data-recall-shelf]");
      if (rec) {{ e.stopPropagation(); moveBookToShelf(rec.dataset.recallShelf); return; }}
      const tgDesk = e.target.closest("[data-toggle-desk]");
      if (tgDesk) {{
        const slug = tgDesk.dataset.toggleDesk;
        if (isBookOnDesk(slug)) moveBookToShelf(slug); else moveBookToDesk(slug);
        return;
      }}
      const pin = e.target.closest("[data-pin]");
      if (pin) {{
        const slug = pin.dataset.pin;
        if (pState.pinned.includes(slug)) pState.pinned = pState.pinned.filter(x => x !== slug);
        else pState.pinned.push(slug);
        savePortalState(); renderDesk(); renderShelf();
        const fpb = $("#folioPinBtn"); if (fpb) fpb.textContent = pState.pinned.includes(slug) ? "📌 已置顶" : "☆ 置顶";
        return;
      }}
      const kw = e.target.closest("[data-open-kw]");
      if (kw) {{ openCmdModal(kw.dataset.openKw); return; }}
      const vis = e.target.closest("[data-visit-slug]");
      if (vis) {{ pState.lastVisited = vis.dataset.visitSlug; savePortalState(); }}
      const pvVault = e.target.closest("[data-vault-preview]");
      if (pvVault && isAdminAuthenticated()) {{ previewVaultCourse(pvVault.dataset.vaultPreview); return; }}
      const pubBtn = e.target.closest("[data-publish-slug]");
      if (pubBtn && isAdminAuthenticated()) {{ dispatchShelfWorkflow("publish", pubBtn.dataset.publishSlug); return; }}
      const unpubBtn = e.target.closest("[data-unpublish-slug]");
      if (unpubBtn && isAdminAuthenticated()) {{ dispatchShelfWorkflow("unpublish", unpubBtn.dataset.unpublishSlug); return; }}
    }});

    $("#resetDeskBtn").addEventListener("click", () => {{
      pState.deskPositions = {{}}; pState.deskZ = {{}}; topZ = 10; savePortalState(); renderDesk();
      showToast("✨ 书桌已整理回默认布局！");
    }});
    $("#resetShelfBtn").addEventListener("click", () => {{
      pState.shelfLayout = defaultShelfLayout(COURSES); savePortalState(); renderShelf();
      showToast("✨ 书架已恢复默认两层摆放！");
    }});
    $("#catPills").addEventListener("click", e => {{ const b = e.target.closest("[data-cat]"); if (b) {{ activeCategory = b.dataset.cat; renderShelf(); }} }});
    $("#courseFilterInput").addEventListener("input", e => {{ filterText = e.target.value; renderShelf(); }});
    $$(".view-switch button").forEach(b => b.addEventListener("click", () => {{ pState.viewMode = b.dataset.view; savePortalState(); renderShelf(); }}));

    $("#bookModal").addEventListener("click", e => {{ if (e.target.id === "bookModal" || e.target.id === "folioStage") closeBookSpread(); }});
    $("#openCmdBtn").addEventListener("click", () => openCmdModal(""));
    $("#closeCmdBtn").addEventListener("click", closeCmdModal);
    $("#cmdModal").addEventListener("click", e => {{ if (e.target.id === "cmdModal") closeCmdModal(); }});
    $("#cmdInput").addEventListener("input", e => renderCmdResults(e.target.value));
    $("#cmdInput").addEventListener("keydown", e => {{
      if (!cmdMatches.length) return;
      if (e.key === "ArrowDown") {{ e.preventDefault(); cmdActiveIdx = (cmdActiveIdx + 1) % cmdMatches.length; $$(".cmd-item", $("#cmdResults")).forEach((el, i) => el.classList.toggle("is-active", i === cmdActiveIdx)); }}
      else if (e.key === "ArrowUp") {{ e.preventDefault(); cmdActiveIdx = (cmdActiveIdx - 1 + cmdMatches.length) % cmdMatches.length; $$(".cmd-item", $("#cmdResults")).forEach((el, i) => el.classList.toggle("is-active", i === cmdActiveIdx)); }}
      else if (e.key === "Enter") {{ const t = cmdMatches[cmdActiveIdx]; if (t) {{ pState.lastVisited = t.slug; savePortalState(); window.location.href = t.href; }} }}
    }});

    // Admin Modal & Floating Logged-In Controls
    $("#openAdminPanelBtn").addEventListener("click", openAdminModal);
    $("#quickAdminLogoutBtn").addEventListener("click", adminLogout);
    $("#adminLogoutBtn").addEventListener("click", adminLogout);
    $("#closeAdminModalBtn").addEventListener("click", () => $("#adminModal").classList.remove("open"));
    $("#adminModal").addEventListener("click", e => {{ if (e.target.id === "adminModal") $("#adminModal").classList.remove("open"); }});
    $("#toggleAdminPwBtn").addEventListener("click", () => {{
      const inp = $("#adminPwInput"), show = inp.type === "password";
      inp.type = show ? "text" : "password"; $("#toggleAdminPwBtn").textContent = show ? "隐藏" : "显示";
    }});
    $("#adminLoginForm").addEventListener("submit", async e => {{
      e.preventDefault();
      const pw = $("#adminPwInput").value.trim();
      const btn = $("#adminLoginSubmitBtn"), err = $("#adminLoginErr");
      err.classList.remove("show"); btn.disabled = true; btn.textContent = "验证中…";
      try {{
        const ok = await verifyAdminPassword(pw);
        if (!ok) {{
          err.textContent = "口令不正确，请重试。"; err.classList.add("show");
          btn.disabled = false; btn.textContent = "验证并进入控制台"; $("#adminPwInput").select();
          return;
        }}
        sessionStorage.setItem(ADMIN_SESSION_KEY, "1");
        COURSES.forEach(c => {{ try {{ sessionStorage.setItem("tgu_preview_pass_" + c.slug, pw); }} catch (er) {{}} }});
        pState.previewMode = true; savePortalState();
        btn.disabled = false; btn.textContent = "验证并进入控制台";
        openAdminModal(); renderDesk(); renderShelf();
        showToast("🧪 已进入管理员模式");
      }} catch (ex) {{
        err.textContent = "当前环境不支持 Web Crypto API（请使用 HTTPS 或 localhost）。"; err.classList.add("show");
        btn.disabled = false; btn.textContent = "验证并进入控制台";
      }}
    }});
    $$(".admin-tab").forEach(tab => tab.addEventListener("click", () => switchAdminTab(tab.dataset.atab)));

    $("#refreshAllStatusBtn").addEventListener("click", () => refreshAllShelfStatus());
    $("#reloadPageSyncBtn").addEventListener("click", () => location.reload());

    $("#testConnBtn").addEventListener("click", async () => {{
      showAdminFeedback("#adminSyncOk", "#adminSyncErr", "", "");
      const token = getStoredGhToken() || $("#ghTokenInput").value.trim();
      const vr = ($("#vaultRepoInput").value.trim() || DEFAULT_VAULT_REPO);
      if (!token) {{ showAdminFeedback("#adminSyncOk", "#adminSyncErr", "", "请先填写 GitHub Fine-Grained Token。"); return; }}
      const headers = {{ Authorization: `Bearer ${{token}}`, Accept: "application/vnd.github+json" }};
      try {{
        const [vRes, wRes] = await Promise.all([
          fetch(`https://api.github.com/repos/${{vr}}/contents/vault_courses.json?ref=main`, {{ headers, cache: "no-store" }}),
          fetch(`https://api.github.com/repos/${{REPO_SLUG}}/actions/workflows/shelf-manage.yml`, {{ headers, cache: "no-store" }})
        ]);
        if (!vRes.ok) throw new Error(`私有缓冲库 ${{vr}} 访问失败（HTTP ${{vRes.status}}）。`);
        if (!wRes.ok) throw new Error(`公开仓库工作流 shelf-manage.yml 访问失败（HTTP ${{wRes.status}}）。`);
        showAdminFeedback("#adminSyncOk", "#adminSyncErr", "✅ 连接成功！私有缓冲库与公开仓库上下架工作流均已就绪。", "");
      }} catch (err) {{
        showAdminFeedback("#adminSyncOk", "#adminSyncErr", "", err.message);
      }}
    }});

    $("#adminChangePwForm").addEventListener("submit", async e => {{
      e.preventDefault();
      showAdminFeedback("#adminPwOk", "#adminPwErr", "", "");
      const cur = $("#curPwInput").value.trim(), nw = $("#newPwInput").value.trim(), cf = $("#confirmPwInput").value.trim();
      if (nw.length < 6) {{ showAdminFeedback("#adminPwOk", "#adminPwErr", "", "新口令至少需要 6 位字符。"); return; }}
      if (nw !== cf) {{ showAdminFeedback("#adminPwOk", "#adminPwErr", "", "两次输入的新口令不一致。"); return; }}
      try {{
        const ok = await verifyAdminPassword(cur);
        if (!ok) {{ showAdminFeedback("#adminPwOk", "#adminPwErr", "", "当前口令验证失败。"); return; }}
        const newAuth = await deriveAdminAuth(nw);
        localStorage.setItem(ADMIN_AUTH_OVERRIDE_KEY, JSON.stringify(newAuth));
        COURSES.forEach(c => {{ try {{ sessionStorage.setItem("tgu_preview_pass_" + c.slug, nw); }} catch (er) {{}} }});
        $("#adminChangePwForm").reset();
        showAdminFeedback("#adminPwOk", "#adminPwErr", "✅ 已生成新口令摘要并立即在本浏览器生效！如需全站生效，请点击「同步新密码到全站」或复制 admin_auth.json 更新仓库。", "");
      }} catch (err) {{ showAdminFeedback("#adminPwOk", "#adminPwErr", "", "当前环境不支持 Web Crypto API，无法修改口令。"); }}
    }});
    $("#copyAuthJsonBtn").addEventListener("click", () => {{
      const text = JSON.stringify(getEffectiveAdminAuth(), null, 2);
      if (navigator.clipboard && navigator.clipboard.writeText) navigator.clipboard.writeText(text).then(() => showAdminFeedback("#adminPwOk", "#adminPwErr", "已复制 admin_auth.json 摘要到剪贴板！", "")).catch(() => showAdminFeedback("#adminPwOk", "#adminPwErr", "", "复制失败。"));
    }});
    $("#syncAuthBtn").addEventListener("click", async () => {{
      showAdminFeedback("#adminPwOk", "#adminPwErr", "", "");
      try {{
        await commitFileToGitHub("admin_auth.json", getEffectiveAdminAuth(), "chore(admin): update salted admin verifier via portal");
        showAdminFeedback("#adminPwOk", "#adminPwErr", "✅ 已提交新密码摘要至 GitHub main（仅哈希，不含明文），Actions 正在部署！", "");
      }} catch (err) {{ showAdminFeedback("#adminPwOk", "#adminPwErr", "", err.message); }}
    }});
    $("#resetAuthOverrideBtn").addEventListener("click", () => {{
      localStorage.removeItem(ADMIN_AUTH_OVERRIDE_KEY);
      showAdminFeedback("#adminPwOk", "#adminPwErr", "已清除本机密码覆盖，恢复为仓库默认 admin_auth.json。", "");
    }});

    $("#saveGhTokenBtn").addEventListener("click", () => {{
      const tok = $("#ghTokenInput").value.trim(), persist = $("#ghTokenPersistChk").checked;
      const vr = $("#vaultRepoInput").value.trim() || DEFAULT_VAULT_REPO;
      try {{ localStorage.setItem(VAULT_REPO_KEY, vr); }} catch (e) {{}}
      sessionStorage.removeItem(GH_TOKEN_SESSION_KEY); localStorage.removeItem(GH_TOKEN_LOCAL_KEY);
      if (tok) {{ if (persist) localStorage.setItem(GH_TOKEN_LOCAL_KEY, tok); else sessionStorage.setItem(GH_TOKEN_SESSION_KEY, tok); }}
      showAdminFeedback("#adminSyncOk", "#adminSyncErr", tok ? "✅ 已保存私有库地址与 Token（仅存当前浏览器）。" : "已清空 Token。", "");
      refreshAllShelfStatus();
    }});
    $("#clearGhTokenBtn").addEventListener("click", () => {{
      sessionStorage.removeItem(GH_TOKEN_SESSION_KEY); localStorage.removeItem(GH_TOKEN_LOCAL_KEY);
      $("#ghTokenInput").value = ""; vaultCatalog = []; renderAdminVaultList();
      showAdminFeedback("#adminSyncOk", "#adminSyncErr", "已清除本地 Token。", "");
    }});

    // Keyboard shortcuts
    document.addEventListener("keydown", e => {{
      if ((e.ctrlKey || e.metaKey) && e.shiftKey && (e.key.toLowerCase() === "d" || e.key.toLowerCase() === "a")) {{
        e.preventDefault(); openAdminModal();
      }} else if ((e.ctrlKey || e.metaKey) && e.key.toLowerCase() === "k") {{ e.preventDefault(); openCmdModal(); }}
      else if (e.key === "/" && !["INPUT", "TEXTAREA"].includes((e.target && e.target.tagName) || "")) {{ e.preventDefault(); openCmdModal(); }}
      else if (e.key === "Escape") {{
        closeBookSpread(); closeCmdModal();
        $("#backupModal").classList.remove("open");
        $("#examModal").classList.remove("open");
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
      savePortalState(); $("#examForm").reset(); renderExamManageList(); renderDesk();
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

  // If URL carries ?admin=1 or ?preview=1 and not yet authenticated, prompt password gate
  try {{
    const sp = new URLSearchParams(window.location.search);
    if ((sp.get("admin") === "1" || sp.get("preview") === "1") && !isAdminAuthenticated()) {{
      openAdminModal();
    }}
  }} catch (e) {{}}
}})();
  </script>
</body>
</html>
"""


def main() -> int:
    import hashlib

    parser = argparse.ArgumentParser(description="Build multi-branch GitHub Pages portal.")
    parser.add_argument("--config", default="courses.json", help="Path to courses.json")
    parser.add_argument("--admin-auth", default="admin_auth.json", help="Path to admin_auth.json (salted PBKDF2 verifier)")
    parser.add_argument("--courses-dir", required=True, help="Directory holding checked-out course branch folders")
    parser.add_argument("--out", required=True, help="Output directory for GitHub Pages artifact")
    args = parser.parse_args()

    config_path = pathlib.Path(args.config)
    auth_path = pathlib.Path(args.admin_auth)
    courses_dir = pathlib.Path(args.courses_dir)
    out_dir = pathlib.Path(args.out)

    courses = json.loads(config_path.read_text(encoding="utf-8"))
    admin_auth = {}
    if auth_path.is_file():
        admin_auth = json.loads(auth_path.read_text(encoding="utf-8"))
        print(f"Loaded admin auth verifier from {auth_path} (iter={admin_auth.get('iter')})")
    else:
        print(f"WARN: admin_auth file not found at {auth_path}; admin gate will be locked until initialized.", file=sys.stderr)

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

        html_text = src_html.read_text(encoding="utf-8", errors="replace")
        is_encrypted = 'name="tgu-preview-encrypted"' in html_text
        is_preview = course.get("visibility") == "preview"
        course["_encrypted"] = is_encrypted

        if is_preview and not is_encrypted:
            # Wrap unencrypted preview/taken-down course behind password gate shell
            token = hashlib.sha256(f"{slug}:{len(html_text)}".encode("utf-8")).hexdigest()[:8]
            gated_name = f"__gated_{token}.html"
            shutil.copy2(src_html, dest_dir / gated_name)
            (dest_dir / "index.html").write_text(
                render_gated_course_shell(course.get("title", slug), slug, f"./{gated_name}", admin_auth),
                encoding="utf-8",
            )
            c_items = []
        else:
            shutil.copy2(src_html, dest_dir / "index.html")
            if is_preview or is_encrypted:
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
            f"encrypted={is_encrypted}, gated={is_preview and not is_encrypted}, index_items={len(c_items)})"
        )

    (out_dir / "index.html").write_text(render_portal(courses, search_index, admin_auth), encoding="utf-8")
    print(f"Portal written to {out_dir / 'index.html'} ({len(search_index)} total searchable items)")
    return 0

if __name__ == "__main__":
    raise SystemExit(main())
