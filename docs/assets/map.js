// Карта сборника: клик по точке или по строке списка открывает карточку рассказа
(function () {
  var wrap = document.querySelector('.mapwrap');
  if (!wrap) return;
  wrap.classList.add('js');
  var box = document.getElementById('mapbox');
  var cards = document.getElementById('mcards');
  var cur = null;
  function all(sel) { return Array.prototype.slice.call(document.querySelectorAll(sel)); }
  function mark(cls, slug, on) {
    all('.pin[data-s="' + slug + '"], .rt[data-s="' + slug + '"], .mlist a[data-s="' + slug + '"]')
      .forEach(function (el) { el.classList.toggle(cls, on); });
  }
  function pinOf(slug) { return document.querySelector('.pin[data-s="' + slug + '"]'); }
  function select(slug, scroll) {
    var card = document.getElementById(slug);
    if (!card || !card.classList.contains('mc')) return;
    if (cur) { document.getElementById(cur).classList.remove('open'); mark('sel', cur, false); }
    cur = slug;
    card.classList.add('open');
    cards.classList.add('has');
    mark('sel', slug, true);
    var pin = pinOf(slug);
    if (pin && pin.parentNode) pin.parentNode.appendChild(pin); // поверх соседних точек
    if (history.replaceState) history.replaceState(null, '', '#' + slug);
    // на узком экране карта прокручивается вбок: подвинуть к точке
    if (pin && box.scrollWidth > box.clientWidth) {
      var r = pin.getBoundingClientRect(), b = box.getBoundingClientRect();
      box.scrollLeft += (r.left + r.width / 2) - (b.left + b.width / 2);
    }
    if (scroll) {
      var narrow = window.matchMedia && matchMedia('(max-width: 860px)').matches;
      (narrow ? card : wrap).scrollIntoView({ behavior: 'smooth', block: 'start' });
    }
  }
  function close() {
    if (!cur) return;
    document.getElementById(cur).classList.remove('open');
    mark('sel', cur, false);
    cards.classList.remove('has');
    cur = null;
    if (history.replaceState) history.replaceState(null, '', location.pathname);
  }
  all('.pin').forEach(function (a) {
    a.addEventListener('click', function (e) { e.preventDefault(); select(a.dataset.s, false); });
    a.addEventListener('mouseenter', function () { mark('on', a.dataset.s, true); });
    a.addEventListener('mouseleave', function () { mark('on', a.dataset.s, false); });
  });
  all('.mlist a').forEach(function (a) {
    a.addEventListener('click', function (e) { e.preventDefault(); select(a.dataset.s, true); });
    a.addEventListener('mouseenter', function () { mark('on', a.dataset.s, true); });
    a.addEventListener('mouseleave', function () { mark('on', a.dataset.s, false); });
  });
  all('.mc .mx').forEach(function (b) { b.addEventListener('click', close); });
  document.addEventListener('keydown', function (e) { if (e.key === 'Escape') close(); });
  var h = decodeURIComponent(location.hash.slice(1));
  if (h) {
    // браузер уже прыгнул к якорю-карточке: вернуть к началу страницы (на телефоне — к карте)
    var go = function () {
      select(h, false);
      var narrow = window.matchMedia && matchMedia('(max-width: 860px)').matches;
      if (narrow) wrap.scrollIntoView({ block: 'start' }); else window.scrollTo(0, 0);
    };
    go();
    window.addEventListener('load', function () { setTimeout(go, 30); });
  }
})();
