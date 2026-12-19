#!/usr/bin/env python3
"""Снимки локальной папки site/ в headless Chrome на VPS (файлы передаются через stdin, на VPS ничего не пишется).
usage: shoot.py <test.js> <outdir>   — в test.js доступны page, BASE, wait, out, shot(name)"""
import sys, json, base64, pathlib, subprocess
R = pathlib.Path(__file__).resolve().parent.parent; SITE = R / "site"
body = pathlib.Path(sys.argv[1]).read_text(); outdir = pathlib.Path(sys.argv[2]); outdir.mkdir(parents=True, exist_ok=True)
files = {}
for p in SITE.rglob('*'):
    if p.is_file() and not p.name.startswith('.'):
        files['/' + p.relative_to(SITE).as_posix()] = base64.b64encode(p.read_bytes()).decode()
ct = {'html':'text/html; charset=utf-8','css':'text/css','js':'application/javascript','webp':'image/webp','avif':'image/avif','jpg':'image/jpeg','png':'image/png','svg':'image/svg+xml','xml':'application/xml','txt':'text/plain','ico':'image/x-icon','webmanifest':'application/manifest+json'}
EXE = '/root/.cache/ms-playwright/chromium_headless_shell-1248/chrome-headless-shell-linux64/chrome-headless-shell'
js = f"""
import {{ chromium }} from '/root/.npm/_npx/bbb8a2c4738e2b0c/node_modules/playwright-core/index.mjs';
const F = {json.dumps(files)}; const CT = {json.dumps(ct)};
const LIVE = 'https://xn----btbegfa0byab6cb6e.xn--p1ai';
const browser = await chromium.launch({{ executablePath: {json.dumps(EXE)}, args:['--no-sandbox'] }});
const ctx = await browser.newContext({{ viewport: {{ width: 1440, height: 844 }} }});
await ctx.route('**/*', async (route) => {{
  const u = new URL(route.request().url());
  if (/mc\\.yandex|yandex\\.ru\\/(sprav|map-widget)/.test(u.href)) return route.abort();
  if (u.hostname === 'preview.test') {{
    let p = decodeURIComponent(u.pathname); if (p.endsWith('/')) p += 'index.html';
    if (F[p] !== undefined) return route.fulfill({{ status: 200, contentType: CT[p.split('.').pop()] || 'application/octet-stream', body: Buffer.from(F[p], 'base64') }});
    
    return route.fulfill({{ status: 404, body: 'nf' }});
  }}
  return route.continue();
}});
const page = await ctx.newPage();
const errs = []; page.on('pageerror', e => errs.push(e.message)); page.on('console', m => {{ if (m.type()==='error') errs.push(m.text()); }});
const wait = ms => new Promise(r => setTimeout(r, ms));
const BASE = 'https://preview.test';
const out = (...a) => console.log(...a);
const shot = async (name, opt={{}}) => console.log('IMG', name, (await page.screenshot({{type:'jpeg', quality:70, ...opt}})).toString('base64'));
try {{
{body}
}} finally {{ console.log('ERRS', JSON.stringify(errs.slice(0,20))); await browser.close(); }}
"""
r = subprocess.run(['ssh', 'vps', 'cd /tmp && node --input-type=module -'], input=js.encode(), capture_output=True)
for line in r.stdout.decode().splitlines():
    if line.startswith('IMG '):
        _, n, b = line.split(' ', 2); (outdir / f'{n}.jpg').write_bytes(base64.b64decode(b))
    else: print(line[:400])
sys.stderr.write(r.stderr.decode()[-2500:])
