// Writes the pages a search engine reads. Run by Vercel on every deployment (vercel.json), and by hand
// with --stamp before a commit:   node web/prerender.mjs --stamp
//
// The reader is one program (public/app.js) that draws any amud from public/data. A search engine
// wants more than that: an address for every amud, the words of the amud in the page before any
// program runs, and plain links from one page to the next. So for every amud in public/data this
// writes public/<masechta>/<amud>/index.html (the reader's own page, with that amud's text, title,
// description and links already in it, and — where the study file has it — that amud's Steinsaltz
// English in a collapsed section below the daf), for every masechta public/<masechta>/index.html
// (a list of its amudim by perek), and the front page, sitemap.xml and robots.txt. Nothing here is
// typed by hand, so a masechta added to public/data has its pages the next time this runs.
//
// The amud and masechta pages and the sitemap are not kept in the repository (.gitignore). The front
// page is, because the service worker's version is worked out from it (build/make.py).
import fs from 'node:fs';
import path from 'node:path';
import crypto from 'node:crypto';
import { fileURLToPath } from 'node:url';

const ROOT = path.resolve(path.dirname(fileURLToPath(import.meta.url)), '..');
const OUT = path.join(ROOT, 'public'), DATA = path.join(OUT, 'data');
const SITE = 'https://easyshas.com', NAME = 'צורת הדף';
const STAMP = process.argv.includes('--stamp');
const TODAY = new Date().toISOString().slice(0, 10);

const SEDER = [
  ['זרעים', ['berakhot']],
  ['מועד', ['shabbat', 'eruvin', 'pesachim', 'shekalim', 'yoma', 'sukkah', 'beitzah', 'roshhashanah', 'taanit', 'megillah', 'moedkatan', 'chagigah']],
  ['נשים', ['yevamot', 'ketubot', 'nedarim', 'nazir', 'sotah', 'gittin', 'kiddushin']],
  ['נזיקין', ['bavakamma', 'bavametzia', 'bavabatra', 'sanhedrin', 'makkot', 'shevuot', 'avodahzarah', 'horayot']],
  ['קדשים', ['zevachim', 'menachot', 'chullin', 'bekhorot', 'arakhin', 'temurah', 'keritot', 'meilah', 'tamid']],
  ['טהרות', ['niddah']],
];

const read = (f) => JSON.parse(fs.readFileSync(f, 'utf8'));
const esc = (s) => String(s).replace(/&/g, '&amp;').replace(/</g, '&lt;').replace(/>/g, '&gt;').replace(/"/g, '&quot;');
const fill = (tpl, o) => tpl.replace(/\{\{(\w+)\}\}/g, (_, k) => (k in o ? o[k] : ''));
const ld = (o) => JSON.stringify(o).replace(/</g, '\\u003c');
function put(rel, body) {
  const f = path.join(OUT, rel);
  fs.mkdirSync(path.dirname(f), { recursive: true });
  fs.writeFileSync(f, body);
}

const shell = fs.readFileSync(path.join(ROOT, 'web', 'shell.html'), 'utf8');
const shas = read(path.join(DATA, 'shas.json')).masechtos;
const dafName = (pg) => 'דף ' + pg.daf + (pg.amud === 'a' ? '.' : ':');
const list = (a) => (a.length > 1 ? a.slice(0, -1).join(', ') + ' ו' + a[a.length - 1] : a[0]);

// when each page last changed: kept in web/lastmod.json, by a mark of the page's contents
const lockFile = path.join(ROOT, 'web', 'lastmod.json');
const lock = fs.existsSync(lockFile) ? read(lockFile) : {};
const seen = {};
function changed(key, bytes) {
  const h = crypto.createHash('sha1').update(bytes).digest('hex').slice(0, 10);
  const was = lock[key];
  seen[key] = was && was[0] === h ? was : [h, TODAY];
  return seen[key][1];
}
const latest = (a) => a.reduce((x, y) => (y > x ? y : x), '2000-01-01');

// every amud of the site in the order of the Shas
const all = [];
for (const m of shas) {
  m.meta = read(path.join(DATA, m.slug, 'index.json'));
  for (const pg of m.meta.pages) all.push({ m, pg });
}

// the links to every masechta, by seder: on every page
function shasNav() {
  const by = Object.fromEntries(shas.map((m) => [m.slug, m]));
  const placed = new Set();
  let h = '<h2>מסכתות הש״ס</h2>';
  const row = (name, ms) => (ms.length ? '<p><b>' + name + '</b> ' + ms.map((m) => '<a href="/' + m.slug + '/">' + esc(m.he) + '</a>').join(' ') + '</p>' : '');
  for (const [name, slugs] of SEDER) {
    const ms = slugs.filter((s) => by[s]).map((s) => by[s]);
    ms.forEach((m) => placed.add(m.slug));
    h += row('סדר ' + name, ms);
  }
  h += row('ועוד', shas.filter((m) => !placed.has(m.slug)));
  return h;
}
const SHASNAV = shasNav();

// the words of the amud as plain text: the Gemara, then Rashi, then Tosafos
function words(doc) {
  const by = { g: [], r: [], t: [] };
  const lines = doc.lines.map((l, i) => ({ l, i }));
  const before = {};                       // an opening word set large stands before its line
  for (const b of doc.bigs || []) {
    const mine = lines.filter((x) => x.l.k === b.k);
    const at = mine.find((x) => Math.abs(x.l.y - b.y) < 1) || mine.find((x) => x.l.y >= b.y);
    if (at) (before[at.i] = before[at.i] || []).push(b.t);
  }
  if (doc.box && doc.box.t) by.g.push('<b>' + esc(doc.box.t) + '</b> ');
  for (const { l, i } of lines) {
    if (!by[l.k]) continue;
    let h = (before[i] || []).map((t) => '<b>' + esc(t) + '</b> ').join('');
    for (const r of l.r) {
      const t = esc(r[1]);
      h += r[0] === 'n' ? t : r[0] === 'sm' ? '<small>' + t + '</small>' : '<b>' + t + '</b>';
    }
    by[l.k].push(h + ' ');
  }
  const para = (a) => a.join('').replace(/\s+/g, ' ').replace(/<\/b> ?<b>/g, ' ').replace(/\s+/g, ' ').trim()
    .split(/(?<=:(?:<\/\w+>)?) /).filter(Boolean).map((p) => '<p>' + p + '</p>').join('\n');
  const names = { g: 'גמרא', r: 'רש״י', t: 'תוספות' };
  let h = '';
  for (const k of ['g', 'r', 't']) if (by[k].length) h += '<section><h2>' + names[k] + '</h2>\n' + para(by[k]) + '\n</section>\n';
  return { html: h, kinds: ['g', 'r', 't'].filter((k) => by[k].length).map((k) => names[k]) };
}

const crumbs = (items) => ld({ '@context': 'https://schema.org', '@type': 'BreadcrumbList',
  itemListElement: items.map((x, i) => ({ '@type': 'ListItem', position: i + 1, name: x[0], item: x[1] })) });

// The same sentences app.js writes when the reader moves to another amud. Only b, i and br are kept,
// which is all the study build leaves in a passage's English. An amud with no study file, or no
// English in it, gets no section.
const EN_ATTR = 'English from the William Davidson Talmud (Koren Steinsaltz), CC BY-NC, via Sefaria. <a href="/credits.html">Credits</a>';
function englishInner(segs) {
  if (!Array.isArray(segs) || !segs.length) return '';
  let ps = '';
  for (const s of segs) {
    const t = String((s && s.en) || '').replace(/<(?!\/?(?:b|i|br)\b)[^>]*>/gi, '').trim();
    if (t) ps += '<p>' + t + '</p>';
  }
  if (!ps) return '';
  return '<details><summary>English (Steinsaltz)</summary><div class="enbody">' + ps + '</div><p class="enattr">' + EN_ATTR + '</p></details>';
}
function englishSection(slug, page) {
  const f = path.join(DATA, slug, 'study', page + '.json');
  if (!fs.existsSync(f)) return '';
  let segs;
  try { segs = JSON.parse(fs.readFileSync(f, 'utf8')).segs; }
  catch (e) { return ''; }
  const inner = englishInner(segs);
  if (!inner) return '';
  return '<section id="english" lang="en" dir="ltr" data-at="' + slug + '/' + page + '">' + inner + '</section>';
}

const sitemap = [];
let count = 0, withEn = 0;

/* ---------- an amud ---------- */
const perMas = new Map();
all.forEach(({ m, pg }, i) => {
  const file = path.join(DATA, m.slug, pg.page + '.json');
  const bytes = fs.readFileSync(file), doc = JSON.parse(bytes.toString('utf8'));
  const mod = changed(m.slug + '/' + pg.page, bytes);
  const name = m.he + ' ' + dafName(pg), url = SITE + '/' + m.slug + '/' + pg.page + '/';
  const w = words(doc);
  const perek = doc.perek ? (doc.perekNum ? 'פרק ' + doc.perekNum + ' – ' + doc.perek : 'פרק ' + doc.perek) : '';
  const desc = 'מסכת ' + m.he + ' דף ' + pg.daf + ' עמוד ' + (pg.amud === 'a' ? 'א' : 'ב') +
    (doc.perek ? ', פרק ' + (doc.perekNum ? doc.perekNum + ' (' + doc.perek + ')' : doc.perek) : '') + ': ' +
    list(w.kinds.length ? w.kinds : ['גמרא']) + ' בצורת הדף של ש״ס וילנא, שורה מול שורה, כטקסט חי.';
  const link = (o, before) => {
    if (!o) return '<a id="' + (before ? 'aprev' : 'anext') + '" rel="' + (before ? 'prev' : 'next') + '" hidden></a>';
    const t = (o.m === m ? '' : o.m.he + ' ') + dafName(o.pg);
    return '<a id="' + (before ? 'aprev' : 'anext') + '" rel="' + (before ? 'prev' : 'next') + '" href="/' + o.m.slug + '/' + o.pg.page + '/">' + (before ? '→ ' + esc(t) : esc(t) + ' ←') + '</a>';
  };
  const pager = link(all[i - 1], true) +
    '<span id="pmid"><h1 id="ptitle">' + esc(name) + '</h1><a id="amas" href="/' + m.slug + '/">כל דפי מסכת ' + esc(m.he) + '</a></span>' +
    link(all[i + 1], false);
  const english = englishSection(m.slug, pg.page);
  if (english) withEn++;
  put(path.join(m.slug, pg.page, 'index.html'), fill(shell, {
    title: esc(name + ' – ' + NAME), desc: esc(desc), url, ogtype: 'article',
    ld: crumbs([[NAME, SITE + '/'], ['מסכת ' + m.he, SITE + '/' + m.slug + '/'], [name, url]]),
    static: '<article class="static">\n' + (perek ? '<p class="sperek">' + esc(perek) + '</p>\n' : '') + w.html + '</article>',
    pager, intro: '', shasnav: SHASNAV, english,
  }));
  sitemap.push([url, mod]);
  count++;
  if (!perMas.has(m)) perMas.set(m, []);
  perMas.get(m).push({ pg, perek, mod });
});

/* ---------- a masechta: its amudim, by perek ---------- */
const plain = (o) => `<!DOCTYPE html>
<html lang="he" dir="rtl">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>${o.title}</title>
<meta name="description" content="${o.desc}">
<link rel="canonical" href="${o.url}">
<meta property="og:title" content="${o.title}">
<meta property="og:description" content="${o.desc}">
<meta property="og:url" content="${o.url}">
<meta property="og:type" content="website">
<meta property="og:locale" content="he_IL">
<meta property="og:site_name" content="${NAME}">
<meta property="og:image" content="${SITE}/og.jpg">
<meta property="og:image:width" content="1200">
<meta property="og:image:height" content="630">
<meta name="twitter:card" content="summary_large_image">
${o.ld ? '<script type="application/ld+json">' + o.ld + '</script>\n' : ''}<meta name="theme-color" content="#2b2a28">
<link rel="icon" href="/icons/icon-192.png">
<link rel="apple-touch-icon" href="/icons/icon-180.png">
<link rel="stylesheet" href="/style.css">
<script>
/* Google Analytics (G-X3GRL97VWY), page views only. Counting is on from the first visit
   unless the reader has turned it off (public/app.js shows the notice and the off switch).
   This copy covers the pages app.js does not run on: a masechta's list and the credits. */
(function () {
  try { if (localStorage.getItem('daf-consent') === '0') return; } catch (e) { return; }
  if (!/^(www\.)?easyshas\.com$/.test(location.hostname)) return;
  window.dataLayer = window.dataLayer || [];
  window.gtag = function () { window.dataLayer.push(arguments); };
  window.gtag('consent', 'default', { ad_storage: 'denied', ad_user_data: 'denied', ad_personalization: 'denied', analytics_storage: 'granted' });
  window.gtag('js', new Date());
  window.gtag('config', 'G-X3GRL97VWY', { allow_google_signals: false, allow_ad_personalization_signals: false });
  var sc = document.createElement('script');
  sc.async = true; sc.src = 'https://www.googletagmanager.com/gtag/js?id=G-X3GRL97VWY';
  document.head.appendChild(sc);
})();
</script>
</head>
<body class="plain">
<header id="ptop"><a href="/">${NAME}</a></header>
<main id="list">
${o.body}
</main>
<nav id="shas" dir="rtl" aria-label="מסכתות">${SHASNAV}</nav>
<footer id="foot" dir="ltr" lang="en">
  <p>Gemara, Rashi and Tosafos set line for line as in the Vilna Shas. <a href="/credits.html">Credits</a></p>
</footer>
</body>
</html>
`;
shas.forEach((m, k) => {
  const pages = perMas.get(m), first = pages[0].pg, last = pages[pages.length - 1].pg;
  const url = SITE + '/' + m.slug + '/', mod = latest(pages.map((x) => x.mod));
  let body = '<h1>מסכת ' + esc(m.he) + '</h1>\n<p class="lede">' + dafName(first) + ' עד ' + dafName(last) + ', ' + pages.length +
    ' עמודים בצורת הדף של ש״ס וילנא: גמרא, רש״י ותוספות שורה מול שורה.</p>\n';
  let open = null;
  for (const x of pages) {
    if (x.perek !== open) { body += (open === null ? '' : '</p>\n') + '<h2>' + esc(x.perek || 'דפים') + '</h2>\n<p class="dapim">'; open = x.perek; }
    body += '<a href="/' + m.slug + '/' + x.pg.page + '/" title="' + esc(m.he + ' ' + dafName(x.pg)) + '">' + x.pg.daf + (x.pg.amud === 'a' ? '.' : ':') + '</a> ';
  }
  body += '</p>\n<p class="sides">' +
    (shas[k - 1] ? '<a rel="prev" href="/' + shas[k - 1].slug + '/">→ מסכת ' + esc(shas[k - 1].he) + '</a>' : '<span></span>') +
    (shas[k + 1] ? '<a rel="next" href="/' + shas[k + 1].slug + '/">מסכת ' + esc(shas[k + 1].he) + ' ←</a>' : '<span></span>') + '</p>';
  put(path.join(m.slug, 'index.html'), plain({
    title: esc('מסכת ' + m.he + ' – ' + NAME), url,
    desc: esc('כל דפי מסכת ' + m.he + ' (' + dafName(first) + ' עד ' + dafName(last) + ', ' + pages.length + ' עמודים) בצורת הדף של ש״ס וילנא: גמרא, רש״י ותוספות שורה מול שורה, כטקסט חי.'),
    ld: crumbs([[NAME, SITE + '/'], ['מסכת ' + m.he, url]]), body,
  }));
  sitemap.push([url, mod]);
});

/* ---------- the front page ---------- */
const homeDesc = 'הגמרא בצורת דף וילנא, כטקסט חי, שורה מול שורה: גמרא, רש״י ותוספות. ' + shas.length + ' מסכתות של התלמוד הבבלי – לקריאה, לחיפוש ולהדפסה.';
put('index.html', fill(shell, {
  title: esc(NAME + ' – גמרא בצורת דף וילנא אונליין'), desc: esc(homeDesc), url: SITE + '/', ogtype: 'website',
  ld: ld({ '@context': 'https://schema.org', '@type': 'WebSite', name: NAME, url: SITE + '/', inLanguage: 'he' }),
  static: '',
  pager: '<a id="aprev" rel="prev" hidden></a><span id="pmid"><p id="ptitle"></p><a id="amas" hidden></a></span><a id="anext" rel="next" hidden></a>',
  intro: '<section id="intro" dir="rtl"><h1 class="ih">' + NAME + ' – גמרא בצורת דף וילנא</h1>\n' +
    '<p>הש״ס בצורת הדף של דפוס וילנא, כטקסט חי ולא כתמונה: גמרא, רש״י ותוספות, כל שורה מתחילה ומסתיימת באותה מילה כמו בדף המודפס. ' +
    shas.length + ' מסכתות של התלמוד הבבלי, לקריאה, לחיפוש ולהדפסה, גם בלי חיבור לרשת. ' +
    'נגיעה במילה פותחת ניקוד, תרגום, ומה שרש״י ותוספות כותבים עליה.</p></section>\n',
  shasnav: SHASNAV,
}));

/* ---------- sitemap and robots ---------- */
const credits = path.join(OUT, 'credits.html');
const top = [[SITE + '/', latest(sitemap.map((x) => x[1]))]];
if (fs.existsSync(credits)) top.push([SITE + '/credits.html', changed('credits', fs.readFileSync(credits))]);
const urls = top.concat(sitemap.filter((x) => !/\/\d+[ab]\/$/.test(x[0])), sitemap.filter((x) => /\/\d+[ab]\/$/.test(x[0])));
put('sitemap.xml', '<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n' +
  urls.map((x) => '<url><loc>' + x[0] + '</loc><lastmod>' + x[1] + '</lastmod></url>').join('\n') + '\n</urlset>\n');
put('robots.txt', 'User-agent: *\nAllow: /\n\nSitemap: ' + SITE + '/sitemap.xml\n');

if (STAMP) {
  const keys = Object.keys(seen).sort(), o = {};
  for (const k of keys) o[k] = seen[k];
  fs.writeFileSync(lockFile, JSON.stringify(o).replace(/\],/g, '],\n') + '\n');
}
console.log('prerender:', count, 'amudim,', withEn, 'with English,', shas.length, 'masechtos,', urls.length, 'addresses in the sitemap' + (STAMP ? '; dates of change saved' : ''));
