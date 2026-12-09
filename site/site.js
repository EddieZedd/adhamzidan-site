// Phone menu
(function () {
  var btn = document.querySelector('.menu-btn');
  var nav = document.getElementById('site-nav');
  if (btn && nav) {
    btn.addEventListener('click', function () {
      var open = nav.classList.toggle('open');
      btn.setAttribute('aria-expanded', open ? 'true' : 'false');
    });
  }
})();

// Discography: filters, and tap-to-see-role on touch screens
(function () {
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
})();
