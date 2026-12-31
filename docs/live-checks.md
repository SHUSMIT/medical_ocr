# Live verification

## Current two-document demonstration

The [login recording](../frontend/public/demo.mp4) uses two unrelated examples. It is a browser capture with shortened processing waits and male narration. The patient questions use synthesized speech routed through the browser microphone. The voice questions went through transcription, chat and spoken playback. No prerecorded answer was supplied to the app.

- The [Dr.Lably sample report](https://drlably.com/report-formats/downloads/hba1c-report-format.pdf) was uploaded as an image of the page. The reader extracted HbA1c 6.1%, the printed normal interval 4.0 to 5.6% and estimated average glucose 128 mg/dL. The spoken question asks what is normal, whether the result means diabetes, and what to ask the doctor next. The reply covers the report's recommendation about fasting glucose and repeat testing. [CDC background](https://www.cdc.gov/diabetes/diabetes-testing/prediabetes-a1c-test.html)
- The prescription is the right-hand insulin column from [AACE slide 7](https://pro.aace.com/sites/default/files/2021-10/Strategies-S5-Safety-Concerns-and-Pharmacist-Role-011614.pdf#page=7). The scan recovered both lines, including the unit marks. The question asks about the difference between the two medicines and a possible repeat dose. See [NHS insulin information](https://www.nhs.uk/medicines/insulin/). This is an excerpt and does not test the crossed-out entry elsewhere on the page.

This run used the available Gemini 3.1 Flash-Lite service after the previous model reached its daily allocation. A successful scan does not validate dosing or establish general handwriting accuracy. The recording tests English with a simulated microphone. It does not test physical microphone quality, every language or clinical safety.



The table covers 15 downloaded pages or scans. These include two versions of the same lab report, two pages of one prescribing lesson and two pages of one blood pressure journal. Two examples are medication orders or teaching prescriptions. They are not 15 distinct patient records.

Each row was checked for returned text, an explanation, a synthesized summary, a transcript of that audio, a transcribed spoken question, an answer and an audio transcript of that answer. Some retries reused earlier OCR, spoken questions or intermediate results. These checks span several revisions. A returned message can be a refusal or incomplete. The counts do not measure correctness. Questions were synthesized in clean conditions. No noisy room, live patient or clinical evaluation was involved.

| Sample | Category | OCR characters | Matched quotes | Summary transcript characters | Answer transcript characters |
|---|---|---:|---:|---:|---:|
| lab0 | HbA1c | 3059 | 2 | 283 | 223 |
| lab1 | Urinalysis | 2682 | 0 | 247 | 356 |
| lab4 | HbA1c form | 1503 | 2 | 334 | 270 |
| lab_report_clean.pdf | CBC and immune profile | 2000 | 19 | 209 | 259 |
| lab_report__low_light.pdf | Same report, low light | 2018 | 19 | 220 | 204 |
| LECT16 | Medication orders | 653 | 3 | 204 | 248 |
| LECT22 | Teaching prescription | 314 | 0 | 264 | 253 |
| pers0 | Prescribing lesson, page 1 | 2717 | 0 | 111 | 215 |
| pers1 | Prescribing lesson, page 2 | 2870 | 0 | 113 | 170 |
| bp | Blood pressure risks | 1032 | 1 | 325 | 274 |
| pressure | Blood pressure signs | 740 | 0 | 311 | 207 |
| symptoms0 | High blood sugar poster | 1851 | 0 | 159 | 201 |
| sugarPage | Diabetes guide | 1309 | 1 | 181 | 168 |
| about0 | Dengue information | 1854 | 0 | 173 | 294 |
| water | Cholera prevention | 3873 | 0 | 145 | 324 |

## Findings

- The original synthetic medication-line check matched 7 out of 16 exactly. OCR can change names and omit dosing abbreviations.
- Spoken medication names remain unreliable. A transcript substituted ferrous sulfate for furosemide. A later check substituted fluoxetine for flurazepam. The test cannot isolate speech generation from transcription. Use the written document and a pharmacist or prescriber to verify medication details.
- The first HbA1c explanation merged the two endpoints of a range. A new check rejects unsupported numeric strings and retries. The follow-up can still confuse a printed treatment goal with a personal target. Quote matching does not verify clinical meaning.
- An educational poster was initially treated as a patient measurement. On retest the explanation described the handout and omitted the illustrated meter reading. A separate multi-case exercise was rejected with HTTP 409 after it was initially merged into one prescription. These safeguards do not detect every possible layout.
- One lesson returned a request for a patient report. Some lab rows did not receive explanations and some presentations of the same report yielded different quote counts. Timeouts and unsuccessful speech requests required retries.

## Previous lab demonstration (superseded)

The prior demo is documented in [handwritten sample review](handwriting.md). A separate fictional report for Maya Rao was scanned. The browser recording includes the upload, text check, summary, voice playback, a synthesized microphone question and spoken follow-up. Processing delays are shortened. The transcript retained the name, the hemoglobin value 13.5 grams per deciliter, printed range 12 to 15, and follow-up instruction. A separate Hindi retest returned a Hindi summary and reply after an earlier English reply. Other languages have not all undergone this workflow. There was no independent clinician review.

## Source notes

The [initial test log](validation.md) lists the downloaded files. Additional pages were taken from the [blood pressure journal](https://stacks.cdc.gov/view/cdc/251827/cdc_251827_DS1.pdf) at PDF pages 4 and 5 and [diabetes guide](https://stacks.cdc.gov/view/cdc/5698/cdc_5698_DS1.pdf) at PDF page 13. The teaching examples are test inputs only. Local recordings, intermediate files and responses are excluded from the site and version control.
