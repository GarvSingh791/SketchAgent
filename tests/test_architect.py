"""Architect agent and architect utils tests."""

from __future__ import annotations

import json
import os

import pytest

from agents.architect_prompts import (
    ARCHITECT_DESIGN_PROMPT,
    ARCHITECT_REPAIR_PROMPT,
    ARCHITECT_SCHEMA_EXAMPLE,
)
from agents.architect_utils import enrich_architecture, suggest_color_scheme, validate_component_references
from agents.schemas import ArchitectureSpec, VisionAnalysis, VisionMetadata
from agents.vision_prompts import SCHEMA_EXAMPLE as VISION_SCHEMA_EXAMPLE


def test_architect_schema_example_is_valid() -> None:
    """Parse ARCHITECT_SCHEMA_EXAMPLE JSON and validate as ArchitectureSpec."""
    parsed = json.loads(ARCHITECT_SCHEMA_EXAMPLE)
    spec = ArchitectureSpec.model_validate(parsed)

    assert len(spec.components) > 0
    assert len(spec.pages) > 0
    assert spec.styling.primary_color


def test_architect_prompt_contains_placeholders() -> None:
    """Assert ARCHITECT_DESIGN_PROMPT and ARCHITECT_REPAIR_PROMPT have required placeholders."""
    assert "{vision_json}" in ARCHITECT_DESIGN_PROMPT
    assert "{schema_example}" in ARCHITECT_DESIGN_PROMPT
    assert "{errors}" in ARCHITECT_REPAIR_PROMPT


def test_architecture_spec_defaults() -> None:
    """Create ArchitectureSpec with minimal fields and assert sensible defaults."""
    spec = ArchitectureSpec()
    assert spec.generation_hints.framework == "nextjs-15"
    assert spec.styling.primary_color


def test_vision_to_architect_data_flow() -> None:
    """Round-trip VisionAnalysis: parse, serialize to dict, reconstruct."""
    parsed = json.loads(VISION_SCHEMA_EXAMPLE)
    vision = VisionAnalysis.model_validate(parsed)
    vision_dict = vision.model_dump()
    vision_reconstructed = VisionAnalysis.model_validate(vision_dict)

    assert len(vision_reconstructed.components) == len(vision.components)
    assert vision_reconstructed.page_title == vision.page_title
    assert vision_reconstructed.page_type == vision.page_type


def test_architect_enrichment_logic() -> None:
    """Create ArchitectureSpec with empty styling/hints, run enrich_architecture, assert defaults filled."""
    spec = ArchitectureSpec(
        spec_id="",
        app_name="test",
        components=[],
        pages=[],
    )
    vision = VisionAnalysis(
        sketch_id="vision-123",
        page_type="login",
        components=[],
        metadata=VisionMetadata(),
    )

    enriched = enrich_architecture(spec, vision)

    assert enriched.spec_id == "vision-123"
    assert enriched.generation_hints.framework == "nextjs-15"
    assert enriched.generation_hints.styling == "tailwind-css"
    assert enriched.styling.primary_color
    assert enriched.styling.secondary_color


def test_validate_component_references() -> None:
    """Validate component references returns warnings for orphaned refs."""
    from agents.schemas import PageSpec

    spec = ArchitectureSpec(
        components=[],
        pages=[
            PageSpec(name="TestPage", component_refs=["MissingComp"]),
        ],
    )
    warnings = validate_component_references(spec)
    assert any("MissingComp" in w for w in warnings)


def test_suggest_color_scheme() -> None:
    """suggest_color_scheme returns correct schemes for page types."""
    login = suggest_color_scheme("login")
    assert "primary_color" in login
    assert login["primary_color"]

    dashboard = suggest_color_scheme("dashboard")
    assert dashboard["primary_color"] == "#6366f1"

    default = suggest_color_scheme("unknown")
    assert default["primary_color"]


@pytest.mark.integration
@pytest.mark.asyncio
async def test_design_architecture_integration() -> None:
    """Integration: design_architecture returns ArchitectureSpec (requires GOOGLE_API_KEY)."""
    if not os.environ.get("GOOGLE_API_KEY"):
        pytest.skip("GOOGLE_API_KEY not set")

    from agents.architect_agent import design_architecture

    vision = VisionAnalysis.model_validate(json.loads(VISION_SCHEMA_EXAMPLE))
    result = await design_architecture(vision)

    assert isinstance(result, ArchitectureSpec)
    assert len(result.components) >= 3
    assert len(result.pages) >= 1
    assert result.styling.primary_color
    assert result.generation_hints.framework == "nextjs-15"
