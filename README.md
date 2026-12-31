# SehatPatra

Vercel deployment is configured for a one click demo account, a Python API and the static demonstration video.

Add SARVAM_API_KEY, GROQ_API_KEY and GEMINI_API_KEY in Vercel Project Settings. The frontend and video are static assets.

For local setup, install backend/requirements.txt, run npm run build at the project root, put your API keys in backend/.env, then run the backend with Python.

Vercel documents a default function request limit of 4.5 MB, with a 20 MiB beta setting. The app caps uploads at 4.5 MB.

The demo account is public and shared. Documents are sent to configured API providers. SehatPatra stores no account history.

## Workspace

- Upload an image or PDF to open a formatted report. The patient introduction uses a name found in the document. Clear entries appear with their units, reference intervals or written dosing details when available. Unclear quantities are withheld.
- Reports and chat responses play automatically. Stop audio interrupts the current response. Eleven languages use the speech service. Additional languages depend on the voices installed in the browser.
- AI chat accepts typed or recorded questions. Microphone access requires localhost or HTTPS.

Changing language regenerates the report. Start over or reload to clear the current document. Text and voice are processed by external services.

## Evidence

See the [handwritten sample audit](docs/handwriting.md), [live checks](docs/live-checks.md) and [initial recognition checks](docs/validation.md). Example intervals are from MedlinePlus for [hemoglobin](https://medlineplus.gov/ency/article/003645.htm) and [hematocrit](https://medlineplus.gov/ency/article/003646.htm). The printed interval for the relevant patient group takes priority. [Understanding reference intervals](https://medlineplus.gov/lab-tests/how-to-understand-your-lab-results/).
