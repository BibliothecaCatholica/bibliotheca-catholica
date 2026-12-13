# Vision model comparison for the two-model reading pass (December 10, 2026)

Owner decision (December 10, 2026): the pair of local vision models used under rule 12 is now **`lfm3-vision` + `local-uncensored`** (Qwen 3.5 9B, vision-capable, 6.6 GB, Ollama digest `518c2f4606e9`; run with an image and a text prompt only, no tools). It replaces `lfm3-vision` + `gemma4:12b` (December 7). Every other part of the rule is unchanged: a form is accepted only if archive.org OCR, Tesseract and both models read it identically (accents kept), as a whole word, at every occurrence; Claude spot-checks 40 words per book; a frontier or hosted model never supplies text.

## Test

The same 159 lines from four scans that were checked by eye on December 7 (Teresa, Huber, Plummer, Reeves), the same crops, the same prompt ("Transcribe the single line of print in this image exactly as printed, keeping accents, the letter ñ, ligatures and punctuation. Do not correct or translate anything. Reply with the transcription only."), temperature 0, one model loaded at a time. 140 crops are printed as read; 19 are misreads or junk. The key records one form per crop, not the whole line, so the table counts right / wrong / declined per form. Plummer #1 is counted as the misread it is (printed "Killyon").

| Model | Right | Wrong | Declined | Time per line |
|---|---|---|---|---|
| `lfm3-vision` | 154 | 3 | 2 | 0.2 s |
| `local-uncensored` (Qwen 3.5 9B) | 155 | 3 | 1 | 0.5 s |
| `gemma4:12b` | 149 | 9 | 1 | 0.5 s |

## Agreement between pairs

Words where both models confirm the printed form (of the 140 correct readings):

| Pair | Accepts | Right | Wrongly accepted |
|---|---|---|---|
| `lfm3-vision` + `local-uncensored` | 137 | 136 | 1 |
| `lfm3-vision` + `gemma4:12b` | 133 | 132 | 1 |
| `gemma4:12b` + `local-uncensored` | 133 | 132 | 1 |

The new pair accepts four more correct words at the same single error. `results.json` holds every crop with each model's text, whether it agreed and what it proposed.

## Books already read under the old pair

Teresa (PR 214, merged), Huber and Plummer (not hosted) were read with `lfm3-vision` + `gemma4:12b`. Their spot-checks stand. Re-running them with the new pair is optional and would accept a few more words.
