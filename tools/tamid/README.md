# Tamid line breaks
HebrewBooks has no Tamid text. These scripts read the Vilna Romm scans (manuscripts.sefaria.org) with tesseract (heb), match each OCR line to Sefaria's Wikisource text, and write raw/tamid/ with the print's line breaks. Run from a work folder holding scans/, ocr/, sef/: ocr.py <pages>, then build_lines.py.
