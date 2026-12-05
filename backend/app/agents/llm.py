"""Shared Gemini helper used by the viva agents.

Every agent calls this inside a try/except and falls back to its rule-based
version, so a viva can still run without a Gemini API key.
"""

import json

from ..config import settings


def llm_enabled() -> bool:
    return bool(settings.gemini_api_key)


def chat_json(
    system: str,
    user: str,
    max_tokens: int = 600,
    temperature: float = 0.3,
    model: str | None = None,
) -> dict:
    from google import genai
    from google.genai import types

    client = genai.Client(api_key=settings.gemini_api_key)
    response = client.models.generate_content(
        model=model or settings.gemini_model,
        contents=user,
        config=types.GenerateContentConfig(
            system_instruction=system,
            temperature=temperature,
            max_output_tokens=max_tokens,
            response_mime_type="application/json",
        ),
    )

    return json.loads(response.text or "{}")
