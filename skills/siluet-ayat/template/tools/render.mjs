// node tools/render.mjs stills <proyek> t1 t2 ...   -> proyek/<nama>/stills/t_<t>.jpg + sheet.jpg
// node tools/render.mjs video  <proyek> [workers]   -> proyek/<nama>/frames/%05d.jpg (lalu build.sh menggabung audio)
import { chromium } from 'playwright-core';
import { createServer } from 'node:http';
import { readFile, mkdir, writeFile, rm } from 'node:fs/promises';
import { extname, join, dirname } from 'node:path';
import { fileURLToPath } from 'node:url';
import { execFileSync } from 'node:child_process';

const ROOT = join(dirname(fileURLToPath(import.meta.url)), '..');
const TYPES = { '.html': 'text/html', '.ttf': 'font/ttf', '.js': 'text/javascript', '.json': 'application/json' };
const server = createServer(async (req, res) => {
  try { const p = join(ROOT, decodeURIComponent(req.url.split('?')[0])); const buf = await readFile(p); res.writeHead(200, { 'content-type': TYPES[extname(p)] || 'application/octet-stream' }); res.end(buf); }
  catch { res.writeHead(404); res.end(); }
}).listen(0);
const [mode, proj, ...args] = process.argv.slice(2);
if (!proj) { console.error('pakai: node tools/render.mjs stills|video <nama-proyek> ...'); process.exit(1); }
const PDIR = join(ROOT, 'proyek', proj);
const URL = `http://127.0.0.1:${server.address().port}/proyek/${proj}/index.html?render=1`;
import { existsSync } from 'node:fs';
const MAC_CHROME = '/Applications/Google Chrome.app/Contents/MacOS/Google Chrome';
const chromePath = process.env.CHROME_PATH || (existsSync(MAC_CHROME) ? MAC_CHROME : undefined);
const browser = await chromium.launch({ ...(chromePath ? { executablePath: chromePath } : { channel: 'chrome' }), headless: true });

async function openPage() {
  const page = await browser.newPage({ viewport: { width: 1080, height: 1920 } });
  page.on('pageerror', (e) => console.error('pageerror:', e.message));
  await page.goto(URL);
  await page.waitForFunction(() => window.__ready === true, null, { timeout: 60000 });
  return page;
}
const grab = async (page, t) => Buffer.from((await page.evaluate((t) => { window.renderAt(t); return document.getElementById('c').toDataURL('image/jpeg', .94); }, t)).split(',')[1], 'base64');

if (mode === 'stills') {
  const dir = join(PDIR, 'stills'); await rm(dir, { recursive: true, force: true }); await mkdir(dir, { recursive: true });
  const page = await openPage(); const files = [];
  for (const t of args.map(Number)) { const f = join(dir, `t_${t}.jpg`); await writeFile(f, await grab(page, t)); files.push(f); }
  const cols = Math.min(8, files.length), rows = Math.ceil(files.length / cols);
  const ins = files.flatMap(f => ['-i', f]); let fc = files.map((_, i) => `[${i}]scale=260:-1[s${i}];`).join('');
  for (let r = 0; r < rows; r++) { for (let c = 0; c < cols; c++) { const j = r * cols + c; fc += `[s${j < files.length ? j : 0}]`; } fc += cols > 1 ? `hstack=${cols}[r${r}];` : `null[r${r}];`; }
  fc += rows > 1 ? Array.from({ length: rows }, (_, r) => `[r${r}]`).join('') + `vstack=${rows}` : '[r0]null';
  execFileSync('ffmpeg', ['-v', 'error', '-y', ...ins, '-filter_complex', fc, join(dir, 'sheet.jpg')]);
  console.log('stills ->', dir);
} else if (mode === 'video') {
  const workers = Number(args[0] || 6), FPS = 30, OUT = join(PDIR, 'frames');
  await rm(OUT, { recursive: true, force: true }); await mkdir(OUT, { recursive: true });
  const probe = await openPage(); const dur = await probe.evaluate(() => window.DUR); await probe.close();
  const N = Math.ceil(dur * FPS); let next = 0, done = 0; const t0 = Date.now();
  await Promise.all(Array.from({ length: workers }, async () => {
    const page = await openPage();
    while (next < N) { const i = next++; await writeFile(join(OUT, `${String(i).padStart(5, '0')}.jpg`), await grab(page, i / FPS)); if (++done % 300 === 0) console.log(`${done}/${N} ${((Date.now() - t0) / 1000).toFixed(0)}s`); }
  }));
  console.log('frames', N);
}
await browser.close(); server.close();
