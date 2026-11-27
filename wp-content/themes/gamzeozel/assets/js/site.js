(function () {
  // Medya sayfası: video kategori filtresi
  var bar = document.querySelector('[data-gz-filters]');
  var grid = document.querySelector('[data-gz-videos]');
  if (!bar || !grid) return;
  bar.addEventListener('click', function (e) {
    var btn = e.target.closest('button[data-cat]');
    if (!btn) return;
    var cat = btn.getAttribute('data-cat');
    bar.querySelectorAll('button').forEach(function (b) {
      b.setAttribute('aria-pressed', b === btn ? 'true' : 'false');
    });
    grid.querySelectorAll('.video-item').forEach(function (item) {
      var cats = (item.getAttribute('data-cats') || '').split(' ');
      item.hidden = !!cat && cats.indexOf(cat) === -1;
    });
  });
})();
