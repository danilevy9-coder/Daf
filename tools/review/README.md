# Colour review tools

Used for the review of all colour files in December 2026. They read and rewrite `colors/<masechta>/<amud>.txt`.
The paths at the top of `lib.py` and `dump.py` point at the working folders they were run from; change them before use.

- `dump.py <masechta>` writes a cache of each page's words, clauses and Steinsaltz bridging words (needs `tools/colouring/data.py`).
- `lib.py` reads a colour file into segment starts and writes it back (anchors are regenerated; a start that repeats the colour before it is dropped).
- `rd.py <masechta> <amud>…` prints a page segment by segment for reading. `fx.py <masechta> <file>` applies corrections written against that view
  (`<amud> <i>=<C>` relabel, `<amud> <i>/<C> <words>` new start inside segment i, `<amud> <i>x` remove a start).
- Passes over the whole Shas, each sampled by eye before it was applied:
  `seq.py` + `apply1.py` (objections coloured proof or tannaic, הכא במאי עסקינן coloured question, ת"ש not coloured proof, and the like),
  `tails.py` + `tails_apply.py` (an answer never split off the question before it),
  `rulings.py` (`ruling` kept for an explicit halachic decision; an Amora's statement of law is `statement`),
  `qs.py` (a statement that is really the reply to the question before it),
  `pat.py` ("<Tanna> אומר" coloured statement, and two smaller patterns).
- `diffsum.py` counts the words whose colour differs from the committed files.

Read by eye, page by page, with `rd.py`/`fx.py`: all of Niddah, Kerisos, Meilah and Tamid.
