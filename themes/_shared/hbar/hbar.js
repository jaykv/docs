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
