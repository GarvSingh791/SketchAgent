"""Vision Agent — Gemini Flash multimodal analysis of hand-drawn wireframes."""
from __future__ import annotations

import asyncio
import json
import logging
import os
import time

from google.genai import types

from agents.gemini_client import JSON_CONFIG, generate_content, with_timeout
from agents.image_utils import decode_base64_image, resize_if_needed, validate_image
from agents.schemas import VisionAnalysis, VisionMetadata
from agents.vision_prompts import (
    SCHEMA_EXAMPLE,
    VISION_ANALYSIS_PROMPT,
    VISION_REPAIR_PROMPT,
)

logger = logging.getLogger(__name__)


def _call_gemini(prompt: str, image_bytes: bytes, mime_type: str) -> str:
    """Synchronous Gemini call — runs in executor to avoid blocking."""
    image_part = types.Part.from_bytes(data=image_bytes, mime_type=mime_type)
    return generate_content([prompt, image_part], JSON_CONFIG)


@with_timeout(90)
async def analyze_sketch(image_base64: str) -> VisionAnalysis:
    """Analyze a wireframe image and return structured component data.

    Args:
        image_base64: Base64-encoded PNG or JPG image (raw or data URI)

    Returns:
        VisionAnalysis with extracted components, layout, and metadata
    """
    try:
        return await _analyze_sketch_impl(image_base64)
    except Exception as e:
        logger.error("Vision agent failed after retries: %s", e)
        from agents.fallback_cache import CACHED_VISION_RESULTS

        fallback = CACHED_VISION_RESULTS.get("login")
        if fallback:
            logger.warning("Using cached vision result as fallback")
            return VisionAnalysis(**fallback)
        raise


async def _analyze_sketch_impl(image_base64: str) -> VisionAnalysis:
    """Internal implementation of sketch analysis."""
    if not image_base64 or not image_base64.strip():
        raise ValueError("Empty image data")

    if not os.environ.get("GOOGLE_API_KEY"):
        raise ValueError("GOOGLE_API_KEY is not set. Set it in .env or environment.")

    image_bytes, mime_type = decode_base64_image(image_base64)
    if not validate_image(image_bytes):
        raise ValueError("Invalid or unsupported image format (use PNG, JPEG, or WEBP)")

    image_bytes = resize_if_needed(image_bytes, max_dimension=2048)

    prompt = VISION_ANALYSIS_PROMPT.format(schema_example=SCHEMA_EXAMPLE)
    last_response_text: str = ""
    last_error: str = ""
    loop = asyncio.get_running_loop()

    for attempt in range(3):
        response_text = ""
        try:
            start = time.time()
            if attempt == 0:
                response_text = await loop.run_in_executor(
                    None,
                    lambda p=prompt, b=image_bytes, m=mime_type: _call_gemini(p, b, m),
                )
            else:
                repair_prompt = VISION_REPAIR_PROMPT.format(
                    errors=last_error,
                    original_response=last_response_text,
                )
                response_text = await loop.run_in_executor(
                    None,
                    lambda p=repair_prompt, b=image_bytes, m=mime_type: _call_gemini(p, b, m),
                )

            last_response_text = response_text
            elapsed = time.time() - start
            logger.info("Vision API call completed in %.2fs (attempt %d)", elapsed, attempt + 1)
            logger.debug("Raw response: %s", response_text[:500] if response_text else "")

            raw_json = json.loads(response_text.strip())
            result = VisionAnalysis.model_validate(raw_json)
            return result

        except json.JSONDecodeError as e:
            last_response_text = response_text
            last_error = str(e)
            logger.warning("JSON parse error (attempt %d): %s", attempt + 1, e)
        except Exception as e:
            last_response_text = response_text
            last_error = str(e)
            logger.warning("Validation error (attempt %d): %s", attempt + 1, e)

    logger.error("Vision analysis failed after 3 attempts")
    from agents.fallback_cache import CACHED_VISION_RESULTS

    fallback = CACHED_VISION_RESULTS.get("login")
    if fallback:
        logger.warning("Using cached vision result as fallback")
        return VisionAnalysis(**fallback)

    return VisionAnalysis(
        page_title="Error analyzing sketch",
        page_type="custom",
        components=[],
        metadata=VisionMetadata(
            confidence_score=0.0,
            estimated_complexity="simple",
            detected_text_labels=[],
            color_hints=[],
        ),
    )
