/* Kiddushin — Vilna page viewer. Each line is placed at a fixed position and
   width (computed at build time) and its word spacing is stretched to fill
   that width, so every line starts and ends on the same word as the print. */
(function () {
  'use strict';
  var page = document.getElementById('page');
  var wrap = document.getElementById('wrap');
  var pick = document.getElementById('pick');
  var prevBtn = document.getElementById('prev');
  var nextBtn = document.getElementById('next');
  var meta = null, cur = null, doc = null, scale = 1, cache = {};

  function esc(s) { return s.replace(/&/g, '&amp;').replace(/</g, '&lt;').replace(/>/g, '&gt;'); }
  function runsHtml(runs) {
    return runs.map(function (r) {
      return r[0] === 'n' ? esc(r[1]) : '<span class="' + r[0] + '">' + esc(r[1]) + '</span>';
    }).join('');
  }
  function el(cls, html, st) {
    var e = document.createElement('div');
    e.className = cls;
    if (html != null) e.innerHTML = html;
    for (var k in st) e.style[k] = st[k];
    page.appendChild(e);
    return e;
  }

  function draw() {
    var g = meta.geom, PW = g.W + 2 * g.MX;
    page.innerHTML = '';
    page.style.width = PW + 'px';
    page.style.height = (doc.h + 20) + 'px';
    // running head
    var num = doc.daf + (doc.amud === 'a' ? '.' : ':');
    var title = doc.perek + ' פרק ' + doc.perekNum + ' ' + meta.masechta;
    el('hd', esc(title), { left: '0', width: PW + 'px', textAlign: 'center', top: '12px', fontSize: '34px' });
    var n = el('hd', esc(num), { top: '12px', fontSize: '34px' });
    n.style[doc.amud === 'a' ? 'left' : 'right'] = (g.MX + 4) + 'px';

    var fit = [];
    doc.lines.forEach(function (l) {
      var main = l.k === 'g';
      var h = main ? g.GP : g.P;
      var d = el('ln ' + l.k + (l.a === 'c' ? ' c' : ''), null, {
        left: (l.x + g.MX) + 'px', top: l.y + 'px', width: l.w + 'px',
        height: h + 'px', lineHeight: h + 'px', fontSize: (main ? g.sMain : g.sSide) + 'px'
      });
      var s = document.createElement('span');
      s.innerHTML = runsHtml(l.r);
      d.appendChild(s);
      fit.push([l, s]);
    });
    doc.bigs.forEach(function (b) {
      var d = el('big', null, {
        left: (b.x + g.MX) + 'px', top: b.y + 'px', width: b.w + 'px',
        height: b.h + 'px', lineHeight: (b.h * 1.04) + 'px', fontSize: (g.bigF * g.sSide) + 'px'
      });
      var s = document.createElement('span');
      s.textContent = b.t;
      d.appendChild(s);
      fit.push([{ w: b.w, j: 0 }, s]);
    });
    doc.cws.forEach(function (c) {
      var main = c.k === 'g';
      el('cw ' + c.k, esc(c.t), {
        left: (c.x + g.MX) + 'px', top: c.y + 'px',
        fontSize: ((main ? g.sMain : g.sSide) * 0.8) + 'px', lineHeight: (main ? g.GP : g.P) + 'px'
      });
    });
    // measure, then stretch or squeeze each line to its width
    var widths = fit.map(function (f) { return f[1].getBoundingClientRect().width / scale; });
    fit.forEach(function (f, i) {
      var l = f[0], s = f[1], nat = widths[i];
      if (nat > l.w) {
        s.style.transform = 'scaleX(' + (l.w / nat) + ')';
      } else if (l.j) {
        var sp = (s.textContent.match(/ /g) || []).length;
        if (sp) s.style.wordSpacing = ((l.w - nat) / sp) + 'px';
      }
    });
  }

  function rescale() {
    if (!meta) return;
    var PW = meta.geom.W + 2 * meta.geom.MX;
    var avail = wrap.clientWidth;
    scale = Math.min(1.25, avail / PW);
    page.style.transform = 'scale(' + scale + ')';
    page.style.marginLeft = Math.max(0, (avail - PW * scale) / 2) + 'px';
    wrap.style.height = ((parseFloat(page.style.height) || 0) * scale + 16) + 'px';
  }

  function index(p) {
    for (var i = 0; i < meta.pages.length; i++) if (meta.pages[i].page === p) return i;
    return -1;
  }
  function getPage(p) {
    if (cache[p]) return Promise.resolve(cache[p]);
    return fetch('data/' + p + '.json').then(function (r) {
      if (!r.ok) throw new Error('missing page');
      return r.json();
    }).then(function (d) { cache[p] = d; return d; });
  }
  function show(p, push) {
    var i = index(p);
    if (i < 0) { p = meta.pages[0].page; i = 0; }
    cur = p;
    pick.value = p;
    prevBtn.disabled = i === 0;
    nextBtn.disabled = i === meta.pages.length - 1;
    if (push !== false && location.hash !== '#' + p) history.replaceState(null, '', '#' + p);
    page.classList.add('loading');
    getPage(p).then(function (d) {
      if (cur !== p) return;
      doc = d;
      draw();
      rescale();
      page.classList.remove('loading');
      window.scrollTo(0, 0);
      // warm the neighbours
      if (meta.pages[i + 1]) getPage(meta.pages[i + 1].page).catch(function () {});
    }).catch(function () {
      page.classList.remove('loading');
      page.innerHTML = '<div id="err">This page could not be loaded. Check your connection and try again.</div>';
    });
  }
  function step(d) {
    var i = index(cur) + d;
    if (i >= 0 && i < meta.pages.length) show(meta.pages[i].page);
  }

  prevBtn.addEventListener('click', function () { step(-1); });
  nextBtn.addEventListener('click', function () { step(1); });
  pick.addEventListener('change', function () { show(pick.value); });
  document.addEventListener('keydown', function (e) {
    if (e.target === pick) return;
    if (e.key === 'ArrowLeft') step(1);      // Hebrew book: next page is to the left
    if (e.key === 'ArrowRight') step(-1);
  });
  window.addEventListener('resize', function () { if (doc) { rescale(); } });
  window.addEventListener('hashchange', function () {
    var p = location.hash.slice(1);
    if (p && p !== cur) show(p, false);
  });

  var fontsReady = document.fonts && document.fonts.load ? Promise.all([
    document.fonts.load('18px "Mekorot Rashi"', 'א'),
    document.fonts.load('27px "Mekorot Vilna"', 'א'),
    document.fonts.load('27px "Mekorot Vilna Bold"', 'א')
  ]).catch(function () {}) : Promise.resolve();

  Promise.all([fetch('data/index.json').then(function (r) { return r.json(); }), fontsReady]).then(function (res) {
    meta = res[0];
    meta.pages.forEach(function (p) {
      var o = document.createElement('option');
      o.value = p.page;
      o.textContent = 'דף ' + p.daf + (p.amud === 'a' ? '.' : ':');
      pick.appendChild(o);
    });
    show(location.hash.slice(1) || meta.pages[0].page);
    document.documentElement.setAttribute('data-ready', '1');
  }).catch(function () {
    page.innerHTML = '<div id="err">The site data could not be loaded. Check your connection and try again.</div>';
  });
})();
