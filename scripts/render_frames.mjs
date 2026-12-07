// Render all frames of the composition using playwright-core + local Chrome.
// Reason: HyperFrames' own renderer fails on some machines (Chrome exits when
// opening the render page). This script bypasses it and drives Chrome directly.
import path from 'path';
import fs from 'fs';
import os from 'os';
import { execFileSync } from 'child_process';
import { fileURLToPath } from 'url';

const argv = process.argv.slice(2);
function arg(name, def) {
  const i = argv.indexOf('--' + name);
  return i >= 0 ? argv[i + 1] : def;
}
const project = path.resolve(arg('project', '.'));
const duration = parseFloat(arg('duration', '30'));
const fps = 30;
const total = Math.round(duration * fps);
const outDir = path.join(project, 'capture', 'frames');
fs.mkdirSync(outDir, { recursive: true });

// playwright-core is not resolvable from a script outside the project by default.
// Try a list of likely locations instead of assuming a bare specifier will work.
async function loadChromium() {
  const candidates = [];
  const add = (p) => { if (p && !candidates.includes(p)) candidates.push(p); };

  add(process.env.PLAYWRIGHT_CORE);           // explicit module path
  add('playwright-core');                     // normal local / NODE_PATH install
  add('playwright');                          // full playwright also exports chromium

  const scriptDir = path.dirname(fileURLToPath(import.meta.url));
  for (const base of [scriptDir, project, process.cwd()]) {
    let dir = base;
    for (let i = 0; i < 6; i++) {
      add(path.join(dir, 'node_modules', 'playwright-core', 'index.mjs'));
      add(path.join(dir, 'node_modules', 'playwright', 'index.mjs'));
      const parent = path.dirname(dir);
      if (parent === dir) break;
      dir = parent;
    }
  }

  try {
    const root = execFileSync('npm', ['root', '-g'], { encoding: 'utf8', timeout: 8000 }).trim();
    add(path.join(root, 'playwright-core', 'index.mjs'));
    add(path.join(root, 'playwright', 'index.mjs'));
  } catch (_) { /* npm not available */ }

  // WorkBuddy ships its own Node + playwright-core under a versioned folder.
  const wbVersions = path.join(os.homedir(), '.workbuddy-ai', 'binaries', 'node', 'versions');
  try {
    for (const v of fs.readdirSync(wbVersions)) {
      const modules = path.join(wbVersions, v, 'lib', 'node_modules');
      add(path.join(modules, 'playwright-core', 'index.mjs'));
      add(path.join(modules, 'playwright', 'index.mjs'));
    }
  } catch (_) { /* not a WorkBuddy environment */ }

  const errors = [];
  for (const spec of candidates) {
    try {
      const mod = await import(spec);
      if (mod.chromium) return mod.chromium;
    } catch (e) {
      errors.push(`${spec}: ${e.code || e.message}`);
    }
  }
  throw new Error(
    'Cannot load playwright-core. Install it with `npm install -g playwright-core` ' +
    'or set PLAYWRIGHT_CORE=/path/to/playwright-core/index.mjs\n' + errors.join('\n')
  );
}

function findChrome() {
  const candidates = [
    process.env.PW_CHROME,
    process.env.CHROME_PATH,
    '/Applications/Google Chrome.app/Contents/MacOS/Google Chrome',
    '/usr/bin/google-chrome',
    '/usr/bin/chromium',
    '/usr/bin/chromium-browser',
    'C:\\Program Files\\Google\\Chrome\\Application\\chrome.exe',
  ];
  for (const p of candidates) {
    if (p && fs.existsSync(p)) return p;
  }
  throw new Error('Chrome not found. Set PW_CHROME=/path/to/chrome');
}

const chromium = await loadChromium();
const browser = await chromium.launch({
  executablePath: findChrome(),
  headless: true,
  args: ['--no-sandbox', '--disable-gpu', '--disable-dev-shm-usage'],
});
const page = await browser.newPage({ viewport: { width: 1080, height: 1920 }, deviceScaleFactor: 1 });
await page.goto('file://' + path.join(project, 'index.html'), { waitUntil: 'load', timeout: 180000 });
// Do NOT use waitForFunction here — it falsely times out in this environment.
await page.waitForTimeout(5000);
await page.evaluate(() => {
  document.querySelectorAll('audio').forEach(a => { a.pause(); a.currentTime = 0; });
});

for (let i = 0; i < total; i++) {
  const t = i / fps;
  await page.evaluate((time) => {
    document.querySelectorAll('.clip').forEach(el => {
      const s = parseFloat(el.getAttribute('data-start') || '0');
      const d = parseFloat(el.getAttribute('data-duration') || '0');
      el.style.visibility = (time >= s && time < s + d) ? 'visible' : 'hidden';
    });
    const tl = window.__timelines.main;
    tl.pause();
    tl.time(time, true);
  }, t);
  await page.screenshot({ path: path.join(outDir, `f${String(i).padStart(4, '0')}.png`) });
  if (i % 60 === 0) console.log(`frame ${i}/${total}`);
}
await browser.close();
console.log('done', total);
