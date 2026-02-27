"""Architect Agent post-processing utilities — enrichment and validation."""

from __future__ import annotations

import logging

from agents.schemas import ArchitectureSpec, VisionAnalysis

logger = logging.getLogger(__name__)


def suggest_color_scheme(page_type: str) -> dict[str, str]:
    """Return a sensible default color scheme based on page type.

    Args:
        page_type: Page type from vision analysis (login, dashboard, landing, etc.)

    Returns:
        Dict with primary_color, secondary_color, accent_color, background_color, text_color
    """
    page_type_lower = (page_type or "").lower()
    if page_type_lower in ("login", "auth", "signin", "signup"):
        return {
            "primary_color": "#3b82f6",
            "secondary_color": "#64748b",
            "accent_color": "#f59e0b",
            "background_color": "#f8fafc",
            "text_color": "#0f172a",
        }
    if page_type_lower == "dashboard":
        return {
            "primary_color": "#6366f1",
            "secondary_color": "#64748b",
            "accent_color": "#8b5cf6",
            "background_color": "#f8fafc",
            "text_color": "#0f172a",
        }
    if page_type_lower == "landing":
        return {
            "primary_color": "#059669",
            "secondary_color": "#6b7280",
            "accent_color": "#10b981",
            "background_color": "#ffffff",
            "text_color": "#111827",
        }
    if page_type_lower == "settings":
        return {
            "primary_color": "#6b7280",
            "secondary_color": "#9ca3af",
            "accent_color": "#3b82f6",
            "background_color": "#ffffff",
            "text_color": "#111827",
        }
    # default: slate + blue
    return {
        "primary_color": "#3b82f6",
        "secondary_color": "#64748b",
        "accent_color": "#f59e0b",
        "background_color": "#f8fafc",
        "text_color": "#0f172a",
    }


def validate_component_references(spec: ArchitectureSpec) -> list[str]:
    """Check that all component names referenced in pages exist in components list.

    Args:
        spec: ArchitectureSpec to validate

    Returns:
        List of warning messages for any orphaned references
    """
    component_names = {c.name for c in spec.components}
    warnings: list[str] = []

    for page in spec.pages:
        for ref in page.component_refs:
            if ref and ref not in component_names:
                warnings.append(
                    f"Page '{page.name}' references component '{ref}' which is not in components list"
                )

    return warnings


def enrich_architecture(
    spec: ArchitectureSpec, vision: VisionAnalysis
) -> ArchitectureSpec:
    """Post-process and enrich the Gemini-generated architecture.

    - Fill missing defaults in styling (colors, font, spacing)
    - Ensure generation_hints.framework is 'nextjs-15'
    - Validate component references in pages
    - Remove duplicate components
    - Ensure every component has at least a description
    """
    from agents.schemas import ArchComponent

    # Set spec_id from vision if empty
    if not spec.spec_id and vision.sketch_id:
        spec = spec.model_copy(update={"spec_id": vision.sketch_id})

    # Force framework and styling hints
    hints = spec.generation_hints.model_copy()
    hints.framework = "nextjs-15"
    hints.styling = "tailwind-css"
    spec = spec.model_copy(update={"generation_hints": hints})

    # Fill missing styling colors
    default_colors = suggest_color_scheme(vision.page_type)
    styling = spec.styling.model_copy()
    if not styling.primary_color:
        styling.primary_color = default_colors["primary_color"]
    if not styling.secondary_color:
        styling.secondary_color = default_colors["secondary_color"]
    if not styling.accent_color:
        styling.accent_color = default_colors["accent_color"]
    if not styling.background_color:
        styling.background_color = default_colors["background_color"]
    if not styling.text_color:
        styling.text_color = default_colors["text_color"]
    spec = spec.model_copy(update={"styling": styling})

    # Remove duplicate components (keep first occurrence by name)
    seen_names: set[str] = set()
    unique_components: list[ArchComponent] = []
    for comp in spec.components:
        if comp.name and comp.name not in seen_names:
            seen_names.add(comp.name)
            unique_components.append(comp)
        elif comp.name:
            logger.debug("Removing duplicate component: %s", comp.name)
    spec = spec.model_copy(update={"components": unique_components})

    # Ensure every component has a description
    enriched_components: list[ArchComponent] = []
    for comp in spec.components:
        if not comp.description and comp.name:
            # Generate description from name (e.g., LoginForm -> "Login form component")
            desc = comp.name[0].lower() + comp.name[1:].replace("_", " ")
            for i, c in enumerate(desc):
                if c.isupper() and i > 0:
                    desc = desc[:i] + " " + desc[i:].lower()
                    break
            comp = comp.model_copy(update={"description": desc or comp.name})
        enriched_components.append(comp)
    spec = spec.model_copy(update={"components": enriched_components})

    # Log component reference warnings
    ref_warnings = validate_component_references(spec)
    for w in ref_warnings:
        logger.warning(w)

    return spec
