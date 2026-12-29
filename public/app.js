/* Vilna page viewer, one masechta at a time. Each line is placed at a fixed position and
   width (computed at build time) and its word spacing is stretched to fill
   that width, so every line starts and ends on the same word as the print.

   The site's masechtos are listed in data/shas.json; each has its own folder, data/<masechta>/.
   Pages marked `s` in a masechta's index also carry a study layer (data/<masechta>/study/<page>.json):
   every word can be tapped, Rashi and Tosafos are tied to the words they explain,
   and the margin notes and the commentaries from the back of the volume are shown. */
(function () {
  'use strict';
  var $ = function (id) { return document.getElementById(id); };
  var page = $('page'), wrap = $('wrap'), pick = $('pick'), prevBtn = $('prev'), nextBtn = $('next');
  var key = $('key'), sheet = $('sheet'), sheetb = $('sheetb'), back = $('back'), menu = $('menu');
  var mpick = $('mpick');
  var shas = [], metas = {}, M = null;   // the masechtos, their indexes once loaded, and the one open now
  var meta = null, cur = null, doc = null, study = null, scale = 1, cache = {}, scache = {};
  var OLD = 'kiddushin';                 // links and bookmarks from before there was a second masechta
  // a place is written masechta/page, as in the address: gittin/12a
  function parseLoc(v) {
    v = (v || '').replace(/^#/, '');
    var m = /^(?:([a-z-]+)\/)?(\d+[ab])$/.exec(v);
    return m ? { m: m[1] || OLD, p: m[2] } : null;
  }
  function here() { return M + '/' + cur; }
  // Every amud has an address of its own, /gittin/12a/. A link from before, /#gittin/12a, is sent there.
  var NAME = 'צורת הדף', SITE = 'https://easyshas.com';
  var oldLink = parseLoc(location.hash);
  if (oldLink) { location.replace('/' + oldLink.m + '/' + oldLink.p + '/'); return; }
  function pathLoc() { var m = /^\/([a-z-]+)\/(\d+[ab])\/?$/.exec(location.pathname); return m ? { m: m[1], p: m[2] } : null; }
  function atHome() { return location.pathname === '/' || location.pathname === '/index.html'; }
  function masName(slug) { for (var i = 0; i < shas.length; i++) if (shas[i].slug === slug) return shas[i].he; return ''; }
  function placeName(v) { var l = parseLoc(v); return l ? (l.m === M ? '' : masName(l.m) + ' ') + pageName(l.p) : v; }
  var MG = 150;                       // width of a margin strip when the margin notes are shown

  function ls(k) { try { return localStorage.getItem(k); } catch (e) { return null; } }
  function lset(k, v) { try { if (v == null || v === '') localStorage.removeItem(k); else localStorage.setItem(k, v); } catch (e) {} }
  var opts = { nikud: !!ls('daf-nikud'), margin: !!ls('daf-margin') };

  // Google Analytics, for page views and nothing else: no advertising signals, no search terms (a search
  // never changes the address, so none can be sent). Turning a page changes the address, and the tag
  // counts that as a page view by itself. Only on the real site, never on a test copy.
  // One rule for every reader, wherever they are (RULE):
  //   'ask'   nothing is loaded or sent until the reader says yes to the notice
  //   'tell'  counted from the first visit; the notice says so and offers to turn it off
  // The answer is kept on the device. It can be changed at any time in the menu, or in the privacy
  // note that the menu and the notice both open.
  var stats = (function () {
    var GA = 'G-X3GRL97VWY', RULE = 'tell';
    var live = /^(www\.)?easyshas\.com$/.test(location.hostname), bar = null;
    function on() { var c = ls('daf-consent'); return c === '1' || (RULE === 'tell' && c !== '0'); }
    function start() {
      window['ga-disable-' + GA] = false;
      if (window.gtag) return;
      window.dataLayer = window.dataLayer || [];
      window.gtag = function () { window.dataLayer.push(arguments); };
      window.gtag('consent', 'default', { ad_storage: 'denied', ad_user_data: 'denied', ad_personalization: 'denied', analytics_storage: 'granted' });
      window.gtag('js', new Date());
      window.gtag('config', GA, { allow_google_signals: false, allow_ad_personalization_signals: false });
      var sc = document.createElement('script');
      sc.async = true; sc.src = 'https://www.googletagmanager.com/gtag/js?id=' + GA;
      document.head.appendChild(sc);
    }
    function stop() {                          // nothing more is sent, and the tag's own cookies are thrown away
      window['ga-disable-' + GA] = true;
      ['_ga', '_ga_' + GA.slice(2)].forEach(function (n) {
        ['', '; domain=' + location.hostname, '; domain=.' + location.hostname.replace(/^www\./, '')].forEach(function (d) {
          document.cookie = n + '=; expires=Thu, 01 Jan 1970 00:00:00 GMT; path=/' + d;
        });
      });
    }
    function set(yes) {
      lset('daf-consent', yes ? '1' : '0');
      if (yes) start(); else stop();
      if (bar) { bar.parentNode.removeChild(bar); bar = null; }
      sync();
    }
    function sync() {
      var o = $('ostats'); if (o) o.checked = on();
      var b = sheetb.querySelector('[data-stats]');
      if (b) { b.setAttribute('data-stats', on() ? '0' : '1'); b.innerHTML = on() ? 'כבה את הספירה · Turn counting off' : 'הפעל את הספירה · Turn counting on'; }
      var st = sheetb.querySelector('#pstate');
      if (st) st.innerHTML = on() ? 'הספירה פועלת במכשיר הזה · Counting is <b>on</b> on this device' : 'הספירה כבויה במכשיר הזה · Counting is <b>off</b> on this device';
    }
    function note() {                          // the privacy note, in the panel
      toggleMenu(false);
      openSheet('<h3>פרטיות · Privacy</h3><div class="priv">' +
        '<p id="pstate"></p><p><button type="button" class="pill" data-stats="1"></button></p>' +
        '<div dir="rtl" lang="he"><h4>מה נספר</h4>' +
        '<p>הספירה פועלת מהביקור הראשון, אלא אם כיביתם אותה.</p><p>כשהספירה פועלת, האתר משתמש ב־Google Analytics כדי לדעת כמה לומדים בו ובאילו דפים. לגוגל נשלחים: כתובת הדף שנפתח וכותרתו (למשל איזה דף גמרא), הדף שממנו הגעתם, סוג המכשיר והדפדפן, והמדינה או העיר בקירוב. מזהה אקראי נשמר בעוגייה במכשיר, עד שנתיים, כדי לזהות ביקור חוזר.</p>' +
        '<p>לא נשלחים: מה שחיפשתם, שם, דוא״ל, סימניות או הגדרות. אין פרסום ואין מעקב לצורכי פרסום.</p>' +
        '<p>אפשר לכבות או להפעיל את הספירה בכל רגע, כאן או בתפריט. כיבוי מוחק את העוגיות של הספירה מהמכשיר.</p></div>' +
        '<div dir="ltr" lang="en"><h4>What is counted</h4>' +
        '<p>Counting is on from your first visit, unless you turn it off.</p><p>When counting is on, this site uses Google Analytics to see how many people learn here and which pages they open. Google is sent: the address and title of each page you open (for example, which daf), the page you came from, the kind of device and browser, and your country or city, roughly. A random ID is kept in a cookie on your device, for up to two years, so that a return visit is recognised.</p>' +
        '<p>Not sent: what you search for, your name or email, your bookmarks or settings. There is no advertising and no tracking for advertising.</p>' +
        '<p>You can turn counting off or on at any time, here or in the menu. Turning it off deletes the counting cookies from this device.</p></div></div>');
      sync();
    }
    if (!live) return { note: function () {} };
    // the menu: a switch, and the way to the note
    var lab = document.createElement('label'), pb = document.createElement('button');
    lab.id = 'lstats'; lab.innerHTML = '<input type="checkbox" id="ostats"> Count my visits <small>ספירת ביקורים · Google Analytics</small>';
    pb.type = 'button'; pb.id = 'mpriv'; pb.textContent = 'Privacy · פרטיות';
    menu.appendChild(lab); menu.appendChild(pb);
    lab.firstChild.addEventListener('change', function () { set(this.checked); });
    pb.addEventListener('click', note);
    sheet.addEventListener('click', function (e) { var b = e.target.closest('[data-stats]'); if (b) set(b.getAttribute('data-stats') === '1'); });
    if (on()) start(); else if (ls('daf-consent') === '0') window['ga-disable-' + GA] = true;
    // the notice, until the reader has answered it
    if (ls('daf-consent') == null) {
      bar = document.createElement('div');
      bar.id = 'consent'; bar.setAttribute('role', 'dialog'); bar.setAttribute('aria-label', 'Privacy · פרטיות');
      var ask = RULE === 'ask';
      bar.innerHTML =
        '<p dir="rtl" lang="he">' + (ask ? 'האם מותר לאתר לספור את הביקור שלך בעזרת Google Analytics? נספרים הדפים שנפתחים, המדינה וסוג המכשיר. בלי פרסום.' : 'האתר סופר ביקורים בעזרת Google Analytics: הדפים שנפתחים, המדינה וסוג המכשיר. בלי פרסום. אפשר לכבות.') + '</p>' +
        '<p dir="ltr" lang="en">' + (ask ? 'May this site count your visit with Google Analytics? It counts the pages opened, the country and the kind of device. No advertising.' : 'This site counts visits with Google Analytics: the pages opened, the country and the kind of device. No advertising. You can turn it off.') + '</p>' +
        '<span><button type="button" data-c="1">' + (ask ? 'כן · Yes' : 'בסדר · OK') + '</button>' +
        '<button type="button" data-c="0">' + (ask ? 'לא · No' : 'כבה · Turn off') + '</button>' +
        '<button type="button" data-c="more" class="more">פרטים · Details</button></span>';
      bar.addEventListener('click', function (e) {
        var b = e.target.closest('[data-c]');
        if (!b) return;
        if (b.getAttribute('data-c') === 'more') note(); else set(b.getAttribute('data-c') === '1');
      });
      document.body.appendChild(bar);
    }
    sync();
    return { note: note };
  })();

  function esc(s) { return String(s).replace(/&/g, '&amp;').replace(/</g, '&lt;').replace(/>/g, '&gt;'); }
  function pageName(p) { var m = /^(\d+)([ab])$/.exec(p); return m ? 'דף ' + heb(+m[1]) + (m[2] === 'a' ? '.' : ':') : p; }
  function heb(n) {
    var o = '', t = [[400, 'ת'], [300, 'ש'], [200, 'ר'], [100, 'ק'], [90, 'צ'], [80, 'פ'], [70, 'ע'], [60, 'ס'], [50, 'נ'], [40, 'מ'], [30, 'ל'], [20, 'כ'], [10, 'י'], [9, 'ט'], [8, 'ח'], [7, 'ז'], [6, 'ו'], [5, 'ה'], [4, 'ד'], [3, 'ג'], [2, 'ב'], [1, 'א']];
    t.forEach(function (x) { while (n >= x[0]) { o += x[1]; n -= x[0]; } });
    return o.replace('יה', 'טו').replace('יו', 'טז');
  }

  /* ---------- drawing the page ---------- */
  var refAt = {}, wordEl = {}, lineEl = {}, gLineY = [];
  function runsHtml(runs, kind, ctr) {
    return runs.map(function (r) {
      var cls = (r[0] === 'n' ? '' : r[0]) + (r[2] ? ' k k-' + r[2] : '');
      var inner;
      if (study) {
        // one rule here and in build/study.py: a run is split into words on spaces
        inner = r[1].split(' ').map(function (t) {
          if (!t) return '';
          var i = ctr.n++, txt = t, c = 'w';
          if (kind === 'g' && opts.nikud && study.gw[i] && study.gw[i][1]) txt = study.gw[i][1];
          if (refAt[kind] && refAt[kind][i] != null) c += ' ref';
          return '<span class="' + c + '" data-i="' + i + '">' + esc(txt) + '</span>';
        }).join(' ');
      } else inner = esc(r[1]);
      if (!cls) return inner;
      return '<span class="' + cls.trim() + '"' + (r[2] ? ' data-k="' + r[2] + '"' : '') + '>' + inner + '</span>';
    }).join('');
  }
  var CHEV = '<svg viewBox="0 0 24 24" width="16" height="16" aria-hidden="true"><path d="M5 9l7 7 7-7" fill="none" stroke="currentColor" stroke-width="2.6" stroke-linecap="round" stroke-linejoin="round"/></svg>';
  key.addEventListener('click', function (e) {
    if (!e.target.closest('#kshow')) return;
    var open = key.classList.contains('shut');
    key.classList.toggle('shut', !open);
    lset('daf-key', open ? '1' : '0');
    $('kshow').setAttribute('aria-expanded', open ? 'true' : 'false');
  });
  // Below the daf, the long lists (the masechtos, the credits) stay folded until asked for.
  // Done here and not in the page itself, so the page a search engine reads is as it was.
  (function () {
    function fold(box, label, keep) {
      if (!box || box.querySelector('details.fold')) return;
      var d = document.createElement('details'), sm = document.createElement('summary');
      d.className = 'fold'; sm.textContent = label; d.appendChild(sm);
      Array.prototype.slice.call(box.childNodes).forEach(function (n) { if (n !== keep) d.appendChild(n); });
      box.insertBefore(d, box.firstChild);
    }
    var sh = $('shas'), h2 = sh && sh.querySelector('h2');
    if (sh) { var lab = h2 ? h2.textContent : 'מסכתות הש״ס'; if (h2) h2.parentNode.removeChild(h2); fold(sh, lab, null); }
    fold($('foot'), 'About this site and credits', $('offline'));
  })();
  function drawKey() {
    key.innerHTML = '';
    var cats = doc.cats || [];
    key.hidden = !cats.length;
    if (!cats.length) return;
    var open = ls('daf-key') === '1';          // folded away until the reader asks for it
    key.classList.toggle('shut', !open);
    var t = document.createElement('button');
    t.type = 'button'; t.id = 'kshow'; t.setAttribute('aria-expanded', open ? 'true' : 'false');
    t.innerHTML = '<b>מקרא הצבעים</b> <i>Colour key</i> ' + CHEV;
    key.appendChild(t);
    cats.forEach(function (c) {
      var b = document.createElement('span');
      b.className = 'chip k-' + c;
      b.setAttribute('data-k', c);
      b.innerHTML = '<b>' + esc(meta.cats[c].he) + '</b> <i>' + esc(meta.cats[c].en) + '</i>';
      key.appendChild(b);
    });
  }
  function flashChip(k) {
    var chip = key.querySelector('.chip[data-k="' + k + '"]');
    if (!chip) return;
    Array.prototype.forEach.call(key.querySelectorAll('.chip.on'), function (c) { c.classList.remove('on'); });
    chip.classList.add('on');
    clearTimeout(page._kt);
    page._kt = setTimeout(function () { chip.classList.remove('on'); }, 2500);
  }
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
    var g = meta.geom, f = doc.f || 1;
    var mg = study && opts.margin && study.notes && study.notes.length ? MG : 0;
    var OX = g.MX + mg, PW = g.W + 2 * g.MX + 2 * mg;
    var sSide = g.sSide * f, sMain = g.sMain * f;
    page.innerHTML = '';
    page.className = study ? 'study' : '';
    page.style.width = PW + 'px';
    page.style.height = (doc.h + 20) + 'px';
    // running head
    var num = doc.daf + (doc.amud === 'a' ? '.' : ':');
    var title = doc.perek + ' פרק ' + doc.perekNum + ' ' + meta.masechta;
    el('hd', esc(title), { left: '0', width: PW + 'px', textAlign: 'center', top: '12px', fontSize: '34px' });
    var n = el('hd', esc(num), { top: '12px', fontSize: '34px' });
    n.style[doc.amud === 'a' ? 'left' : 'right'] = (OX + 4) + 'px';

    fitList = [];
    refAt = { g: {}, r: {}, t: {} }; wordEl = { g: [], r: [], t: [] }; lineEl = { g: [], r: [], t: [] }; gLineY = [];
    if (study) ['g', 'r', 't'].forEach(function (k) {
      (study.refs[k] || []).forEach(function (r, ri) { for (var i = r[0]; i < r[1]; i++) refAt[k][i] = ri; });
    });
    var ctr = { g: { n: 0 }, r: { n: 0 }, t: { n: 0 } };
    doc.lines.forEach(function (l) {
      var main = l.k === 'g';
      var h = main ? g.GP : g.P;
      var d = el('ln ' + l.k + (l.a === 'c' ? ' c' : ''), null, {
        left: (l.x + OX) + 'px', top: l.y + 'px', width: l.w + 'px',
        height: h + 'px', lineHeight: h + 'px', fontSize: (main ? sMain : sSide) + 'px'
      });
      d.setAttribute('data-kind', l.k);
      var s = document.createElement('span');
      var from = ctr[l.k].n;
      s.innerHTML = runsHtml(l.r, l.k, ctr[l.k]);
      d.appendChild(s);
      lineEl[l.k].push(d);
      if (main) for (var q = from; q < ctr.g.n; q++) gLineY[q] = l.y;
      // the most a word space may be tightened before the letters are narrowed
      fitList.push([l, s, 0.35 * (main ? g.spMain * sMain : g.spSide * sSide)]);
    });
    if (study) Array.prototype.forEach.call(page.querySelectorAll('.w'), function (w) {
      wordEl[w.closest('.ln').getAttribute('data-kind')][+w.getAttribute('data-i')] = w;
    });
    var BIGLH = 0.56;
    doc.bigs.forEach(function (b, bi) {
      var d = el('big', null, {
        left: (b.x + OX) + 'px', top: b.y + 'px', width: b.w + 'px',
        // As in the print: the large word stands on the first of its two lines, level with the words
        // beside it, and only hangs a little into the second (it used to float between the two).
        height: b.h + 'px', lineHeight: (b.h * BIGLH) + 'px', fontSize: (g.bigF * sSide) + 'px'
      });
      d.setAttribute('data-big', bi); d.setAttribute('data-kind', b.k);
      var s = document.createElement('span');
      s.textContent = b.t;
      d.appendChild(s);
      fitList.push([{ w: b.w, j: 0 }, s, 0]);
    });
    if (doc.box) {
      var bx = doc.box;
      el('tbox', null, { left: (bx.x + OX) + 'px', top: bx.y + 'px', width: bx.w + 'px', height: bx.h + 'px' });
      var tw = el('tword', null, { left: (bx.x + OX) + 'px', top: bx.y + 'px', width: bx.w + 'px', height: bx.h + 'px',
        lineHeight: bx.h + 'px', fontSize: (bx.h * 0.36) + 'px' });
      tw.textContent = bx.t;
    }
    doc.cws.forEach(function (c) {
      var main = c.k === 'g';
      el('cw ' + c.k, esc(c.t), {
        left: (c.x + OX) + 'px', top: c.y + 'px',
        fontSize: ((main ? sMain : sSide) * 0.8) + 'px', lineHeight: (main ? g.GP : g.P) + 'px'
      });
    });
    if (mg) drawMargin(PW, mg);
    lastNat = null;
    fit();
  }

  // The margin, as the print has it: Ein Mishpat on the outer side, Mesoras HaShas and Torah Or on the inner.
  function drawMargin(PW, mg) {
    var g = meta.geom, w = mg + g.MX - 18;
    var outerLeft = doc.amud === 'a';
    var xs = { outer: outerLeft ? 8 : PW - w - 8, inner: outerLeft ? PW - w - 8 : 8 };
    var cols = { outer: [], inner: [] };
    study.notes.forEach(function (nt, ni) {
      var y = gLineY[nt.w] || 64, html, side;
      if (nt.k === 'ein') { side = 'outer'; html = '<b>' + esc(nt.m) + '</b> ' + esc(nt.t); }
      else if (nt.k === 'riz') { side = 'outer'; html = '<i>תוס\' ר"י הזקן</i>' + esc(nt.h.length > 150 ? nt.h.slice(0, 150).replace(/\s\S*$/, '') + ' …' : nt.h); }
      else if (nt.k === 'mes') { side = 'inner'; html = '[' + esc(nt.t) + ']'; }
      else { side = 'inner'; html = esc(nt.h.split(' ').slice(0, 9).join(' ')) + ' <b>[' + esc(nt.t) + ']</b>'; }
      cols[side].push({ y: y, html: html, cls: nt.k, ni: ni });
    });
    var bottom = 0;
    ['outer', 'inner'].forEach(function (side) {
      var top = 60;
      var h = el('mg hdr', side === 'outer' ? 'עין משפט<br>נר מצוה' : 'מסורת הש"ס', { left: xs[side] + 'px', width: w + 'px', top: '34px' });
      top = 34 + h.offsetHeight + 4;
      cols[side].sort(function (a, b) { return a.y - b.y; }).forEach(function (c) {
        var e = el('mg ' + c.cls, c.html, { left: xs[side] + 'px', width: w + 'px', top: '0px' });
        e.setAttribute('data-note', c.ni);
        var y = Math.max(c.y, top);
        e.style.top = y + 'px';
        top = y + e.offsetHeight + 5;
      });
      bottom = Math.max(bottom, top);
    });
    if (bottom + 10 > doc.h + 20) page.style.height = (bottom + 10) + 'px';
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
      s.style.fontSize = '';
    }
    // the scale the page is really shown at just now (on paper it is set by the print style sheet)
    var live = page.offsetWidth ? page.getBoundingClientRect().width / page.offsetWidth : scale;
    var nat = fitList.map(function (x) { return x[1].getBoundingClientRect().width / live; });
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
        var k = l.w / (w - take * gaps);
        if (k < 0.88) {
          // far too long for its measure: the print set such a line (a bracketed addition to
          // Tosafos, as a rule) in smaller type, and so do we, rather than squeeze its letters
          sp.style.fontSize = (l.w / w * 100) + '%';
        } else {
          if (take) sp.style.wordSpacing = (-take) + 'px';
          sp.style.transform = 'scaleX(' + k + ')';
        }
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
    var PW = parseFloat(page.style.width) || (meta.geom.W + 2 * meta.geom.MX);
    var PH = parseFloat(page.style.height) || 0;
    var avail = wrap.clientWidth;
    scale = Math.min(1.25, avail / PW);
    page.style.transform = 'scale(' + scale + ')';
    page.style.marginLeft = Math.max(0, (avail - PW * scale) / 2) + 'px';
    wrap.style.height = (PH * scale + 16) + 'px';
    // for paper (see @media print): one daf to one A4 sheet, whatever the screen is doing
    wrap.style.setProperty('--ps', Math.min(733 / PW, 1000 / PH));
    wrap.style.setProperty('--pw', PW + 'px');
    wrap.style.setProperty('--ph', PH + 'px');
  }

  /* ---------- pages ---------- */
  function index(p) {
    for (var i = 0; i < meta.pages.length; i++) if (meta.pages[i].page === p) return i;
    return -1;
  }
  function getPage(p) {
    var k = M + '/' + p;
    if (cache[k]) return Promise.resolve(cache[k]);
    return fetch('/data/' + k + '.json').then(function (r) {
      if (!r.ok) throw new Error('missing page');
      return r.json();
    }).then(function (d) { cache[k] = d; return d; });
  }
  function getStudy(p) {
    var i = index(p);
    if (i < 0 || !meta.pages[i].s) return Promise.resolve(null);
    var k = M + '/' + p;
    if (scache[k]) return Promise.resolve(scache[k]);
    return fetch('/data/' + M + '/study/' + p + '.json').then(function (r) { return r.ok ? r.json() : null; })
      .then(function (d) { if (d) scache[k] = d; return d; }).catch(function () { return null; });
  }
  var pendingFind = null, docAt = null;
  /* ---------- what a search engine and a shared link read: the title, the description, the address,
     the heading and the links to the amud before and after. The same words are written into each
     amud's own page when the site is built (web/prerender.mjs); this keeps them right as the reader moves. ---------- */
  var HOME = { title: document.title, desc: (document.querySelector('meta[name=description]') || {}).content || '', ld: ($('ld') || {}).textContent || '' };
  function setAttr(sel, attr, v) { var e = document.querySelector(sel); if (e) e.setAttribute(attr, v); }
  function near(d) {          // the amud before (-1) or after (1), across masechtos
    var i = index(cur) + d;
    if (i >= 0 && i < meta.pages.length) return { m: M, p: meta.pages[i].page };
    for (var k = 0; k < shas.length; k++) if (shas[k].slug === M) { var o = shas[k + d]; return o && o.first ? { m: o.slug, p: d < 0 ? o.last : o.first } : null; }
    return null;
  }
  function aim(a, l, before) {
    if (!a) return;
    a.hidden = !l;
    if (!l) { a.removeAttribute('href'); return; }
    var t = (l.m === M ? '' : masName(l.m) + ' ') + pageName(l.p);
    a.href = '/' + l.m + '/' + l.p + '/'; a.textContent = before ? '→ ' + t : t + ' ←';
  }
  function head() {
    if (!meta || !cur) return;
    var home = atHome(), he = meta.masechta, name = he + ' ' + pageName(cur), url = SITE + '/' + here() + '/';
    var title = name + ' – ' + NAME, desc = null, ld = HOME.ld;
    if (docAt === here() && doc) {
      var has = {}; doc.lines.forEach(function (l) { has[l.k] = 1; });
      var ks = ['גמרא']; if (has.r) ks.push('רש״י'); if (has.t) ks.push('תוספות');
      var m = /^(\d+)([ab])$/.exec(cur);
      desc = 'מסכת ' + he + ' דף ' + heb(+m[1]) + ' עמוד ' + (m[2] === 'a' ? 'א' : 'ב') + (doc.perek ? ', פרק ' + (doc.perekNum ? doc.perekNum + ' (' + doc.perek + ')' : doc.perek) : '') + ': ' +
        (ks.length > 1 ? ks.slice(0, -1).join(', ') + ' ו' + ks[ks.length - 1] : ks[0]) + ' בצורת הדף של ש״ס וילנא, שורה מול שורה, כטקסט חי.';
    }
    if (home) { title = HOME.title; desc = HOME.desc; url = SITE + '/'; }
    else ld = JSON.stringify({ '@context': 'https://schema.org', '@type': 'BreadcrumbList', itemListElement: [
      { '@type': 'ListItem', position: 1, name: NAME, item: SITE + '/' },
      { '@type': 'ListItem', position: 2, name: 'מסכת ' + he, item: SITE + '/' + M + '/' },
      { '@type': 'ListItem', position: 3, name: name, item: url }] });
    document.title = title;
    setAttr('link[rel=canonical]', 'href', url);
    setAttr('meta[property="og:title"]', 'content', title);
    setAttr('meta[property="og:url"]', 'content', url);
    setAttr('meta[property="og:type"]', 'content', home ? 'website' : 'article');
    if (desc) { setAttr('meta[name=description]', 'content', desc); setAttr('meta[property="og:description"]', 'content', desc); }
    if ($('ld') && ld) $('ld').textContent = ld;
    // the heading of the page is the amud; on the front page it is the name of the site, in the lines below
    var retag = function (e, tag) {
      if (!e || e.tagName === tag) return e;
      var n = document.createElement(tag); n.id = e.id; n.className = e.className; n.textContent = e.textContent; e.replaceWith(n); return n;
    };
    var pt = retag($('ptitle'), home ? 'P' : 'H1');
    if (pt) pt.textContent = name;
    if ($('intro')) { $('intro').hidden = !home; retag($('intro').firstElementChild, home ? 'H1' : 'P'); }
    aim($('aprev'), near(-1), true); aim($('anext'), near(1), false);
    var am = $('amas'); if (am) { am.hidden = false; am.href = '/' + M + '/'; am.textContent = 'כל דפי מסכת ' + he; }
  }
  // The English below the daf. The same markup web/prerender.mjs writes into the page, so a search
  // engine reads it before any program runs and the reader keeps it on the amud now open. The study
  // file is already loaded for a tap; this only rearranges its passages.
  var EN_ATTR = 'English from the William Davidson Talmud (Koren Steinsaltz), CC BY-NC, via Sefaria. <a href="/credits.html">Credits</a>';
  function englishInner(segs) {
    if (!segs || !segs.length) return '';
    var ps = '';
    for (var i = 0; i < segs.length; i++) {
      var t = segs[i] && segs[i].en ? String(segs[i].en).replace(/<(?!\/?(?:b|i|br)\b)[^>]*>/gi, '').trim() : '';
      if (t) ps += '<p>' + t + '</p>';
    }
    if (!ps) return '';
    return '<details><summary>English (Steinsaltz)</summary><div class="enbody">' + ps + '</div><p class="enattr">' + EN_ATTR + '</p></details>';
  }
  function drawEnglish() {
    var el = $('english'), h = !atHome() && study ? englishInner(study.segs) : '';
    if (!h) {
      if (el && (atHome() || study)) { el.hidden = true; el.innerHTML = ''; el.removeAttribute('data-at'); }
      return;
    }
    if (!el) {
      el = document.createElement('section');
      el.id = 'english'; el.lang = 'en'; el.dir = 'ltr';
      var back = $('back');
      if (back && back.parentNode) back.parentNode.insertBefore(el, back);
      else document.body.appendChild(el);
    }
    el.innerHTML = h; el.hidden = false; el.setAttribute('data-at', here());
  }
  function show(p, push) {
    var i = index(p);
    if (i < 0) { p = meta.pages[0].page; i = 0; }
    var place = M + '/' + p, en0 = $('english');
    if (en0 && en0.getAttribute('data-at') && en0.getAttribute('data-at') !== place) {
      en0.hidden = true; en0.innerHTML = ''; en0.removeAttribute('data-at');
    }
    cur = p;
    var m0 = M;
    pick.value = p;
    prevBtn.disabled = i === 0;
    nextBtn.disabled = i === meta.pages.length - 1;
    var path = '/' + here() + '/';
    if (push !== false && (location.pathname !== path || location.hash)) history[push === 'replace' ? 'replaceState' : 'pushState'](null, '', path);
    head();
    page.classList.add('loading');
    closeSheet();
    Promise.all([getPage(p), getStudy(p)]).then(function (res) {
      if (cur !== p || M !== m0) return;
      doc = res[0]; study = res[1]; docAt = here();
      head();
      lset('daf-last', here()); lset('daf-at-' + M, here());
      drawKey();
      draw();
      rescale();
      refitSoon();
      drawBack();
      drawEnglish();
      syncMenu();
      page.classList.remove('loading');
      var pp = pendingPass && pendingPass.page === p && pendingPass.m === M ? pendingPass : null;
      pendingPass = null;
      var po = pp && study ? passOrder() : [];
      if (pendingFind && pendingFind.page === p && pendingFind.m === M) { var pf = pendingFind; pendingFind = null; setTimeout(function () { showFound(pf); }, 60); }
      else if (po.length) { if (!pp.last) window.scrollTo(0, 0); setTimeout(function () { if (cur === p && M === m0) selectPassage(po[pp.last ? po.length - 1 : 0]); }, 60); }
      else window.scrollTo(0, 0);
      // warm the neighbours
      if (meta.pages[i + 1]) getPage(meta.pages[i + 1].page).catch(function () {});
    }).catch(function () {
      page.classList.remove('loading');
      page.innerHTML = '<div id="err">This page could not be loaded. Check your connection and try again.</div>';
      var en = $('english'); if (en) { en.hidden = true; en.innerHTML = ''; en.removeAttribute('data-at'); }
    });
  }
  function redraw() { if (!doc) return; var y = window.scrollY; clearMarks(); draw(); rescale(); refitSoon(); window.scrollTo(0, y); }
  function step(d) {
    var i = index(cur) + d;
    if (i >= 0 && i < meta.pages.length) show(meta.pages[i].page);
  }

  /* ---------- the study layer ---------- */
  function comOf(kind, i) {
    var cs = study.com[kind] || [];
    for (var c = 0; c < cs.length; c++) if (i >= cs[c].a && i < cs[c].b) return c;
    return -1;
  }
  function clearMarks() {
    Array.prototype.forEach.call(page.querySelectorAll('.sel,.tg,.cm,.dh,.sg,.warm,.on,.found'), function (e) {
      e.classList.remove('sel', 'tg', 'cm', 'dh', 'sg', 'warm', 'on', 'found');
    });
    unveil();
  }
  // The passage the panel is quoting is shaded on the daf, lightly, over its colour: one band on each
  // line, from its first word of the passage to its last, so the spaces between the words are covered too.
  function unveil() { Array.prototype.forEach.call(page.querySelectorAll('.veil'), function (v) { v.parentNode.removeChild(v); }); }
  function veil() {
    unveil();
    var rows = [];
    Array.prototype.forEach.call(page.querySelectorAll('.w.sg'), function (w) {
      var ln = w.closest('.ln'), box = w;
      if (!ln) return;
      while (box.parentNode !== ln) box = box.parentNode;   // the line's own span, which is what gets squeezed to fit
      var r = w.getBoundingClientRect(), row = rows.length && rows[rows.length - 1].box === box ? rows[rows.length - 1] : null;
      if (!row) rows.push(row = { box: box, l: r.left, r: r.right });
      row.l = Math.min(row.l, r.left); row.r = Math.max(row.r, r.right);
    });
    rows.forEach(function (row) {
      var br = row.box.getBoundingClientRect(), sx = br.width / (row.box.offsetWidth || 1);
      if (!sx) return;
      var v = document.createElement('span');
      v.className = 'veil';
      v.style.left = ((row.l - br.left) / sx - 2) + 'px';
      v.style.width = ((row.r - row.l) / sx + 4) + 'px';
      row.box.appendChild(v);
    });
  }
  function mark(kind, a, b, cls) { for (var i = a; i < b; i++) if (wordEl[kind][i]) wordEl[kind][i].classList.add(cls); }
  function words(kind, a, b) {
    var out = [];
    for (var i = a; i < b; i++) if (wordEl[kind][i]) out.push(kind === 'g' && opts.nikud ? rawWord(i) : wordEl[kind][i].textContent);
    return out.join(' ');
  }
  var rawG = null;
  function rawWord(i) {
    if (!rawG || rawG.p !== here()) { rawG = { p: here(), w: [] }; doc.lines.forEach(function (l) { if (l.k === 'g') l.r.forEach(function (r) { r[1].split(' ').forEach(function (t) { if (t) rawG.w.push(t); }); }); }); }
    return rawG.w[i];
  }
  function dhText(kind, c) {
    var cm = study.com[kind][c], t = words(kind, cm.a, cm.a + cm.n);
    if (cm.big != null) t = doc.bigs[cm.big].t + ' ' + t;
    return t.replace(/[.:]$/, '');
  }
  function markDh(kind, c, cls) {
    var cm = study.com[kind][c];
    mark(kind, cm.a, cm.a + cm.n, cls);
    if (cm.big != null) { var b = page.querySelector('.big[data-big="' + cm.big + '"]'); if (b && cls === 'dh') b.classList.add('dh'); }
  }
  function bring(e) {                       // bring an element into the part of the screen the panel leaves free
    if (!e) return;
    var r = e.getBoundingClientRect(), free = sheet.hidden ? window.innerHeight : Math.max(160, sheet.getBoundingClientRect().top);
    if (r.top < 70 || r.bottom > free - 10) window.scrollBy({ top: r.top - Math.max(80, free * 0.4), behavior: 'smooth' });
  }
  // The passage the panel is showing (null when it shows something that is not a passage), and the
  // two arrows beside the close button that step to the passage before or after it.
  var curSeg = null, pendingPass = null;
  // As in the bar at the top, and as in a Hebrew book: left goes on, right goes back.
  var LEFT = '<svg viewBox="0 0 24 24" width="20" height="20" aria-hidden="true"><path d="M15 5l-7 7 7 7" fill="none" stroke="currentColor" stroke-width="2.4" stroke-linecap="round" stroke-linejoin="round"/></svg>';
  var RIGHT = '<svg viewBox="0 0 24 24" width="20" height="20" aria-hidden="true"><path d="M9 5l7 7-7 7" fill="none" stroke="currentColor" stroke-width="2.4" stroke-linecap="round" stroke-linejoin="round"/></svg>';
  var sheetnav = document.createElement('span');
  sheetnav.id = 'sheetnav'; sheetnav.hidden = true;
  sheetnav.innerHTML = '<button type="button" data-pstep="1" aria-label="Next passage" title="Next passage">' + LEFT + '</button>' +
    '<button type="button" data-pstep="-1" aria-label="Previous passage" title="Previous passage">' + RIGHT + '</button>';
  var sheeth = document.createElement('div'), sheett = document.createElement('div');
  sheeth.id = 'sheeth'; sheett.id = 'sheett';
  sheeth.innerHTML = '<span id="sheetgrip" aria-hidden="true"></span>';
  sheet.insertBefore(sheeth, sheet.firstChild);
  sheeth.appendChild($('sheetx')); sheeth.appendChild(sheetnav); sheeth.appendChild(sheett);
  // Dragging the head up or down gives the panel more or less of the screen; the choice is kept.
  var sheetFrac = parseFloat(ls('daf-sheet')) || 0, drag = null;
  function sizeSheet(px, moving) {
    var vh = window.innerHeight;
    if (px == null) { if (!sheetFrac) return; px = sheetFrac * vh; }
    px = Math.max(130, Math.min(vh - 64, px));
    sheet.style.height = px + 'px';
    sheet.style.maxHeight = 'none';
    if (!moving) document.body.style.setProperty('--sheet-pad', (px + 16) + 'px');   // while the finger moves, only the panel is resized
    return px;
  }
  // Touch events, not pointer events: on an iPhone the page behind starts to scroll and the pointer
  // is taken away, unless the touch itself is claimed as it moves.
  function dragStart(y) { drag = { y: y, h: sheet.getBoundingClientRect().height }; sheet.classList.add('dragging'); }
  function dragMove(y) { if (drag) sizeSheet(drag.h + drag.y - y, true); }
  function dragEnd() {
    if (!drag) return;
    drag = null; sheet.classList.remove('dragging');
    var h = sheet.getBoundingClientRect().height;
    document.body.style.setProperty('--sheet-pad', (h + 16) + 'px');
    sheetFrac = h / window.innerHeight;
    lset('daf-sheet', sheetFrac.toFixed(3));
    var fw = page.querySelector('.w.sg') || page.querySelector('.w.sel'); if (fw) bring(fw);
  }
  sheeth.addEventListener('touchstart', function (e) {
    if (e.touches.length !== 1 || e.target.closest('button')) return;
    dragStart(e.touches[0].clientY);
    e.preventDefault();
  }, { passive: false });
  sheeth.addEventListener('touchmove', function (e) {
    if (!drag) return;
    dragMove(e.touches[0].clientY);
    e.preventDefault();
  }, { passive: false });
  sheeth.addEventListener('touchend', dragEnd);
  sheeth.addEventListener('touchcancel', dragEnd);
  sheeth.addEventListener('mousedown', function (e) {
    if (e.button || e.target.closest('button')) return;
    dragStart(e.clientY);
    e.preventDefault();
  });
  window.addEventListener('mousemove', function (e) { if (drag) dragMove(e.clientY); });
  window.addEventListener('mouseup', dragEnd);
  window.addEventListener('resize', function () { if (!sheet.hidden) sizeSheet(); });
  function passOrder() {                    // the passages of this amud, in the order they stand on the daf
    var o = [];
    if (study) study.gw.forEach(function (x, j) { if (x[0] != null && wordEl.g[j] && o.indexOf(x[0]) < 0) o.push(x[0]); });
    return o;
  }
  function canStep(d) {
    if (!study || curSeg == null) return false;
    var o = passOrder(), k = o.indexOf(curSeg) + d;
    if (k >= 0 && k < o.length) return true;
    var i = index(cur) + d;
    return i >= 0 && i < meta.pages.length;
  }
  function openSheet(html, seg) {
    curSeg = seg == null ? null : seg;
    sheetb.innerHTML = html;
    var t = sheetb.querySelector('h3');       // the title rides in the head, beside the buttons
    sheett.innerHTML = t ? t.innerHTML : '';
    if (t) t.parentNode.removeChild(t);
    sheet.hidden = false; sizeSheet(); sheetb.scrollTop = 0; document.body.classList.add('sheet-open');
    veil();
    sheetnav.hidden = curSeg == null;
    Array.prototype.forEach.call(sheet.querySelectorAll('[data-pstep]'), function (b) { b.disabled = !canStep(+b.getAttribute('data-pstep')); });
  }
  function closeSheet() { sheet.hidden = true; curSeg = null; document.body.classList.remove('sheet-open'); }
  $('sheetx').addEventListener('click', function () { closeSheet(); clearMarks(); });
  var KIND = { r: 'רש"י', t: 'תוספות', g: 'גמרא' };
  var lastTap = null;                       // what the reader last touched, for a mistake report

  function abbrOf(t, kind, i) {
    var core = t.replace(/^[(\[]+/, '').replace(/[.,:;)\]]+$/, '');
    var own = study.ax && study.ax[kind] && study.ax[kind][i];   // what it means in this place
    if (own) return [core, own];
    return study.abbr && study.abbr[core] ? [core, study.abbr[core]] : null;
  }
  function skel(t) { return t.replace(/[^א-ת]/g, '').replace(/ך/g, 'כ').replace(/ם/g, 'מ').replace(/ן/g, 'נ').replace(/ף/g, 'פ').replace(/ץ/g, 'צ'); }

  function segComments(seg) {
    var out = [];
    ['r', 't'].forEach(function (k) {
      (study.com[k] || []).forEach(function (cm, c) { if (cm.g && study.gw[cm.g[0]] && study.gw[cm.g[0]][0] === seg) out.push([k, c]); });
    });
    return out;
  }
  function passageHtml(seg) {
    var s = study.segs[seg];
    if (!s) return '';
    return '<h4>The passage</h4><div class="he">' + esc(s.he) + '</div><div class="en">' + s.en + '</div>' +
      '<div class="pnav"><button type="button" data-pstep="1">' + LEFT + ' Next</button><button type="button" data-pstep="-1">Previous ' + RIGHT + '</button></div>';
  }
  function comsHtml(coms, on) {
    if (!coms.length) return '';
    var h = '<h4>Rashi and Tosafos here</h4><div class="row">';
    coms.forEach(function (x) {
      var hot = on.some(function (o) { return o[0] === x[0] && o[1] === x[1]; });
      h += '<button class="pill" data-com="' + x[0] + ':' + x[1] + '"' + (hot ? ' style="border-color:#c2410c"' : '') + '><small>' + KIND[x[0]] + '</small>' + esc(dhText(x[0], x[1])) + '</button>';
    });
    return h + '</div>';
  }
  // A whole passage, reached with the arrows: lit on the daf, with its English, its Rashi and Tosafos and its notes.
  function selectPassage(seg) {
    clearMarks();
    var first = -1;
    study.gw.forEach(function (x, j) { if (x[0] === seg && wordEl.g[j]) { wordEl.g[j].classList.add('sg'); if (first < 0) first = j; } });
    if (first < 0) return;
    var coms = segComments(seg);
    coms.forEach(function (x) { markDh(x[0], x[1], 'warm'); });
    lastTap = { kind: 'g', text: words('g', first, first + 7) };
    var h = '<h3>' + esc(words('g', first, first + 4).replace(/[.:]$/, '')) + ' …</h3>';
    var kEl = wordEl.g[first].closest('[data-k]');
    if (kEl) { var k = kEl.getAttribute('data-k'); h += '<p><span class="chipk k-' + k + '">' + esc(meta.cats[k].he) + ' · ' + esc(meta.cats[k].en) + '</span></p>'; flashChip(k); }
    h += comsHtml(coms, []) + passageHtml(seg) + notesHtml(seg);
    openSheet(h, seg);
    bring(wordEl.g[first]);
  }
  function stepPassage(d) {
    if (!study || curSeg == null) return;
    var o = passOrder(), k = o.indexOf(curSeg) + d;
    if (k >= 0 && k < o.length) { selectPassage(o[k]); return; }
    var i = index(cur) + d;                  // past the end of the amud: on to the one beside it
    if (i < 0 || i >= meta.pages.length) return;
    pendingPass = { m: M, page: meta.pages[i].page, last: d < 0 };
    go(M, meta.pages[i].page);
  }
  function notesHtml(seg) {
    var h = '';
    var ns = study.notes.map(function (n, i) { return [n, i]; }).filter(function (x) { return x[0].seg === seg; });
    if (ns.length) {
      h += '<h4>In the margin</h4><div class="row">';
      ns.forEach(function (x) {
        var n = x[0], lab = n.k === 'ein' ? 'עין משפט ' + n.m : n.k === 'mes' ? n.t : n.k === 'tor' ? n.t : 'ר"י הזקן';
        h += '<button class="pill" data-note="' + x[1] + '">' + esc(lab) + '</button>';
      });
      h += '</div>';
    }
    var bs = study.back.map(function (b, i) { return [b, i]; }).filter(function (x) { return x[0].seg === seg; });
    if (bs.length) {
      h += '<h4>Back of the volume</h4><div class="row">';
      bs.forEach(function (x) { h += '<button class="pill" data-back="' + x[1] + '">' + esc(x[0].s) + '</button>'; });
      h += '</div>';
    }
    return h;
  }

  function selectGemara(i) {
    clearMarks();
    var gw = study.gw[i], seg = gw[0], raw = rawWord(i), e = wordEl.g[i];
    lastTap = { kind: 'g', text: words('g', Math.max(0, i - 3), i + 4) };
    study.gw.forEach(function (x, j) { if (x[0] === seg && wordEl.g[j]) wordEl.g[j].classList.add('sg'); });
    e.classList.add('sel');
    var coms = segComments(seg), on = [];
    coms.forEach(function (x) {
      var cm = study.com[x[0]][x[1]], hit = i >= cm.g[0] && i < cm.g[1];
      markDh(x[0], x[1], hit ? 'dh' : 'warm');
      if (hit) on.push(x);
    });
    var h = '<h3>' + esc(raw.replace(/[.:]$/, '')) + '</h3>';
    if (gw[2]) h += '<div class="exp">' + esc(gw[2]) + '</div>';
    else { var ab = abbrOf(raw, 'g', i); if (ab) h += '<div class="exp">' + esc(ab[1]) + '</div>'; else if (gw[1] && !opts.nikud) h += '<div class="exp">' + esc(gw[1].replace(/[.,:;?!]+$/, '')) + '</div>'; }
    var lx = study.lex && (!study.lx || study.lx.indexOf(i) >= 0) && study.lex[skel(raw)];   // only where this passage bears the meaning out
    if (lx && lx.length) h += '<div class="lex"><b>' + esc(lx[0][0]) + '</b> ' + esc(lx[0][1]) + ' <small>(Jastrow)</small></div>';
    var kEl = e.closest('[data-k]');
    if (kEl) { var k = kEl.getAttribute('data-k'); h += '<p><span class="chipk k-' + k + '">' + esc(meta.cats[k].he) + ' · ' + esc(meta.cats[k].en) + '</span></p>'; flashChip(k); }
    h += comsHtml(coms, on) + passageHtml(seg) + notesHtml(seg);
    openSheet(h, seg);
    bring(e);
  }

  function selectComment(kind, c, tapped) {
    clearMarks();
    var cm = study.com[kind][c], pseg = null;
    mark(kind, cm.a, cm.b, 'cm'); markDh(kind, c, 'dh');
    lastTap = { kind: kind, text: dhText(kind, c) || words(kind, cm.a, Math.min(cm.b, cm.a + 6)) };
    var h = '<h3><small style="font-size:15px;opacity:.6">' + KIND[kind] + ' · </small>' + esc(dhText(kind, c) || '…') + '</h3>';
    if (tapped != null && wordEl[kind][tapped]) {
      var ab = abbrOf(wordEl[kind][tapped].textContent, kind, tapped);
      if (ab) h += '<p class="hs"><b>' + esc(ab[0]) + '</b> — ' + esc(ab[1]) + '</p>';
    }
    if (cm.g) {
      mark('g', cm.g[0], cm.g[1], 'tg');
      var seg = study.gw[cm.g[0]][0];
      if (study.segs[seg]) pseg = seg;
      h += '<h4>Explains these words of the Gemara</h4><div class="row"><button class="pill" data-goto="' + cm.g[0] + '">' + esc(words('g', cm.g[0], cm.g[1])) + ' ←</button></div>';
      h += passageHtml(seg);
    } else if (cm.p) {
      h += '<h4>Explains the Gemara on another amud</h4><div class="row"><a class="pill" href="/' + M + '/' + cm.p + '/">' + esc(pageName(cm.p)) + ' ←</a></div>';
    } else if (!cm.n) {
      h += '<p>This is the end of a comment that begins on the amud before.</p>';
    }
    var abs = {}, list = '';
    for (var i = cm.a; i < cm.b; i++) if (wordEl[kind][i]) { var a2 = abbrOf(wordEl[kind][i].textContent, kind, i); if (a2 && !abs[a2[0] + a2[1]]) { abs[a2[0] + a2[1]] = 1; list += '<b>' + esc(a2[0]) + '</b> ' + esc(a2[1]) + ' · '; } }
    if (list) h += '<h4>Abbreviations in this comment</h4><p class="hs">' + list.replace(/ · $/, '') + '</p>';
    openSheet(h, pseg);
  }

  function noteHtml(n) {
    var h = '';
    if (n.k === 'ein') {
      h += '<h3><small style="font-size:15px;opacity:.6">עין משפט · </small>' + esc(n.m) + '</h3><p class="hs">' + esc(n.t) + '</p>';
      n.src.forEach(function (s) {
        if (s.h) h += '<details><summary>' + esc(s.t) + '</summary><div class="he">' + esc(s.h) + '</div><a href="' + s.u + '" target="_blank" rel="noopener">Open on Sefaria</a></details>';
        else h += '<p class="hs">' + esc(s.t) + ' — <a href="' + s.u + '" target="_blank" rel="noopener" style="font-family:system-ui;font-size:14px">Open on Sefaria</a></p>';
      });
    } else if (n.k === 'mes') {
      h += '<h3><small style="font-size:15px;opacity:.6">מסורת הש"ס · </small>' + esc(n.t) + '</h3>';
      if (n.h) h += '<div class="he">' + esc(n.h) + '</div>';
      h += n.p ? '<div class="row"><a class="pill" href="/' + (n.m || M) + '/' + n.p + '/">' + esc(placeName((n.m || M) + '/' + n.p)) + ' ←</a></div>' : '<p><a href="' + n.u + '" target="_blank" rel="noopener">Open on Sefaria</a></p>';
    } else if (n.k === 'tor') {
      h += '<h3><small style="font-size:15px;opacity:.6">תורה אור · </small>' + esc(n.t) + '</h3><div class="he">' + esc(n.h) + '</div><p><a href="' + n.u + '" target="_blank" rel="noopener">Open on Sefaria</a></p>';
    } else {
      h += '<h3>תוספות ר"י הזקן</h3><div class="hs">' + esc(n.h) + '</div>';
    }
    return h;
  }
  function selectNote(ni) {
    clearMarks();
    var n = study.notes[ni];
    study.gw.forEach(function (x, j) { if (x[0] === n.seg && wordEl.g[j]) wordEl.g[j].classList.add('sg'); });
    var m = page.querySelector('.mg[data-note="' + ni + '"]'); if (m) m.classList.add('on');
    openSheet(noteHtml(n) + '<h4>On this passage</h4><div class="row"><button class="pill" data-goto="' + n.w + '">' + esc(words('g', n.w, n.w + 5)) + ' ←</button></div>');
  }

  function drawBack() {
    if (!study || !study.back || !study.back.length) { back.hidden = true; back.innerHTML = ''; return; }
    var h = '<details class="fold" id="backall"><summary>מאחורי הגמרא <small>' + study.back.length + '</small></summary>';
    study.back.forEach(function (b, i) {
      h += '<details id="back' + i + '"><summary>' + esc(b.s) + '<small>' + esc(b.r) + '</small></summary>' +
        '<p><button data-goto="' + b.w + '">על: ' + esc(rawWords(b.w, 5)) + ' ←</button></p>' +
        '<div class="txt">' + b.h + '</div><a href="' + b.u + '" target="_blank" rel="noopener">Open on Sefaria</a></details>';
    });
    back.innerHTML = h + '</details>'; back.hidden = false;
  }
  function rawWords(i, n) { var o = []; for (var j = i; j < i + n; j++) { var w = rawWord(j); if (w) o.push(w); } return o.join(' '); }
  function gotoWord(i) {
    var e = wordEl.g[i]; if (!e) return;
    var seg = study.gw[i][0];
    Array.prototype.forEach.call(page.querySelectorAll('.sg'), function (x) { x.classList.remove('sg'); });
    study.gw.forEach(function (x, j) { if (x[0] === seg && wordEl.g[j]) wordEl.g[j].classList.add('sg'); });
    veil();
    var r = e.getBoundingClientRect();
    window.scrollBy({ top: r.top - 110, behavior: 'smooth' });
  }

  function followRef(kind, ri) {
    var r = study.refs[kind][ri][2];
    if (r.p) go(r.m || M, r.p);
    else if (r.u) window.open(r.u, '_blank', 'noopener');
  }

  page.addEventListener('click', function (e) {
    var t = e.target;
    if (!study) {                                   // plain pages: point to the colour's entry in the key
      var k = t.closest && t.closest('[data-k]');
      if (k) flashChip(k.getAttribute('data-k'));
      var ln0 = t.closest && t.closest('.ln');
      if (ln0) lastTap = { kind: ln0.getAttribute('data-kind'), text: ln0.textContent.slice(0, 60) };
      return;
    }
    var note = t.closest('.mg[data-note]');
    if (note) { selectNote(+note.getAttribute('data-note')); return; }
    var big = t.closest('.big');
    if (big) {
      var kind0 = big.getAttribute('data-kind'), bi = +big.getAttribute('data-big');
      var cs = study.com[kind0] || [];
      for (var c0 = 0; c0 < cs.length; c0++) if (cs[c0].big === bi) { selectComment(kind0, c0); return; }
      return;
    }
    var w = t.closest('.w');
    if (!w) { closeSheet(); clearMarks(); return; }
    var kind = w.closest('.ln').getAttribute('data-kind'), i = +w.getAttribute('data-i');
    if (refAt[kind][i] != null) { followRef(kind, refAt[kind][i]); return; }
    if (kind === 'g') selectGemara(i);
    else { var c = comOf(kind, i); if (c >= 0) selectComment(kind, c, i); }
  });
  function sheetClick(e) {
    var b = e.target.closest('[data-com],[data-goto],[data-note],[data-back],[data-pstep]');
    if (!b) return;
    if (b.hasAttribute('data-pstep')) stepPassage(+b.getAttribute('data-pstep'));
    else if (b.hasAttribute('data-com')) {
      var p = b.getAttribute('data-com').split(':');
      selectComment(p[0], +p[1]);
      var cm = study.com[p[0]][+p[1]];
      bring(wordEl[p[0]][cm.a]);
    } else if (b.hasAttribute('data-goto')) gotoWord(+b.getAttribute('data-goto'));
    else if (b.hasAttribute('data-note')) selectNote(+b.getAttribute('data-note'));
    else if (b.hasAttribute('data-back')) {
      var d = $('back' + b.getAttribute('data-back'));
      if (d) { if ($('backall')) $('backall').open = true; d.open = true; closeSheet(); d.scrollIntoView({ behavior: 'smooth', block: 'start' }); }
    }
  }
  sheet.addEventListener('click', sheetClick);
  back.addEventListener('click', function (e) { var b = e.target.closest('[data-goto]'); if (b && study) gotoWord(+b.getAttribute('data-goto')); });

  /* ---------- menu: bookmark, night, layers, print, report ---------- */
  var bmenu = $('bmenu');
  function setNight(on) { document.body.classList.toggle('night', on); var m = document.querySelector('meta[name=theme-color]'); if (m) m.content = on ? '#161514' : '#2b2a28'; }
  (function () {
    var n = ls('daf-night');
    setNight(n === '1' || (n == null && window.matchMedia && window.matchMedia('(prefers-color-scheme: dark)').matches));
    if (ls('daf-nocolor')) document.body.classList.add('nocolor');
  })();
  function syncMenu() {
    $('onight').checked = document.body.classList.contains('night');
    $('ocolor').checked = !document.body.classList.contains('nocolor');
    $('onikud').checked = opts.nikud; $('omargin').checked = opts.margin;
    var has = !!study;
    ['lnikud', 'lmargin'].forEach(function (id) {
      $(id).classList.toggle('off', !has);
      $(id).querySelector('small').textContent = has ? '' : '(not on this page yet)';
    });
    var mk = ls('daf-mark');
    var ml = parseLoc(mk), at = !!ml && ml.m === M && ml.p === cur;
    $('mmark').textContent = at ? '★ Bookmarked here — tap to remove' : '☆ Bookmark this daf';
    $('mgo').hidden = !ml || at;
    if (ml) $('mgo').textContent = '→ Go to my bookmark: ' + masName(ml.m) + ' ' + pageName(ml.p);
  }
  function toggleMenu(open) {
    var o = open == null ? menu.hidden : open;
    menu.hidden = !o; bmenu.setAttribute('aria-expanded', o ? 'true' : 'false');
    if (o) { syncMenu(); closeSheet(); }
  }
  bmenu.addEventListener('click', function () { toggleMenu(); });
  document.addEventListener('click', function (e) { if (!menu.hidden && !menu.contains(e.target) && !bmenu.contains(e.target)) toggleMenu(false); });
  $('onight').addEventListener('change', function () { setNight(this.checked); lset('daf-night', this.checked ? '1' : '0'); });
  $('ocolor').addEventListener('change', function () { document.body.classList.toggle('nocolor', !this.checked); lset('daf-nocolor', this.checked ? '' : '1'); });
  $('onikud').addEventListener('change', function () { opts.nikud = this.checked; lset('daf-nikud', opts.nikud ? '1' : ''); closeSheet(); redraw(); });
  $('omargin').addEventListener('change', function () { opts.margin = this.checked; lset('daf-margin', opts.margin ? '1' : ''); closeSheet(); redraw(); });
  $('mmark').addEventListener('click', function () { var ml = parseLoc(ls('daf-mark')); lset('daf-mark', ml && ml.m === M && ml.p === cur ? '' : here()); syncMenu(); });
  $('mgo').addEventListener('click', function () { var ml = parseLoc(ls('daf-mark')); if (ml) { toggleMenu(false); go(ml.m, ml.p); } });

  // Printing: one daf to one sheet of paper, in its colours. The sizing is done in the print style sheet.
  $('mprint').addEventListener('click', function () { toggleMenu(false); closeSheet(); clearMarks(); setTimeout(function () { window.print(); }, 120); });

  $('mreport').addEventListener('click', function () {
    toggleMenu(false);
    var where = pageName(cur) + (lastTap ? ' · ' + KIND[lastTap.kind] + ' · "' + lastTap.text + '"' : '');
    openSheet('<h3 style="direction:ltr;text-align:left;font-family:system-ui;font-size:19px">Report a mistake</h3>' +
      '<p>' + esc(where) + '</p><p style="font-size:13px;opacity:.7">Tap the word or line first and it is added here.</p>' +
      '<textarea id="rtext" placeholder="What is wrong?"></textarea>' +
      '<div class="act"><button class="go" id="rsend">Send</button><button id="rcopy">Copy</button></div><p id="rmsg" style="font-size:13px"></p>');
    var body = function () { return meta.en + ' ' + cur + ' (' + where + ')\n' + $('rtext').value + '\n' + location.origin + '/' + here() + '/'; };
    $('rsend').addEventListener('click', function () {
      location.href = 'mailto:danilevy9@gmail.com?subject=' + encodeURIComponent('Daf — mistake on ' + meta.en + ' ' + cur) + '&body=' + encodeURIComponent(body());
    });
    $('rcopy').addEventListener('click', function () {
      var done = function () { $('rmsg').textContent = 'Copied.'; };
      if (navigator.clipboard) navigator.clipboard.writeText(body()).then(done, function () {}); else { $('rtext').value = body(); $('rtext').select(); document.execCommand('copy'); done(); }
    });
  });

  /* ---------- search across the masechta ---------- */
  var sIdx = null, sFor = null, sBusy = false, search = $('search'), sq = $('sq'), sres = $('sres'), sstat = $('sstat');
  function norm(s) { return s.replace(/[^א-ת ]/g, '').replace(/\s+/g, ' ').trim(); }
  function buildSearch() {
    if (sFor !== M) { sIdx = null; sFor = M; }           // the search is of the masechta that is open
    if (sIdx || sBusy) return Promise.resolve();
    sBusy = true; sstat.textContent = 'Reading the masechta…';
    var names = meta.pages.map(function (p) { return p.page; }), out = [], at = 0, m0 = M;
    function next() {
      if (M !== m0) { sBusy = false; return; }
      if (at >= names.length) { sIdx = out; sBusy = false; return; }
      var batch = names.slice(at, at + 12); at += 12;
      return Promise.all(batch.map(function (p) { return getPage(p).catch(function () { return null; }); })).then(function (ds) {
        ds.forEach(function (d) {
          if (!d) return;
          ['g', 'r', 't'].forEach(function (k) {
            var text = '', starts = [], raws = [];
            d.lines.forEach(function (l) {
              if (l.k !== k) return;
              var raw = l.r.map(function (r) { return r[1]; }).join(''), n = norm(raw);
              starts.push(text.length); raws.push(raw); text += n + ' ';
            });
            if (text) out.push({ p: d.page, k: k, text: text, starts: starts, raws: raws });
          });
        });
        sstat.textContent = 'Reading the masechta… ' + Math.min(at, names.length) + ' of ' + names.length;
        return next();
      });
    }
    return Promise.resolve(next());
  }
  function runSearch() {
    var q = norm(sq.value);
    sres.innerHTML = '';
    if (q.length < 2) { sstat.textContent = sIdx ? 'Type two letters or more.' : sstat.textContent; return; }
    if (!sIdx) return;
    var hits = [], total = 0;
    sIdx.forEach(function (e) {
      var from = 0, pos;
      while ((pos = e.text.indexOf(q, from)) >= 0) {
        total++;
        if (hits.length < 250) {
          var li = 0; while (li + 1 < e.starts.length && e.starts[li + 1] <= pos) li++;
          var endLi = li; while (endLi + 1 < e.starts.length && e.starts[endLi + 1] < pos + q.length) endLi++;
          hits.push({ m: M, page: e.p, k: e.k, li: li, end: endLi, text: e.raws.slice(li, endLi + 1).join(' ') });
        }
        from = pos + q.length;
      }
    });
    sstat.textContent = total ? total + (total === 1 ? ' place' : ' places') + (total > hits.length ? ', showing the first ' + hits.length : '') : 'Nothing found.';
    var frag = document.createDocumentFragment();
    hits.forEach(function (h, n) {
      var li = document.createElement('li');
      li.innerHTML = '<b>' + esc(pageName(h.page).replace('דף ', '')) + '</b><i>' + KIND[h.k] + '</i><span class="' + (h.k === 'g' ? '' : 'c') + '">' + esc(h.text) + '</span>';
      li.addEventListener('click', function () { search.hidden = true; pendingFind = h; if (cur === h.page) { pendingFind = null; showFound(h); } else show(h.page); });
      frag.appendChild(li);
    });
    sres.appendChild(frag);
  }
  function showFound(h) {
    clearMarks();
    var first = null;
    for (var i = h.li; i <= h.end; i++) { var e = lineEl[h.k][i]; if (e) { e.classList.add('found'); first = first || e; } }
    if (first) { var r = first.getBoundingClientRect(); window.scrollBy({ top: r.top - window.innerHeight * 0.3, behavior: 'smooth' }); }
  }
  $('bsearch').addEventListener('click', function () {
    toggleMenu(false); closeSheet(); search.hidden = false; sq.focus();
    buildSearch().then(function () { if (sIdx) { sstat.textContent = 'Gemara, Rashi and Tosafos, all 162 amudim.'; runSearch(); } });
  });
  $('sx').addEventListener('click', function () { search.hidden = true; });
  var sTimer = null;
  sq.addEventListener('input', function () { clearTimeout(sTimer); sTimer = setTimeout(runSearch, 180); });

  /* ---------- moving about ---------- */
  prevBtn.addEventListener('click', function () { step(-1); });
  nextBtn.addEventListener('click', function () { step(1); });
  pick.addEventListener('change', function () { show(pick.value); });
  mpick.addEventListener('change', function () {
    // back to where the reader was in that masechta, or its first page
    var was = parseLoc(ls('daf-at-' + mpick.value));
    go(mpick.value, was ? was.p : null);
  });
  document.addEventListener('keydown', function (e) {
    if (e.key === 'Escape') { search.hidden = true; toggleMenu(false); closeSheet(); return; }
    if (e.target === pick || e.target === mpick || e.target === sq || (e.target.tagName === 'TEXTAREA')) return;
    if (e.key === 'ArrowLeft') step(1);      // Hebrew book: next page is to the left
    if (e.key === 'ArrowRight') step(-1);
  });
  window.addEventListener('resize', function () { if (doc) { rescale(); } });
  window.addEventListener('hashchange', function () {
    var l = parseLoc(location.hash);
    if (l) go(l.m, l.p, 'replace');
  });
  // back and forward
  window.addEventListener('popstate', function () {
    var l = pathLoc();
    if (l && (l.m !== M || l.p !== cur)) go(l.m, l.p, false);
    else { head(); if (atHome()) drawEnglish(); }
  });
  // a link to another amud opens it here, without loading the site again
  document.addEventListener('click', function (e) {
    if (e.defaultPrevented || e.button || e.metaKey || e.ctrlKey || e.shiftKey || e.altKey || !e.target.closest) return;
    var a = e.target.closest('a[href]');
    if (!a || a.target) return;
    var m = /^\/([a-z-]+)\/(\d+[ab])\/?$/.exec(a.getAttribute('href'));
    if (!m || !shas.length) return;
    e.preventDefault();
    var up = !!a.closest('#pager');
    go(m[1], m[2]).then(function () { if (up) window.scrollTo(0, 0); });
  });

  var fontsReady = document.fonts && document.fonts.load ? Promise.all([
    document.fonts.load('18px "Mekorot Rashi"', 'א'),
    document.fonts.load('27px "Mekorot Vilna"', 'א'),
    document.fonts.load('27px "Mekorot Vilna Bold"', 'א')
  ]).catch(function () {}) : Promise.resolve();

  function getMeta(slug) {
    if (metas[slug]) return Promise.resolve(metas[slug]);
    return fetch('/data/' + slug + '/index.json').then(function (r) { if (!r.ok) throw new Error('no masechta'); return r.json(); })
      .then(function (d) { metas[slug] = d; return d; });
  }
  // Open a masechta at a page. The page list, the sizes and the search all belong to the masechta.
  function go(slug, p, push) {
    if (!shas.some(function (x) { return x.slug === slug; })) slug = shas[0].slug;
    if (slug === M) { show(p || meta.pages[0].page, push); return Promise.resolve(); }
    return getMeta(slug).then(function (d) {
      M = slug; meta = d;
      sres.innerHTML = ''; sstat.textContent = '';
      if (note) note.textContent = '';
      mpick.value = slug;
      sq.placeholder = 'חיפוש במסכת ' + d.masechta;
      var allStudy = d.pages.every(function (x) { return x.s; });   // mark pages only while some lack the tap layer
      pick.innerHTML = '';
      d.pages.forEach(function (x) {
        var o = document.createElement('option');
        o.value = x.page;
        o.textContent = 'דף ' + x.daf + (x.amud === 'a' ? '.' : ':') + (allStudy || !x.s ? '' : ' ✦');
        pick.appendChild(o);
      });
      show(p || d.pages[0].page, push);
      keepOffline(slug);
    }).catch(function () {
      page.innerHTML = '<div id="err">This masechta could not be loaded. Check your connection and try again.</div>';
    });
  }

  Promise.all([fetch('/data/shas.json').then(function (r) { return r.json(); }), fontsReady]).then(function (res) {
    shas = res[0].masechtos;
    shas.forEach(function (x) {
      var o = document.createElement('option');
      o.value = x.slug; o.textContent = x.he;
      mpick.appendChild(o);
    });
    // open where the reader stopped last time
    // open the amud in the address; at the front page, where the reader stopped last time
    var l = pathLoc(), mo = /^\/([a-z-]+)\/?$/.exec(location.pathname);
    if (l) return go(l.m, l.p, 'replace');
    if (mo && shas.some(function (x) { return x.slug === mo[1]; })) { l = parseLoc(ls('daf-at-' + mo[1])); return go(mo[1], l && l.m === mo[1] ? l.p : null, 'replace'); }
    l = parseLoc(ls('daf-last')) || { m: OLD, p: null };
    return go(l.m, l.p, false);
  }).then(function () {
    document.documentElement.setAttribute('data-ready', '1');
  }).catch(function () {
    page.innerHTML = '<div id="err">The site data could not be loaded. Check your connection and try again.</div>';
  });

  // Offline: a service worker keeps the site on the device. The reader itself is saved at once;
  // each masechta is saved when it is first opened, pages first and then what a tap opens.
  var note = $('offline'), swOn = 'serviceWorker' in navigator && location.protocol !== 'file:', wantOff = null;
  function keepOffline(slug) {
    wantOff = slug;
    if (!swOn) return;
    navigator.serviceWorker.ready.then(function (reg) { if (reg.active) reg.active.postMessage({ fill: slug }); }).catch(function () {});
  }
  if (swOn) {
    var sw = navigator.serviceWorker, had = !!sw.controller, reloading = false;
    // when a newer copy of the site takes over, show it at once
    sw.addEventListener('controllerchange', function () {
      if (!had || reloading) return;
      reloading = true; location.reload();
    });
    sw.addEventListener('message', function (e) {
      var d = e.data || {};
      if (!note || d.slug !== M) return;
      if (d.filled) note.textContent = masName(d.slug) + ' is saved on this device. It will open without a connection.';
      else if (d.left) note.textContent = 'Saving ' + masName(d.slug) + ' on this device…';
    });
    sw.register('/sw.js', { updateViaCache: 'none' }).then(function (reg) {
      // an app left open on the home screen is never loaded afresh, so look for a new version
      // whenever it comes back to the front, and once an hour while it stays open
      var check = function () { if (navigator.onLine !== false) reg.update().catch(function () {}); };
      document.addEventListener('visibilitychange', function () { if (document.visibilityState === 'visible') check(); });
      setInterval(check, 3600000);
      return sw.ready;
    }).then(function () { if (wantOff) keepOffline(wantOff); }).catch(function () {});
  }
})();
