# Sertillanges, La vie intellectuelle: candidate transcription, NOT accepted

## Printing (title page checked on the scan)
Internet Archive `lavieintellectue00sert`, leaf 8: A.-D. Sertillanges, *La vie intellectuelle: son esprit, ses conditions, ses méthodes*, Éditions de la Revue des Jeunes, 3 rue de Luynes, Paris. No date on the title page; leaf 9 gives the imprimatur (9 March 1921) and "Copyright by Revue des Jeunes 1921". Body: leaves 10-255.

## Run
tools/transcribe_scan.py on origin/main: archive.org OCR, tesseract 5.5.0 (fra+lat) and Unlimited-OCR-2 per line, period and Hunspell word lists. 59966 words, 13 unread, read rate 99.98%. All 255 unread occurrences of the first pass were checked on page crops; corrections follow readings of the local models lfm3-vision and local-uncensored and are listed in verified-forms.json. The 13 words still unread are line-end fragments and marks.

## Why it is not accepted
The gate only counts unknown words. Compared word for word with the Unlimited-OCR-2 reading of the same pages there are 576 places that differ (ocr2-disagreements.json), and in a sample of them OCR-2 is usually right (for example "T un" for "l'un", "Terreur" for "l'erreur", "sacerdoce" for "sacerdote"). Some differences are only layout (headings, footnotes). These need to be resolved against the page images, or the text rebuilt on the OCR-2 reading, before hosting or translating.
