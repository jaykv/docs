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
      try { localStorage.setItem('hd-mode-' + HD.slug, next); } catch (e) {}
    }),
  );

  // ---------- mobile menu ----------
  $$('[data-menu]').forEach((b) =>
    b.addEventListener('click', () => document.documentElement.classList.toggle('menu-open')),
  );

  // keep the active sidebar link in view
  const active = $('.sidebar .active, .sidebar [aria-current="page"]');
  if (active && active.scrollIntoView) {
    const sb = $('.sidebar');
    const r = active.getBoundingClientRect();
    if (sb && r.top > window.innerHeight * 0.7) sb.scrollTop += r.top - window.innerHeight * 0.4;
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

  // ---------- links that leave the mirror need the internet ----------
  $$('.prose a[href^="http"]').forEach((a) => {
    if (a.host === location.host) return;
    a.classList.add('ext');
    if (!a.title) a.title = 'Opens ' + a.host + ' (needs internet)';
  });
})();
