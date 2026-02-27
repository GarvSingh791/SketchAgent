"""MCP server tests."""

from __future__ import annotations

import base64
import io
import os
import tempfile
from pathlib import Path

import pytest
from PIL import Image

from mcp_server.utils import (
    format_analysis_summary,
    format_generation_summary,
    load_image_from_path,
)


# Minimal valid 1x1 PNG (from test_vision.py)
PNG_1X1_B64 = "iVBORw0KGgoAAAANSUhEUgAAAAEAAAABCAYAAAAfFcSJAAAADUlEQVR42mP8z8BQDwAEhQGAhKmMIQAAAABJRU5ErkJggg=="


def test_mcp_server_creates() -> None:
    """Import mcp from mcp_server and assert it is a FastMCP instance."""
    from mcp_server.server import mcp

    from fastmcp import FastMCP

    assert mcp is not None
    assert isinstance(mcp, FastMCP)
    assert mcp.name == "SketchAgent"


@pytest.mark.asyncio
async def test_mcp_tools_registered() -> None:
    """List tools on the mcp server and assert all 3 are registered."""
    from mcp_server.server import mcp

    tools = await mcp.list_tools()
    tool_names = [t.name for t in tools]
    assert "generate_app_from_sketch" in tool_names
    assert "analyze_sketch" in tool_names
    assert "list_generated_projects" in tool_names


def test_load_image_from_path() -> None:
    """Create a temp image file, load it, verify base64."""
    img = Image.new("RGB", (10, 10), color="red")
    buf = io.BytesIO()
    img.save(buf, format="PNG")
    image_bytes = buf.getvalue()

    with tempfile.NamedTemporaryFile(suffix=".png", delete=False) as tmp:
        tmp.write(image_bytes)
        tmp_path = tmp.name

    try:
        result = load_image_from_path(tmp_path)
        assert result
        assert isinstance(result, str)
        decoded = base64.b64decode(result)
        assert len(decoded) > 0
        assert decoded[:8] == b"\x89PNG\r\n\x1a\n"
    finally:
        os.unlink(tmp_path)


def test_load_image_invalid_path() -> None:
    """Call load_image_from_path with nonexistent path, assert ValueError."""
    with pytest.raises(ValueError, match="not found"):
        load_image_from_path("/nonexistent/path/to/image.png")


def test_load_image_not_an_image() -> None:
    """Create a temp .txt file, call load_image_from_path, assert ValueError."""
    with tempfile.NamedTemporaryFile(suffix=".txt", delete=False) as tmp:
        tmp.write(b"not an image")
        tmp_path = tmp.name

    try:
        with pytest.raises(ValueError, match="Unsupported|Invalid|format"):
            load_image_from_path(tmp_path)
    finally:
        os.unlink(tmp_path)


def test_format_generation_summary() -> None:
    """Call with sample data, assert returns non-empty string with file count and URL."""
    summary = format_generation_summary(
        session_id="test-123",
        files=[
            {"path": "app/page.tsx", "content": "..."},
            {"path": "package.json", "content": "..."},
        ],
        deployment_url="https://test.vercel.app",
        vision_result={
            "components": [{"type": "button", "label": "Submit"}],
            "metadata": {"page_type": "login"},
        },
        architecture_spec=None,
    )
    assert summary
    assert "2 files" in summary or "2" in summary
    assert "https://test.vercel.app" in summary


def test_format_analysis_summary() -> None:
    """Call with sample vision result, assert returns string with component count and page type."""
    vision_result = {
        "components": [
            {"type": "input_text", "label": "email"},
            {"type": "input_text", "label": "password"},
            {"type": "button_primary", "label": "Login"},
        ],
        "layout": {"type": "form-centered"},
        "metadata": {"page_type": "login", "confidence_score": 0.95},
    }
    summary = format_analysis_summary(vision_result)
    assert summary
    assert "3" in summary or "login" in summary
    assert "login" in summary
    assert "0.95" in summary or "confidence" in summary


def test_run_pipeline_function_exists() -> None:
    """Import run_pipeline from agents.orchestrator, assert it exists and is async."""
    import inspect

    from agents.orchestrator import run_pipeline

    assert run_pipeline is not None
    assert inspect.iscoroutinefunction(run_pipeline)


@pytest.mark.integration
@pytest.mark.asyncio
async def test_mcp_generate_integration() -> None:
    """Integration: full pipeline via generate_app_from_sketch (requires GOOGLE_API_KEY)."""
    if not os.environ.get("GOOGLE_API_KEY"):
        pytest.skip("GOOGLE_API_KEY not set")

    from mcp_server.server import generate_app_from_sketch

    sample_dir = Path(__file__).parent / "sample_sketches"
    sample_path = sample_dir / "login_page.png"
    if not sample_path.exists():
        img = Image.new("RGB", (100, 100), color="white")
        buf = io.BytesIO()
        img.save(buf, format="PNG")
        sample_dir.mkdir(parents=True, exist_ok=True)
        sample_path.write_bytes(buf.getvalue())

    result = await generate_app_from_sketch(image_path=str(sample_path))

    assert isinstance(result, dict)
    assert "session_id" in result
    assert "files" in result
    assert "summary" in result
    if "error" not in result:
        assert len(result["files"]) > 0


@pytest.mark.integration
@pytest.mark.asyncio
async def test_mcp_analyze_integration() -> None:
    """Integration: vision-only via analyze_sketch tool (requires GOOGLE_API_KEY)."""
    if not os.environ.get("GOOGLE_API_KEY"):
        pytest.skip("GOOGLE_API_KEY not set")

    from mcp_server.server import analyze_sketch

    sample_dir = Path(__file__).parent / "sample_sketches"
    sample_path = sample_dir / "login_page.png"
    if not sample_path.exists():
        img = Image.new("RGB", (100, 100), color="white")
        buf = io.BytesIO()
        img.save(buf, format="PNG")
        sample_dir.mkdir(parents=True, exist_ok=True)
        sample_path.write_bytes(buf.getvalue())

    result = await analyze_sketch(image_path=str(sample_path))

    assert isinstance(result, dict)
    assert "components" in result
    assert "page_type" in result
    assert "confidence" in result
    assert "summary" in result
    if "error" not in result:
        assert result.get("confidence", 0) >= 0
