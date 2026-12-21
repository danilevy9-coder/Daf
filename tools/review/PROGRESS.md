# Colour review – progress (working notes; not in git)
Site: /home/claude/site (branch main, HEAD af3ec34a when the review began). Nothing from the review is committed yet.
Tools here: lib.py (parse/write colour files), rd.py (compact view), fx.py (apply corrections: "<page> <i>=<C>", "<page> <i>/<C> <words>", "<page> <i>x"),
 diffsum.py (what changed vs HEAD), apply1.py, tails_apply.py, rulings.py, qs.py (all already run with --write).
Done across Shas (automatic, sampled by eye):
 1. 391 flagged labels fixed (objections coloured proof/tannaic -> question; הכא במאי עסקינן etc. -> answer; ת"ש -> proof; ת"ר inside answers -> tannaic; inserted questions/answers at Steinsaltz "asks/answers" passages)
 2. answers never split off their question (question segment running past its last question mark): 252 splits, mostly Niddah 141, Kerisos 47, Meilah 17
 3. "ruling" kept only for explicit halachic decisions; Amora's statement of law -> "statement" (2,476 segments in Moed/Kodashim/Berachos/Niddah), to match Nashim/Nezikin
 4. statement right after a question -> answer (Amora's reply) or question (אילימא…): 389
Reading by eye, page by page (rd.py + fx.py):  Niddah done (all 143 pages read).  Kerisos done (all pages read). Meilah done (all pages read). Tamid done. READING FINISHED for Niddah, Kerisos, Meilah, Tamid. NEXT: Pesachim 99b study file; Tamid 33a/33b header; Tamid line breaks vs scans; rebuild all changed masechtos, test, commit, push, verify.
Still to do after reading: Pesachim 99b study file rebuild (tap layer off by one); Tamid 33a/33b perek header check; Tamid line breaks vs scans;
 rebuild changed masechtos (NOSTUDY=1 python3 -I build/make.py public <slug>; node web/prerender.mjs --stamp), geometry/text compare, tap test, commit, push (git only), verify live sha1.
- Six Mishnah-only pages had no colour file at all (keritot 2a, bavabatra 158a, sanhedrin 2a, shevuot 2a, zevachim 71a, 112b): coloured tannaic. They are not in cache/ (no study file) – rd.py cannot show them.
- All 4 weak masechtos read. 41 more "ואי אשמעינן…" question->answer fixes across Shas. Six uncoloured Mishnah pages coloured. Pesachim 99b study file rebuilt.
- Tamid: new whole-column aligner (/home/claude/tamid/galign.py, copied to tools/tamid) used for 27a 28a 30a 31b 32a 33a; 32a checked by eye vs scan (50/54 line ends exact). raw/tamid rewritten for those pages.
- All masechtos rebuilt (NOSTUDY), prerender --stamp done. Compare vs HEAD: no Gemara words changed anywhere; geometry changed only Pesachim (<=0.1 unit, from the 99b fix) and Tamid (new line breaks).
- Tap test running in background for all 37 (logs /tmp/tap/<slug>.log, done list /tmp/tap/done.txt). THEN: git add -A colors raw/tamid tools public web/lastmod.json README; commit "Colour review…"; push origin main; verify live sha1 (niddah/2b, keritot/10a, tamid/32a, pesachim/99b study, chullin/100a).

# ROUND 2 (21 Dec 2026): user asked "check everything pls all the pages" -> read the other 33 masechtos page by page with rd.py/fx.py.
Order: temurah, then berakhot shabbat eruvin pesachim yoma sukkah beitzah roshhashanah taanit megillah moedkatan chagigah yevamot ketubot nedarim nazir sotah gittin kiddushin bavakamma bavametzia bavabatra sanhedrin makkot shevuot avodahzarah horayot zevachim menachot chullin bekhorot arakhin.
After each masechta: check_colors on all its pages; NOSTUDY=1 python3 -I build/make.py public <slug>; node web/prerender.mjs --stamp; commit "<Name>: colours read page by page"; push; (tap test: cd /home/claude/audit && STEP=4 python3 -I all3.py <slug>, server on :8765 from site/public).
Google: told user to send the google-site-verification TXT value; add to Vercel DNS for easyshas.com when it arrives.
ROUND 2 STATUS: temurah read + published (pub.sh). midrash.py pattern run. berakhot 2a–10b read (few errors: aggadah pages are fine). Decided to go worst-first: horayot makkot shevuot avodahzarah sanhedrin bavabatra bavametzia, then the rest. NEXT: horayot 2a.

ROUND 2 LOG (21 Dec):
- Read page by page + published: temurah, horayot, makkot. berakhot 2a-10b read (fixes applied, not yet published on their own).
- Pattern passes written and run on all masechtos (in tools/review): midrash.py, citetail.py, citetail2.py, aftv.py, pat2.py, alt.py (-rqa -raq only), pat3.py.
  Published up to pat2 in f7f5fac8. citetail2/alt/pat3 + 6 Amora fixes are written to colors/ but NOT yet published -> run ./puball.sh "<msg>".
- shevuot read fully (about 250 fixes). puball started for it + citetail2/alt/pat3. avodahzarah read + published (about 270 fixes). NEXT: sanhedrin 2a, then bavabatra, bavametzia, bavakamma, then the rest (berakhot from 11a). Then avodahzarah, sanhedrin, bavabatra, bavametzia (worst), then the rest.
- Error rate when reading: Nezikin (late auto-labelled) about 3 per page, mostly un-introduced "statement" that continues a question/answer. Temurah/Berachos about 0.5-1 per page.
