(function () {
  var $ = function (s, r) { return (r || document).querySelector(s); };
  var $$ = function (s, r) { return [].slice.call((r || document).querySelectorAll(s)); };

  // Jump menu: go to the chosen version (on this page or another one)
  var jump = $('#jump');
  if (jump) {
    var syncJump = function (id) {
      var opt = $$('option', jump).filter(function (o) { return o.value.split('#')[1] === id; })[0];
      if (opt) jump.value = opt.value;
    };
    jump.addEventListener('change', function () { location.href = jump.value; });
  }

  // Sidebar filter
  var q = $('#vq'), list = $('#vlist');
  if (q && list) {
    q.addEventListener('input', function () {
      var v = q.value.trim().toLowerCase().replace(/^v/, '');
      $$('.vgroup', list).forEach(function (g) {
        var shown = 0;
        $$('li', g).forEach(function (li) {
          var a = li.firstElementChild;
          var hit = !v || a.dataset.v.toLowerCase().indexOf(v) >= 0 || a.textContent.toLowerCase().indexOf(v) >= 0;
          li.hidden = !hit; if (hit) shown++;
        });
        g.hidden = !shown;
        if (v) g.open = shown > 0;
      });
    });
    q.addEventListener('keydown', function (e) {
      if (e.key === 'Enter') { var a = $$('li:not([hidden]) a', list)[0]; if (a) location.href = a.href; }
    });
  }

  // Highlight the version being read, in the sidebar and the jump menu
  var vers = $$('.ver');
  var links = {};
  $$('#vlist a').forEach(function (a) { links[a.dataset.id] = a; });
  var current = null;
  function mark(id) {
    if (id === current) return;
    current = id;
    $$('#vlist a.current').forEach(function (a) { a.classList.remove('current'); });
    var a = links[id];
    if (a) {
      a.classList.add('current');
      var det = a.closest('details'); if (det && !det.open) det.open = true;
      var box = list.getBoundingClientRect(), r = a.getBoundingClientRect();
      if (r.top < box.top || r.bottom > box.bottom) a.scrollIntoView({ block: 'center' });
    }
    if (jump) syncJump(id);
  }
  if (vers.length && 'IntersectionObserver' in window) {
    var visible = {};
    var io = new IntersectionObserver(function (es) {
      es.forEach(function (e) { visible[e.target.id] = e.isIntersecting; });
      var first = vers.filter(function (v) { return visible[v.id]; })[0];
      if (first) mark(first.id);
    }, { rootMargin: '-70px 0px -60% 0px' });
    vers.forEach(function (v) { io.observe(v); });
  }
  if (location.hash) mark(location.hash.slice(1)); else if (vers[0]) mark(vers[0].id);
  window.addEventListener('hashchange', function () { if (location.hash) mark(location.hash.slice(1)); });

  // j / k: older / newer version
  document.addEventListener('keydown', function (e) {
    if (e.metaKey || e.ctrlKey || e.altKey) return;
    var t = e.target.tagName;
    if (t === 'INPUT' || t === 'SELECT' || t === 'TEXTAREA') return;
    if (e.key === '/') { e.preventDefault(); if (q) q.focus(); return; }
    if (e.key !== 'j' && e.key !== 'k') return;
    var el = current && document.getElementById(current);
    var nav = el && $(e.key === 'j' ? '.vnav .older' : '.vnav .newer', el);
    if (nav) { e.preventDefault(); location.href = nav.href; var id = nav.href.split('#')[1]; if (id && document.getElementById(id)) mark(id); }
  });
  // links that leave the mirror need the internet: mark them
  Array.prototype.forEach.call(document.querySelectorAll('.md a[href^="http"]'), function (a) {
    if (a.host === location.host) return;
    a.classList.add('ext');
    if (!a.title) a.title = 'Opens ' + a.host + ' (needs internet)';
  });
})();
