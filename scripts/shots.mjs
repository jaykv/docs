// Screenshot each original docs page and our copy, and record the original's
// design tokens (fonts, colours, sizes) so themes can be matched to them.
//
//   node scripts/shots.mjs screens.yaml out-dir [ours-base-url] [only-slug ...]
//
// Writes, per pair:  <slug>-<n>-original.png, <slug>-<n>-ours.png,
//                    <slug>-<n>-tokens.json (original), <slug>-<n>-links.json
import fs from 'node:fs';
import path from 'node:path';
import { chromium } from 'playwright';
import YAML from 'yaml';

const [, , cfgPath, outDir, oursBase = '', ...only] = process.argv;
const cfg = YAML.parse(fs.readFileSync(cfgPath, 'utf8'));
fs.mkdirSync(outDir, { recursive: true });
const vp = cfg.viewport || { width: 1440, height: 900 };

const browser = await chromium.launch({ channel: process.env.PW_CHANNEL || 'chrome' });
const ctx = await browser.newContext({
  viewport: vp,
  colorScheme: 'light',
  deviceScaleFactor: 1,
  userAgent:
    'Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/140.0 Safari/537.36',
});

// Runs inside the page: computed styles of the elements a docs theme is made of.
function collectTokens() {
  const pick = (sels) => {
    for (const s of sels) {
      const el = document.querySelector(s);
      if (el) return [s, el];
    }
    return [null, null];
  };
  const props = [
    'font-family', 'font-size', 'font-weight', 'line-height', 'letter-spacing',
    'color', 'background-color', 'border-bottom', 'border-right', 'border-left',
    'border-radius', 'padding', 'margin', 'width', 'height', 'max-width',
    'text-transform', 'box-shadow',
  ];
  const parts = {
    body: ['body'],
    header: ['header', '.navbar', 'nav[aria-label="Main"]', '#navbar', 'nav'],
    sidebar: ['aside nav', '#sidebar', '.sidebar', '.theme-doc-sidebar-container', 'aside', 'nav[aria-label*="idebar"]'],
    sidebarGroup: ['#sidebar h5', '.sidebar-group-header', '.menu__list-item-collapsible', 'aside h5', 'aside h2', 'aside summary', 'nav .group-label', '.nav-list-item .nav-category'],
    sidebarLink: ['aside nav a', '#sidebar a', '.menu__link', '.sidebar a', 'aside a'],
    sidebarActive: ['[aria-current="page"]', '.menu__link--active', 'aside a.active', '.active > a', 'a.active'],
    main: ['main article', 'article', 'main', '#content', '.main-content'],
    h1: ['main h1', 'article h1', 'h1'],
    h2: ['main h2', 'article h2', 'h2'],
    h3: ['main h3', 'article h3', 'h3'],
    p: ['main p', 'article p', 'p'],
    a: ['main p a', 'article p a', 'main a'],
    li: ['main li', 'article li'],
    code: ['main p code', 'article p code', 'p code', 'li code'],
    pre: ['main pre', 'article pre', 'pre'],
    table: ['main table', 'table'],
    th: ['main th', 'th'],
    td: ['main td', 'td'],
    callout: ['.callout', '[class*="callout"]', '.admonition', '.theme-admonition', 'aside.starlight-aside', 'blockquote'],
    toc: ['#table-of-contents', '.table-of-contents', 'nav[aria-labelledby*="toc"]', '.toc', 'starlight-toc', '[class*="toc"]'],
    tocLink: ['#table-of-contents a', '.table-of-contents a', 'starlight-toc a', '.toc a', '[class*="toc"] a'],
    search: ['#search-bar-entry', 'button[aria-label*="earch"]', '.DocSearch-Button', 'site-search button', 'input[type="search"]', '[class*="search"]'],
    logo: ['header a img', 'header svg', '.navbar__logo', 'header a'],
  };
  const out = { url: location.href, title: document.title, parts: {}, vars: {}, fonts: [], layout: {} };
  for (const [name, sels] of Object.entries(parts)) {
    const [sel, el] = pick(sels);
    if (!el) continue;
    const cs = getComputedStyle(el);
    const r = el.getBoundingClientRect();
    const o = { selector: sel, rect: [Math.round(r.x), Math.round(r.y), Math.round(r.width), Math.round(r.height)] };
    for (const p of props) o[p] = cs.getPropertyValue(p);
    if (name === 'logo' || name === 'header' || name === 'search')
      o.text = (el.innerText || '').trim().slice(0, 120);
    out.parts[name] = o;
  }
  const root = getComputedStyle(document.documentElement);
  for (let i = 0; i < root.length; i++) {
    const k = root[i];
    if (k.startsWith('--') && Object.keys(out.vars).length < 400) out.vars[k] = root.getPropertyValue(k).trim();
  }
  document.fonts.forEach((f) => out.fonts.push(`${f.family} ${f.weight} ${f.style} ${f.status}`));
  out.fonts = [...new Set(out.fonts)].slice(0, 60);
  out.layout = {
    scrollWidth: document.documentElement.scrollWidth,
    scrollHeight: document.documentElement.scrollHeight,
    htmlClass: document.documentElement.className,
    dataTheme: document.documentElement.getAttribute('data-theme'),
  };
  return out;
}

function collectLinks() {
  const seen = new Set();
  const out = [];
  for (const a of document.querySelectorAll('a[href]')) {
    const u = a.href.split('#')[0];
    if (!u.startsWith(location.origin) || seen.has(u)) continue;
    seen.add(u);
    out.push({ href: u, text: (a.innerText || '').trim().slice(0, 80) });
  }
  return out.slice(0, 300);
}

async function shoot(url, file, { tokens = false } = {}) {
  const page = await ctx.newPage();
  try {
    const resp = await page.goto(url, { waitUntil: 'networkidle', timeout: 60000 }).catch(async (e) => {
      // some sites never go network-idle; fall back to load
      return page.goto(url, { waitUntil: 'load', timeout: 60000 });
    });
    await page.waitForTimeout(1500);
    // dismiss cookie banners that cover the page
    for (const label of ['Accept all', 'Accept', 'Got it', 'I agree', 'OK', 'Agree']) {
      const b = page.getByRole('button', { name: label, exact: true });
      if (await b.count().catch(() => 0)) {
        await b.first().click({ timeout: 2000 }).catch(() => {});
        await page.waitForTimeout(400);
        break;
      }
    }
    await page.screenshot({ path: `${file}.png` });
    await page.evaluate(() => window.scrollTo(0, 1400));
    await page.waitForTimeout(500);
    await page.screenshot({ path: `${file}-scrolled.png` });
    await page.evaluate(() => window.scrollTo(0, 0));
    if (tokens) {
      const t = await page.evaluate(collectTokens);
      t.status = resp ? resp.status() : null;
      fs.writeFileSync(`${file.replace(/-original$/, '')}-tokens.json`, JSON.stringify(t, null, 2));
      const dom = await page.evaluate(() => {
        const grab = (sels) => {
          for (const s of sels) {
            const el = document.querySelector(s);
            if (el) return `<!-- ${s} -->\n` + el.outerHTML.slice(0, 80000);
          }
          return '';
        };
        return [
          grab(['header', '.navbar', '#navbar']),
          grab(['#sidebar', 'aside nav', 'nav.sidebar', '.theme-doc-sidebar-container', '.side-bar', 'aside', 'nav[aria-label*="idebar"]', 'nav']),
        ].join('\n\n<!-- ===== -->\n\n');
      });
      fs.writeFileSync(`${file.replace(/-original$/, '')}-dom.html`, dom);
      const links = await page.evaluate(collectLinks);
      fs.writeFileSync(`${file.replace(/-original$/, '')}-links.json`, JSON.stringify(links, null, 2));
    }
    console.log('ok ', resp ? resp.status() : '-', url);
  } catch (e) {
    console.log('ERR', url, String(e).slice(0, 200));
  } finally {
    await page.close();
  }
}

for (const [slug, pairs] of Object.entries(cfg.pairs)) {
  if (only.length && !only.includes(slug)) continue;
  for (const [i, pair] of pairs.entries()) {
    const base = path.join(outDir, `${slug}-${i + 1}`);
    await shoot(pair.original, `${base}-original`, { tokens: true });
    if (oursBase) await shoot(oursBase.replace(/\/$/, '') + '/' + pair.ours, `${base}-ours`);
  }
}
await browser.close();
