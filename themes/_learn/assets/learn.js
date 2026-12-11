// Progress for the Learn page: pages marked done anywhere on the site
// (localStorage "hd-done": {"<slug>/<page>/": time}) tick off here.
(function () {
  let done = {};
  try { done = JSON.parse(localStorage.getItem('hd-done') || '{}') || {}; } catch (e) {}
  document.querySelectorAll('.lh').forEach((sec) => {
    const items = Array.from(sec.querySelectorAll('li[data-href]'));
    let n = 0;
    items.forEach((li) => { if (done[li.dataset.href]) { li.classList.add('done'); n++; } });
    const path = Array.from(sec.querySelectorAll('.path li[data-href]'));
    const next = path.find((li) => !done[li.dataset.href]);
    const cont = sec.querySelector('[data-continue]');
    if (cont) {
      if (next && path.indexOf(next) > 0) { cont.href = next.querySelector('a').href; cont.textContent = 'Continue: ' + next.textContent.trim() + ' →'; }
      else if (!next && path.length) cont.textContent = 'Path complete ✓ Start again →';
    }
    const pct = items.length ? Math.round((n / items.length) * 100) : 0;
    const bar = sec.querySelector('.lh-prog .bar i');
    if (bar) bar.style.width = pct + '%';
    const num = sec.querySelector('.lh-prog .num');
    if (num) num.textContent = n + ' / ' + items.length;
  });
  document.querySelectorAll('.cmp a[data-href]').forEach((a) => { if (done[a.dataset.href]) a.classList.add('is-done'); });
  const reset = document.querySelector('[data-reset]');
  if (reset) reset.addEventListener('click', () => {
    if (!reset.dataset.armed) { reset.dataset.armed = '1'; reset.textContent = 'Click again to clear all progress'; return; }
    try { localStorage.removeItem('hd-done'); } catch (e) {}
    location.reload();
  });
})();
