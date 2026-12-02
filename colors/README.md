# Colour coding

One file per amud (`9a.txt`). Each line is `category | first words of the segment`.
A segment runs from its first words up to the start of the next segment.
The first words must appear in the Gemara text exactly as in the page data,
in order. `build/make.py` reports any segment it cannot find.

Categories are defined in `build/colors.py` (and their colours in `public/style.css`).
