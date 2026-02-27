"""Architect Agent — Gemini Flash converts vision analysis into application architecture spec."""

from __future__ import annotations

import asyncio
import json
import logging
import os
import time

from agents.architect_prompts import (
    ARCHITECT_DESIGN_PROMPT,
    ARCHITECT_REPAIR_PROMPT,
    ARCHITECT_SCHEMA_EXAMPLE,
    ARCHITECT_SYSTEM_PROMPT,
)
from agents.architect_utils import enrich_architecture
from agents.gemini_client import ARCHITECT_CONFIG, generate_content, with_timeout
from agents.schemas import ArchitectureSpec, VisionAnalysis

logger = logging.getLogger(__name__)


def _call_gemini_text(prompt: str) -> str:
    """Synchronous Gemini text-only call — runs in executor to avoid blocking."""
    return generate_content(prompt, ARCHITECT_CONFIG)


@with_timeout(60)
async def design_architecture(vision: VisionAnalysis) -> ArchitectureSpec:
    """Convert vision analysis into application architecture.

    Args:
        vision: Structured wireframe analysis from Vision Agent

    Returns:
        Complete ArchitectureSpec for code generation
    """
    if not vision.components:
        logger.warning("Vision has no components; proceeding with minimal architecture")

    if not os.environ.get("GOOGLE_API_KEY"):
        raise ValueError("GOOGLE_API_KEY is not set. Set it in .env or environment.")

    vision_json = vision.model_dump_json(indent=2)
    design_prompt = ARCHITECT_DESIGN_PROMPT.format(
        vision_json=vision_json,
        schema_example=ARCHITECT_SCHEMA_EXAMPLE,
    )
    full_prompt = f"{ARCHITECT_SYSTEM_PROMPT}\n\n{design_prompt}"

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
                    lambda p=full_prompt: _call_gemini_text(p),
                )
            else:
                repair_prompt = ARCHITECT_REPAIR_PROMPT.format(
                    errors=last_error,
                    original_response=last_response_text,
                )
                repair_full = f"{ARCHITECT_SYSTEM_PROMPT}\n\n{repair_prompt}"
                response_text = await loop.run_in_executor(
                    None,
                    lambda p=repair_full: _call_gemini_text(p),
                )

            last_response_text = response_text
            elapsed = time.time() - start
            logger.info(
                "Architect API call completed in %.2fs (attempt %d)",
                elapsed,
                attempt + 1,
            )
            logger.debug(
                "Raw response: %s",
                response_text[:500] if response_text else "",
            )

            raw_json = json.loads(response_text.strip())
            spec = ArchitectureSpec.model_validate(raw_json)
            enriched = enrich_architecture(spec, vision)
            return enriched

        except json.JSONDecodeError as e:
            last_response_text = response_text
            last_error = str(e)
            logger.warning("JSON parse error (attempt %d): %s", attempt + 1, e)
        except Exception as e:
            last_response_text = response_text
            last_error = str(e)
            logger.warning("Validation error (attempt %d): %s", attempt + 1, e)

    logger.error("Architect design failed after 3 attempts")
    from agents.fallback_cache import detect_sketch_type, get_cached_result

    sketch_type = detect_sketch_type(vision.model_dump())
    fallback = get_cached_result(sketch_type, "architect")
    if fallback:
        logger.warning("Using cached architect result (%s) as fallback", sketch_type)
        return ArchitectureSpec(**fallback)
    return ArchitectureSpec(
        spec_id=vision.sketch_id,
        app_name="error-fallback",
        app_description="Architecture design failed after retries",
        pages=[],
        components=[],
    )
