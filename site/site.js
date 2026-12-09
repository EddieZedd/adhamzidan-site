// Page set-up (runs on first load and after every in-site page change)
function azInit() {
  // Phone menu
  var btn = document.querySelector('.menu-btn');
  var nav = document.getElementById('site-nav');
  if (btn && nav) {
    btn.addEventListener('click', function () {
      var open = nav.classList.toggle('open');
      btn.setAttribute('aria-expanded', open ? 'true' : 'false');
    });
  }

  // Discography: filters, and tap-to-see-role on touch screens
  var grid = document.querySelector('.disco-grid');
  if (!grid) return;
  var recs = Array.prototype.slice.call(grid.querySelectorAll('.rec'));
  var count = document.querySelector('.count');
  document.querySelectorAll('.filter').forEach(function (b) {
    b.addEventListener('click', function () {
      var f = b.getAttribute('data-f');
      document.querySelectorAll('.filter').forEach(function (x) { x.classList.toggle('on', x === b); });
      var n = 0;
      recs.forEach(function (r) {
        var c = r.getAttribute('data-cat');
        var show = f === 'all' || c === f || (f === 'music' && c === 'both');
        r.hidden = !show; if (show) n++;
      });
      if (count) count.textContent = n;
    });
  });
  var touch = window.matchMedia('(hover: none)');
  recs.forEach(function (r) {
    r.addEventListener('click', function (e) {
      if (!touch.matches) return;
      var cv = r.querySelector('.cv');
      if (!cv.classList.contains('show')) {
        e.preventDefault();
        grid.querySelectorAll('.cv.show').forEach(function (x) { x.classList.remove('show'); });
        cv.classList.add('show');
      }
    });
  });
}
azInit();

// Change pages inside the site without reloading, so anything playing keeps playing.
// Elements marked data-keep (such as a music player) stay in place across pages.
(function () {
  if (!window.fetch || !window.history || !history.pushState || !window.DOMParser) return;
  var busy = false;

  function isInternal(a) {
    if (!a || a.target === '_blank' || a.hasAttribute('download')) return false;
    var href = a.getAttribute('href');
    if (!href || href.charAt(0) === '#' || /^(mailto|tel):/i.test(href)) return false;
    var u = new URL(a.href, location.href);
    if (u.origin !== location.origin) return false;
    if (/\.(pdf|jpe?g|png|webp|gif|mp3|wav|zip)$/i.test(u.pathname)) return false;
    return true;
  }

  function swap(doc, url, push) {
    document.title = doc.title;
    var d = doc.querySelector('meta[name="description"]');
    var here = document.querySelector('meta[name="description"]');
    if (d && here) here.setAttribute('content', d.getAttribute('content'));
    Array.prototype.slice.call(document.body.children).forEach(function (el) {
      if (!el.hasAttribute('data-keep') && el.tagName !== 'SCRIPT') el.remove();
    });
    var first = document.body.firstChild;
    Array.prototype.slice.call(doc.body.children).forEach(function (el) {
      if (el.tagName === 'SCRIPT' || el.hasAttribute('data-keep')) return;
      document.body.insertBefore(document.importNode(el, true), first);
    });
    if (push) history.pushState({ az: 1 }, '', url);
    var u = new URL(url, location.href);
    var target = u.hash && document.getElementById(decodeURIComponent(u.hash.slice(1)));
    if (target) target.scrollIntoView(); else window.scrollTo(0, 0);
    azInit();
  }

  function go(url, push) {
    if (busy) return;
    busy = true;
    fetch(url, { credentials: 'same-origin' })
      .then(function (r) { if (!r.ok) throw new Error(r.status); return r.text(); })
      .then(function (html) { swap(new DOMParser().parseFromString(html, 'text/html'), url, push); })
      .catch(function () { location.href = url; })
      .then(function () { busy = false; });
  }

  document.addEventListener('click', function (e) {
    if (e.defaultPrevented || e.button !== 0 || e.metaKey || e.ctrlKey || e.shiftKey || e.altKey) return;
    var a = e.target.closest && e.target.closest('a');
    if (!isInternal(a)) return;
    var u = new URL(a.href, location.href);
    if (u.pathname === location.pathname && u.hash) return; // same-page anchor
    e.preventDefault();
    go(a.href, true);
  });

  history.replaceState({ az: 1 }, '', location.href);
  window.addEventListener('popstate', function (e) {
    if (e.state && e.state.az) go(location.href, false);
  });
})();
