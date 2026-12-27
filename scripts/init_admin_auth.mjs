#!/usr/bin/env node
/**
 * Generate admin_auth.json containing a salted PBKDF2-SHA256 verifier hash
 * for the portal Admin Console. The plaintext password stays strictly local
 * and is NEVER printed or embedded in the output file.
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
  const args = { out: path.join(REPO_ROOT, "admin_auth.json") };
  for (let i = 2; i < argv.length; i++) {
    const k = argv[i];
    if (k === "--pass-file" || k === "--out") {
      if (i + 1 >= argv.length) throw new Error(`Missing value for ${k}`);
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
    if (!p) throw new Error(`Password file is missing or empty: ${passFileArg}`);
    return { password: p, source: "pass-file" };
  }

  for (const candidate of [path.join(REPO_ROOT, ".preview-pass"), SCRATCH_DEFAULT_PASS]) {
    const p = readPassFile(candidate);
    if (p) return { password: p, source: path.basename(candidate) };
  }

  if (process.stdin.isTTY) {
    const p = await promptPasswordHidden("Enter admin password (input hidden): ");
    if (!p) throw new Error("Password cannot be empty.");
    return { password: p, source: "prompt" };
  }

  throw new Error(
    "No password found. Set TGU_PREVIEW_PASS, pass --pass-file <path>, or create a local .preview-pass file."
  );
}

async function main() {
  const args = parseArgs(process.argv);
  if (args.help) {
    console.log("Usage: node scripts/init_admin_auth.mjs [--pass-file <path>] [--out <admin_auth.json>]");
    return;
  }
  const { password, source } = await resolvePassword(args["pass-file"]);
  const salt = crypto.randomBytes(16);
  const hash = crypto.pbkdf2Sync(Buffer.from(password, "utf8"), salt, ITERATIONS, 32, "sha256");

  const payload = {
    v: 1,
    kdf: "PBKDF2-SHA256",
    iter: ITERATIONS,
    salt: salt.toString("base64"),
    hash: hash.toString("base64"),
  };

  const outPath = path.resolve(args.out);
  fs.mkdirSync(path.dirname(outPath), { recursive: true });
  fs.writeFileSync(outPath, JSON.stringify(payload, null, 2) + "\n", "utf8");
  console.log(`Wrote salted PBKDF2-SHA256 verifier -> ${outPath} [source: ${source}, iter: ${ITERATIONS}]`);
}

main().catch((err) => {
  console.error("ERROR:", err && err.message ? err.message : err);
  process.exit(1);
});
