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
