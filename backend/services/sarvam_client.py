from __future__ import annotations

import asyncio
import base64
import os
import shutil
import subprocess
import tempfile
import time
from typing import Any, Dict, List, Optional, Tuple

import httpx



class SarvamAPIError(Exception):
    """Raised when a Sarvam API call fails or the API key is missing/invalid."""

    def __init__(self, message: str, status_code: int = 502) -> None:
        super().__init__(message)
        self.message = message
        self.status_code = status_code


class SarvamClient:
    """Modular async client for Sarvam Document AI, Sarvam 105B, and Bulbul v4 Pro TTS."""

    def __init__(self) -> None:
        self.default_api_key = os.getenv("SARVAM_API_KEY", "").strip()
        self.base_url = os.getenv("SARVAM_BASE_URL", "https://api.sarvam.ai").rstrip(
            "/"
        )
        self.token_factory_base_url = os.getenv(
            "SARVAM_TOKEN_FACTORY_BASE_URL", "https://api.sarvam.ai/v2"
        ).rstrip("/")
        self.llm_model = os.getenv("SARVAM_LLM_MODEL", "sarvam-105b")
        self.chat_model = os.getenv("SARVAM_CHAT_MODEL", "sarvam-105b-conversations")
        self.tts_model = os.getenv("SARVAM_TTS_MODEL", "bulbul:v4-pro")
        self.tts_fallback_model = os.getenv("SARVAM_TTS_FALLBACK_MODEL", "bulbul:v3")
        self.stt_model = os.getenv("SARVAM_STT_MODEL", "saaras:v4")
        self.voice_agent_id = os.getenv("SARVAM_VOICE_AGENT_ID", "").strip()
        # Session-scoped in-memory semantic report vectors (cleared per upload)
        self._session_vectors: Dict[str, List[Tuple[str, List[float]]]] = {}

    def resolve_key(self, api_key: Optional[str] = None) -> str:
        key = (api_key or "").strip() or self.default_api_key
        if not key:
            raise SarvamAPIError(
                "Sarvam API key is missing. Please add your key in Settings (⚙️).",
                status_code=401,
            )
        return key

    @staticmethod
    def _headers(api_key: str, json_content: bool = True) -> Dict[str, str]:
        headers = {"api-subscription-key": api_key}
        if json_content:
            headers["Content-Type"] = "application/json"
        return headers

    @staticmethod
    def _raise_for_sarvam_status(resp: httpx.Response, service_name: str) -> None:
        if resp.status_code in (401, 403):
            raise SarvamAPIError(
                "Sarvam API key is invalid or unauthorized. Please check your key in Settings (⚙️).",
                status_code=401,
            )
        if resp.status_code >= 400:
            detail = resp.text[:240]
            raise SarvamAPIError(
                f"{service_name} failed (HTTP {resp.status_code}): {detail}",
                status_code=502 if resp.status_code >= 500 else 400,
            )

    async def extract_document(
        self, file_bytes: bytes, filename: str, api_key: Optional[str] = None
    ) -> Tuple[str, dict]:
        """Step 1: Sarvam Document AI async job extraction (submit -> poll -> results)."""
        t0 = time.perf_counter()
        key = self.resolve_key(api_key)

        if filename.lower().endswith(".txt"):
            text = file_bytes.decode("utf-8", errors="replace").strip()
            if not text:
                raise SarvamAPIError("Uploaded text file is empty.", status_code=400)
            elapsed = int((time.perf_counter() - t0) * 1000)
            return text, {"ms": elapsed, "mode": "live", "model": "direct-text"}

        async with httpx.AsyncClient(timeout=45.0) as client:
            try:
                start_resp = await client.post(
                    f"{self.base_url}/doc-ai/v1/job/parse",
                    headers={"api-subscription-key": key},
                    files={"file": (filename, file_bytes)},
                    data={"output_format": "md"},
                )
            except httpx.HTTPError as exc:
                raise SarvamAPIError(
                    f"Could not connect to Sarvam Document AI: {type(exc).__name__}",
                    status_code=502,
                ) from exc

            self._raise_for_sarvam_status(start_resp, "Sarvam Document AI")
            start_data = start_resp.json()
            job_id = start_data.get("job_id")
            if not job_id:
                raise SarvamAPIError(
                    "Sarvam Document AI did not return a job_id.", status_code=502
                )

            # Poll job status until completed/failed (up to ~40 seconds)
            status = start_data.get("status", "pending")
            for _ in range(30):
                if status in ("completed", "partially_completed", "failed"):
                    break
                await asyncio.sleep(1.2)
                poll_resp = await client.get(
                    f"{self.base_url}/doc-ai/v1/job/{job_id}/status",
                    headers={"api-subscription-key": key},
                )
                self._raise_for_sarvam_status(poll_resp, "Sarvam Document AI Status")
                status = poll_resp.json().get("status", "pending")

            if status in ("failed", "partially_completed"):
                raise SarvamAPIError(
                    "Sarvam Document AI could not process this file. Please upload a clearer JPG, PNG, or PDF.",
                    status_code=400,
                )
            if status not in ("completed", "partially_completed"):
                raise SarvamAPIError(
                    "Sarvam Document AI timed out while reading the document. Please try again.",
                    status_code=504,
                )

            results_resp = await client.get(
                f"{self.base_url}/doc-ai/v1/job/{job_id}/results",
                headers={"api-subscription-key": key},
            )
            self._raise_for_sarvam_status(results_resp, "Sarvam Document AI Results")
            results_json = results_resp.json()

        extracted_text = self._flatten_doc_ai_results(results_json)
        if not extracted_text:
            raise SarvamAPIError(
                "No readable text was detected in the uploaded document. Please upload a clearer photo or PDF.",
                status_code=400,
            )

        elapsed = int((time.perf_counter() - t0) * 1000)
        return extracted_text, {"ms": elapsed, "mode": "live", "model": "sarvam-doc-ai"}

    @staticmethod
    def _flatten_doc_ai_results(results_json: Dict[str, Any]) -> str:
        chunks: list[str] = []
        for doc in results_json.get("documents", []):
            if doc.get("markdown"):
                chunks.append(str(doc["markdown"]))
                continue
            if doc.get("text"):
                chunks.append(str(doc["text"]))
                continue
            for page in doc.get("pages", []):
                if page.get("markdown"):
                    chunks.append(str(page["markdown"]))
                    continue
                for block in page.get("blocks", []):
                    txt = (
                        block.get("text")
                        or block.get("markdown")
                        or block.get("content")
                        or ""
                    )
                    if txt:
                        chunks.append(str(txt).strip())
        return "\n".join(c for c in chunks if c).strip()

    async def synthesize_speech(
        self,
        script: str,
        language: str,
        voice_preset: str,
        doctor_gender: str = "male",
        api_key: Optional[str] = None,
    ) -> Tuple[bytes, dict]:
        """Step 3: Bulbul v4 Pro TTS synthesis."""
        t0 = time.perf_counter()
        key = self.resolve_key(api_key)
        clipped_script = script.strip()[:950] or "Namaste."

        pace = 0.88 if voice_preset == "gentle_caregiver" else 0.98
        models_to_try = [self.tts_model, self.tts_fallback_model]
        last_error: Optional[SarvamAPIError] = None
        speaker = "ritu" if doctor_gender == "female" else "shubh"

        tts_language = language
        async with httpx.AsyncClient(timeout=45.0) as client:
            for idx, model_name in enumerate(models_to_try):
                if not model_name:
                    continue
                for text_candidate in (clipped_script,):
                    payload: Dict[str, Any] = {
                        "inputs": [text_candidate],
                        "target_language_code": tts_language,
                        "model": model_name,
                        "speaker": speaker,
                        "pace": pace,
                        "enable_preprocessing": True,
                    }
                    try:
                        resp = await client.post(
                            f"{self.base_url}/text-to-speech",
                            headers=self._headers(key),
                            json=payload,
                        )
                    except httpx.HTTPError as exc:
                        last_error = SarvamAPIError(
                            f"Could not connect to Bulbul TTS: {type(exc).__name__}",
                            status_code=502,
                        )
                        break

                    if resp.status_code in (401, 403):
                        self._raise_for_sarvam_status(resp, "Bulbul TTS")

                    if resp.status_code == 200:
                        data = resp.json()
                        audios = data.get("audios") or []
                        if audios:
                            audio_bytes = base64.b64decode(audios[0])
                            elapsed = int((time.perf_counter() - t0) * 1000)
                            mode = "live" if idx == 0 else "hybrid_fallback"
                            return audio_bytes, {
                                "ms": elapsed,
                                "mode": mode,
                                "model": model_name,
                            }
                    last_error = SarvamAPIError(
                        f"Bulbul TTS ({model_name}) failed with HTTP {resp.status_code}",
                        status_code=502,
                    )
                    if resp.status_code != 400 or len(text_candidate) <= 480:
                        break

        raise last_error or SarvamAPIError(
            "Bulbul TTS failed to generate audio.", status_code=502
        )

    @staticmethod
    def _sanitize_audio_upload(
        file_bytes: bytes, filename: str, content_type: str
    ) -> Tuple[bytes, str, str]:
        """Normalize MIME type (strip ;codecs=...) and verify magic bytes for Sarvam STT."""
        raw_mime = (content_type or "").split(";", 1)[0].strip().lower()
        ext = os.path.splitext(filename or "")[1].lower()

        # Check magic bytes first so WebM bytes aren't mislabeled as WAV
        is_riff_wav = (
            len(file_bytes) >= 12
            and file_bytes[:4] == b"RIFF"
            and file_bytes[8:12] == b"WAVE"
        )
        is_mp3 = file_bytes[:3] == b"ID3" or (
            len(file_bytes) >= 2
            and file_bytes[0] == 0xFF
            and (file_bytes[1] & 0xE0) == 0xE0
        )

        if (
            is_riff_wav
            or raw_mime in ("audio/wav", "audio/x-wav", "audio/wave", "audio/vnd.wave")
            or ext == ".wav"
        ):
            if not is_riff_wav and raw_mime in ("audio/webm", "audio/ogg"):
                pass  # handle below
            else:
                return file_bytes, "query.wav", "audio/wav"

        if (
            is_mp3
            or raw_mime in ("audio/mpeg", "audio/mp3", "audio/x-mp3")
            or ext == ".mp3"
        ):
            return file_bytes, "query.mp3", "audio/mpeg"

        # Optional server-side ffmpeg fallback for WebM/Ogg uploads
        ffmpeg_bin = shutil.which("ffmpeg")
        if ffmpeg_bin and raw_mime in ("audio/webm", "audio/ogg", "video/webm", ""):
            with tempfile.TemporaryDirectory() as tmpdir:
                in_path = os.path.join(tmpdir, f"in{ext or '.webm'}")
                out_path = os.path.join(tmpdir, "query.wav")
                with open(in_path, "wb") as f:
                    f.write(file_bytes)
                proc = subprocess.run(
                    [
                        ffmpeg_bin,
                        "-y",
                        "-i",
                        in_path,
                        "-ar",
                        "16000",
                        "-ac",
                        "1",
                        "-f",
                        "wav",
                        out_path,
                    ],
                    capture_output=True,
                    timeout=20,
                )
                if proc.returncode == 0 and os.path.exists(out_path):
                    with open(out_path, "rb") as f:
                        return f.read(), "query.wav", "audio/wav"

        raise SarvamAPIError(
            f"Unsupported audio format '{raw_mime or 'unknown'}'. Please upload WAV or MP3 audio.",
            status_code=400,
        )

    async def transcribe_audio(
        self,
        file_bytes: bytes,
        filename: str = "query.wav",
        content_type: str = "audio/wav",
        api_key: Optional[str] = None,
    ) -> Dict[str, Any]:
        """Speech-to-Text powered by Sarvam Saaras."""
        t0 = time.perf_counter()
        key = self.resolve_key(api_key)
        clean_bytes, safe_filename, safe_mime = self._sanitize_audio_upload(
            file_bytes, filename, content_type
        )
        models_to_try = (
            [self.stt_model]
            if self.stt_model == "saaras:v3"
            else [self.stt_model, "saaras:v3"]
        )
        last_error: Optional[SarvamAPIError] = None

        async with httpx.AsyncClient(timeout=45.0) as client:
            for model_name in models_to_try:
                try:
                    resp = await client.post(
                        f"{self.base_url}/speech-to-text",
                        headers={"api-subscription-key": key},
                        files={"file": (safe_filename, clean_bytes, safe_mime)},
                        data={"model": model_name, "mode": "transcribe"},
                    )
                except httpx.HTTPError as exc:
                    last_error = SarvamAPIError(
                        f"Could not connect to Sarvam Saaras STT: {type(exc).__name__}",
                        status_code=502,
                    )
                    continue

                if resp.status_code in (401, 403):
                    self._raise_for_sarvam_status(resp, "Sarvam Saaras STT")

                if resp.status_code == 200:
                    data = resp.json()
                    transcript = (data.get("transcript") or "").strip()
                    elapsed = int((time.perf_counter() - t0) * 1000)
                    return {
                        "transcript": transcript,
                        "language_code": data.get("language_code"),
                        "model": model_name,
                        "stt_ms": elapsed,
                    }

                last_error = SarvamAPIError(
                    f"Sarvam Saaras STT ({model_name}) failed (HTTP {resp.status_code}): {resp.text[:180]}",
                    status_code=502 if resp.status_code >= 500 else 400,
                )

        raise last_error or SarvamAPIError("Speech-to-text failed.", status_code=502)
