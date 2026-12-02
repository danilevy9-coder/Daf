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
      var cls = (r[0] === 'n' ? '' : r[0]) + (r[2] ? ' k k-' + r[2] : '');
      if (!cls) return esc(r[1]);
      return '<span class="' + cls.trim() + '"' + (r[2] ? ' data-k="' + r[2] + '"' : '') + '>' + esc(r[1]) + '</span>';
    }).join('');
  }
  var key = document.getElementById('key');
  function drawKey() {
    key.innerHTML = '';
    var cats = doc.cats || [];
    key.hidden = !cats.length;
    if (!cats.length) return;
    cats.forEach(function (c) {
      var b = document.createElement('span');
      b.className = 'chip k-' + c;
      b.setAttribute('data-k', c);
      b.innerHTML = '<b>' + esc(meta.cats[c].he) + '</b> <i>' + esc(meta.cats[c].en) + '</i>';
      key.appendChild(b);
    });
    var t = document.createElement('button');
    t.type = 'button';
    t.id = 'ktoggle';
    t.textContent = document.body.classList.contains('nocolor') ? 'Show colours' : 'Hide colours';
    t.addEventListener('click', function () {
      var off = document.body.classList.toggle('nocolor');
      t.textContent = off ? 'Show colours' : 'Hide colours';
      try { localStorage.setItem('daf-nocolor', off ? '1' : ''); } catch (e) {}
    });
    key.appendChild(t);
  }
  // tapping a coloured passage points to its entry in the key
  page.addEventListener('click', function (e) {
    var k = e.target.closest && e.target.closest('[data-k]');
    if (!k) return;
    var chip = key.querySelector('.chip[data-k="' + k.getAttribute('data-k') + '"]');
    if (!chip) return;
    Array.prototype.forEach.call(key.querySelectorAll('.chip.on'), function (c) { c.classList.remove('on'); });
    chip.classList.add('on');
    clearTimeout(page._kt);
    page._kt = setTimeout(function () { chip.classList.remove('on'); }, 2500);
  });
  try { if (localStorage.getItem('daf-nocolor')) document.body.classList.add('nocolor'); } catch (e) {}
  function el(cls, html, st) {
    var e = document.createElement('div');
    e.className = cls;
    if (html != null) e.innerHTML = html;
    for (var k in st) e.style[k] = st[k];
    page.appendChild(e);
    return e;
  }

  var fitList = [], lastNat = null;

  function draw() {
    var g = meta.geom, PW = g.W + 2 * g.MX, f = doc.f || 1;
    var sSide = g.sSide * f, sMain = g.sMain * f;
    page.innerHTML = '';
    page.style.width = PW + 'px';
    page.style.height = (doc.h + 20) + 'px';
    // running head
    var num = doc.daf + (doc.amud === 'a' ? '.' : ':');
    var title = doc.perek + '\u2003פרק ' + doc.perekNum + '\u2003' + meta.masechta;
    el('hd', esc(title), { left: '0', width: PW + 'px', textAlign: 'center', top: '12px', fontSize: '34px' });
    var n = el('hd', esc(num), { top: '12px', fontSize: '34px' });
    n.style[doc.amud === 'a' ? 'left' : 'right'] = (g.MX + 4) + 'px';

    fitList = [];
    doc.lines.forEach(function (l) {
      var main = l.k === 'g';
      var h = main ? g.GP : g.P;
      var d = el('ln ' + l.k + (l.a === 'c' ? ' c' : ''), null, {
        left: (l.x + g.MX) + 'px', top: l.y + 'px', width: l.w + 'px',
        height: h + 'px', lineHeight: h + 'px', fontSize: (main ? sMain : sSide) + 'px'
      });
      var s = document.createElement('span');
      s.innerHTML = runsHtml(l.r);
      d.appendChild(s);
      // the most a word space may be tightened before the letters are narrowed
      fitList.push([l, s, 0.35 * (main ? g.spMain * sMain : g.spSide * sSide)]);
    });
    doc.bigs.forEach(function (b) {
      var d = el('big', null, {
        left: (b.x + g.MX) + 'px', top: b.y + 'px', width: b.w + 'px',
        height: b.h + 'px', lineHeight: (b.h * 1.04) + 'px', fontSize: (g.bigF * sSide) + 'px'
      });
      var s = document.createElement('span');
      s.textContent = b.t;
      d.appendChild(s);
      fitList.push([{ w: b.w, j: 0 }, s, 0]);
    });
    if (doc.box) {
      var bx = doc.box;
      el('tbox', null, { left: (bx.x + g.MX) + 'px', top: bx.y + 'px', width: bx.w + 'px', height: bx.h + 'px' });
      var tw = el('tword', null, { left: (bx.x + g.MX) + 'px', top: bx.y + 'px', width: bx.w + 'px', height: bx.h + 'px',
        lineHeight: bx.h + 'px', fontSize: (bx.h * 0.36) + 'px' });
      tw.textContent = bx.t;
    }
    doc.cws.forEach(function (c) {
      var main = c.k === 'g';
      el('cw ' + c.k, esc(c.t), {
        left: (c.x + g.MX) + 'px', top: c.y + 'px',
        fontSize: ((main ? sMain : sSide) * 0.8) + 'px', lineHeight: (main ? g.GP : g.P) + 'px'
      });
    });
    lastNat = null;
    fit();
  }

  // Set every line to its exact width: stretch the word spaces of a short line,
  // tighten them on a long one, and only then narrow the letters.
  // Safe to call again: it starts from the natural width each time.
  function fit() {
    if (!fitList.length) return;
    var i, s;
    for (i = 0; i < fitList.length; i++) {
      s = fitList[i][1];
      s.style.wordSpacing = '';
      s.style.transform = '';
    }
    var nat = fitList.map(function (x) { return x[1].getBoundingClientRect().width / scale; });
    if (lastNat && lastNat.length === nat.length) {
      var same = true;
      for (i = 0; i < nat.length; i++) if (Math.abs(nat[i] - lastNat[i]) > 0.3) { same = false; break; }
      if (same) nat = lastNat;
    }
    lastNat = nat;
    fitList.forEach(function (x, k) {
      var l = x[0], sp = x[1], tight = x[2], w = nat[k];
      var gaps = (sp.textContent.match(/ /g) || []).length;
      if (w > l.w) {
        // a long line: narrow the letters a touch (up to 4%), then tighten the word
        // spaces, and only narrow further if it still does not fit
        var take = gaps ? Math.min(tight, Math.max(0, (w * 0.96 - l.w) / (0.96 * gaps))) : 0;
        if (take) sp.style.wordSpacing = (-take) + 'px';
        sp.style.transform = 'scaleX(' + (l.w / (w - take * gaps)) + ')';
      } else if (l.j && gaps) {
        sp.style.wordSpacing = ((l.w - w) / gaps) + 'px';
      }
    });
  }
  // Fonts can arrive after the first drawing (slow connection, first visit on a phone).
  // Measure again whenever they do, and a few times shortly after each page is drawn.
  function refitSoon() {
    [120, 500, 1500, 4000].forEach(function (ms) { setTimeout(fit, ms); });
  }
  if (document.fonts) {
    if (document.fonts.ready) document.fonts.ready.then(fit);
    if (document.fonts.addEventListener) document.fonts.addEventListener('loadingdone', fit);
  }
  window.addEventListener('pageshow', fit);
  window.addEventListener('orientationchange', function () { setTimeout(fit, 300); });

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
      drawKey();
      draw();
      rescale();
      refitSoon();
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
      o.textContent = 'דף ' + p.daf + (p.amud === 'a' ? '.' : ':') + (p.c ? ' ●' : '');
      pick.appendChild(o);
    });
    show(location.hash.slice(1) || meta.pages[0].page);
    document.documentElement.setAttribute('data-ready', '1');
  }).catch(function () {
    page.innerHTML = '<div id="err">The site data could not be loaded. Check your connection and try again.</div>';
  });

  // offline: a service worker keeps a copy of every page on the device
  if ('serviceWorker' in navigator && location.protocol !== 'file:') {
    var note = document.getElementById('offline');
    navigator.serviceWorker.register('sw.js').then(function () {
      return navigator.serviceWorker.ready;
    }).then(function () {
      if (note) note.textContent = 'Saved on this device. It will open without a connection.';
    }).catch(function () {});
  }
})();
