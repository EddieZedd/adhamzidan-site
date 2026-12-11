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
      if (count) count.textContent = document.documentElement.dir === 'rtl' ? String(n).replace(/[0-9]/g, function (d) { return '٠١٢٣٤٥٦٧٨٩'[d]; }) : n;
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
    // a page in another folder (e.g. switching language) loads normally, with its own styles
    var dir = function (p) { return p.replace(/[^\/]*$/, ''); };
    if (dir(u.pathname) !== dir(location.pathname)) return false;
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
// Picks from soundcloud.com/adhamzidan (own tracks and reposts), never Katalog, the Khyam Allami interview, or the DJ mixes (Painless Listening, dublab, Radio Bollwerk).
(function () {
  var SC_LIST = [
    'maurice-louca/sets/bar-y-fera',
    'maurice-louca/el-gawhara',
    'leguesswho/sets/asher-gamedze-with-another',
    'cookiesforthugs/sets/baskot-lel-baltageyya',
    'nancy-mounir/sets/nozhet-el-nofous-1',
    'mostakell/ayez-awsal-lekhfa',
    'kelabcairo/sets/f9if36s4f0sl',
    'akuphone/sets/the-green-dogs-of-dahshur',
    'landofkush/sets/sand-enigma',
    'clandestinequartet/sets/one-for-the-fossa-two-for-the',
    'youssraelhawary/sets/nooum-nasyeen',
    'nadahelshazly/sets/ahwar-1',
    'collapsingfaith/alvarius-b-wanted-man',
    'nawarecordings/sets/the-dwarfs-of-east-agouza-bes',
    'the-invisible-hands/sets/teslam',
    'todayistomorrow/sets/whats-to-want',
    'the-invisible-hands/sets/insect-dilemma-disallowed-b-w'
  ];
  var NEVER = /katalog|كتالوج|khyam|allami|painless listening|dublab|bollwerk/i;
  var bar, frame, widget, played = {}, entry = -1, stopped = false, cued = false;
  // Phones and tablets only let SoundCloud play when its own play button is tapped,
  // so there the player shows SoundCloud's player with a random record loaded, ready to tap.
  var PHONE = (window.matchMedia && window.matchMedia('(hover: none) and (pointer: coarse)').matches) || /[?&]phone=1\b/.test(location.search);
  var OPTS = '&auto_play=false&visual=false&show_comments=false&show_teaser=false&hide_related=true';

  function url(i) { return 'https://soundcloud.com/' + SC_LIST[i]; }
  function nextEntry() {
    var c = [];
    for (var i = 0; i < SC_LIST.length; i++) if (!played[i] && i !== entry) c.push(i);
    if (!c.length) { played = {}; for (var j = 0; j < SC_LIST.length; j++) if (j !== entry) c.push(j); }
    entry = c[Math.floor(Math.random() * c.length)];
    played[entry] = true;
    return entry;
  }

  // Once a track or album is loaded: play a random track from it
  function playLoaded() {
    widget.getSounds(function (s) {
      if (PHONE) {
        // On phones, never start or skip from code (that leaves the play button stuck).
        // For an album, reload it starting at a random track, then wait for the visitor's tap.
        if (s && s.length > 1 && !cued) {
          cued = true;
          widget.load(url(entry), { auto_play: false, visual: false, show_comments: false, show_teaser: false, hide_related: true,
            start_track: Math.floor(Math.random() * s.length), callback: function () { showCurrent(0); } });
        } else showCurrent(0);
        return;
      }
      if (s && s.length > 1) widget.skip(Math.floor(Math.random() * s.length));
      // skipping inside an album does not always start playback, so ask for it again
      setTimeout(function () { if (!stopped) widget.play(); }, 600);
    });
  }
  function another() {
    if (!widget || stopped) return;
    if (!PHONE) guard();
    cued = false;
    widget.load(url(nextEntry()), { auto_play: false, visual: false, show_comments: false, show_teaser: false, hide_related: true, callback: playLoaded });
  }

  function makeBar() {
    bar = document.createElement('div');
    bar.id = 'az-player';
    bar.setAttribute('data-keep', '');
    bar.setAttribute('role', 'region');
    bar.setAttribute('aria-label', 'Music player');
    bar.hidden = true;
    if (PHONE) bar.className = 'azp-phone';
    bar.innerHTML =
      '<span class="azp-note" aria-hidden="true">♫</span>' +
      '<a class="azp-title" target="_blank" rel="noopener" href="https://soundcloud.com/adhamzidan"></a>' +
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
    frame.src = 'https://w.soundcloud.com/player/?url=' + encodeURIComponent(url(nextEntry())) + OPTS;
    bar.appendChild(frame);
    bar.querySelector('.azp-next').addEventListener('click', function (e) { e.stopPropagation(); another(); });
    bar.querySelector('.azp-pause').addEventListener('click', function (e) {
      e.stopPropagation();
      widget && widget.isPaused(function (p) { p ? widget.play() : widget.pause(); });
    });
    bar.querySelector('.azp-stop').addEventListener('click', function (e) {
      e.stopPropagation();
      stopped = true;
      widget && widget.pause();
      bar.remove();
      document.body.style.paddingBottom = '';
    });
  }

  var watchdog = null, gotProgress = false;
  function guard() {
    // If nothing is actually heard within 8 seconds (blocked or unavailable track), try another one
    clearTimeout(watchdog);
    gotProgress = false;
    watchdog = setTimeout(function () {
      if (gotProgress || stopped) return;
      widget.play();
      watchdog = setTimeout(function () { if (!gotProgress && !stopped) another(); }, 5000);
    }, 4000);
  }
  function showCurrent(tries) {
    widget.getCurrentSound(function (s) {
      if (!s || !s.title) {
        if (tries < 8) setTimeout(function () { showCurrent(tries + 1); }, 400);
        return;
      }
      if (NEVER.test(s.title)) { another(); return; }
      var a = bar.querySelector('.azp-title');
      var who = s.user && s.user.username ? s.user.username : '';
      a.textContent = s.title + (who && s.title.indexOf(who) < 0 ? ' | ' + who : '');
      if (s.permalink_url) a.href = s.permalink_url;
      bar.querySelector('.azp-pause').textContent = '❚❚';
      bar.hidden = false;
      document.body.style.paddingBottom = '64px';
    });
  }

  function start() {
    makeBar();
    var api = document.createElement('script');
    api.src = 'https://w.soundcloud.com/player/api.js';
    api.onload = function () {
      widget = SC.Widget(frame);
      var E = SC.Widget.Events;
      widget.bind(E.READY, function () { if (!PHONE) guard(); playLoaded(); });
      widget.bind(E.PLAY, function () {
        if (stopped) { widget.pause(); return; }
        showCurrent(0);
      });
      widget.bind(E.PLAY_PROGRESS, function (e) { if (e && e.currentPosition > 0) gotProgress = true; });
      widget.bind(E.PAUSE, function () { if (bar) bar.querySelector('.azp-pause').textContent = '▶'; });
      widget.bind(E.FINISH, another);
      if (E.ERROR && !PHONE) widget.bind(E.ERROR, another);
    };
    document.head.appendChild(api);
  }

  // Start on the first click anywhere on the site
  function first(e) {
    if (e.target.closest && e.target.closest('.filter, .menu-btn')) return;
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
