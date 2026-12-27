#!/usr/bin/env node
/**
 * Encrypt a single-file HTML review guide into a standalone AES-256-GCM
 * password-locked HTML shell using Node.js built-in crypto only.
 *
 * The password stays strictly local and is NEVER embedded in the output.
 * Browser decryption uses native Web Crypto API (PBKDF2-SHA256 + AES-256-GCM).
 */

import fs from "node:fs";
import path from "node:path";
import crypto from "node:crypto";
import readline from "node:readline";
import { fileURLToPath } from "node:url";

const __filename = fileURLToPath(import.meta.url);
const __dirname = path.dirname(__filename);
const REPO_ROOT = path.resolve(__dirname, "..");
const SCRATCH_DEFAULT_PASS = "C:\\Users\\Luminescence\\.gemini\\antigravity\\scratch\\.preview-pass";
const ITERATIONS = 200000;

function parseArgs(argv) {
  const args = {};
  for (let i = 2; i < argv.length; i++) {
    const k = argv[i];
    if (k === "--in" || k === "--out" || k === "--title" || k === "--slug" || k === "--pass-file") {
      if (i + 1 >= argv.length) {
        throw new Error(`Missing value for ${k}`);
      }
      args[k.slice(2)] = argv[++i];
    } else if (k === "--help" || k === "-h") {
      args.help = true;
    } else {
      throw new Error(`Unknown argument: ${k}`);
    }
  }
  return args;
}

function readPassFile(filePath) {
  if (!filePath || !fs.existsSync(filePath)) return "";
  const raw = fs.readFileSync(filePath, "utf8").replace(/^\uFEFF/, "");
  // Allow optional comment lines starting with # so users can document the file.
  const line = raw
    .split(/\r?\n/)
    .map((s) => s.trim())
    .find((s) => s && !s.startsWith("#"));
  return line || "";
}

function promptPasswordHidden(promptText) {
  return new Promise((resolve, reject) => {
    if (!process.stdin.isTTY) {
      reject(new Error("Non-interactive terminal and no password provided."));
      return;
    }
    const rl = readline.createInterface({
      input: process.stdin,
      output: process.stdout,
      terminal: true,
    });
    const origWrite = rl._writeToOutput.bind(rl);
    let muted = false;
    rl._writeToOutput = (str) => {
      if (!muted) origWrite(str);
    };
    rl.question(promptText, (answer) => {
      muted = false;
      rl.close();
      process.stdout.write("\n");
      resolve((answer || "").trim());
    });
    muted = true;
  });
}

async function resolvePassword(passFileArg) {
  const envPass = (process.env.TGU_PREVIEW_PASS || "").trim();
  if (envPass) return { password: envPass, source: "env" };

  if (passFileArg) {
    const p = readPassFile(passFileArg);
    if (!p) {
      throw new Error(`Password file is missing or empty: ${passFileArg}`);
    }
    return { password: p, source: "pass-file" };
  }

  for (const candidate of [path.join(REPO_ROOT, ".preview-pass"), SCRATCH_DEFAULT_PASS]) {
    const p = readPassFile(candidate);
    if (p) return { password: p, source: path.basename(candidate) };
  }

  if (process.stdin.isTTY) {
    const p = await promptPasswordHidden("Enter local preview password (input hidden): ");
    if (!p) throw new Error("Password cannot be empty.");
    return { password: p, source: "prompt" };
  }

  throw new Error(
    "No password found. Set TGU_PREVIEW_PASS, pass --pass-file <path>, or create a local .preview-pass file (ignored by git)."
  );
}

function escapeHtml(s) {
  return String(s || "")
    .replace(/&/g, "&amp;")
    .replace(/</g, "&lt;")
    .replace(/>/g, "&gt;")
    .replace(/"/g, "&quot;")
    .replace(/'/g, "&#39;");
}

function safeJsonForScript(obj) {
  return JSON.stringify(obj).replace(/<\//g, "<\\/");
}

function buildLockedHtml({ title, slug, payload }) {
  const safeTitle = escapeHtml(title || "受保护预览课程");
  const safeSlugJson = safeJsonForScript(String(slug || "preview"));
  const payloadJson = safeJsonForScript(payload);

  return `<!DOCTYPE html>
<html lang="zh-CN">
<head>
  <meta charset="UTF-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1.0" />
  <meta name="robots" content="noindex,nofollow,noarchive" />
  <meta name="tgu-preview-encrypted" content="aes-256-gcm" />
  <title>${safeTitle} · 加密预览锁</title>
  <style>
    :root {
      --bg: #f5efe4;
      --bg-glow: rgba(255, 250, 236, 0.85);
      --card: #fffcf6;
      --card-2: #f4eee3;
      --border: #dfd3c0;
      --border-strong: #c8b69d;
      --ink: #2c231c;
      --ink-2: #615245;
      --ink-3: #8c7b6c;
      --accent: #3d5a80;
      --accent-hover: #304968;
      --accent-soft: #e8eef5;
      --warn: #a05a17;
      --warn-soft: #fbf0df;
      --err: #b8423f;
      --err-soft: #fae8e7;
      --shadow: 0 22px 54px rgba(56, 40, 24, 0.14), 0 4px 14px rgba(56, 40, 24, 0.08);
      --font-sans: -apple-system, BlinkMacSystemFont, "Segoe UI", "PingFang SC", "Hiragino Sans GB", "Microsoft YaHei", sans-serif;
      --font-serif: "Noto Serif SC", "Songti SC", "STSong", Georgia, serif;
    }
    @media (prefers-color-scheme: dark) {
      :root {
        --bg: #1e1915;
        --bg-glow: rgba(182, 138, 86, 0.12);
        --card: #28221c;
        --card-2: #312a22;
        --border: #43392e;
        --border-strong: #5a4c3e;
        --ink: #f3ece2;
        --ink-2: #cbbda9;
        --ink-3: #9b8c79;
        --accent: #7da2cc;
        --accent-hover: #96b6da;
        --accent-soft: rgba(125, 162, 204, 0.16);
        --warn: #f0c27b;
        --warn-soft: rgba(240, 194, 123, 0.14);
        --err: #f08e8b;
        --err-soft: rgba(240, 142, 139, 0.14);
        --shadow: 0 24px 60px rgba(0, 0, 0, 0.42), 0 4px 16px rgba(0, 0, 0, 0.28);
      }
    }
    * { box-sizing: border-box; }
    html, body {
      margin: 0;
      min-height: 100%;
      font-family: var(--font-sans);
      color: var(--ink);
      background:
        radial-gradient(900px 540px at 16% 12%, var(--bg-glow), transparent 64%),
        radial-gradient(760px 460px at 88% 84%, var(--bg-glow), transparent 62%),
        var(--bg);
    }
    body {
      display: flex;
      align-items: center;
      justify-content: center;
      padding: 24px 16px;
    }
    .lock-card {
      width: 100%;
      max-width: 440px;
      background: var(--card);
      border: 1px solid var(--border);
      border-radius: 20px;
      padding: 28px 26px 24px;
      box-shadow: var(--shadow);
      position: relative;
    }
    .lock-card::before {
      content: "";
      position: absolute;
      inset: 0 0 auto 0;
      height: 5px;
      border-radius: 20px 20px 0 0;
      background: linear-gradient(90deg, #b5654d, #d1a367, #3d5a80);
    }
    .badge {
      display: inline-flex;
      align-items: center;
      gap: 6px;
      padding: 4px 10px;
      border-radius: 999px;
      font-size: 12px;
      font-weight: 700;
      color: var(--warn);
      background: var(--warn-soft);
      border: 1px dashed var(--border-strong);
    }
    h1 {
      margin: 14px 0 6px;
      font-family: var(--font-serif);
      font-size: 22px;
      line-height: 1.35;
      letter-spacing: 0.01em;
    }
    .sub {
      margin: 0 0 20px;
      font-size: 13.5px;
      line-height: 1.6;
      color: var(--ink-2);
    }
    .field-label {
      display: block;
      font-size: 12.5px;
      font-weight: 700;
      color: var(--ink-2);
      margin-bottom: 6px;
    }
    .pw-wrap {
      display: flex;
      align-items: stretch;
      border: 1.5px solid var(--border-strong);
      border-radius: 12px;
      background: var(--card-2);
      overflow: hidden;
      transition: border-color 0.16s ease, box-shadow 0.16s ease;
    }
    .pw-wrap:focus-within {
      border-color: var(--accent);
      box-shadow: 0 0 0 3px var(--accent-soft);
    }
    .pw-input {
      flex: 1;
      min-width: 0;
      border: 0;
      outline: 0;
      background: transparent;
      color: var(--ink);
      font-size: 15px;
      padding: 11px 12px;
      font-family: inherit;
    }
    .toggle-btn {
      border: 0;
      background: transparent;
      color: var(--ink-2);
      font-size: 12.5px;
      font-weight: 700;
      padding: 0 12px;
      cursor: pointer;
      white-space: nowrap;
      font-family: inherit;
    }
    .toggle-btn:hover { color: var(--ink); }
    .remember-row {
      display: flex;
      align-items: center;
      gap: 8px;
      margin: 12px 0 16px;
      font-size: 12.5px;
      color: var(--ink-2);
      cursor: pointer;
      user-select: none;
    }
    .remember-row input {
      width: 15px;
      height: 15px;
      accent-color: var(--accent);
      cursor: pointer;
    }
    .unlock-btn {
      width: 100%;
      border: 0;
      border-radius: 12px;
      padding: 12px 16px;
      font-size: 14.5px;
      font-weight: 700;
      color: #fff;
      background: var(--accent);
      cursor: pointer;
      font-family: inherit;
      transition: background 0.16s ease, transform 0.12s ease, opacity 0.16s ease;
    }
    .unlock-btn:hover { background: var(--accent-hover); }
    .unlock-btn:active { transform: translateY(1px); }
    .unlock-btn:disabled { opacity: 0.68; cursor: wait; }
    .msg {
      margin-top: 12px;
      padding: 9px 12px;
      border-radius: 10px;
      font-size: 12.8px;
      line-height: 1.5;
      display: none;
    }
    .msg.show { display: block; }
    .msg.err {
      color: var(--err);
      background: var(--err-soft);
      border: 1px solid rgba(184, 66, 63, 0.25);
    }
    .msg.info {
      color: var(--ink-2);
      background: var(--card-2);
      border: 1px solid var(--border);
    }
    .foot {
      margin-top: 18px;
      padding-top: 14px;
      border-top: 1px dashed var(--border);
      display: flex;
      align-items: center;
      justify-content: space-between;
      gap: 10px;
      flex-wrap: wrap;
      font-size: 12.2px;
      color: var(--ink-3);
    }
    .back-link {
      color: var(--accent);
      text-decoration: none;
      font-weight: 700;
    }
    .back-link:hover { text-decoration: underline; }
    @media (max-width: 420px) {
      .lock-card { padding: 24px 18px 20px; border-radius: 16px; }
      h1 { font-size: 20px; }
    }
  </style>
</head>
<body>
  <main class="lock-card" aria-label="加密预览解锁">
    <span class="badge">🔒 AES-256-GCM · 加密预览版</span>
    <h1>${safeTitle}</h1>
    <p class="sub">该课程当前处于测试预览阶段，内容已在本地使用口令加密托管。请输入管理员预览口令，在浏览器本地解密查看（口令不会上传至任何服务器）。</p>

    <form id="unlockForm" autocomplete="off">
      <label class="field-label" for="pwInput">预览口令</label>
      <div class="pw-wrap">
        <input id="pwInput" class="pw-input" type="password" placeholder="请输入本地预览口令" required autofocus />
        <button id="togglePwBtn" class="toggle-btn" type="button" aria-label="显示或隐藏口令">显示</button>
      </div>

      <label class="remember-row">
        <input id="rememberBox" type="checkbox" checked />
        <span>本次会话记住口令（关闭标签页后自动清除）</span>
      </label>

      <button id="unlockBtn" class="unlock-btn" type="submit">解锁并进入复习</button>
      <div id="statusMsg" class="msg" role="status" aria-live="polite"></div>
    </form>

    <div class="foot">
      <a class="back-link" href="../">← 返回书房门户</a>
      <span>TGU 自动化 · 科学抱佛脚</span>
    </div>
  </main>

  <script>
    (function () {
      "use strict";
      const SLUG = ${safeSlugJson};
      const PAYLOAD = ${payloadJson};
      const SESSION_KEY = "tgu_preview_pass_" + SLUG;

      const form = document.getElementById("unlockForm");
      const pwInput = document.getElementById("pwInput");
      const toggleBtn = document.getElementById("togglePwBtn");
      const rememberBox = document.getElementById("rememberBox");
      const unlockBtn = document.getElementById("unlockBtn");
      const statusMsg = document.getElementById("statusMsg");

      function showMsg(text, kind) {
        statusMsg.textContent = text;
        statusMsg.className = "msg show " + (kind || "info");
      }

      function clearMsg() {
        statusMsg.textContent = "";
        statusMsg.className = "msg";
      }

      function b64ToBytes(b64) {
        const bin = atob(b64);
        const out = new Uint8Array(bin.length);
        for (let i = 0; i < bin.length; i++) out[i] = bin.charCodeAt(i);
        return out;
      }

      async function decryptHtml(password) {
        if (!window.crypto || !window.crypto.subtle) {
          throw new Error("NO_SUBTLE");
        }
        const enc = new TextEncoder();
        const salt = b64ToBytes(PAYLOAD.salt);
        const iv = b64ToBytes(PAYLOAD.iv);
        const ct = b64ToBytes(PAYLOAD.ct);
        const baseKey = await window.crypto.subtle.importKey(
          "raw",
          enc.encode(password),
          "PBKDF2",
          false,
          ["deriveKey"]
        );
        const aesKey = await window.crypto.subtle.deriveKey(
          {
            name: "PBKDF2",
            salt: salt,
            iterations: PAYLOAD.iter,
            hash: "SHA-256"
          },
          baseKey,
          { name: "AES-GCM", length: 256 },
          false,
          ["decrypt"]
        );
        const plainBuf = await window.crypto.subtle.decrypt(
          { name: "AES-GCM", iv: iv },
          aesKey,
          ct
        );
        return new TextDecoder("utf-8").decode(plainBuf);
      }

      async function tryUnlock(password, fromSession) {
        clearMsg();
        if (!password) {
          showMsg("请输入预览口令。", "err");
          pwInput.focus();
          return;
        }
        unlockBtn.disabled = true;
        unlockBtn.textContent = "正在本地解密…";
        try {
          const plaintextHtml = await decryptHtml(password);
          try {
            if (rememberBox.checked) sessionStorage.setItem(SESSION_KEY, password);
            else sessionStorage.removeItem(SESSION_KEY);
          } catch (e) {}
          document.open();
          document.write(plaintextHtml);
          document.close();
        } catch (err) {
          unlockBtn.disabled = false;
          unlockBtn.textContent = "解锁并进入复习";
          if (err && err.message === "NO_SUBTLE") {
            showMsg("当前浏览环境不支持 Web Crypto API（请通过 HTTPS 或 localhost 打开页面）。", "err");
            return;
          }
          if (fromSession) {
            try { sessionStorage.removeItem(SESSION_KEY); } catch (e) {}
            showMsg("会话中缓存的口令已失效，请重新输入。", "info");
          } else {
            showMsg("口令不正确或密文校验未通过，请重试。", "err");
            pwInput.select();
          }
        }
      }

      toggleBtn.addEventListener("click", function () {
        const show = pwInput.type === "password";
        pwInput.type = show ? "text" : "password";
        toggleBtn.textContent = show ? "隐藏" : "显示";
        pwInput.focus();
      });

      form.addEventListener("submit", function (e) {
        e.preventDefault();
        tryUnlock(pwInput.value.trim(), false);
      });

      try {
        const saved = sessionStorage.getItem(SESSION_KEY);
        if (saved) {
          pwInput.value = saved;
          tryUnlock(saved, true);
        }
      } catch (e) {}
    })();
  </script>
</body>
</html>
`;
}

async function main() {
  const args = parseArgs(process.argv);
  if (args.help) {
    console.log("Usage: node scripts/encrypt_preview.mjs --in <input.html> --out <output.html> --title <title> --slug <slug> [--pass-file <path>]");
    return;
  }
  if (!args.in || !args.out) {
    throw new Error("Both --in and --out are required.");
  }

  const inPath = path.resolve(args.in);
  const outPath = path.resolve(args.out);
  if (!fs.existsSync(inPath)) {
    throw new Error(`Input file not found: ${inPath}`);
  }

  const { password, source } = await resolvePassword(args["pass-file"]);
  const plaintext = fs.readFileSync(inPath);
  const salt = crypto.randomBytes(16);
  const iv = crypto.randomBytes(12);
  const key = crypto.pbkdf2Sync(Buffer.from(password, "utf8"), salt, ITERATIONS, 32, "sha256");
  const cipher = crypto.createCipheriv("aes-256-gcm", key, iv);
  const encrypted = Buffer.concat([cipher.update(plaintext), cipher.final(), cipher.getAuthTag()]);

  const payload = {
    v: 1,
    alg: "AES-256-GCM",
    kdf: "PBKDF2-SHA256",
    iter: ITERATIONS,
    salt: salt.toString("base64"),
    iv: iv.toString("base64"),
    ct: encrypted.toString("base64"),
  };

  const title = args.title || path.basename(inPath, path.extname(inPath));
  const slug = args.slug || "preview";
  const lockedHtml = buildLockedHtml({ title, slug, payload });

  fs.mkdirSync(path.dirname(outPath), { recursive: true });
  fs.writeFileSync(outPath, lockedHtml, "utf8");

  console.log(
    `Encrypted ${path.basename(inPath)} (${plaintext.length} B) -> ${outPath} (${Buffer.byteLength(lockedHtml, "utf8")} B) [key source: ${source}]`
  );
}

main().catch((err) => {
  console.error("ERROR:", err && err.message ? err.message : err);
  process.exit(1);
});
