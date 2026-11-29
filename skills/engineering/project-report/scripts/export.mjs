// export.mjs — 把单文件 HTML 幻灯片导出为 PDF 和逐页 PNG。
// 用本机已装的 Chrome（channel: chrome），不下载 Chromium，不在临时目录装依赖。
//
// 用法: node export.mjs <deck.html> [输出目录] [--scale=1|2]
// 产出: <输出目录>/<名>.pdf 和 <输出目录>/slides/NN.png
// 依赖: 同目录 node_modules/playwright-core（bun install 一次）
import { chromium } from "playwright-core";
import { createServer } from "node:http";
import { readFileSync, mkdirSync, existsSync } from "node:fs";
import { dirname, basename, extname, join, resolve } from "node:path";

const args = process.argv.slice(2);
const input = args.find((a) => !a.startsWith("--"));
if (!input || !existsSync(input)) {
  console.error("用法: node export.mjs <deck.html> [输出目录] [--scale=1|2]");
  process.exit(1);
}
const positional = args.filter((a) => !a.startsWith("--"));
const html = resolve(input);
const outDir = resolve(positional[1] ?? dirname(html));
const scale = Number((args.find((a) => a.startsWith("--scale=")) ?? "--scale=1").split("=")[1]) || 1;
const name = basename(html, extname(html));
const W = 1920, H = 1080;

const MIME = { ".html": "text/html; charset=utf-8", ".css": "text/css", ".js": "text/javascript",
  ".svg": "image/svg+xml", ".png": "image/png", ".jpg": "image/jpeg", ".webp": "image/webp",
  ".woff2": "font/woff2", ".woff": "font/woff", ".ttf": "font/ttf", ".json": "application/json" };
const root = dirname(html);
const server = createServer((req, res) => {
  const p = decodeURIComponent(new URL(req.url, "http://x").pathname);
  const f = join(root, p === "/" ? basename(html) : p);
  let body;
  try { body = readFileSync(f); } catch { res.writeHead(404); res.end(); return; }
  res.writeHead(200, { "Content-Type": MIME[extname(f).toLowerCase()] ?? "application/octet-stream" });
  res.end(body);
});
const port = await new Promise((r) => server.listen(0, "127.0.0.1", () => r(server.address().port)));

let browser;
try {
  browser = await chromium.launch({ channel: "chrome" });
} catch (e) {
  server.close();
  console.error("启动本机 Chrome 失败。需要安装 Google Chrome。原始错误: " + e.message.split("\n")[0]);
  process.exit(1);
}

try {
  const page = await browser.newPage({ viewport: { width: W, height: H }, deviceScaleFactor: scale });
  await page.goto(`http://127.0.0.1:${port}/`, { waitUntil: "networkidle" });
  await page.evaluate(() => document.fonts.ready);
  // 关掉动画，保证截到的是终态
  await page.addStyleTag({ content: "*,*::before,*::after{animation-duration:0s!important;animation-delay:0s!important;transition:none!important}" });

  const n = await page.evaluate(() => document.querySelectorAll(".slide").length);
  if (n === 0) throw new Error("页面里没有 .slide 元素");

  const slidesDir = join(outDir, "slides");
  mkdirSync(slidesDir, { recursive: true });
  const shots = [];
  for (let i = 0; i < n; i++) {
    await page.evaluate((idx) => {
      document.querySelectorAll(".slide").forEach((s, k) => {
        const on = k === idx;
        s.classList.toggle("active", on);
        s.classList.toggle("visible", on);
        s.style.visibility = on ? "visible" : "hidden";
        s.style.opacity = on ? "1" : "0";
        s.style.display = on ? "" : "none";
      });
      window.scrollTo(0, 0);
    }, i);
    await page.waitForTimeout(150);
    const p = join(slidesDir, String(i + 1).padStart(2, "0") + ".png");
    await page.screenshot({ path: p });
    shots.push(p);
  }

  // 用截图拼 PDF：每页一张图，页面尺寸 = 16:9
  const pdfPage = await browser.newPage();
  const imgs = shots.map((p) => `<img src="data:image/png;base64,${readFileSync(p).toString("base64")}">`).join("");
  await pdfPage.setContent(`<style>@page{size:${W}px ${H}px;margin:0}body{margin:0}img{display:block;width:${W}px;height:${H}px;page-break-after:always}</style>${imgs}`);
  const pdf = join(outDir, name + ".pdf");
  await pdfPage.pdf({ path: pdf, width: `${W}px`, height: `${H}px`, printBackground: true });
  console.log(JSON.stringify({ slides: n, pdf, png: slidesDir }));
} catch (e) {
  console.error("导出失败: " + e.message);
  process.exitCode = 1;
} finally {
  await browser.close();
  server.close();
}
