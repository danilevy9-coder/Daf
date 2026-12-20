# Colour coding

One file per amud (`9a.txt`). Each line is `category | first words of the segment`.
A segment runs from its first words up to the start of the next segment.
The first words must appear in the Gemara text exactly as in the page data,
in order. `build/make.py` reports any segment it cannot find.

Categories are defined in `build/colors.py` (and their colours in `public/style.css`).

## How passages are sorted

- `tannaic` — a Mishna or baraisa being quoted (with its opening word: דתניא, ת"ר, תנן).
- `verse` — a pasuk quoted with כתיב / שנאמר / אמר קרא. Split out of the passage that quotes it.
- `statement` — an Amora's own teaching, not said in reply to anything.
- `question` — an objection or a request for a source or reason (מיתיבי, מתקיף, מנלן, מאי טעמא).
- `answer` — what resolves a question.
- `inquiry` — a בעיא.
- `proof` — an attempt to settle an inquiry or support a view (תא שמע and the inference drawn).
- `rejection` — pushing off a proof or an answer (הכי קאמר, לעולם, דלמא).
- `story` — a מעשה.
- `ruling` — והלכתא, or an Amora's explicit decision (הלכה כפלוני). An Amora's own statement of law is `statement`.

## Two helper words

- `back` — carry on with whatever was running before the verse that has just ended.
  Put it straight after a `verse` line, with the first words that follow the pasuk,
  so the drasha on the verse is not coloured as part of the verse.
- `none` — leave the text plain. Used for the הדרן עלך line at the end of a perek.

## Checks

- `python3 -I scripts/check_colors.py <masechta> 9a 9b …` — every segment is found.
- `python3 -I scripts/lint_colors.py <masechta> head|markers|long|kw` — text left uncoloured at the top of a page,
  a מתני' / גמ' that does not start a segment, runs that are suspiciously long, and
  telltale words (מיתיבי, ת"ר, איבעיא להו …) sitting inside the wrong colour.
- `python3 -I scripts/check_text.py` — compares every line of every built page with the source text.
