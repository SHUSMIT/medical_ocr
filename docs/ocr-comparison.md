# OCR comparison

These are transcription checks on teaching material. No clinician verified the output.

## Labeled medication lines

The first 16 [synthetic lines](https://huggingface.co/datasets/nehaMe123/indian-prescription-synthetic/tree/main/train) use the same labels as [the original evaluation](validation.md). Each column is a direct transcription. Exact matches require the entire line, including units and case, after stripping outer whitespace. A dash denotes a missing response. These are individual images without the complexity of a whole page.

| Image | Label | Original | Vision fallback | Gemini |
|---|---|---|---|---|
| syn_00000 | Emeset OD | Emeset QD | Emeset OD | Emeset OD |
| syn_00001 | Ecosprin 100mg | Ecasprin 100mg | Ecosprin 100mg | Ecosprin 100mg |
| syn_00002 | Ramipril 100mg | Ramipril 100mg | Ramipril 100mg | Ramipril 100mg |
| syn_00003 | Repace 50mg | Repace 50mg | Repace 50mg | Repace 50mg |
| syn_00004 | Ramipril Tab | Raniniril Tale | Ramipril Tab | Ramipril Tab |
| syn_00005 | PCM Tab | RM Tab | PCM tab | PCM Tab |
| syn_00006 | Vomistop 50mg | Vemistop 50mg | Vemistop 50mg | Vomistop 50mg |
| syn_00007 | Aten Cap | Aten Cap | Aten Cap | Aten Cap |
| syn_00008 | Disprin 50mg | Disprin 50mg | Dissrin 50mg | Disprin 50mg |
| syn_00009 | Gelusil Syrup | Gelusil Syrup | Gelusil Syrup | Gelusil Syrup |
| syn_00010 | ATEN | ATEN | ATEN | ATEN |
| syn_00011 | Folvite 10mg | Felaite 10mg | Folvite 10mg | Folvite 10mg |
| syn_00012 | Combiflam OD | Combiflam | Combiflam OD | Combiflam OD |
| syn_00013 | Cetirizine BD | Catirginia BD | Catherine BD | Cetirizine BD |
| syn_00014 | Calpol | Calpol | Calpol | - |
| syn_00015 | Voveran 250mg | Veocran 250mg | Voveran 250mg | - |

The original pass matched 7/16. The fallback alone matched 12/16. Gemini matched 14/14 completed lines. The API reported a daily limit of 20 requests for the project and model. The final two lines were then uploaded through the authenticated reader during the quota limit and both matched exactly. The combined result of 16/16 spans separate runs.

## Full pages and difficult handwriting

The [ten originals](handwriting.md) were read by the original and fallback services. Gemini was tested separately on the AACE medication list, the four Pharmacy Times handwriting crops without their printed captions, and a synthetic lab PDF. It returned the PDF table, flags, units and printed reference intervals. This was a format check. No complete value audit was performed.

In the earlier AACE demonstration, the recorded upload captured all six apparent medicine names. The earlier reading of the first insulin mark as a second digit changed to a unit mark. A crossed-out entry and part of the history remain ambiguous. The recording uses a synthesized question and shortened waits. The reply explains the timing difference but does not explicitly answer the substitution question. The question instructions were subsequently tightened.

None of the four difficult Pharmacy Times crops reliably recovered the published medicine name. Some wrong words looked convincing. Shared words are only comparison aids. Do not use this reader to select medication or doses.

## Configuration

The server uses [structured JSON](https://ai.google.dev/gemini-api/docs/structured-output) for the primary pass. Gemini 3 Flash Preview responded to the image test after newer Flash variants timed out. This is an availability decision. [Free-tier availability](https://ai.google.dev/gemini-api/docs/pricing) and [project limits](https://ai.google.dev/gemini-api/docs/rate-limits) can change. The default caps the primary pass at five starts per minute per server process. Short waits of up to 90 seconds are queued with up to three total attempts and a 130-second retry window. Daily limits, malformed responses and timeouts allow the other readers to continue. Use one worker for the local demo. Only submit non-sensitive demonstration data under the [service terms](https://ai.google.dev/gemini-api/terms).
