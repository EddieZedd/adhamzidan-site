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

// Random tune from SoundCloud, started by the visitor's first click.
// Plays tracks from soundcloud.com/adhamzidan, never Katalog or the Khyam Allami interviews.
(function () {
  var PROFILE = 'https://soundcloud.com/adhamzidan';
  var NEVER = /katalog|كتالوج|khyam|allami/i;
  try { if (sessionStorage.getItem('az-music') === 'off') return; } catch (e) {}

  var bar, frame, widget, count = 0, played = {}, current = -1, stopped = false;

  function makeBar() {
    bar = document.createElement('div');
    bar.id = 'az-player';
    bar.setAttribute('data-keep', '');
    bar.setAttribute('role', 'region');
    bar.setAttribute('aria-label', 'Music player');
    bar.hidden = true;
    bar.innerHTML =
      '<span class="azp-note" aria-hidden="true">♫</span>' +
      '<a class="azp-title" target="_blank" rel="noopener" href="' + PROFILE + '"></a>' +
      '<button type="button" class="azp-btn azp-pause" aria-label="Pause">❚❚</button>' +
      '<button type="button" class="azp-btn azp-next" aria-label="Another track">↻</button>' +
      '<button type="button" class="azp-btn azp-stop" aria-label="Stop music">×</button>';
    document.body.appendChild(bar);
    frame = document.createElement('iframe');
    frame.className = 'azp-frame';
    frame.title = 'SoundCloud player';
    frame.setAttribute('allow', 'autoplay');
    frame.setAttribute('aria-hidden', 'true');
    frame.tabIndex = -1;
    frame.src = 'https://w.soundcloud.com/player/?url=' + encodeURIComponent(PROFILE) +
      '&auto_play=false&visual=false&show_comments=false&show_teaser=false&hide_related=true';
    bar.appendChild(frame);
    bar.querySelector('.azp-next').addEventListener('click', function (e) { e.stopPropagation(); pick(); });
    bar.querySelector('.azp-pause').addEventListener('click', function (e) {
      e.stopPropagation();
      widget && widget.isPaused(function (p) { p ? widget.play() : widget.pause(); });
    });
    bar.querySelector('.azp-stop').addEventListener('click', function (e) {
      e.stopPropagation();
      stopped = true;
      try { sessionStorage.setItem('az-music', 'off'); } catch (x) {}
      widget && widget.pause();
      bar.remove();
    });
  }

  function pick() {
    if (!widget || !count) return;
    var choices = [];
    for (var i = 0; i < count; i++) if (!played[i] && i !== current) choices.push(i);
    if (!choices.length) { played = {}; for (var j = 0; j < count; j++) if (j !== current) choices.push(j); }
    if (!choices.length) return;
    current = choices[Math.floor(Math.random() * choices.length)];
    played[current] = true;
    widget.skip(current);
  }

  function start() {
    makeBar();
    var api = document.createElement('script');
    api.src = 'https://w.soundcloud.com/player/api.js';
    api.onload = function () {
      widget = SC.Widget(frame);
      var E = SC.Widget.Events;
      widget.bind(E.READY, function () {
        widget.getSounds(function (s) { count = s.length; pick(); });
      });
      widget.bind(E.PLAY, function () {
        if (stopped) { widget.pause(); return; }
        widget.getCurrentSound(function (s) {
          if (!s) return;
          if (NEVER.test(s.title || '')) { pick(); return; }
          var a = bar.querySelector('.azp-title');
          var who = s.user && s.user.username ? s.user.username : '';
          a.textContent = s.title + (who && s.title.indexOf(who) < 0 ? ' | ' + who : '');
          if (s.permalink_url) a.href = s.permalink_url;
          bar.querySelector('.azp-pause').textContent = '❚❚';
          bar.hidden = false;
        });
      });
      widget.bind(E.PAUSE, function () { if (bar) bar.querySelector('.azp-pause').textContent = '▶'; });
      widget.bind(E.FINISH, pick);
    };
    document.head.appendChild(api);
  }

  // Start on the first click anywhere on the site
  function first(e) {
    if (e.target.closest && e.target.closest('iframe, .filter, .menu-btn')) return;
    document.removeEventListener('click', first, true);
    start();
  }
  document.addEventListener('click', first, true);

  // Pause when the visitor starts one of the players on the Radio page
  window.addEventListener('blur', function () {
    setTimeout(function () {
      var f = document.activeElement;
      if (widget && f && f.tagName === 'IFRAME' && f !== frame) widget.pause();
    }, 0);
  });
})();
