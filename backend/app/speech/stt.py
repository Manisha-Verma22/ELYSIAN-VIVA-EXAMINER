"""Transcribe spoken answers with Gemini or local faster-whisper.

When neither server transcription provider is configured, the browser's own
live transcript is used.
"""

import importlib.util
import logging
import threading
import time
from pathlib import Path

from ..config import settings

log = logging.getLogger("elysian.speech")

_local_model = None
_local_lock = threading.Lock()

AUDIO_MIME_TYPES = {
    ".webm": "audio/webm",
    ".ogg": "audio/ogg",
    ".m4a": "audio/m4a",
    ".mp3": "audio/mp3",
    ".wav": "audio/wav",
}


def _installed(module: str) -> bool:
    return importlib.util.find_spec(module) is not None


def gemini_available() -> bool:
    return bool(settings.gemini_api_key and _installed("google.genai"))


def local_available() -> bool:
    return _installed("faster_whisper")


def providers() -> list[str]:
    choice = settings.stt_provider

    if choice == "browser":
        return []

    if choice == "gemini":
        return ["gemini"] if gemini_available() else []

    if choice == "local":
        return ["local"] if local_available() else []

    found = []

    if gemini_available():
        found.append("gemini")

    if local_available():
        found.append("local")

    return found


def _gemini(path: Path, prompt: str) -> str:
    from google import genai
    from google.genai import types

    mime_type = AUDIO_MIME_TYPES.get(path.suffix.lower(), "audio/webm")
    client = genai.Client(api_key=settings.gemini_api_key)
    response = client.models.generate_content(
        model=settings.gemini_model,
        contents=[
            types.Part.from_bytes(data=path.read_bytes(), mime_type=mime_type),
            (
                "Transcribe this student's spoken answer verbatim. Return only the "
                "spoken words, without commentary, labels, or corrections. "
                "The subject context is: "
                f"{prompt[:600] or 'unavailable'}"
            ),
        ],
        config=types.GenerateContentConfig(
            temperature=0.0,
            max_output_tokens=1200,
        ),
    )

    return (response.text or "").strip()


def _local(path: Path, prompt: str) -> str:
    global _local_model

    from faster_whisper import WhisperModel

    with _local_lock:
        if _local_model is None:
            _local_model = WhisperModel(
                settings.local_whisper_model, device="cpu", compute_type="int8"
            )

    segments, _info = _local_model.transcribe(
        str(path),
        language="en",
        initial_prompt=prompt[:400] or None,
        vad_filter=True,
        beam_size=1,
    )

    return " ".join(segment.text.strip() for segment in segments).strip()


def transcribe(path: Path, prompt: str = "") -> tuple[str, str, int]:
    """Returns (text, provider used, milliseconds). Text is "" if none worked."""
    for provider in providers():
        started = time.perf_counter()

        try:
            text = _gemini(path, prompt) if provider == "gemini" else _local(path, prompt)
            elapsed = int((time.perf_counter() - started) * 1000)

            if text:
                return text, provider, elapsed
        except Exception as error:  # noqa: BLE001
            log.warning("STT provider %s failed: %s", provider, error)

    return "", "", 0
