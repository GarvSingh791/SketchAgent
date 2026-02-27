"""MCP-specific helpers for image loading and summary formatting."""

from __future__ import annotations

import base64
import os
from pathlib import Path

from agents.image_utils import validate_image

from mcp_server.config import MAX_IMAGE_SIZE_MB, SUPPORTED_EXTENSIONS


def load_image_from_path(image_path: str) -> str:
    """Load an image file and return base64-encoded string.

    Resolves relative paths against CWD.
    Validates file exists, is a supported image format, and is under size limit.
    Returns base64 string (without data URI prefix).
    Raises ValueError with clear message if file is invalid.
    """
    resolved = Path(image_path).resolve()
    if not resolved.exists():
        raise ValueError(f"Image file not found: {image_path}")

    if not resolved.is_file():
        raise ValueError(f"Path is not a file: {image_path}")

    ext = resolved.suffix.lower()
    if ext not in SUPPORTED_EXTENSIONS:
        raise ValueError(
            f"Unsupported image format: {ext}. Use PNG, JPEG, or WEBP."
        )

    size_mb = resolved.stat().st_size / (1024 * 1024)
    if size_mb > MAX_IMAGE_SIZE_MB:
        raise ValueError(
            f"Image too large: {size_mb:.1f}MB. Maximum is {MAX_IMAGE_SIZE_MB}MB."
        )

    content = resolved.read_bytes()
    if not validate_image(content):
        raise ValueError(
            "Invalid or corrupted image file. Use a valid PNG, JPEG, or WEBP."
        )

    return base64.b64encode(content).decode("utf-8")


def format_generation_summary(
    session_id: str,
    files: list[dict],
    deployment_url: str | None,
    vision_result: dict | None,
    architecture_spec: dict | None,
) -> str:
    """Create a human-readable summary of the generation result.

    Example output:
    "Generated a login page application with 8 components across 12 files.
    Components: LoginForm, EmailInput, PasswordInput, SubmitButton, ...
    Tech: Next.js 15, TypeScript, Tailwind CSS.
    Deployed to: https://my-app-abc123.vercel.app"
    """
    parts: list[str] = []
    file_count = len(files) if files else 0

    component_names: list[str] = []
    page_type = "application"
    if vision_result:
        comps = vision_result.get("components") or []
        component_names = [
            c.get("label") or c.get("type", "component")
            for c in comps
            if c.get("label") or c.get("type")
        ]
        page_type = vision_result.get("metadata", {}).get("page_type") or "custom"

    if component_names:
        parts.append(
            f"Generated a {page_type} with {len(component_names)} components "
            f"across {file_count} files."
        )
        parts.append(f"Components: {', '.join(component_names[:12])}")
        if len(component_names) > 12:
            parts[-1] += f" (+{len(component_names) - 12} more)"
    else:
        parts.append(f"Generated {file_count} files.")

    if architecture_spec:
        hints = architecture_spec.get("generation_hints") or {}
        tech_parts = []
        if hints.get("framework"):
            tech_parts.append(hints["framework"])
        if hints.get("typescript"):
            tech_parts.append("TypeScript")
        if hints.get("styling"):
            tech_parts.append(hints["styling"])
        if tech_parts:
            parts.append(f"Tech: {', '.join(str(t) for t in tech_parts)}.")

    if deployment_url:
        parts.append(f"Deployed to: {deployment_url}")

    return " ".join(parts)


def format_analysis_summary(vision_result: dict) -> str:
    """Create a human-readable summary of the vision analysis.

    Example output:
    "Detected 9 UI components in a login page layout:
    - 2 TextInputs (email, password)
    - 1 Button (submit/login)
    - 1 Card (main container)
    Layout: form-centered, confidence: 0.95"
    """
    comps = vision_result.get("components") or []
    layout = vision_result.get("layout") or {}
    metadata = vision_result.get("metadata") or {}
    page_type = metadata.get("page_type") or "custom"
    confidence = metadata.get("confidence_score", 0.0)

    type_counts: dict[str, list[str]] = {}
    for c in comps:
        ctype = c.get("type", "unknown")
        label = c.get("label", "")
        if ctype not in type_counts:
            type_counts[ctype] = []
        type_counts[ctype].append(label or "(unnamed)")

    lines: list[str] = []
    lines.append(
        f"Detected {len(comps)} UI components in a {page_type} layout:"
    )
    for ctype, labels in sorted(type_counts.items()):
        count = len(labels)
        label_str = ", ".join(labels[:3])
        if len(labels) > 3:
            label_str += f" (+{len(labels) - 3} more)"
        lines.append(f"- {count} {ctype} ({label_str})")

    layout_type = layout.get("type", "unknown")
    lines.append(f"Layout: {layout_type}, confidence: {confidence:.2f}")

    return "\n".join(lines)
