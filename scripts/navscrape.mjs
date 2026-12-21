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
//
// Cache: _nav.json records `pages_key`, a hash of the mirrored page list. A
// harness whose page list is unchanged and whose sidebar was read less than
// NAV_MAX_AGE_DAYS (default 7) ago is not opened at all. A re-read that finds
// the same sidebar leaves _nav.json untouched until it is that old, so an
// unchanged site makes no commit. Slugs named on the command line, or
// NAV_FORCE=1, are always read.
import crypto from 'node:crypto';
import fs from 'node:fs';
import path from 'node:path';
import { chromium } from 'playwright';
import YAML from 'yaml';

const ROOT = path.resolve(path.dirname(new URL(import.meta.url).pathname), '..');
const cfg = YAML.parse(fs.readFileSync(path.join(ROOT, 'sources.yaml'), 'utf8')).harnesses;
const only = process.argv.slice(2);

// bump when readTree changes: every sidebar is read again once
const READER = 'tree-v3';
const MAX_AGE_MS = Number(process.env.NAV_MAX_AGE_DAYS || 7) * 86400e3;
const FORCE = !['', '0', 'false'].includes(process.env.NAV_FORCE || '');

// the browser starts only when some harness needs reading
let browser = null;
let ctx = null;
async function context() {
  if (!ctx) {
    browser = await chromium.launch({ channel: process.env.PW_CHANNEL || 'chrome' });
    ctx = await browser.newContext({
      viewport: { width: 1440, height: 1000 },
      userAgent:
        'Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/140.0 Safari/537.36',
    });
  }
  return ctx;
}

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
  // textContent, not innerText: keep the source casing (CSS may uppercase labels)
  const text = (el) => {
    // text nodes joined with spaces ("Planning" + "/plan" -> "Planning /plan"),
    // from the source (not innerText, which applies CSS uppercase)
    const parts = [];
    const w = document.createTreeWalker(el, NodeFilter.SHOW_TEXT);
    for (let n = w.nextNode(); n; n = w.nextNode()) {
      const p = n.parentElement;
      if (p && (p.closest('svg, style, script, [aria-hidden="true"]') && p !== el)) continue;
      if (n.nodeValue.trim()) parts.push(n.nodeValue.trim());
    }
    return parts.join(' ').replace(/\s+/g, ' ').trim();
  };
  const hasLinks = (el) => !!el.querySelector('a[href]');
  const isList = (el) => /^(UL|OL)$/.test(el.tagName) || !!el.querySelector('ul, ol');
  const keepHidden = document.documentElement.dataset.hdKeepHidden === '1';
  const hidden = (el) => {
    if (keepHidden) return false;   // sites that hide collapsed groups with CSS (just-the-docs)
    const cs = getComputedStyle(el);
    return cs.display === 'none' || cs.visibility === 'hidden';
  };
  const clean = (s) => s.replace(/^\[[ \-x]?\]\s*/, '').replace(/\s*(↗|↙|›|»|→|NEW|New|BETA|Beta|🔬)\s*$/, '').trim();

  const isListish = (el) => /^(UL|OL)$/.test(el.tagName) || !!el.querySelector('ul, ol') ||
    el.querySelectorAll('a[href]').length >= 2;
  const visibleKids = (node) => [...node.children].filter((c) =>
    !/^(SCRIPT|STYLE|SVG|TEMPLATE)$/.test(c.tagName) && !(c.tagName === 'BUTTON' && !text(c)) && !hidden(c));
  const linkOf = (el) => el.tagName === 'A' && el.getAttribute('href') ? el
    : (!isList(el) && el.querySelectorAll('a[href]').length === 1 ? el.querySelector('a[href]') : null);
  const item = (a) => ({ title: clean(text(a)), href: a.href });

  // Rules, in order, for each child of a sidebar element:
  //  1. a toggle that names its panel (aria-controls) -> group of that panel
  //  2. <summary>                                     -> group of the rest of <details>
  //  3. short text with a list right after it          -> group of that list only
  //  4. a lone link with a list right after it, in a small wrapper -> group with a page
  //  5. a link -> page;  anything else with links -> read inside it
  const walked = new WeakSet();
  function walk(node) {
    if (walked.has(node)) return [];
    walked.add(node);
    const out = [];
    const kids = visibleKids(node);
    const used = new Set();
    for (let i = 0; i < kids.length; i++) {
      const c = kids[i];
      if (used.has(c)) continue;
      const nextIdx = kids.findIndex((k, n) => n > i && !used.has(k) && hasLinks(k));
      const next = nextIdx >= 0 ? kids[nextIdx] : null;
      let immediate = next && nextIdx === i + 1 ? next : null;
      // a list that carries its own toggle/summary is its own group, not ours;
      // a toggle placed after the list it controls ("Show more") titles nothing
      if (immediate) {
        const tg = immediate.querySelector(':scope > [aria-controls], :scope > summary, :scope > details > summary, :scope > * > [aria-controls]');
        const panel = tg && tg.getAttribute('aria-controls') && document.getElementById(tg.getAttribute('aria-controls'));
        const trailing = panel && (tg.compareDocumentPosition(panel) & Node.DOCUMENT_POSITION_PRECEDING);
        if (tg && !trailing) immediate = null;
      }

      const ctl = c.matches('[aria-controls]') ? c : c.querySelector(':scope > [aria-controls], :scope > * > [aria-controls]');
      if (ctl) {
        const tgt = document.getElementById(ctl.getAttribute('aria-controls'));
        if (tgt && node.contains(tgt) && !c.contains(tgt) && !tgt.contains(c) && !walked.has(tgt) && hasLinks(tgt)) {
          const a = linkOf(c);
          const g = { title: clean(text(c) || text(ctl)), children: walk(tgt) };
          if (a && (a.getAttribute('href') || '')[0] !== '#') g.href = a.href;
          kids.forEach((k) => { if (k === tgt || k.contains(tgt)) used.add(k); });
          if (g.children.length || g.href) out.push(g);
          continue;
        }
      }
      if (c.tagName === 'SUMMARY') {
        const a = c.querySelector('a[href]');
        const g = { title: clean(text(c)), children: [] };
        if (a) g.href = a.href;
        kids.slice(i + 1).forEach((k) => { used.add(k); g.children.push(...walk(k)); });
        out.push(g);
        break;
      }
      const t = text(c);
      if (!hasLinks(c) && t && t.length < 70 && c.tagName !== 'LI' && immediate && isListish(immediate)) {
        out.push({ title: clean(t), children: walk(immediate) });
        used.add(immediate);
        continue;
      }
      const a = linkOf(c);
      const linkKids = kids.filter(hasLinks).length;
      if (a && clean(text(a)) && immediate && isList(immediate) && linkKids <= 3 && (a.getAttribute('href') || '')[0] !== '#') {
        out.push({ title: clean(text(a) || t), href: a.href, children: walk(immediate) });
        used.add(immediate);
        continue;
      }
      if (c.tagName === 'A') {
        if ((c.getAttribute('href') || '').startsWith('#') || !c.getAttribute('href') || !clean(text(c))) continue;
        out.push(item(c));
        continue;
      }
      if (hasLinks(c)) out.push(...walk(c));
    }
    // untitled groups and headings that only hold one group are not levels of their own
    const flat = [];
    for (const x of out) {
      if (x.children && (!x.title || (!x.href && x.children.length === 1 && x.children[0].children))) flat.push(...x.children);
      else flat.push(x);
    }
    return flat.filter((x) => x.href || (x.children && x.children.length));
  }
  return walk(root);
}

// The highlighted item in the page's top bars (the current tab), plus the
// texts of its siblings in order (the tab list), for naming and ordering tabs.
function activeTab(tabSel) {
  const root = document.querySelector('[data-hd-root]');
  const els = [...document.querySelectorAll(tabSel || 'a, button, [role="tab"]')].filter((e) => {
    const r = e.getBoundingClientRect();
    const t = (e.innerText || '').replace(/\s+/g, ' ').trim();
    return (tabSel || r.top >= 0 && r.top < 180) && r.height > 0 && r.width > 0 && t && t.length < 40 && (tabSel || !(root && root.contains(e)));
  });
  const txt = (e) => (e.innerText || '').replace(/\s+/g, ' ').trim();
  const marked = els.filter((e) =>
    ['page', 'true', 'location'].includes(e.getAttribute('aria-current')) ||
    e.getAttribute('aria-selected') === 'true' || e.hasAttribute('data-active') && e.getAttribute('data-active') !== 'false' ||
    e.getAttribute('data-state') === 'active' || /(^|[\s_-])(active|current|selected|is-active)([\s_-]|$)/i.test(typeof e.className === 'string' ? e.className : ''));
  const sig = (e) => { const cs = getComputedStyle(e); return [cs.fontWeight, cs.borderBottomWidth, cs.backgroundColor, cs.color].join('|'); };
  let active = null;
  // a tab row: visible items near the active one that share a CSS class with it
  const classes = (e) => (typeof e.className === 'string' ? e.className.split(/\s+/) : []).filter((c) => c && !/^(active|current|selected|is-active|group|flex|link)$/i.test(c));
  const rowOf = (e) => {
    const box = e.parentElement && e.parentElement.parentElement && e.parentElement.parentElement.parentElement || document.body;
    const mine = new Set(classes(e));
    if (tabSel) return els;
    const same = [...box.querySelectorAll('a, button, [role="tab"]')].filter((x) => els.includes(x) && classes(x).some((c) => mine.has(c)));
    if (same.length >= 3) return same;
    // unclassed links: siblings of the same kind under the same parent
    const p = e.parentElement && e.parentElement.parentElement;
    return p ? [...p.querySelectorAll(e.tagName)].filter((x) => els.includes(x)) : [e];
  };
  // prefer an explicitly marked item that sits in such a row
  for (const e of marked) {
    if (e.querySelector('img, svg') && !txt(e)) continue;
    if (rowOf(e).length >= 3) { active = e; break; }
  }
  if (!active) {
    // otherwise the one item styled differently from the rest of its row
    const seen = new Set();
    for (const e of els) {
      if (seen.has(e)) continue;
      const row = rowOf(e);
      row.forEach((x) => seen.add(x));
      if (row.length < 3) continue;
      const counts = {};
      row.forEach((e) => { const k = sig(e); counts[k] = (counts[k] || 0) + 1; });
      const odd = row.filter((e) => counts[sig(e)] === 1);
      if (odd.length === 1) { active = odd[0]; break; }
      if (odd.length > 1) {
        // several stand out: the current tab is the boldest or underlined one
        const score = (e) => { const cs = getComputedStyle(e); return parseInt(cs.fontWeight, 10) + 1000 * (parseFloat(cs.borderBottomWidth) > 0) + 1000 * !!e.querySelector('[class*="border-b"], [class*="underline"]'); };
        const ranked = odd.slice().sort((a, b) => score(b) - score(a));
        if (score(ranked[0]) > score(ranked[1])) { active = ranked[0]; break; }
      }
    }
  }
  if (!active && tabSel) {
    // a given tab row with no marked item (e.g. just two links): the link whose
    // address is the longest start of this page's address
    const here = location.origin + location.pathname.replace(/\/$/, '');
    let best = -1;
    for (const e of els) {
      const h = (e.href || '').split(/[?#]/)[0].replace(/\/$/, '');
      if (h && (here === h || here.startsWith(h + '/')) && h.length > best) { best = h.length; active = e; }
    }
  }
  if (!active) return { title: null, row: [] };
  return { title: txt(active), row: rowOf(active).map(txt) };
}

async function scrapeSidebar(page, url, rootSel, tabSel, keepHidden) {
  await open(page, url);
  const found = await page.evaluate(findRoot, rootSel || null);
  if (!found.ok) {
    console.log(`    ${url}: no sidebar (${found.tried})`);
    return { tree: [], root: null };
  }
  await expandAll(page);
  if (keepHidden) await page.evaluate(() => { document.documentElement.dataset.hdKeepHidden = '1'; });
  const tab = await page.evaluate(activeTab, tabSel || null);
  // a tab switch drawn inside the sidebar (fx's "fx / libfx") is not part of the tree
  if (tabSel) await page.evaluate((sel) => document.querySelectorAll(sel).forEach((e) => e.remove()), tabSel);
  const tree = await page.evaluate(readTree);
  console.log(`    ${url}: root ${found.root}, ${count(tree)} links, tab ${JSON.stringify(tab.title)}  [${found.tried}]`);
  return { tree, root: found.root, tab };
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

const normUrl = (u) => u.replace(/[?#].*$/, '').replace(/\/index(\.html?|\.md)?$/, '').replace(/\.(html?|md|mdx)$/, '').replace(/\/$/, '');

// Official URLs of the pages we mirror, in manifest order.
function mirroredUrls(slug, src) {
  const man = path.join(ROOT, 'mirror', slug, '_manifest.json');
  if (!fs.existsSync(man)) return [];
  const m = JSON.parse(fs.readFileSync(man, 'utf8'));
  const base = (src.site_base || '').replace(/\/$/, '');
  return m.files.filter((f) => !f.tab).map((f) => {
    if (m.type === 'llms') return f.url.replace(/\.md$/, '');
    const stem = f.path.replace(/\.(md|mdx|markdown)$/, '').replace(/(^|\/)(index|README)$/i, '');
    return base + (stem ? '/' + stem : '') + (/aider\.chat/.test(base) && stem ? '.html' : '');
  });
}

// share of links that lead to another host than the docs start page's
function offSite(hrefs, start) {
  const host = new URL(start).host;
  let off = 0;
  for (const h of hrefs) { try { if (new URL(h).host !== host) off++; } catch { off++; } }
  return hrefs.size ? off / hrefs.size : 0;
}

function hrefsOf(tree) {
  const out = new Set();
  const walk = (xs) => xs.forEach((x) => { if (x.href) out.add(normUrl(x.href)); if (x.children) walk(x.children); });
  walk(tree);
  return out;
}

const MAX_VISITS = 40;

// Top-level entries of a sidebar: equal keys mean the same sidebar, opened
// differently on different pages (e.g. just-the-docs shows only one branch).
function topKey(tree) {
  return tree.map((x) => x.title + (x.children ? '/' : '')).join('|');
}

function mergeTrees(a, b) {
  const out = a.map((x) => ({ ...x }));
  const nh = (u) => (u ? normUrl(u) : '');
  const find = (x) => out.find((y) => y.title === x.title && (nh(y.href) === nh(x.href) || !y.href || !x.href));
  for (const x of b) {
    const y = find(x);
    if (!y) { out.push(x); continue; }
    if (x.children) y.children = mergeTrees(y.children || [], x.children);
  }
  return out;
}
function readNav(slug) {
  try {
    return JSON.parse(fs.readFileSync(path.join(ROOT, 'mirror', slug, '_nav.json'), 'utf8'));
  } catch {
    return null;
  }
}

for (const [slug, src] of Object.entries(cfg)) {
  if (only.length && !only.includes(slug)) continue;
  if (src.enabled === false || !src.nav_start) continue;
  if (src.summary) continue;   // an mdBook: sync.py reads its SUMMARY.md sidebar
  let pages = [];
  try { pages = mirroredUrls(slug, src); } catch (e) { console.log(`!   ${slug}: unreadable manifest (${e})`); }
  const pagesKey = crypto.createHash('sha256')
    .update(READER + ' ' + JSON.stringify([src.nav_start, src.nav_root || '', src.nav_mode || '', src.nav_tab_selector || '', ...pages.map(normUrl).sort()]))
    .digest('hex').slice(0, 16);
  const prev = readNav(slug);
  const age = prev && prev.scraped ? Date.now() - Date.parse(prev.scraped) : Infinity;
  if (prev && prev.pages_key === pagesKey && age < MAX_AGE_MS && !FORCE && !only.length) {
    console.log(`ok  ${slug}: cached (page list unchanged, read ${Math.round(age / 3600e3)}h ago)`);
    continue;
  }
  const page = await (await context()).newPage();
  const t0 = Date.now();
  try {
    const covered = new Set();
    const tabs = [];
    let tabRow = [];
    let visits = 0;
    let next = src.nav_start;
    while (next && visits < MAX_VISITS) {
      visits++;
      covered.add(normUrl(next));
      const r = await scrapeSidebar(page, next, src.nav_root, src.nav_tab_selector, !!src.nav_keep_hidden);
      if (r.tree.length) {
        const hrefs = hrefsOf(r.tree);
        const fresh = [...hrefs].filter((h) => !covered.has(h)).length;
        const key = topKey(r.tree);
        const single = src.nav_mode === 'single';
        const hsig = [...hrefs].sort().join('|');
        const same = single ? tabs[0] : tabs.find((t) => (r.tab.title && t.title === r.tab.title) || t.hsig === hsig) || (!r.tab.title && tabs.find((t) => t.key === key));
        if (r.tab.row && r.tab.row.length > tabRow.length) tabRow = r.tab.row;
        if (same && single && r.tree.length > same.items.length) {
          // this page shows more of the sidebar: use its order, merge the rest in
          same.items = mergeTrees(r.tree, same.items);
        } else if (same) {
          same.items = mergeTrees(same.items, r.tree);
          // keep the name that is really in the site's tab row
          if (r.tab.title && !tabRow.includes(same.title) && tabRow.includes(r.tab.title)) same.title = r.tab.title;
        } else if (tabs.length && !r.tab.title && offSite(hrefs, src.nav_start) > 0.5) {
          // a page that now shows another site's sidebar and no docs tab (e.g. a help centre)
          console.log(`    skipped: most of its ${hrefs.size} links lead off the docs site`);
        } else if (tabs.length === 0 || fresh > 0) {
          const title = r.tab.title || (r.tree[0] && !r.tree[0].href && r.tree[0].title) || src.name;
          tabs.push({ title, href: next, items: r.tree, key, hsig });
          if (r.tab.row && r.tab.row.length > tabRow.length) tabRow = r.tab.row;
        }
        hrefs.forEach((h) => covered.add(h));
      }
      next = pages.find((u) => !covered.has(normUrl(u)));
    }
    if (!tabs.length) throw new Error('no sidebar found');
    // a "sidebar" that is really the tab row (flat links named like the tabs) is dropped
    const names = new Set([...tabs.map((t) => t.title), ...tabRow]);
    for (let k = tabs.length - 1; k >= 0 && tabs.length > 1; k--) {
      const leaves = tabs[k].items.filter((x) => !x.children);
      const hits = leaves.filter((x) => names.has(x.title)).length;
      if (leaves.length === tabs[k].items.length && hits >= Math.max(2, leaves.length * 0.6)) tabs.splice(k, 1);
    }
    // order tabs as the site's tab row does
    if (tabRow.length) tabs.sort((a, b) => {
      const ia = tabRow.indexOf(a.title), ib = tabRow.indexOf(b.title);
      return (ia < 0 ? 999 : ia) - (ib < 0 ? 999 : ib);
    });
    // a single sidebar keeps the harness name as its tab title
    if (tabs.length === 1) tabs[0].title = src.name;
    const result = { slug, start: src.nav_start, scraped: new Date().toISOString(), pages_key: pagesKey,
      tabs: tabs.map(({ key, hsig, ...t }) => t) };
    const total = result.tabs.reduce((n, t) => n + count(t.items), 0);
    if (total < 3) throw new Error(`only ${total} links found`);
    const same = prev && prev.pages_key === pagesKey && prev.start === result.start &&
      JSON.stringify(prev.tabs) === JSON.stringify(result.tabs);
    if (same && age < MAX_AGE_MS) {
      console.log(`ok  ${slug}: sidebar unchanged (${Math.round((Date.now() - t0) / 1000)}s)`);
      continue;
    }
    const dir = path.join(ROOT, 'mirror', slug);
    fs.mkdirSync(dir, { recursive: true });
    fs.writeFileSync(path.join(dir, '_nav.json'), JSON.stringify(result, null, 1) + '\n');
    const uncovered = pages.filter((u) => !covered.has(normUrl(u))).length;
    console.log(`ok  ${slug}: ${result.tabs.length} tab(s) [${result.tabs.map((t) => t.title).join(', ')}], ${total} links, ${visits} pages visited, ${uncovered} mirrored pages in no sidebar, ${Math.round((Date.now() - t0) / 1000)}s`);
  } catch (e) {
    console.log(`x   ${slug}: ${String(e).slice(0, 200)} (keeping previous _nav.json)`);
  } finally {
    await page.close();
  }
}
if (browser) await browser.close();
process.exit(0);
