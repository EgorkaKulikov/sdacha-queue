// Screenshots + keyboard/focus audit of the design prototypes.
// Usage (from design/):
//   npm install && npx playwright install chromium
//   npm run shoot                      → png/*.png, prints audit; exit 1 on problems
// SCALE=2 npm run shoot gives retina screenshots (≈3× larger files; not committed).
import { chromium } from "playwright";
import path from "node:path";
import { fileURLToPath, pathToFileURL } from "node:url";
import fs from "node:fs";

const here = process.env.DESIGN_DIR || path.dirname(fileURLToPath(import.meta.url));
const out = path.join(here, "png");
fs.mkdirSync(out, { recursive: true });

const pages = [
  ["kit", "kit.html"],
  ["student", "screens/student.html"],
  ["teacher-day", "screens/teacher-day.html"],
];
const viewports = [
  ["desktop", { width: 1280, height: 800 }],
  ["mobile", { width: 390, height: 844 }],
];

const browser = await chromium.launch();
let problems = 0;
for (const [name, rel] of pages) {
  for (const [vp, size] of viewports) {
    const page = await browser.newPage({ viewport: size, deviceScaleFactor: Number(process.env.SCALE || 1) });
    await page.goto(pathToFileURL(path.join(here, rel)).href);
    await page.screenshot({ path: path.join(out, `${name}-${vp}.png`), fullPage: true });

    // horizontal overflow = broken reflow
    const overflow = await page.evaluate(() => document.documentElement.scrollWidth - window.innerWidth);
    if (overflow > 1) { problems++; console.log(`FAIL ${name}/${vp}: horizontal overflow ${overflow}px`); }

    // touch targets of enabled controls (WCAG 2.5.8 ≥ 24px; craft target 44px)
    const small = await page.evaluate(() => [...document.querySelectorAll("button, a.btn, select, input:not([type=radio]), .slot:not(:has(input:disabled)), .seg label:not(:has(input:disabled))")]
      .map(e => ({ t: (e.textContent || e.id || e.tagName).trim().slice(0, 30), r: e.getBoundingClientRect() }))
      .filter(x => x.r.width && (x.r.height < 24 || x.r.width < 24))
      .map(x => `${x.t} ${Math.round(x.r.width)}×${Math.round(x.r.height)}`));
    if (small.length) { problems++; console.log(`FAIL ${name}/${vp}: targets < 24px: ${small.join("; ")}`); }
    await page.close();
  }
}

// keyboard pass on student screen: Tab order + visible focus ring
const page = await browser.newPage({ viewport: { width: 1280, height: 800 } });
await page.goto(pathToFileURL(path.join(here, "screens/student.html")).href);
const order = [];
for (let i = 0; i < 12; i++) {
  await page.keyboard.press("Tab");
  order.push(await page.evaluate(() => {
    const el = document.activeElement;
    if (el === document.body) return { label: "(конец страницы, фокус уходит из документа)", ring: true };
    const target = el.matches("input[type=radio]") ? el.nextElementSibling : el;
    const ring = getComputedStyle(target).boxShadow;
    const label = (el.closest("label")?.innerText || el.innerText || el.getAttribute("aria-label") || el.tagName).replace(/\s+/g, " ").trim().slice(0, 40);
    return { label, ring: ring !== "none" };
  }));
}
await page.keyboard.press("Shift+Tab");
await page.screenshot({ path: path.join(out, "student-focus.png") });
console.log("Tab order (student):");
for (const s of order) {
  console.log(`  ${s.ring ? "ring" : "NO RING"}  ${s.label}`);
  if (!s.ring) problems++;
}
await browser.close();
console.log(problems ? `\n${problems} problem(s)` : "\nno problems");
process.exit(problems ? 1 : 0);
