# Daf — the Vilna page as live text

Static site. Each amud is drawn in the Vilna page shape with the printed line breaks: every line
of Gemara, Rashi and Tosafos starts and ends on the same word as the print.

Built so far, one masechta at a time:

| Masechta | Pages | Tap layer | Colours |
|---|---|---|---|
| Yevamos (`yevamot`) | 2a–122b | all | 2a–53b (first pass) |
| Kesuvos (`ketubot`) | 2a–112b | all | all (first pass) |
| Nedarim | 2a–91b | all | all (first pass) |
| Nazir | 2a–66b | all | all (first pass) |
| Sotah | 2a–49b | all | all (first pass) |
| Gittin | 2a–90b | all | all (first pass) |
| Kiddushin | 2a–82b | all | all (first pass) |
| Bava Kamma (`bavakamma`) | 2a–119b | all | not yet |
| Bava Metzia (`bavametzia`) | 2a–119a | all | not yet |
| Bava Basra (`bavabatra`) | 2a–176b | all | not yet |
| Sanhedrin | 2a–113b | all | not yet |
| Makkos (`makkot`) | 2a–24b | all | not yet |
| Shevuos (`shevuot`) | 2a–49b | all | not yet |
| Avodah Zarah (`avodahzarah`) | 2a–76b | all | not yet |

Nedarim: the source has only the Gemara and Rashi laid out line for line, so the page shows those two and leaves the Ran's column empty; the Ran is in the tap panel. Nazir 33b has no Gemara on the page (it is all Tosafos).

Horayos is not published: its pages are set differently in the print (Rashi on both sides and a block of Tosafos under the Gemara) and the layout does not handle that yet.

Pages known to be imperfect: Bava Basra 13a and 62b (pages with a diagram: the Gemara's lines are set closer than they should be); Bava Kamma 5a, 5b, 41b and 99a, Sanhedrin 48b and Shevuos 36b (a line or two of a commentary runs into its neighbour). The marginal commentaries of the print (Rabbeinu Chananel and the like) are not included.

Where the source broke a commentary line in the wrong place and that was noticed, the break was corrected from the scan of the print (`build/fixes.json`). A short line followed by an over-long one is the sign; not every such pair is a mistake (a line beside a large opening word is short in the print too), so each was checked by eye, and others remain unchecked.

## Layout of the repository

- `public/` — the site Vercel serves (no build step).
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
