# Kiddushin — Vilna page as live text

Static site. Each amud of Masechta Kiddushin is drawn in the Vilna page shape
with the printed line breaks: every line of Gemara, Rashi and Tosafos starts
and ends on the same word as the print.

Built: the whole masechta, 2a–82b.

## Layout

- `public/` — the site Vercel serves (no build step).
  - `data/<page>.json` — one file per amud: every line with its position, width and text.
  - `app.js` — draws a page and stretches each line to its width.
- `build/` — Python scripts that make the data files.
  - `parse.py` reads the raw page text and measures line widths with the fonts.
  - `layout.py` sorts lines into narrow / half / full width and places them.
  - `make.py <out> <first daf> <last daf>` writes `data/`.
- `raw/` — the source text per amud as fetched (`scripts/fetch.py`).
- `scripts/fetch_scans.sh` downloads the Romm Vilna page images Sefaria publishes, for checking the layout by eye (not committed).

To add more dapim: `python3 build/make.py public 2 82` (needs `fonttools`).

## Colour coding

`colors/<page>.txt` marks each passage of the Gemara as a question, answer, tannaic source and so on. See `colors/README.md`. Done for perek 1, 2a–41a (first pass, needs review).

## Offline

`build/make.py` also writes `public/sw.js`, a service worker that keeps every file on the device, so the site opens without a connection once it has been visited (on iPhone: Safari, Share, Add to Home Screen).

`build/fixes.json` holds corrections to typos found in the source text.

## Sources

Text with line breaks: HebrewBooks.org via the talmud.dev feed (their terms apply).
Fonts: Mekorot Vilna (GPL v2), Mekorot Rashi (LPPL). See `public/credits.html`.

## Study layer (the whole masechta)

Pages listed in `build/study_pages.txt` get a study file, `public/data/study/<page>.json`, built by
`build/study.py` from Sefaria data kept in `sefaria/`:

    python3 -I scripts/fetch_sefaria.py sefaria 2a 2b 3a …                # every page; saved as sefaria/<page>.json.gz
    python3 -I scripts/fetch_lexicon.py 2a 2b 3a …                       # Jastrow; about half an hour for the masechta
    python3 -I build/make.py public 2 82                                  # builds everything, study files included

It holds, for each page: every Gemara word matched to Sefaria's vocalised text (nikud, punctuation,
abbreviations spelled out), the passages with their English, each Rashi and Tosafos comment tied to
the Gemara words it explains, references that can be followed, the margin notes (Ein Mishpat,
Mesoras HaShas, Torah Or, Tosafos Ri HaZaken) and Rif, Rosh, Maharsha and Maharshal.
`build/abbr.py` spells out the abbreviations of Rashi and Tosafos: a list, plus rules for prefixes
(ו ד ב ל כ ש מ ה), numbers, references (פ"ה מ"א inside brackets is a perek and a mishnah) and
Tosafos (ר"י, פ"ה). A word meaning from Jastrow is shown only where the English of that same
passage uses the word, since Jastrow lists every sense a spelling can have.
Offline: the service worker saves the pages first and the study files after, one by one.
To add a daf: fetch it and its neighbours, add it to `study_pages.txt`, rebuild, and read the report
that `python3 -I build/study.py public <page>` prints for comments it could not place.

The reader also has search over the whole masechta, a bookmark, night mode, printing one daf to a
sheet, and a form for reporting a mistake. None of these needs the study layer.
