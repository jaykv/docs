// The harness bar hides while you scroll down and comes back as soon as you
// scroll up (or reach the top, or tab into it). The current tab is kept in view.
(function () {
  var bar = document.querySelector('[data-hb]');
  if (!bar) return;
  var root = document.documentElement;
  var last = window.scrollY, ticking = false;
  function show(on) { root.classList.toggle('hb-hidden', !on); }
  function onScroll() {
    var y = window.scrollY, h = bar.offsetHeight;
    if (y < h * 2) show(true);
    else if (y > last + 6) show(false);
    else if (y < last - 6) show(true);
    last = y; ticking = false;
  }
  window.addEventListener('scroll', function () {
    if (!ticking) { ticking = true; requestAnimationFrame(onScroll); }
  }, { passive: true });
  bar.addEventListener('focusin', function () { show(true); });
  // a jump to an anchor shouldn't leave the bar covering the heading
  window.addEventListener('hashchange', function () { last = window.scrollY; });
  var cur = bar.querySelector('[aria-current="page"]');
  var tabs = bar.querySelector('.hb-tabs');
  if (cur && tabs && cur.offsetLeft + cur.offsetWidth > tabs.clientWidth) {
    tabs.scrollLeft = cur.offsetLeft - 40;
  }
})();

// Links that leave the mirror stay exactly as the docs have them. We only mark
// them (↗), and check once per site whether it answers from this network; a
// site that doesn't gets a dotted underline and a note, but keeps its link.
(function () {
  var sel = '.prose a[href^="http"], .md a[href^="http"], .mirror-note a[href^="http"], .foot a[href^="http"], .cl-main a[href^="http"]';
  var links = Array.prototype.filter.call(document.querySelectorAll(sel), function (a) {
    return a.host && a.host !== location.host;
  });
  if (!links.length) return;
  var byHost = {};
  links.forEach(function (a) {
    a.classList.add('ext');
    (byHost[a.host] = byHost[a.host] || []).push(a);
  });
  function mark(host, ok) {
    (byHost[host] || []).forEach(function (a) {
      a.classList.toggle('ext-down', !ok);
      a.classList.toggle('ext-up', ok);
      if (!a.dataset.hdTitled) {
        a.dataset.hdTitled = '1';
        a.title = (a.title ? a.title + ' · ' : '') + (ok ? 'Opens ' + host : host + " didn't answer from this network, so this link may not open");
      }
    });
  }
  var KEY = 'hd-reach:';
  function check(host) {
    var known = null;
    try { known = sessionStorage.getItem(KEY + host); } catch (e) {}
    if (known) return mark(host, known === 'up');
    var done = false;
    function finish(ok) {
      if (done) return; done = true;
      try { sessionStorage.setItem(KEY + host, ok ? 'up' : 'down'); } catch (e) {}
      mark(host, ok);
    }
    setTimeout(function () { finish(false); }, 5000);
    // any answer at all (even an error page) means the site is reachable
    fetch('https://' + host + '/favicon.ico', { mode: 'no-cors', cache: 'no-store', credentials: 'omit' })
      .then(function () { finish(true); }, function () { finish(false); });
  }
  var hosts = Object.keys(byHost).slice(0, 24);
  var go = function () { hosts.forEach(check); };
  if ('requestIdleCallback' in window) requestIdleCallback(go, { timeout: 3000 }); else setTimeout(go, 1200);
})();



// One light/dark switch for the whole site (every harness, changelogs, Learn).
// Until it is used, each docs site keeps its own default look.
(function () {
  var root = document.documentElement;
  function current() {
    if (root.dataset.theme === 'dark' || root.dataset.theme === 'light') return root.dataset.theme;
    return window.matchMedia && matchMedia('(prefers-color-scheme: dark)').matches ? 'dark' : 'light';
  }
  function apply(m) {
    root.dataset.theme = m;
    try { localStorage.setItem('hd-mode', m); } catch (e) {}
  }
  document.querySelectorAll('[data-hb-mode]').forEach(function (b) {
    b.addEventListener('click', function () { apply(current() === 'dark' ? 'light' : 'dark'); });
  });
  // pages without their own toggle: "t" switches too
  if (!document.querySelector('[data-mode]')) {
    document.addEventListener('keydown', function (e) {
      var t = e.target || {};
      if (e.key !== 't' || e.metaKey || e.ctrlKey || e.altKey || /input|textarea|select/i.test(t.tagName || '')) return;
      apply(current() === 'dark' ? 'light' : 'dark');
    });
  }
  // another tab switched: follow it
  window.addEventListener('storage', function (e) {
    if (e.key === 'hd-mode' && (e.newValue === 'light' || e.newValue === 'dark')) root.dataset.theme = e.newValue;
  });
})();
