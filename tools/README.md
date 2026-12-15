# Working tools

These are the scripts the colour-coding and the browser checks were done with. They are kept here so
the work can be picked up again; they are not part of the site and are not needed to build it.
They were written to run from a working copy at `/home/claude/site` (with the colouring scripts in
`/home/claude/col` and the test scripts in `/home/claude/audit`): the paths inside them say so and
need changing if they are run from somewhere else.

## colouring/

Colour-coding is done by hand, about ten amudim at a time.

- `show.py <masechta> <first> <last>` prints each page as numbered stretches of the Gemara (a
  stretch is a sentence or clause; the Mishna, the הדרן and quoted verses are handled by the tool).
- `apply.py <masechta>` reads judgments on standard input, one page per line, for example
  `12a 0T 3Q 4A 9S`: stretch 0 is tannaic, from stretch 3 a question, from 4 an answer, from 9 a
  statement. Letters: T tannaic, S statement, Q question, A answer, I inquiry, P proof,
  R rejection, M story, H ruling, V verse, N none. It writes `colors/<masechta>/<page>.txt` and
  keeps the judgments in `labels_<masechta>.txt` (do not feed that file back in as input: use a copy).
- `labels_*.txt` are the judgments made so far (Kiddushin was coloured before this tool existed).

The pages of the masechta must be built with their tap layer first (`build/make.py`), because the
tool reads the built pages.

## test/

- `taptest.py <masechta>` opens every page of a masechta in a phone-sized browser, checks that every
  line fits, and taps every word (`STEP=4` taps on every fourth page only). It needs the built site
  served on port 8765 and Chrome with Playwright.
- `multi.py` checks moving between masechtos, references, bookmark and search.
- `shotm.py <masechta> <width> <pages…>` takes screenshots; `cmp.py <masechta> <SefariaName>
  <scan folder> <pages…>` sets a page beside the scan of the Vilna print.
