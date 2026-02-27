"""Shared Gemini client configuration — one place, all agents use this."""
import asyncio
import os
from functools import wraps

from dotenv import load_dotenv

load_dotenv()

from google import genai
from google.genai import types

client = genai.Client(api_key=os.getenv("GOOGLE_API_KEY"))

FLASH_MODEL = os.getenv("GEMINI_FLASH_MODEL", "gemini-2.5-flash")
PRO_MODEL = os.getenv("GEMINI_PRO_MODEL", "gemini-2.5-pro")

JSON_CONFIG = types.GenerateContentConfig(
    response_mime_type="application/json",
    temperature=0.1,
)

CODE_GEN_CONFIG = types.GenerateContentConfig(
    response_mime_type="application/json",
    temperature=0.3,
    max_output_tokens=65536,
)

ARCHITECT_CONFIG = types.GenerateContentConfig(
    response_mime_type="application/json",
    temperature=0.2,
)


def generate_content(
    contents,
    config: types.GenerateContentConfig,
    model: str = FLASH_MODEL,
) -> str:
    """Synchronous Gemini call — meant to be run in an executor."""
    response = client.models.generate_content(
        model=model,
        contents=contents,
        config=config,
    )
    return response.text


def with_timeout(timeout_seconds: int = 60):
    """Decorator that adds a timeout to any async agent function.

    If the function doesn't complete within timeout_seconds,
    raises asyncio.TimeoutError which triggers the fallback cache.
    """

    def decorator(func):
        @wraps(func)
        async def wrapper(*args, **kwargs):
            return await asyncio.wait_for(
                func(*args, **kwargs),
                timeout=timeout_seconds,
            )

        return wrapper

    return decorator

def generate_content_pro(
    contents,
    config: types.GenerateContentConfig,
) -> str:
    """Synchronous Gemini Pro call for code generation — higher quality output."""
    response = client.models.generate_content(
        model=PRO_MODEL,
        contents=contents,
        config=config,
    )
    return response.text
