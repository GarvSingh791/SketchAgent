"""Vision agent and image utils tests."""
from __future__ import annotations

import base64
import io
import json
import os

import pytest
from PIL import Image

from agents.image_utils import decode_base64_image, resize_if_needed, validate_image
from agents.schemas import VisionAnalysis
from agents.vision_prompts import SCHEMA_EXAMPLE


# Minimal valid 1x1 PNG (transparent pixel)
PNG_1X1_B64 = "iVBORw0KGgoAAAANSUhEUgAAAAEAAAABCAYAAAAfFcSJAAAADUlEQVR42mP8z8BQDwAEhQGAhKmMIQAAAABJRU5ErkJggg=="


def test_decode_base64_png() -> None:
    """Raw base64 of 1x1 PNG returns correct bytes and image/png mime type."""
    decoded, mime = decode_base64_image(PNG_1X1_B64)
    assert mime == "image/png"
    assert len(decoded) > 0
    assert decoded[:8] == b"\x89PNG\r\n\x1a\n"


def test_decode_base64_data_uri() -> None:
    """Data URI format is stripped and correct mime type returned."""
    jpeg_b64 = base64.b64encode(b"\xff\xd8\xff\xe0\x00\x10JFIF").decode()
    data_uri = f"data:image/jpeg;base64,{jpeg_b64}"
    decoded, mime = decode_base64_image(data_uri)
    assert mime == "image/jpeg"
    assert decoded[:3] == b"\xff\xd8\xff"


def test_resize_large_image() -> None:
    """Image with dimension > 2048 is resized preserving aspect ratio."""
    img = Image.new("RGB", (4000, 3000), color="red")
    buf = io.BytesIO()
    img.save(buf, format="PNG")
    image_bytes = buf.getvalue()

    resized = resize_if_needed(image_bytes, max_dimension=2048)
    resized_img = Image.open(io.BytesIO(resized))
    w, h = resized_img.size

    assert max(w, h) == 2048
    assert w / h == pytest.approx(4000 / 3000, rel=0.01)


def test_validate_image_valid() -> None:
    """Valid PNG bytes return True."""
    image_bytes = base64.b64decode(PNG_1X1_B64)
    assert validate_image(image_bytes) is True


def test_validate_image_invalid() -> None:
    """Random bytes return False."""
    assert validate_image(b"not an image\x00\x01\x02") is False


def test_vision_analysis_schema() -> None:
    """SCHEMA_EXAMPLE parses into valid VisionAnalysis with expected fields."""
    parsed = json.loads(SCHEMA_EXAMPLE)
    result = VisionAnalysis.model_validate(parsed)

    assert result.page_title == "Login Page"
    assert result.page_type == "login"
    assert len(result.components) == 6
    assert result.layout.type == "single_column"
    assert len(result.layout.sections) == 2
    assert result.metadata.confidence_score == 0.92
    assert result.metadata.estimated_complexity == "simple"


@pytest.mark.integration
@pytest.mark.asyncio
async def test_analyze_sketch_integration() -> None:
    """Integration test: analyze_sketch returns VisionAnalysis with components (requires GOOGLE_API_KEY)."""
    if not os.environ.get("GOOGLE_API_KEY"):
        pytest.skip("GOOGLE_API_KEY not set")

    from agents.vision_agent import analyze_sketch

    sample_path = "tests/sample_sketches/login_page.png"
    if not os.path.exists(sample_path):
        pytest.skip(f"Sample sketch not found: {sample_path}")

    with open(sample_path, "rb") as f:
        image_base64 = base64.b64encode(f.read()).decode()

    result = await analyze_sketch(image_base64)

    assert isinstance(result, VisionAnalysis)
    if result.metadata.confidence_score == 0 and len(result.components) == 0:
        pytest.skip(
            "Vision API returned error fallback (model may be unavailable or rate limited)"
        )
    assert len(result.components) >= 3, f"Expected >= 3 components, got {len(result.components)}"
    assert result.page_type
    assert result.layout.type
