# Tamid line breaks
HebrewBooks has no Tamid text. These scripts read the Vilna Romm scans (manuscripts.sefaria.org) with tesseract (heb), match each OCR line to Sefaria's Wikisource text, and write raw/tamid/ with the print's line breaks. Run from a work folder holding scans/, ocr/, sef/: ocr.py <pages>, then build_lines.py.

galign.py is a second way to find the breaks: one alignment of the whole Gemara column's OCR words, in reading order, against the text (it does not lose its place where a phrase repeats). It is used for 27a, 28a, 30a, 31b, 32a and 33a, where it gave more even lines; the other pages keep the line-by-line result. On 32a, checked by eye against the scan, 50 of 54 line endings are exact and the rest are one word off.
