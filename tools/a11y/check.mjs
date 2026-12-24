// The accessibility check CI runs over the playground, so what the audit in
// issue #30 fixed doesn't come back.
//
//     spidder build --out-dir build/a11y
//     npm ci --prefix tools/a11y
//     node tools/a11y/check.mjs build/a11y
//     node tools/a11y/check.mjs build/a11y dark
//
// It serves the built playground, opens it in Chrome (CHROME_PATH, or
// /usr/bin/google-chrome), light or, with `dark`, as a visitor who chose
// dark sees it, and checks that:
//
// 1. axe-core finds nothing against WCAG 2.2 A and AA and its best practices;
// 2. every id is used once, and every aria-labelledby, aria-describedby,
//    aria-controls, aria-activedescendant and label `for` names an element
//    that is on the page;
// 3. every select shows an option: one with none selected is a blank box,
//    as Select's placeholder was in 0.9.1 (#95);
// 4. each stop of the Tab key shows that it has the focus: the page looks
//    different with the focus there than without it;
// 5. the page fits 320 px without scrolling sideways (WCAG 1.4.10).
//
// What it can't judge: text on a gradient (axe leaves it "incomplete"), what
// a real screen reader says, and the arrow keys inside each component.

import fs from "node:fs";
import http from "node:http";
import path from "node:path";
import { createRequire } from "node:module";
import { PNG } from "pngjs";
import puppeteer from "puppeteer-core";

const require = createRequire(import.meta.url);
const root = path.resolve(process.argv[2] ?? "build/a11y");
const theme = process.argv[3] ?? "light";
if (theme !== "light" && theme !== "dark") {
  console.error(`error: the theme is "light" or "dark", not "${theme}"`);
  process.exit(2);
}
if (!fs.existsSync(path.join(root, "index.html"))) {
  console.error(`error: no index.html in ${root}. Build the playground first: spidder build --out-dir ${process.argv[2] ?? "build/a11y"}`);
  process.exit(2);
}

const TYPES = { ".html": "text/html", ".js": "text/javascript", ".css": "text/css", ".json": "application/json", ".svg": "image/svg+xml", ".png": "image/png", ".jpg": "image/jpeg", ".map": "application/json" };
const server = http.createServer((req, res) => {
  const url = decodeURIComponent(new URL(req.url, "http://x").pathname);
  let file = path.join(root, url);
  if (!file.startsWith(root)) return res.writeHead(403).end();
  if (fs.existsSync(file) && fs.statSync(file).isDirectory()) file = path.join(file, "index.html");
  if (!fs.existsSync(file)) return res.writeHead(404).end();
  res.writeHead(200, { "content-type": TYPES[path.extname(file)] ?? "application/octet-stream" });
  fs.createReadStream(file).pipe(res);
});
await new Promise((resolve) => server.listen(0, "127.0.0.1", resolve));
const url = `http://127.0.0.1:${server.address().port}/`;

const failures = [];
const fail = (message) => {
  console.log(`  FAIL  ${message}`);
  failures.push(message);
};
const ok = (message) => console.log(`  ok    ${message}`);
const wait = (ms) => new Promise((resolve) => setTimeout(resolve, ms));

const browser = await puppeteer.launch({
  executablePath: process.env.CHROME_PATH || "/usr/bin/google-chrome",
  headless: true,
  args: ["--no-sandbox", "--no-first-run", "--font-render-hinting=none"],
});

try {
  const page = await browser.newPage();
  const errors = [];
  page.on("pageerror", (error) => errors.push(error.message));
  await page.setViewport({ width: 1280, height: 900 });
  await page.goto(url, { waitUntil: "networkidle0" });
  // Dark as set_theme("dark") shows it: the script spidder writes in the
  // page's head turns it dark, for this page only (the browser is new).
  if (theme === "dark") await page.evaluate(() => window.__spidderTheme("dark"));
  await wait(500);
  const shown = await page.evaluate(() => document.documentElement.dataset.theme);
  if (shown !== theme) fail(`the page shows ${shown}, not ${theme}`);
  else console.log(`The playground, ${theme}.`);

  console.log("\n1. axe-core: WCAG 2.2 A and AA, and best practices");
  await page.evaluate(fs.readFileSync(require.resolve("axe-core/axe.min.js"), "utf8"));
  const axe = await page.evaluate(async () => {
    const result = await window.axe.run(document, {
      runOnly: { type: "tag", values: ["wcag2a", "wcag2aa", "wcag21a", "wcag21aa", "wcag22aa", "best-practice"] },
    });
    const section = (selector) => document.querySelector(selector)?.closest("section[id]")?.id ?? "(page)";
    return {
      passes: result.passes.length,
      violations: result.violations.map((v) => ({
        id: v.id,
        help: v.help,
        nodes: v.nodes.map((n) => `${section(n.target[0])}: ${n.html.slice(0, 120)}`),
      })),
    };
  });
  for (const v of axe.violations) {
    fail(`${v.id}: ${v.help}`);
    for (const node of v.nodes) console.log(`          ${node}`);
  }
  if (!axe.violations.length) ok(`no violations (${axe.passes} rules pass)`);

  console.log("\n2. Ids are unique, and every reference to one finds it");
  const ids = await page.evaluate(() => {
    const all = [...document.querySelectorAll("[id]")].map((el) => el.id);
    const twice = [...new Set(all.filter((id, i) => all.indexOf(id) !== i))];
    const missing = [];
    for (const attr of ["aria-labelledby", "aria-describedby", "aria-controls", "aria-activedescendant", "for"]) {
      for (const el of document.querySelectorAll(`[${attr}]`)) {
        for (const id of el.getAttribute(attr).split(/\s+/).filter(Boolean)) {
          if (!document.getElementById(id)) missing.push(`${attr}="${id}" on <${el.tagName.toLowerCase()}>`);
        }
      }
    }
    return { count: all.length, twice, missing };
  });
  for (const id of ids.twice) fail(`id "${id}" is used more than once`);
  for (const ref of ids.missing) fail(`${ref} names no element`);
  if (!ids.twice.length && !ids.missing.length) ok(`${ids.count} ids, each used once, and every reference finds its element`);

  console.log("\n3. Every select shows an option");
  const selects = await page.evaluate(() =>
    [...document.querySelectorAll("select")].map((el) => ({
      name: `${el.closest("section[id]")?.id ?? "(page)"}: <select> ${el.getAttribute("aria-label") ?? ""}`.trim(),
      blank: el.selectedIndex === -1,
    })),
  );
  for (const s of selects.filter((s) => s.blank)) fail(`${s.name} has no option selected, so it shows an empty box`);
  if (!selects.some((s) => s.blank)) ok(`all ${selects.length} selects show an option`);

  console.log("\n4. Every Tab stop shows that it has the focus");
  const shot = async (clip) => PNG.sync.read(Buffer.from(await page.screenshot({ clip, captureBeyondViewport: true })));
  const differs = (a, b) => a.data.length !== b.data.length || !a.data.equals(b.data);
  const seen = new Set();
  let stops = 0;
  await page.evaluate(() => document.activeElement?.blur());
  for (let i = 0; i < 400; i++) {
    await page.keyboard.press("Tab");
    await wait(60);
    const stop = await page.evaluate(() => {
      const el = document.activeElement;
      if (!el || el === document.body) return null;
      if (!el.dataset.a11yStop) el.dataset.a11yStop = String(Math.random()).slice(2);
      // A visually hidden control (Checkbox's input) draws its focus on what
      // is around it: take the box of its label or parent.
      let box = el.getBoundingClientRect();
      const around = el.closest("label") ?? el.parentElement;
      if ((box.width < 4 || box.height < 4) && around) box = around.getBoundingClientRect();
      const pad = 8;
      return {
        key: el.dataset.a11yStop,
        name: `${el.closest("section[id]")?.id ?? "(page)"}: <${el.tagName.toLowerCase()}> ${(el.getAttribute("aria-label") ?? el.textContent ?? "").trim().slice(0, 40)}`,
        clip: {
          x: Math.max(0, box.left + scrollX - pad),
          y: Math.max(0, box.top + scrollY - pad),
          width: Math.ceil(box.width + 2 * pad),
          height: Math.ceil(box.height + 2 * pad),
        },
      };
    });
    if (!stop || seen.has(stop.key)) break;
    seen.add(stop.key);
    stops++;
    await wait(250); // focus rings fade in
    const focused = await shot(stop.clip);
    await page.evaluate(() => document.activeElement.blur());
    await wait(250);
    const unfocused = await shot(stop.clip);
    if (!differs(focused, unfocused)) fail(`no visible focus on ${stop.name}`);
  }
  if (stops === 0) fail("the Tab key reaches nothing");
  else if (!failures.some((f) => f.startsWith("no visible focus"))) ok(`focus is visible on all ${stops} stops`);

  console.log("\n5. The page fits 320 px");
  await page.setViewport({ width: 320, height: 800 });
  await wait(300);
  const width = await page.evaluate(() => document.documentElement.scrollWidth);
  if (width > 320) fail(`at 320 px the page is ${width} px wide, so it scrolls sideways`);
  else ok("no sideways scrolling at 320 px");

  if (errors.length) for (const error of errors) fail(`the page raised: ${error}`);
} finally {
  await browser.close();
  server.close();
}

console.log(failures.length ? `\n${failures.length} problem(s) found.` : "\nAll accessibility checks passed.");
process.exit(failures.length ? 1 : 0);
