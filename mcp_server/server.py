"""SketchAgent MCP server — exposes sketch-to-app pipeline as Cursor MCP tools."""

from __future__ import annotations

import os
from datetime import datetime
from pathlib import Path

from dotenv import load_dotenv
from fastmcp import FastMCP

from agents.orchestrator import run_pipeline as orchestrator_run_pipeline
from agents.project_writer import create_project_zip, write_project_to_disk
from agents.schemas import GeneratedProject
from agents.vision_agent import analyze_sketch as vision_analyze_sketch

from mcp_server.config import DEFAULT_OUTPUT_DIR
from mcp_server.utils import (
    format_analysis_summary,
    format_generation_summary,
    load_image_from_path,
)

load_dotenv()

mcp = FastMCP(
    "SketchAgent",
    instructions="Transform hand-drawn wireframes into deployed Next.js applications. "
    "Upload a sketch image and get a complete, working web app.",
)


def _get_image_base64(
    image_path: str | None,
    image_base64: str | None,
) -> str:
    """Resolve image input to base64 string. Raises ValueError if invalid."""
    if image_path and image_base64:
        raise ValueError("Provide either image_path or image_base64, not both.")
    if not image_path and not image_base64:
        raise ValueError("Provide either image_path or image_base64.")
    if image_path:
        return load_image_from_path(image_path)
    return image_base64.strip()


@mcp.tool()
async def generate_app_from_sketch(
    image_path: str | None = None,
    image_base64: str | None = None,
) -> dict:
    """Generate a complete Next.js application from a hand-drawn wireframe sketch.

    Provide either a file path to a sketch image or a base64-encoded image string.
    The tool analyzes the wireframe, designs the architecture, generates production
    TypeScript code, and optionally deploys to Vercel.

    Args:
        image_path: Path to a sketch image file (PNG, JPEG, WEBP).
                    Can be absolute or relative to the current workspace.
        image_base64: Base64-encoded image string as an alternative to image_path.

    Returns:
        A dict containing:
        - session_id: Unique ID for this generation
        - files: List of generated files with paths and content
        - deployment_url: Live URL if deployed (may be null)
        - download_url: Path to the project ZIP on disk
        - summary: Human-readable summary of what was generated
    """
    try:
        base64_str = _get_image_base64(image_path, image_base64)

        result = await orchestrator_run_pipeline(base64_str)
        session_id = result["session_id"]
        vision_result = result.get("vision_result")
        architecture_spec = result.get("architecture_spec")
        project_data = result.get("generated_project")
        deployment_url = result.get("deployment_url")
        error = result.get("error")

        if error:
            return {
                "session_id": session_id,
                "files": [],
                "deployment_url": None,
                "download_url": None,
                "summary": f"Pipeline failed: {error}",
                "error": error,
            }

        files: list[dict] = []
        download_path: str | None = None

        if project_data:
            project = GeneratedProject.model_validate(project_data)
            files = [{"path": f.path, "content": f.content} for f in project.files]

            output_dir = Path(DEFAULT_OUTPUT_DIR) / session_id
            try:
                os.makedirs(output_dir, exist_ok=True)
                write_project_to_disk(project, str(output_dir))
                zip_path = output_dir.parent / f"{session_id}.zip"
                create_project_zip(str(output_dir), str(zip_path))
                download_path = str(zip_path)
            except Exception:
                pass

        summary = format_generation_summary(
            session_id=session_id,
            files=files,
            deployment_url=deployment_url,
            vision_result=vision_result,
            architecture_spec=architecture_spec,
        )

        return {
            "session_id": session_id,
            "files": files,
            "deployment_url": deployment_url,
            "download_url": download_path,
            "summary": summary,
        }
    except ValueError as e:
        return {"error": str(e), "summary": f"Validation error: {e}"}
    except Exception as e:
        return {"error": str(e), "summary": f"Generation failed: {e}"}


@mcp.tool()
async def analyze_sketch(
    image_path: str | None = None,
    image_base64: str | None = None,
) -> dict:
    """Analyze a hand-drawn wireframe sketch and extract UI components.

    Returns a structured analysis of the wireframe without generating code.
    Use this to preview what SketchAgent sees before running full generation.

    Args:
        image_path: Path to a sketch image file (PNG, JPEG, WEBP).
        image_base64: Base64-encoded image string.

    Returns:
        A dict containing:
        - components: List of detected UI components with types and labels
        - layout: Page layout type and sections
        - page_type: Detected page type (login, dashboard, form, etc.)
        - confidence: Overall analysis confidence (0.0–1.0)
        - summary: Human-readable summary
    """
    try:
        base64_str = _get_image_base64(image_path, image_base64)

        result = await vision_analyze_sketch(base64_str)
        vision_dict = result.model_dump()

        components = [
            {"type": c.get("type"), "label": c.get("label")}
            for c in vision_dict.get("components", [])
        ]
        layout = vision_dict.get("layout", {})
        page_type = (
            vision_dict.get("metadata", {}).get("page_type") or "custom"
        )
        confidence = (
            vision_dict.get("metadata", {}).get("confidence_score") or 0.0
        )
        summary = format_analysis_summary(vision_dict)

        return {
            "components": components,
            "layout": layout,
            "page_type": page_type,
            "confidence": confidence,
            "summary": summary,
        }
    except ValueError as e:
        return {"error": str(e), "summary": f"Validation error: {e}"}
    except Exception as e:
        return {"error": str(e), "summary": f"Analysis failed: {e}"}


@mcp.tool()
async def list_generated_projects() -> dict:
    """List all previously generated SketchAgent projects.

    Returns a list of session IDs with their generation status,
    file count, and deployment URLs.
    """
    try:
        output_path = Path(DEFAULT_OUTPUT_DIR)
        if not output_path.exists():
            return {"projects": []}

        projects: list[dict] = []
        for item in output_path.iterdir():
            if not item.is_dir():
                continue
            session_id = item.name
            file_count = sum(1 for f in item.rglob("*") if f.is_file())
            try:
                mtime = item.stat().st_mtime
                created_at = datetime.fromtimestamp(mtime).isoformat()
            except Exception:
                created_at = None

            projects.append(
                {
                    "session_id": session_id,
                    "file_count": file_count,
                    "created_at": created_at,
                }
            )

        projects.sort(key=lambda p: p.get("created_at") or "", reverse=True)
        return {"projects": projects}
    except Exception as e:
        return {"projects": [], "error": str(e)}


if __name__ == "__main__":
    mcp.run()
