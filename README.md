# Daf — the Vilna page as live text

Static site. Each amud is drawn in the Vilna page shape with the printed line breaks: every line
of Gemara, Rashi and Tosafos starts and ends on the same word as the print.

Built so far, one masechta at a time:

| Masechta | Pages | Tap layer | Colours |
|---|---|---|---|
| Berachos | 2a–64a | all | all |
| Shabbos | 2a–157b | all | all |
| Eruvin | 2a–105a | all | all |
| Pesachim | 2a–121b | all | all |
| Yoma | 2a–88a | all | all |
| Sukkah | 2a–56b | all | all |
| Beitzah | 2a–40b | all | all |
| Rosh Hashanah | 2a–35a | all | all |
| Taanis | 2a–31a | all | all |
| Megillah | 2a–32a | all | all |
| Moed Katan | 2a–29a | all | all |
| Chagigah | 2a–27a | all | all |
| Yevamos (`yevamot`) | 2a–122b | all | all |
| Kesuvos (`ketubot`) | 2a–112b | all | all (first pass) |
| Nedarim | 2a–91b | all | all (first pass) |
| Nazir | 2a–66b | all | all (first pass) |
| Sotah | 2a–49b | all | all (first pass) |
| Gittin | 2a–90b | all | all (first pass) |
| Kiddushin | 2a–82b | all | all (first pass) |
| Bava Kamma | 2a–119b | all | all |
| Bava Metzia | 2a–119a | all | all |
| Bava Basra (`bavabatra`) | 2a–176b | all | all |
| Sanhedrin | 2a–113b | all | all |
| Makkos (`makkot`) | 2a–24b | all | all |
| Shevuos (`shevuot`) | 2a–49b | all | all |
| Avodah Zarah | 2a–76b | all | all |
| Horayos | 2a–14a | all | all |
| Zevachim | 2a–120b | all | all |
| Menachos | 2a–110a | all | all |
| Chullin | 2a–142a | all | all |
| Bechoros | 2a–61a | all | all |
| Arachin | 2a–34a | all | all |
| Temurah | 2a–34a | all | all |
| Kerisos | 2a–28b | all | all |
| Meilah | 2a–22a | all | all |
| Tamid | 25b–33b | all | all |
| Niddah | 2a–73a | all | all |

Nedarim: the source has only the Gemara and Rashi laid out line for line, so the page shows those two and leaves the Ran's column empty; the Ran is in the tap panel. Nazir 33b has no Gemara on the page (it is all Tosafos).

Pages set plainly. On 78 amudim the print's arrangement is one the layout cannot yet reproduce (a commentary that changes sides or stands in pieces inside the Gemara, a second Rashi, a diagram). Rather than let lines land on each other, these pages are set in a plain way (`repack` in `build/layout.py`): every line keeps its words, its width and its side, and the three texts are let down the page so that nothing touches. They read correctly line for line but are not the print's shape: Berachos 61b; Shabbos 32b, 80b; Eruvin 6b, 56b, 74b, 105a; Pesachim 47a, 110b, 112b; Yoma 4b, 17b, 73a; Sukkah 8b; Rosh Hashanah 11b, 31a, 34a; Taanis 21a; Megillah 10b, 11a, 13b, 14a, 15b, 16b; Moed Katan 29a; Chagigah 26b; Bava Kamma 5b; Bava Basra 13a, 62b; Horayos 2a, 2b, 3a, 3b, 4a, 4b, 5a, 5b, 6a, 6b, 7a, 7b, 8a, 8b; Zevachim 29b, 79a, 102a, 112b; Menachos 76b, 78a, 80b, 82b, 83a, 84a, 85a, 85b, 86b, 93b; Bechoros 10a, 53b, 58a, 58b, 59a; Arachin 2a; Temurah 14b, 17b, 18b, 20b, 25a, 29a; Meilah 2a, 2b, 19a, 21a; Niddah 6a, 8a, 13a, 13b, 14a.

A few other pages have a line or two of a commentary running into its neighbour (Bava Kamma 5a, 41b, 99a, Sanhedrin 48b, Shevuos 36b, and some thirty amudim in the newer masechtos; the build prints them as warnings). The marginal commentaries of the print (Rabbeinu Chananel, Rabbeinu Gershom, Shitah Mekubetzes and the like) are not included; in Menachos 72b-94a and some pages of Bechoros the second Rashi (from a manuscript) is set under its own title after the first.

Tamid has its Gemara only: HebrewBooks has no text for it, so the text is Sefaria's Wikisource edition, broken into lines where the Vilna page breaks them, read from the page scans (by OCR, matched to the text); its commentaries are not shown. Not on the site: Shekalim (not in the source: its Gemara is from the Yerushalmi).

A line of a narrow commentary column that is twice the column's width, alone among ordinary lines, is two lines of the print whose break the source has lost; it is set as two even lines (`halve` in `build/parse.py`; seven lines in all).

Where the source broke a commentary line in the wrong place and that was noticed, the break was corrected from the scan of the print (`build/fixes.json`). A short line followed by an over-long one is the sign; not every such pair is a mistake (a line beside a large opening word is short in the print too), so each was checked by eye, and others remain unchecked.

## Layout of the repository

- `public/` — the site Vercel serves. The data, the reader and the front page are kept here ready-made; the page of each amud and masechta is written at deployment (see Addresses and search engines).
- `web/` — `prerender.mjs`, which writes those pages, the page they are made from (`shell.html`) and the day each amud last changed (`lastmod.json`).
  - `data/shas.json` — the masechtos the site has.
  - `data/<masechta>/index.json` — its pages and type sizes.
  - `data/<masechta>/<page>.json` — one file per amud: every line with its position, width and text.
  - `data/<masechta>/study/<page>.json` — what a tap on a word opens (see below).
  - `app.js` — draws a page and stretches each line to its width. Addresses are `#gittin/12a`;
    an old address such as `#12a` still opens Kiddushin.
- `build/` — Python scripts that make the data files.
  - `conf.py` lists the masechtos (name, first and last page, where each perek ends).
  - `parse.py` reads the raw page text and measures line widths with the fonts.
  - `layout.py` sorts lines into narrow / half / full width and places them.
  - `make.py <out> [masechta ...]` writes `data/` and the service worker. With no masechta it builds all.
    `NOSTUDY=1` builds the pages alone.
  - `fixes.json` holds corrections to slips in the source text or its markup, by masechta.
- `raw/<masechta>/` — the source text per amud as fetched.
- `colors/<masechta>/` — the colour coding (see `colors/README.md`).
- `sefaria/<masechta>/` — the study data per amud; `sefaria/lexicon.json` is shared.

## Adding a masechta

1. Add it to `SHAS` in `build/conf.py` (in the order of the Shas), with the amud on which each perek ends.
2. `python3 -I scripts/fetch.py <masechta>` — the page text.
3. `NOSTUDY=1 python3 -I build/make.py public <masechta>` — the pages. Read every `WARN` line:
   - `overlaps` or `gemara compress`: the layout misread the page; look at it beside the print
     (`scripts/fetch_scans.sh` downloads the Romm Vilna page images Sefaria publishes).
   - `nearly all set as headings`: an unclosed tag in the source; mend it in `fixes.json`.
4. `python3 -I scripts/check_text.py <masechta>` — must say `PROBLEMS 0`: every built line equals a source line.
5. The tap layer:

       python3 -I scripts/fetch_sefaria.py <Sefaria name> sefaria/<masechta> 2a 2b 3a …   # about an hour
       python3 -I scripts/fetch_lexicon.py <masechta>                                      # Jastrow, about 15 minutes
       python3 -I build/make.py public <masechta>

   `python3 -I build/study.py <out> <masechta> [pages]` prints, page by page, how the words and the
   comments matched.
6. Colours are written by hand, a file per amud.

Layout cases the print has and the code knows: a top block of four wide rows; a perek that ends in
the first rows of a commentary; a page with Rashi alone set down one side, or down both sides of
the Gemara; a half-width line that runs on under the Gemara; closing lines of one commentary that
run the full width below the end of the other.

## The tap layer

A study file holds, for its page: every Gemara word matched to Sefaria's vocalised text (nikud,
punctuation, abbreviations spelled out), the passages with their English, each Rashi and Tosafos
comment tied to the Gemara words it explains, references that can be followed (to another page of
the site where it has the masechta, otherwise to Sefaria), the margin notes (Ein Mishpat, Mesoras
HaShas, Torah Or, Tosafos Ri HaZaken) and Rif, Rosh, Maharsha and Maharshal.

`build/abbr.py` spells out the abbreviations of Rashi and Tosafos: a list, plus rules for prefixes
(ו ד ב ל כ ש מ ה), numbers, references (פ"ה מ"א inside brackets is a perek and a mishnah) and
Tosafos (ר"י, פ"ה). A word meaning from Jastrow is shown only where the English of that same
passage uses the word, since Jastrow lists every sense a spelling can have.

## Addresses and search engines

The site is at https://easyshas.com. Every amud has an address of its own, `/ketubot/2a/`, and every masechta a page that lists its amudim by perek, `/ketubot/`. An old link of the form `/#ketubot/2a` is sent to the new address.

The reader is still one program that draws any amud from `public/data`. A search engine needs the words in the page before any program runs, so `web/prerender.mjs` writes, for every amud, the reader's page with that amud's text, title, description, canonical address and links to the amud before and after already in it; a page for every masechta; the front page; `sitemap.xml` and `robots.txt`. Where `data/<masechta>/study/<page>.json` has English, the amud's page also gets that Steinsaltz translation in a collapsed section below the daf (`lang="en"`). An amud with no English gets no section, and the Hebrew title and description stay as they are. `app.js` fills the same section as the reader moves from amud to amud, from the study file it already loads. Vercel runs it on every deployment (`vercel.json`), so these pages are not kept in the repository, apart from the front page (`public/index.html`), which the service worker's version is worked out from. `web/shell.html` is the page they are all made from: change the reader's page there, not in `public/index.html`.

Before a commit that changes pages or the reader's page:

    node web/prerender.mjs --stamp     # writes the front page, and in web/lastmod.json the day each amud last changed
    python3 -I build/make.py public none   # the list of masechtos and the service worker

`app.js` keeps the title, description, canonical address, heading and links right as the reader moves from amud to amud (`head()`), in the same words `prerender.mjs` writes. The service worker answers an amud's address with the reader it has saved, never with a saved copy of that amud's page, so a page cannot go stale on a device. `vercel.json` sends an address without its closing slash, and `/index.html`, to the right place.

## Offline

`build/make.py` writes `public/sw.js`. The reader itself is saved when the site is first opened.
Each masechta is saved when it is first opened, pages first and then the study files, into a cache
named by its contents, so a new version of the site does not fetch again a masechta that has not
changed. On iPhone: Safari, Share, Add to Home Screen.

## The reader

Search over the open masechta, a bookmark, night mode, printing one daf to a sheet, and a form for
reporting a mistake. None of these needs the tap layer.

## Sources

Text with line breaks: HebrewBooks.org via the talmud.dev feed (their terms apply).
Fonts: Mekorot Vilna (GPL v2), Mekorot Rashi (LPPL). Study data: Sefaria; the vocalised text and
the English are the William Davidson Talmud (Koren Steinsaltz), CC BY-NC. See `public/credits.html`.
