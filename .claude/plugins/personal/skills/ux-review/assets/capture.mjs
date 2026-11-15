#!/usr/bin/env node
// node capture.mjs <board.dc.html> <width> <height> <out.png> [x,y ...]
// node capture.mjs --selftest
// Screenshots a Design-canvas board in headless Chrome, clicking each x,y first (500 ms apart).
// Node built-ins only (global WebSocket/fetch, Node >= 22): the repo's one exception to "stdlib Python only".
import { spawn, spawnSync } from "node:child_process";
import { existsSync, mkdtempSync, readFileSync, writeFileSync, rmSync } from "node:fs";
import { tmpdir } from "node:os";
import { dirname, join, resolve } from "node:path";
import { fileURLToPath } from "node:url";

const CHROME = process.env.CHROME || "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome";
const sleep = (ms) => new Promise((r) => setTimeout(r, ms));
const die = (msg) => { console.error(msg); process.exit(1); };

async function capture(file, w, h, out, clicks) {
  file = resolve(file);
  if (!existsSync(file)) die(`board not found: ${file}`);
  // CAPTURE_NO_SUPPORT is for --selftest only: its fake page has no canvas runtime.
  if (!process.env.CAPTURE_NO_SUPPORT && !existsSync(join(dirname(file), "support.js")))
    die(`support.js missing beside ${file}: copy the canvas type's artifact-type/dc-runtime.js there as support.js`);
  const dir = mkdtempSync(join(tmpdir(), "capture-"));
  const chrome = spawn(CHROME, ["--headless=new", "--remote-debugging-port=0", `--user-data-dir=${dir}`, "--hide-scrollbars", "about:blank"], { stdio: "ignore" });
  const done = async (code) => {
    const exited = new Promise((r) => chrome.once("exit", r));
    chrome.kill(); await Promise.race([exited, sleep(2000)]);
    try { rmSync(dir, { recursive: true, force: true, maxRetries: 5 }); } catch {} // best-effort temp profile cleanup
    if (code !== undefined) process.exit(code);
  };
  try {
    let port;
    for (let i = 0; i < 50 && !port; i++) {
      try { port = readFileSync(join(dir, "DevToolsActivePort"), "utf8").split("\n")[0]; } catch { await sleep(200); }
    }
    if (!port) throw new Error(`Chrome did not start (${CHROME}); set $CHROME`);
    const tabs = await (await fetch(`http://127.0.0.1:${port}/json`)).json();
    const ws = new WebSocket(tabs.find((t) => t.type === "page").webSocketDebuggerUrl);
    await new Promise((r) => ws.addEventListener("open", r));
    let id = 0; const pending = new Map();
    ws.addEventListener("message", (e) => { const m = JSON.parse(e.data); pending.get(m.id)?.(m); pending.delete(m.id); });
    const send = (method, params = {}) => new Promise((r) => { const i = ++id; pending.set(i, r); ws.send(JSON.stringify({ id: i, method, params })); });
    await send("Page.enable");
    await send("Emulation.setDeviceMetricsOverride", { width: +w, height: +h, deviceScaleFactor: 1, mobile: false });
    await send("Page.navigate", { url: "file://" + file });
    // Wait for the board to render: the runtime swaps <x-dc> for #dc-root; the selftest page keeps a plain <x-dc> with children.
    const deadline = Date.now() + 10_000;
    for (;;) {
      const r = await send("Runtime.evaluate", { expression: "!!(document.querySelector('#dc-root, x-dc')?.children.length)", returnByValue: true });
      if (r.result?.result?.value) break;
      if (Date.now() > deadline) throw new Error("timeout: x-dc never rendered children within 10 s");
      await sleep(200);
    }
    await sleep(500); // let fonts and layout settle
    for (const c of clicks) {
      const [x, y] = c.split(",").map(Number);
      for (const type of ["mousePressed", "mouseReleased"]) await send("Input.dispatchMouseEvent", { type, x, y, button: "left", clickCount: 1 });
      await sleep(500);
    }
    const s = await send("Page.captureScreenshot", { format: "png" });
    writeFileSync(out, Buffer.from(s.result.data, "base64"));
    ws.close();
    await done(0);
  } catch (e) { await done(); die(String(e.message || e)); }
}

function selftest() {
  const dir = mkdtempSync(join(tmpdir(), "capture-self-"));
  const self = fileURLToPath(import.meta.url);
  const run = (...a) => spawnSync("node", [self, ...a], { env: { ...process.env, CAPTURE_NO_SUPPORT: "1" }, encoding: "utf8" });
  const ok = join(dir, "ok.html"), hang = join(dir, "hang.html");
  writeFileSync(ok, `<body style="margin:0;background:#fff" onclick="document.body.style.background='#f00'"><x-dc><div>ok</div></x-dc></body>`);
  writeFileSync(hang, `<body><x-dc></x-dc></body>`);
  const a = join(dir, "a.png"), b = join(dir, "b.png"), c = join(dir, "c.png");
  const fail = (m) => { console.error("selftest FAIL: " + m); rmSync(dir, { recursive: true, force: true }); process.exit(1); };
  let r = run(ok, "300", "200", a); if (r.status !== 0 || !existsSync(a)) fail("plain capture: " + r.stderr);
  r = run(ok, "300", "200", b, "10,10"); if (r.status !== 0 || !existsSync(b)) fail("click capture: " + r.stderr);
  if (readFileSync(a).equals(readFileSync(b))) fail("click did not change the screenshot");
  const t0 = Date.now();
  r = run(hang, "300", "200", c);
  if (r.status !== 1) fail(`hang page exit ${r.status}, want 1`);
  if (Date.now() - t0 > 12_000) fail("hang page took over 12 s");
  if (existsSync(c)) fail("hang page wrote a file");
  r = spawnSync("node", [self, ok, "300", "200", c], { encoding: "utf8" }); // no CAPTURE_NO_SUPPORT
  if (r.status !== 1 || !/support\.js/.test(r.stderr)) fail("missing support.js not reported");
  rmSync(dir, { recursive: true, force: true });
  console.log("selftest ok");
}

const args = process.argv.slice(2);
if (args[0] === "--selftest") selftest();
else if (args.length < 4) die("usage: capture.mjs <board.dc.html> <width> <height> <out.png> [x,y ...] | --selftest");
else await capture(args[0], args[1], args[2], args[3], args.slice(4));
