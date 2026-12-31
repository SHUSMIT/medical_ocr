# SehatPatra OCR checks

Public and synthetic material only. A nonempty output does not mean the content was correct. Never use these sample doses as advice.

## Medication lines

The first 16 [Indian synthetic samples](https://huggingface.co/datasets/nehaMe123/indian-prescription-synthetic/tree/main/train) were compared with their paired text files. Exact matches after trimming whitespace were 7/16 original and 6/16 enlarged.

| Sample | Published label | Original scan | Enlarged scan |
|---|---|---|---|
| syn_00000 | Emeset OD | Emeset QD | Emeset QD |
| syn_00001 | Ecosprin 100mg | Ecasprin 100mg | Ecasprin 100mg |
| syn_00002 | Ramipril 100mg | Ramipril 100mg | Ramipril 100mg |
| syn_00003 | Repace 50mg | Repace 50mg | Repace 50mg |
| syn_00004 | Ramipril Tab | Raniniril Tale | Ranijnil Tab |
| syn_00005 | PCM Tab | RM Tab | RMM Tab |
| syn_00006 | Vomistop 50mg | Vemistop 50mg | Vemistop 50mg |
| syn_00007 | Aten Cap | Aten Cap | Aten Cap |
| syn_00008 | Disprin 50mg | Disprin 50mg | Dissprin 50mg |
| syn_00009 | Gelusil Syrup | Gelusil Syrup | Gelusil Syrup |
| syn_00010 | ATEN | ATEN | ATEN |
| syn_00011 | Folvite 10mg | Felaite 10mg | Faloite 10mg |
| syn_00012 | Combiflam OD | Combiflam | Combiflam |
| syn_00013 | Cetirizine BD | Catirginia BD | Catirzina BD |
| syn_00014 | Calpol | Calpol | Calpol |
| syn_00015 | Voveran 250mg | Veocran 250mg | Vocaran 250mg |

## Other downloaded pages

Two scans of the same [synthetic lab report](https://huggingface.co/datasets/sree1577/synthetic-lab-report-ocr-sample) were read as PDFs. The clean report produced 24 source-matched explanation cards in one English run. This checks quotations, not clinical interpretation.

- [symptoms0](https://www.cdc.gov/diabetes-toolkit/media/pdfs/2024/08/symptoms-high-blood-sugar.pdf) returned 1589 characters.
- [about0](https://www.cdc.gov/dengue/media/pdfs/2024/08/about-dengue.pdf) returned 2138 characters.
- [cdc_2510](https://stacks.cdc.gov/view/cdc/251827/cdc_251827_DS1.pdf) returned 660 characters.
- [LECT16](https://iunajaf.edu.iq/Gradual/Publicationoflectures/uploadsPdf/LECTURE%203%20Interpretation%20of%20prescription%20or%20medication%20orders.pdf%20-%202023.01.05%20-%2012.53.17pm.pdf) returned 965 characters.
- [LECT22](https://iunajaf.edu.iq/Gradual/Publicationoflectures/uploadsPdf/LECTURE%203%20Interpretation%20of%20prescription%20or%20medication%20orders.pdf%20-%202023.01.05%20-%2012.53.17pm.pdf) returned 314 characters.
- [pers0](https://www.columbia.edu/itc/hs/medical/primcare/s_info/perscription_writing.pdf) returned 2954 characters.
- [pers1](https://www.columbia.edu/itc/hs/medical/primcare/s_info/perscription_writing.pdf) returned 3501 characters.
- [pers2](https://www.columbia.edu/itc/hs/medical/primcare/s_info/perscription_writing.pdf) returned 3000 characters.
- [water](https://www.cdc.gov/cholera/media/pdfs/Cholera_5-Basic-Prevention-Steps_English.pdf) returned 4022 characters.
- [lab0](https://images.hod.care/web/sample-report/PL0006.pdf) returned 3413 characters.
- [lab1](https://images.hod.care/web/sample-report/PK0016.pdf) returned 4047 characters.
- [lab2](https://dnahealthcorp.com/wp-content/uploads/2021/08/Sample-Report-Annual_small.pdf) returned 116 characters.
- [lab4](https://drlably.com/report-formats/downloads/hba1c-report-format.pdf) returned 1905 characters.

LECT16 and LECT22 are a medication order and a teaching prescription. The pers pages are teaching material. Lab0 and lab4 include HbA1c. Lab1 is urinalysis. Lab2 and the blood pressure journal are covers. Public health pages test text recognition only.

## Separate local checks

Three generated printed examples in Hindi, Tamil and Bengali preserved 13.5 g/dL and the follow-up line. These are not handwriting tests. English and Hindi speech were tested using generated audio, not ambient microphone recordings.