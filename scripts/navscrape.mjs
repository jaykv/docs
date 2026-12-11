// Copy each original docs site's sidebar (and header tabs) into
// mirror/<slug>/_nav.json, so our sites keep the original order and groups.
//
//   node scripts/navscrape.mjs [slug ...]
//
// For every harness with `nav_start` in sources.yaml:
//   1. open nav_start, find the sidebar (the block around the link to the
//      current page, below the element that holds the page body), open every
//      collapsed group, read it as a tree of groups and links
//   2. find header tabs (links in the header that lead into the docs), visit
//      each and read its sidebar the same way
// A harness that fails keeps its previous _nav.json.
import fs from 'node:fs';
import path from 'node:path';
import { chromium } from 'playwright';
import YAML from 'yaml';

const ROOT = path.resolve(path.dirname(new URL(import.meta.url).pathname), '..');
const cfg = YAML.parse(fs.readFileSync(path.join(ROOT, 'sources.yaml'), 'utf8')).harnesses;
const only = process.argv.slice(2);

const browser = await chromium.launch({ channel: process.env.PW_CHANNEL || 'chrome' });
const ctx = await browser.newContext({
  viewport: { width: 1440, height: 1000 },
  userAgent:
    'Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/140.0 Safari/537.36',
});

async function open(page, url) {
  await page.goto(url, { waitUntil: 'networkidle', timeout: 60000 }).catch(() =>
    page.goto(url, { waitUntil: 'load', timeout: 60000 }),
  );
  await page.waitForTimeout(1200);
}

// ---- in-page: locate the sidebar root -------------------------------------
// Tries, in order: the configured selector, the block around the link to the
// current page, then common sidebar containers. Each candidate is scored by
// its real page links (not #anchors); the first with >= 3 wins, else the best.
function findRoot(rootSel) {
  const norm = (u) => u.replace(/[?#].*$/, '').replace(/\/(index)?(\.html?)?$/, '').replace(/\.html?$/, '');
  const pageLinks = (el) => [...el.querySelectorAll('a[href]')].filter((a) => {
    const h = a.getAttribute('href') || '';
    return !h.startsWith('#') && !h.startsWith('javascript') && a.href.startsWith(location.origin);
  }).length;
  const describe = (el) => el.tagName.toLowerCase() + (el.id ? '#' + el.id : '') +
    (typeof el.className === 'string' && el.className ? '.' + el.className.trim().split(/\s+/).slice(0, 3).join('.') : '');
  const tried = [];
  const accept = (el, how) => {
    if (!el) return null;
    const n = pageLinks(el);
    tried.push(`${how}:${describe(el)}=${n}`);
    return n >= 3 ? el : null;
  };

  let root = null;
  if (rootSel) root = accept(document.querySelector(rootSel), 'config');

  if (!root) {
    const here = norm(location.href);
    const body = document.querySelector('article h1') || document.querySelector('main h1') || document.querySelector('h1');
    const inHeader = (el) => !!el.closest('header, [role="banner"]');
    const visible = (el) => { const r = el.getBoundingClientRect(); return r.width > 0 && r.height > 0; };
    const cands = [...document.querySelectorAll('a[href]')].filter(
      (a) => !inHeader(a) && (a.getAttribute('aria-current') === 'page' || norm(a.href) === here) &&
        !(body && body.closest('article, main, [role="main"]') && body.closest('article, main, [role="main"]').contains(a)),
    );
    const cur = cands.find(visible) || cands[0];
    if (cur) {
      let el = cur;
      while (el.parentElement && el.parentElement !== document.body) {
        const p = el.parentElement;
        if (body && p.contains(body)) break;
        if (p.matches('header, footer, [role="banner"]')) break;
        el = p;
      }
      root = accept(el, 'current');
    } else tried.push('current:none');
  }

  if (!root) {
    const sels = ['#navigation-items', '#sidebar', 'nav#sidebar', '#site-nav', '#starlight__sidebar', 'nav.sidebar',
      'nav.docs-sidebar', '.side-bar', 'aside nav', 'nav[aria-label="Docs"]', 'nav[aria-label="Documentation"]',
      'nav[aria-label*="idebar"]', '[class*="sidebar"]', '[class*="Sidebar"]', 'aside', 'nav'];
    let best = null, bestN = 0;
    for (const sel of sels) {
      for (const el of document.querySelectorAll(sel)) {
        if (el.closest('header, footer')) continue;
        const n = pageLinks(el);
        if (n > bestN) { best = el; bestN = n; }
      }
    }
    if (best) { tried.push(`best:${describe(best)}=${bestN}`); root = best; }
  }
  document.querySelectorAll('[data-hd-root]').forEach((e) => e.removeAttribute('data-hd-root'));
  if (root) root.setAttribute('data-hd-root', '1');
  return { ok: !!root, tried: tried.join(' | '), root: root ? describe(root) : null };
}

// ---- in-page: open collapsed groups ----------------------------------------
async function expandAll(page) {
  for (let round = 0; round < 12; round++) {
    const n = await page.evaluate(() => {
      const root = document.querySelector('[data-hd-root]');
      if (!root) return 0;
      let clicked = 0;
      root.querySelectorAll('details:not([open])').forEach((d) => { d.open = true; clicked++; });
      for (const b of root.querySelectorAll('[aria-expanded="false"]')) {
        if (b.tagName === 'A' && b.getAttribute('href') && !b.getAttribute('href').startsWith('#')) {
          // a link that also toggles: click its caret instead, if any
          const caret = b.parentElement && b.parentElement.querySelector('button[aria-expanded="false"]');
          if (caret && caret !== b) { caret.click(); clicked++; }
          continue;
        }
        b.click();
        clicked++;
      }
      return clicked;
    });
    if (!n) break;
    await page.waitForTimeout(250);
  }
}

// ---- in-page: read the tree -------------------------------------------------
function readTree() {
  const root = document.querySelector('[data-hd-root]');
  if (!root) return [];
  const text = (el) => (el.innerText || el.textContent || '').replace(/\s+/g, ' ').trim();
  const hasLinks = (el) => !!el.querySelector('a[href]');
  const isList = (el) => /^(UL|OL)$/.test(el.tagName) || !!el.querySelector('ul, ol');
  const hidden = (el) => {
    const cs = getComputedStyle(el);
    return cs.display === 'none' && !el.closest('details');
  };
  const clean = (s) => s.replace(/^\[[ \-x]?\]\s*/, '').replace(/\s*(↗|↙|›|»|→|NEW|New|BETA|Beta|🔬)\s*$/, '').trim();

  function walk(node) {
    const out = [];
    const kids = [...node.children].filter((c) => !/^(SCRIPT|STYLE|SVG|TEMPLATE|BUTTON)$/.test(c.tagName) || c.tagName === 'BUTTON' && text(c));
    let label = null;
    for (let i = 0; i < kids.length; i++) {
      const c = kids[i];
      if (hidden(c) && !c.querySelector('[data-hd-keep]')) { /* skip hidden noise */ }
      const later = kids.slice(i + 1);
      const laterHasList = later.some((s) => hasLinks(s) && isList(s));
      const t = text(c);
      // a plain heading-ish element followed by links
      if (!hasLinks(c) && t && t.length < 70 && later.some(hasLinks) && c.tagName !== 'LI') {
        label = { title: clean(t), children: [] };
        out.push(label);
        continue;
      }
      // a link (or wrapper around exactly one link) that heads a nested list
      const onlyLink = c.tagName === 'A' ? c : (!isList(c) && c.querySelectorAll('a[href]').length === 1 ? c.querySelector('a[href]') : null);
      if (onlyLink && laterHasList) {
        label = { title: clean(text(onlyLink) || t), href: onlyLink.href, children: [] };
        out.push(label);
        continue;
      }
      if (c.tagName === 'A' && (c.getAttribute('href') || '').startsWith('#')) continue;
      if (c.tagName === 'A' && c.getAttribute('href')) {
        const item = { title: clean(t), href: c.href };
        (label ? label.children : out).push(item);
        continue;
      }
      if (c.tagName === 'SUMMARY') {
        const a = c.querySelector('a[href]');
        label = { title: clean(t), children: [] };
        if (a) label.href = a.href;
        out.push(label);
        continue;
      }
      if (hasLinks(c)) {
        const sub = walk(c);
        (label ? label.children : out).push(...sub);
      }
    }
    // drop empty groups, unwrap groups that only hold one group
    return out.filter((x) => x.href || (x.children && x.children.length));
  }
  return walk(root);
}

function headerTabs(include) {
  const hdr = document.querySelector('header') || document.body;
  const seen = new Set();
  const out = [];
  for (const a of hdr.querySelectorAll('a[href]')) {
    const u = a.href.replace(/[?#].*$/, '');
    const t = (a.innerText || '').replace(/\s+/g, ' ').trim();
    if (!t || t.length > 40 || seen.has(u)) continue;
    if (!include.some((p) => u.startsWith(p))) continue;
    seen.add(u);
    out.push({ title: t, href: u });
  }
  return out;
}

async function scrapeSidebar(page, url, rootSel) {
  await open(page, url);
  const found = await page.evaluate(findRoot, rootSel || null);
  if (!found.ok) {
    console.log(`    ${url}: no sidebar (${found.tried})`);
    return { tree: [], root: null };
  }
  await expandAll(page);
  const tree = await page.evaluate(readTree);
  console.log(`    ${url}: root ${found.root}, ${count(tree)} links  [${found.tried}]`);
  return { tree, root: found.root };
}

function signature(tree) {
  const urls = [];
  const walk = (xs) => xs.forEach((x) => { if (x.href) urls.push(x.href); if (x.children) walk(x.children); });
  walk(tree);
  return urls.slice(0, 8).join('|');
}

function count(tree) {
  let n = 0;
  const walk = (xs) => xs.forEach((x) => { if (x.href) n++; if (x.children) walk(x.children); });
  walk(tree);
  return n;
}

let failures = 0;
for (const [slug, src] of Object.entries(cfg)) {
  if (only.length && !only.includes(slug)) continue;
  if (src.enabled === false || !src.nav_start) continue;
  const page = await ctx.newPage();
  try {
    const include = src.nav_include || [src.site_base || src.nav_start];
    const first = await scrapeSidebar(page, src.nav_start, src.nav_root);
    let tabs = [];
    if (src.nav_tabs !== false) {
      await open(page, src.nav_start);
      tabs = await page.evaluate(headerTabs, include);
    }
    const result = { slug, start: src.nav_start, scraped: new Date().toISOString(), tabs: [] };
    const seen = new Set();
    if (tabs.length > 1) {
      for (const tab of tabs) {
        const r = await scrapeSidebar(page, tab.href, src.nav_root);
        const sig = signature(r.tree);
        if (!r.tree.length || seen.has(sig)) continue;
        seen.add(sig);
        result.tabs.push({ title: tab.title, href: tab.href, items: r.tree });
      }
    }
    if (!result.tabs.length) result.tabs.push({ title: src.name, href: src.nav_start, items: first.tree });
    const total = result.tabs.reduce((n, t) => n + count(t.items), 0);
    if (total < 3) throw new Error(`only ${total} links found`);
    const dir = path.join(ROOT, 'mirror', slug);
    fs.mkdirSync(dir, { recursive: true });
    fs.writeFileSync(path.join(dir, '_nav.json'), JSON.stringify(result, null, 1) + '\n');
    console.log(`ok  ${slug}: ${result.tabs.length} tab(s), ${total} links`);
  } catch (e) {
    failures++;
    console.log(`x   ${slug}: ${String(e).slice(0, 200)} (keeping previous _nav.json)`);
  } finally {
    await page.close();
  }
}
await browser.close();
process.exit(0);
