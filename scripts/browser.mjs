import { spawn } from "node:child_process";
import { createRequire } from "node:module";
import { existsSync, mkdirSync, readFileSync, readdirSync, writeFileSync } from "node:fs";
import { setTimeout as sleep } from "node:timers/promises";

if (process.env.GITHUB_ACTIONS !== "true" || process.env.RUNNER_ENVIRONMENT !== "github-hosted")
  throw Error("User journeys run only on a GitHub-hosted VM");
const { chromium } = createRequire(process.env.RUNNER_TEMP + "/driver.js")("playwright-core");
const read = file => JSON.parse(readFileSync(file, "utf8"));
const url = "http://127.0.0.1:4173";
const demo = !existsSync("release.json");
const cases = demo ? ["demo"] : (existsSync("journeys") ? readdirSync("journeys")
  .filter(name => /^[a-z][a-z0-9-]*\.json$/.test(name)).map(name => name.slice(0, -5)) : []);
mkdirSync("screenshots", { recursive: true });
const record = text => writeFileSync("screenshots/report.txt", text + "\n", { flag: "a" });
record(demo ? "Template demo only" : "Application journeys");
if (!demo) {
  for (const f of read("release.json").features) {
    if (f.ui && existsSync("specs/" + f.id + "/spec.md") && !cases.includes(f.id))
      throw Error("Missing UI journey " + f.id);
  }
  if (!cases.length) {
    record("No UI feature implemented yet. No application screenshots.");
    process.exit(0);
  }
}
const app = demo
  ? spawn("python3", ["-m", "http.server", "4173", "-b", "127.0.0.1", "-d", "examples"], { stdio: "inherit" })
  : spawn("make", ["-f", "project.mk", "serve"], { stdio: "inherit" });
let browser;
try {
  for (let i = 0; i < 90; i++) {
    if (app.exitCode !== null) throw Error("App exited before user tests");
    try { if ((await fetch(url, { signal: AbortSignal.timeout(1500) })).ok) break; } catch {}
    await sleep(1000);
  }
  browser = await chromium.launch({channel: "chrome"});
  for (const [device, width, height] of [["desktop",1440,960], ["mobile",390,844]]) {
    for (const name of cases) {
      const key = name + "-" + device;
      const page = await browser.newPage({viewport: {width,height}, isMobile: device === "mobile",
        hasTouch: device === "mobile", reducedMotion: "reduce"});
      const shot = suffix => page.screenshot({path: "screenshots/" + key + "-" + suffix + ".png",
        animations: "disabled", fullPage: true});
      page.setDefaultTimeout(8000);
      try {
        const steps = read((demo ? "examples/" : "journeys/") + name + ".json");
        if (!Array.isArray(steps) || steps.length > 50 || !steps.some(x => x.expect))
          throw Error("Provide 1–50 steps including an assertion");
        await page.goto(url);
        await shot("00");
        for (const [i, step] of steps.entries()) {
          if (step.fill) await page.getByLabel(step.fill, {exact:true}).fill(step.value);
          else if (step.click) await page.getByRole("button", { name: step.click, exact:true }).click();
          else if (step.reload) await page.reload();
          else if (step.expect) await page.getByText(step.expect, {exact:true}).waitFor({state:"visible"});
          else throw Error("Unknown journey step");
          if (step.expect || step.capture) await shot(String(i + 1).padStart(2, "0"));
        }
        if (await page.evaluate(() => document.documentElement.scrollWidth > innerWidth + 2))
          throw Error("Horizontal overflow");
        await shot("final");
        record(key + " PASS");
      } catch (e) {
        process.exitCode = 1;
        record(key + " FAIL " + e.message);
        console.error(e);
        await shot("error").catch(() => {});
      } finally { await page.close(); }
    }
  }
} finally {
  if (browser) await browser.close();
  app.kill();
}
