"""Structured page transcription."""

import asyncio
import base64
from typing import Literal
import os
import time
import math


import httpx
from pydantic import BaseModel, ConfigDict, Field

from .handwriting import PROMPT


class Scan(BaseModel):
    model_config = ConfigDict(extra="forbid", strict=True)
    text: str = Field(min_length=1, max_length=45000)
    uncertain_fragments: list[str]
    document_type: Literal["prescription", "lab", "other"]


_lock = asyncio.Lock()
_next = 0.0


def enabled():
    return bool(os.getenv("GEMINI_API_KEY"))


def parse(response):
    candidate = response["candidates"][0]
    if candidate["finishReason"] != "STOP":
        raise ValueError("incomplete")
    raw = "".join(
        part["text"]
        for part in candidate["content"]["parts"]
        if not part.get("thought")
    )
    scan = Scan.model_validate_json(raw)
    if not scan.text.strip() or scan.document_type not in (
        "prescription",
        "lab",
        "other",
    ):
        raise ValueError("invalid transcription")
    return scan


async def read(blob, ext):
    global _next
    key = os.getenv("GEMINI_API_KEY")
    if not key or not enabled():
        return None
    try:
        rpm = max(1, min(5, int(os.getenv("GEMINI_RPM", "5"))))
    except ValueError:
        rpm = 5
    deadline = time.monotonic() + 130
    for attempt in range(3):
        async with _lock:
            wait = _next - time.monotonic()
            if wait > 90 or _next > deadline:
                return None
            if wait > 0:
                await asyncio.sleep(wait)
            _next = time.monotonic() + 60 / rpm + 0.2
        try:
            return await _request(blob, ext, key)
        except RateLimit as exc:
            _next = max(_next, time.monotonic() + exc.seconds)
            if exc.seconds > 90:
                return None
    return None


class RateLimit(Exception):
    def __init__(self, seconds):
        self.seconds = seconds


async def _request(blob, ext, key):
    mime = {"jpg": "image/jpeg", "png": "image/png", "pdf": "application/pdf"}[ext]
    prompt = (
        PROMPT
        + """ Return a literal transcription in text, including every visible line, preserving tables and reference ranges. document_type must be prescription, lab or other. List ambiguous readings in uncertain_fragments, otherwise an empty array. A crossed-out quantity is ambiguous. Never give advice."""
    )
    payload = {
        "contents": [
            {
                "role": "user",
                "parts": [
                    {
                        "inlineData": {
                            "mimeType": mime,
                            "data": base64.b64encode(blob).decode(),
                        }
                    },
                    {"text": prompt},
                ],
            }
        ],
        "generationConfig": {
            "responseMimeType": "application/json",
            "responseJsonSchema": Scan.model_json_schema(),
            "maxOutputTokens": 8192,
            "thinkingConfig": {"thinkingLevel": "LOW"},
        },
    }
    model = os.getenv("GEMINI_OCR_MODEL", "gemini-3-flash-preview")
    try:
        async with asyncio.timeout(32), httpx.AsyncClient(timeout=30) as client:
            r = await client.post(
                f"https://generativelanguage.googleapis.com/v1beta/models/{model}:generateContent",
                headers={"x-goog-api-key": key},
                json=payload,
            )
            if r.status_code == 429:
                delay = r.headers.get("Retry-After", "60")
                seconds = int(delay) if delay.isdigit() else 60
                try:
                    for detail in r.json()["error"]["details"]:
                        value = detail.get("retryDelay", "0s")
                        seconds = max(
                            seconds, math.ceil(float(value.removesuffix("s")))
                        )
                except (KeyError, AttributeError, ValueError, TypeError, OverflowError):
                    pass
                raise RateLimit(seconds + 0.5)
            r.raise_for_status()
            return parse(r.json())
    except (TimeoutError, httpx.HTTPError, ValueError, IndexError, KeyError, TypeError):
        return None
