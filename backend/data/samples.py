from __future__ import annotations

from typing import Dict

MAYURA_LANGUAGES: Dict[str, str] = {
    "hi-IN": "Hindi (हिन्दी)",
    "mr-IN": "Marathi (मराठी)",
    "ta-IN": "Tamil (தமிழ்)",
    "te-IN": "Telugu (తెలుగు)",
    "kn-IN": "Kannada (ಕನ್ನಡ)",
    "bn-IN": "Bengali (বাংলা)",
    "gu-IN": "Gujarati (ગુજરાતી)",
    "ml-IN": "Malayalam (മലയാളം)",
    "pa-IN": "Punjabi (ਪੰਜਾਬੀ)",
    "od-IN": "Odia (ଓଡ଼ିଆ)",
    "en-IN": "Indian English",
}

TRANSLATE_V1_LANGUAGES: Dict[str, str] = {
    "as-IN": "Assamese (অসমীয়া)",
    "brx-IN": "Bodo (बड़ो)",
    "doi-IN": "Dogri (डोगरी)",
    "kok-IN": "Konkani (कोंकणी)",
    "ks-IN": "Kashmiri (कॉशुर)",
    "mai-IN": "Maithili (मैथिली)",
    "mni-IN": "Manipuri (মৈতৈলোন্)",
    "ne-IN": "Nepali (नेपाली)",
    "sa-IN": "Sanskrit (संस्कृतम्)",
    "sat-IN": "Santali (ᱥᱟᱱᱛᱟᱲᱤ)",
    "sd-IN": "Sindhi (सिंधी)",
    "ur-IN": "Urdu (اردو)",
}

LANGUAGE_LABELS: Dict[str, str] = {**MAYURA_LANGUAGES, **TRANSLATE_V1_LANGUAGES}
