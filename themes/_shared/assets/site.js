// Shared behaviour for every harness site: per-site Pagefind search, copy
// buttons, tabs, TOC highlight, mobile menu, light/dark toggle.
(function () {
  const HD = window.HD || {};
  const $ = (s, r = document) => r.querySelector(s);
  const $$ = (s, r = document) => Array.from(r.querySelectorAll(s));

  // ---------- search (Pagefind: this harness, or every harness at once) ----------
  const modal = $('[data-search-modal]');
  const others = (HD.harnesses || []).filter((h) => h !== HD.slug);
  let scope = 'one';
  try { if (localStorage.getItem('hd-search-scope') === 'all' && others.length) scope = 'all'; } catch (e) {}
  let ui = null;
  let script = null;
  const abs = (u) => new URL(u, location.href).pathname;
  function makeUI(keep) {
    if (ui) { try { ui.destroy(); } catch (e) {} ui = null; }
    $('#pagefind-search').innerHTML = '';
    const all = scope === 'all';
    if (modal) modal.dataset.scope = scope;
    $$('[data-scope]').forEach((b) => b.setAttribute('aria-pressed', String(b.dataset.scope === scope)));
    try {
      ui = new window.PagefindUI({
        element: '#pagefind-search',
        bundlePath: abs(HD.pagefind),
        baseUrl: abs(HD.top || '/'),
        mergeIndex: all ? others.map((h) => ({ bundlePath: abs((HD.top || '/') + h + '/pagefind/') })) : [],
        showSubResults: true,
        showImages: false,
        resetStyles: false,
        autofocus: true,
        translations: { placeholder: all ? 'Search all harness docs' : 'Search ' + (HD.name || 'docs') },
        // in "all harnesses" mode, say which harness each result is from
        processResult: (r) => {
          if (all && r.meta && r.meta.harness && r.meta.title) r.meta.title = r.meta.harness + ' · ' + r.meta.title;
          return r;
        },
      });
      if (keep) {
        ui.triggerSearch(keep);
        const i = $('#pagefind-search input');
        if (i) { i.value = keep; i.focus(); }
      }
    } catch (e) { console.warn(e); }
  }
  function loadPagefind() {
    if (script) return script;
    script = new Promise((resolve) => {
      const css = document.createElement('link');
      css.rel = 'stylesheet';
      css.href = HD.pagefind + 'pagefind-ui.css';
      document.head.appendChild(css);
      const s = document.createElement('script');
      s.src = HD.pagefind + 'pagefind-ui.js';
      s.onload = () => { makeUI(); resolve(); };
      s.onerror = () => {
        $('#pagefind-search').innerHTML = '<p class="search-off">Search index not built (run pagefind).</p>';
        resolve();
      };
      document.head.appendChild(s);
    });
    return script;
  }
  $$('[data-scope]').forEach((b) => b.addEventListener('click', () => {
    if (b.dataset.scope === scope) return;
    scope = b.dataset.scope;
    try { localStorage.setItem('hd-search-scope', scope); } catch (e) {}
    const i = $('#pagefind-search input');
    if (window.PagefindUI) makeUI(i ? i.value : '');
  }));
  if (modal) modal.dataset.scope = scope;
  $$('[data-scope]').forEach((b) => b.setAttribute('aria-pressed', String(b.dataset.scope === scope)));
  // Alt+click a result in "all" search keeps working like any link; nothing else needed.
  function openSearch() {
    if (!modal) return;
    modal.hidden = false;
    document.documentElement.classList.add('search-open');
    loadPagefind().then(() => {
      const i = $('#pagefind-search input');
      if (i) setTimeout(() => i.focus(), 30);
    });
  }
  function closeSearch() {
    if (!modal) return;
    modal.hidden = true;
    document.documentElement.classList.remove('search-open');
  }
  $$('[data-search]').forEach((b) => b.addEventListener('click', openSearch));
  if (/[?&]q=/.test(location.search)) {
    // ?q=... opens search straight away (the landing page's search box sends you here)
    const q = new URLSearchParams(location.search).get('q') || '';
    if (new URLSearchParams(location.search).get('scope') === 'all' && others.length) scope = 'all';
    openSearch();
    loadPagefind().then(() => { if (q && ui) { ui.triggerSearch(q); const i = $('#pagefind-search input'); if (i) i.value = q; } });
  }
  $$('[data-search-close]').forEach((b) => b.addEventListener('click', closeSearch));
  document.addEventListener('keydown', (e) => {
    const typing = /input|textarea|select/i.test((e.target || {}).tagName || '');
    if ((e.key === 'k' && (e.metaKey || e.ctrlKey)) || (e.key === '/' && !typing)) {
      e.preventDefault();
      modal && modal.hidden ? openSearch() : closeSearch();
    } else if (e.key === 'Escape') closeSearch();
  });

  // ---------- light / dark ----------
  $$('[data-mode]').forEach((b) =>
    b.addEventListener('click', () => {
      const root = document.documentElement;
      const next = root.dataset.theme === 'dark' ? 'light' : 'dark';
      root.dataset.theme = next;
      try { localStorage.setItem('hd-mode', next); } catch (e) {}
      document.dispatchEvent(new CustomEvent('hd-mode', { detail: next }));
    }),
  );

  // ---------- mobile menu ----------
  $$('[data-menu]').forEach((b) =>
    b.addEventListener('click', () => document.documentElement.classList.toggle('menu-open')),
  );

  // keep the active sidebar link in view
  const active = $('.sidebar .active, .sidebar [aria-current="page"]');
  if (active && active.scrollIntoView) {
    // the scrolling box may be the sidebar or a wrapper inside it
    let sb = active.parentElement;
    while (sb && sb !== document.body && !(sb.scrollHeight > sb.clientHeight + 4 && /auto|scroll/.test(getComputedStyle(sb).overflowY))) sb = sb.parentElement;
    if (sb && sb !== document.body) {
      const r = active.getBoundingClientRect(), b = sb.getBoundingClientRect();
      const vb = Math.min(b.bottom, window.innerHeight);
      // just enough to bring it into view, like the originals do
      if (r.bottom > vb) sb.scrollTop += r.bottom - vb + 80;
      else if (r.top < b.top) sb.scrollTop -= b.top - r.top + 80;
    }
  }

  // ---------- code blocks: copy button + title bar ----------
  $$('.prose div.highlight').forEach((div) => {
    const pre = $('pre', div);
    if (!pre) return;
    const bar = document.createElement('div');
    bar.className = 'code-bar';
    const title = div.dataset.title || '';
    bar.innerHTML = `<span class="code-title">${title.replace(/</g, '&lt;')}</span>`;
    const btn = document.createElement('button');
    btn.type = 'button';
    btn.className = 'copy-btn';
    btn.setAttribute('aria-label', 'Copy code');
    btn.innerHTML = '<svg viewBox="0 0 24 24" width="15" height="15"><rect x="9" y="9" width="11" height="11" rx="2" fill="none" stroke="currentColor" stroke-width="2"/><path d="M5 15V5a2 2 0 0 1 2-2h10" fill="none" stroke="currentColor" stroke-width="2"/></svg><span>Copy</span>';
    btn.addEventListener('click', () => {
      const text = pre.innerText;
      (navigator.clipboard ? navigator.clipboard.writeText(text) : Promise.reject())
        .then(() => {
          btn.classList.add('copied');
          setTimeout(() => btn.classList.remove('copied'), 1200);
        })
        .catch(() => {});
    });
    bar.appendChild(btn);
    div.insertBefore(bar, div.firstChild);
    if (title) div.classList.add('has-title');
  });

  // ---------- TOC scroll spy ----------
  const tocLinks = $$('.toc a[href^="#"]');
  if (tocLinks.length && 'IntersectionObserver' in window) {
    const map = new Map();
    tocLinks.forEach((a) => {
      const el = document.getElementById(decodeURIComponent(a.hash.slice(1)));
      if (el) map.set(el, a);
    });
    let current = null;
    const setActive = (a) => {
      if (current === a) return;
      tocLinks.forEach((x) => x.classList.toggle('active', x === a));
      current = a;
    };
    const obs = new IntersectionObserver(
      (entries) => {
        const vis = entries.filter((e) => e.isIntersecting).sort((a, b) => a.boundingClientRect.top - b.boundingClientRect.top);
        if (vis.length) setActive(map.get(vis[0].target));
      },
      { rootMargin: '-80px 0px -70% 0px' },
    );
    map.forEach((_, el) => obs.observe(el));
    if (tocLinks[0]) setActive(tocLinks[0]);
  }

  // ---------- "Copy page": the page's Markdown, for pasting into an agent ----------
  $$('[data-copy-md]').forEach((b) => b.addEventListener('click', async () => {
    const label = b.querySelector('[data-copy-label]');
    const was = label ? label.textContent : '';
    const say = (t) => { if (label) { label.textContent = t; setTimeout(() => { label.textContent = was; }, 1600); } };
    try {
      const r = await fetch(b.dataset.copyMd);
      if (!r.ok) throw new Error(r.status);
      await navigator.clipboard.writeText(await r.text());
      say(was === was.toUpperCase() ? 'COPIED' : 'Copied');
    } catch (e) {
      location.href = b.dataset.copyMd;   // file:// or no clipboard: just show the Markdown
    }
  }));

  // ---------- the original page's address (footer): copy it ----------
  $$('[data-copy-text]').forEach((b) => b.addEventListener('click', () => {
    const t = b.dataset.copyText;
    const done = () => { const w = b.textContent; b.textContent = 'Copied'; setTimeout(() => { b.textContent = w; }, 1400); };
    if (navigator.clipboard) navigator.clipboard.writeText(t).then(done, () => {});
  }));

})();

// Tabs with the same label switch together across the page (pick "macOS" once).
(function () {
  const sets = Array.from(document.querySelectorAll('.prose .tabbed-set'));
  if (sets.length < 2) return;
  const labelOf = (input) => {
    const l = input.parentElement.querySelector('label[for="' + input.id + '"]');
    return l ? l.textContent.trim() : '';
  };
  let syncing = false;
  document.addEventListener('change', (e) => {
    const t = e.target;
    if (syncing || !t.matches || !t.matches('.tabbed-set > input[type="radio"]')) return;
    const want = labelOf(t);
    const keep = t.getBoundingClientRect().top;
    syncing = true;
    sets.forEach((set) => {
      if (set.contains(t)) return;
      Array.from(set.querySelectorAll(':scope > input[type="radio"]')).forEach((i) => {
        if (labelOf(i) === want) i.checked = true;
      });
    });
    syncing = false;
    // keep the clicked tab where it was on screen
    window.scrollBy(0, t.getBoundingClientRect().top - keep);
    try { localStorage.setItem('hd-tab', want); } catch (err) {}
  });
  // remember the last choice (e.g. your OS) across pages
  let saved = null;
  try { saved = localStorage.getItem('hd-tab'); } catch (err) {}
  if (saved) sets.forEach((set) => {
    Array.from(set.querySelectorAll(':scope > input[type="radio"]')).forEach((i) => {
      if (labelOf(i) === saved) i.checked = true;
    });
  });
})();

// ---------- learning: reading time, done marks, progress, shortcuts ----------
(function () {
  const HD = window.HD || {};
  const doc = document.querySelector('article.doc');
  if (!doc) return;
  const topPath = new URL(HD.top || '../', location.href).pathname;
  const keyOf = (href) => {
    try {
      let p = new URL(href, location.href).pathname;
      if (!p.startsWith(topPath)) return null;
      p = p.slice(topPath.length).replace(/index\.html$/, '');
      return p.endsWith('/') ? p : p + '/';
    } catch (e) { return null; }
  };
  const here = keyOf(location.href);
  const load = () => { try { return JSON.parse(localStorage.getItem('hd-done') || '{}') || {}; } catch (e) { return {}; } };
  const save = (d) => { try { localStorage.setItem('hd-done', JSON.stringify(d)); } catch (e) {} };
  let done = load();

  // reading time + done toggle under the title
  const prose = doc.querySelector('.prose');
  const words = prose ? (prose.innerText || '').split(/\s+/).filter(Boolean).length : 0;
  const mins = Math.max(1, Math.round(words / 230));
  const title = doc.querySelector('h1');
  const meta = document.createElement('div');
  meta.className = 'hd-meta';
  meta.setAttribute('data-pagefind-ignore', '');
  meta.innerHTML = '<span class="hd-time">' + mins + ' min read</span><button type="button" class="hd-done" aria-pressed="false" title="Mark this page as done (d)"></button>';
  if (title) title.insertAdjacentElement('afterend', meta);
  const btns = [meta.querySelector('.hd-done')];

  // the same toggle at the end of the page
  const end = document.createElement('div');
  end.className = 'hd-end';
  end.setAttribute('data-pagefind-ignore', '');
  end.innerHTML = '<button type="button" class="hd-done big" aria-pressed="false"></button>';
  doc.insertAdjacentElement('afterend', end);
  btns.push(end.querySelector('.hd-done'));

  const paint = () => {
    const on = !!done[here];
    btns.forEach((b, i) => {
      b.setAttribute('aria-pressed', on ? 'true' : 'false');
      b.textContent = on ? '✓ Done' : (i ? 'Mark as done ✓' : 'Mark as done');
    });
    document.querySelectorAll('.sidebar a[href]').forEach((a) => {
      const k = keyOf(a.href);
      a.classList.toggle('is-done', !!(k && done[k]));
    });
    // progress per top-level sidebar group
    document.querySelectorAll('.sidebar .nav-top').forEach((g) => {
      const links = Array.from(g.querySelectorAll('a[href]')).filter((a) => keyOf(a.href));
      const n = links.filter((a) => done[keyOf(a.href)]).length;
      let badge = g.querySelector(':scope > .hd-prog, :scope > details > summary .hd-prog');
      const label = g.querySelector(':scope > .nav-group-label, :scope > details > summary');
      if (!label || links.length < 2) return;
      if (!badge) { badge = document.createElement('span'); badge.className = 'hd-prog'; label.appendChild(badge); }
      badge.textContent = n ? n + '/' + links.length : '';
    });
  };
  const toggle = (val) => {
    done = load();
    if (val === undefined ? !done[here] : val) done[here] = Date.now(); else delete done[here];
    save(done);
    paint();
  };
  btns.forEach((b) => b.addEventListener('click', () => toggle()));
  paint();

  // reaching the end of the page after a real read marks it done
  const start = Date.now();
  if ('IntersectionObserver' in window) {
    const io = new IntersectionObserver((es) => {
      if (es.some((e) => e.isIntersecting) && Date.now() - start > Math.min(60, mins * 12) * 1000 && !load()[here]) {
        toggle(true);
        io.disconnect();
      }
    });
    io.observe(end);
  }

  // shortcuts
  const help = document.createElement('div');
  help.className = 'hd-help';
  help.hidden = true;
  help.innerHTML = '<div class="hd-help-in" role="dialog" aria-label="Keyboard shortcuts"><h2>Keyboard shortcuts</h2><dl>' +
    [['/', 'or Ctrl/⌘ K: search'], ['[', 'previous page'], [']', 'next page'], ['d', 'mark page as done'],
     ['t', 'light / dark'], ['c', 'copy page as Markdown'], ['h', 'this harness’s home'], ['l', 'Learn: where to start'], ['?', 'this help']]
      .map(([k, v]) => '<dt><kbd>' + k + '</kbd></dt><dd>' + v + '</dd>').join('') +
    '</dl><p>Press <kbd>Esc</kbd> to close.</p></div>';
  document.body.appendChild(help);
  help.addEventListener('click', (e) => { if (e.target === help) help.hidden = true; });
  const click = (sel) => { const el = document.querySelector(sel); if (el) el.click(); return !!el; };
  document.addEventListener('keydown', (e) => {
    if (e.metaKey || e.ctrlKey || e.altKey) return;
    const t = e.target || {};
    if (/input|textarea|select/i.test(t.tagName || '') || t.isContentEditable) return;
    if (document.documentElement.classList.contains('search-open')) return;
    const go = (sel) => { const a = document.querySelector(sel); if (a && a.href) location.href = a.href; };
    switch (e.key) {
      case '[': go('.pager-prev'); break;
      case ']': go('.pager-next'); break;
      case 'd': toggle(); break;
      case 't': click('[data-mode]'); break;
      case 'c': click('[data-copy-md]'); break;
      case 'h': go('.brand, .side-brand, .aider-logo'); break;
      case 'l': location.href = new URL('learn/#' + (HD.slug || ''), new URL(HD.top || '../', location.href)).href; break;
      case '?': help.hidden = !help.hidden; break;
      case 'Escape': help.hidden = true; return;
      default: return;
    }
    e.preventDefault();
  });
})();
