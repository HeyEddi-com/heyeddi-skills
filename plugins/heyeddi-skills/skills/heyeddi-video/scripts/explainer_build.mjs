#!/usr/bin/env node
// Drives the pinned explainer-video engine without its voice step.
//   inspect <root> <html> --aspects 16:9,9:16   text-overlap check, load-time network check, scene facts
//   render  <root> <html> --aspect 16:9 --fps 30 --out film.mp4 [--voice voice.wav]
// Prints one JSON line. The narration is spoken by video.py with the local voice: the engine's
// own speech step sends text to a hosted service and is never called from here.
import fs from "node:fs";
import os from "node:os";
import path from "node:path";
import { execFileSync } from "node:child_process";
import { pathToFileURL } from "node:url";

const [mode, root, html, ...rest] = process.argv.slice(2);
const opt = (flag, fallback = null) => {
  const i = rest.indexOf(flag);
  return i >= 0 && i + 1 < rest.length ? rest[i + 1] : fallback;
};
const load = (file) => import(pathToFileURL(path.join(root, file)).href);
const say = (value, code = 0) => {
  console.log(JSON.stringify(value));
  process.exit(code);
};

const { launchHeadlessBrowser, resolveTargetUrl } = await load("core/render/browser.mjs");
const { startStaticServer, REPO_ROOT } = await load("core/render/server.mjs");

async function inspect() {
  const { runReadcheck } = await load("core/render/readcheck.mjs");
  const aspects = opt("--aspects", "16:9").split(",");
  const browser = await launchHeadlessBrowser();
  try {
    const check = await runReadcheck({ target: html, aspects, samples: 6, browserInstance: browser });
    const resolved = resolveTargetUrl(html, "", REPO_ROOT);
    const server = await startStaticServer({ rootDir: REPO_ROOT, extraMount: resolved.extraMount });
    const blocked = [];
    try {
      const context = await browser.newContext({ viewport: { width: 1920, height: 1080 } });
      // Anything that is not this machine is refused and listed.
      await context.route("**/*", (route) => {
        const url = route.request().url();
        if (/^(http:\/\/127\.0\.0\.1|data:|blob:)/.test(url)) return route.continue();
        blocked.push(url);
        return route.abort();
      });
      const page = await context.newPage();
      await page.goto(`${server.baseUrl}${resolved.urlPath}?aspect=${encodeURIComponent(aspects[0])}&capture=1`, { waitUntil: "networkidle" });
      await page.waitForFunction(() => window.READY === true, null, { timeout: 15000 });
      const meta = await page.evaluate(() => ({
        ...(window.EXPLAINER_META || {}),
        duration: window.DUR || (window.EXPLAINER_META && window.EXPLAINER_META.duration) || 12,
        events: window.EV || (window.EXPLAINER_META && window.EXPLAINER_META.events) || [],
      }));
      await context.close();
      const passed = check.passed && blocked.length === 0;
      say(
        {
          passed,
          readcheck: Object.fromEntries(Object.entries(check.aspects).map(([k, v]) => [k, { passed: v.passed, issues: v.issues }])),
          blocked_requests: blocked,
          id: meta.id,
          duration: meta.duration,
          narration: meta.narration || "",
          events: meta.events,
          bgm: meta.bgm || "editorial_pulse",
        },
        passed ? 0 : 1,
      );
    } finally {
      await server.close();
    }
  } finally {
    await browser.close();
  }
}

async function render() {
  const { renderExplainer } = await load("core/render/render-video.mjs");
  const aspect = opt("--aspect", "16:9");
  const fps = Number(opt("--fps", "30"));
  const out = opt("--out");
  const voice = opt("--voice");
  const browser = await launchHeadlessBrowser();
  const work = fs.mkdtempSync(path.join(os.tmpdir(), "heyeddi-explainer-"));
  try {
    const resolved = resolveTargetUrl(html, "", REPO_ROOT);
    const server = await startStaticServer({ rootDir: REPO_ROOT, extraMount: resolved.extraMount });
    let meta;
    try {
      const context = await browser.newContext({ viewport: { width: 1920, height: 1080 } });
      const page = await context.newPage();
      await page.goto(`${server.baseUrl}${resolved.urlPath}?aspect=${encodeURIComponent(aspect)}&capture=1`, { waitUntil: "networkidle" });
      await page.waitForFunction(() => window.READY === true, null, { timeout: 15000 });
      meta = await page.evaluate(() => ({
        duration: window.DUR || (window.EXPLAINER_META && window.EXPLAINER_META.duration) || 12,
        events: window.EV || (window.EXPLAINER_META && window.EXPLAINER_META.events) || [],
        bgm: (window.EXPLAINER_META && window.EXPLAINER_META.bgm) || "editorial_pulse",
      }));
      await context.close();
    } finally {
      await server.close();
    }
    const events = path.join(work, "events.json");
    fs.writeFileSync(events, JSON.stringify(meta.events));
    const mix = path.join(work, "mix.wav");
    const mixArgs = [path.join(root, "core/audio/mix_master.py"), "--duration", String(meta.duration), "--bgm", meta.bgm, "--events-json", events, "--out", mix];
    if (voice) mixArgs.push("--voice", voice);
    execFileSync(process.env.EXPLAINER_PYTHON || "python3", mixArgs, { stdio: "pipe" });
    await renderExplainer({ target: html, aspect, fps, duration: meta.duration, outMp4: out, audioPath: mix, browserInstance: browser });
    say({ ok: true, duration: meta.duration, aspect, out });
  } finally {
    fs.rmSync(work, { recursive: true, force: true });
    await browser.close();
  }
}

try {
  if (mode === "inspect") await inspect();
  else if (mode === "render") await render();
  else say({ ok: false, error: `unknown mode ${mode}` }, 2);
} catch (error) {
  say({ ok: false, error: String(error && error.stack ? error.stack : error) }, 1);
}
