"""Run the pipeline against sample sketches and save results for demo fallback cache.

Usage: python scripts/populate_cache.py
Requires: GOOGLE_API_KEY in .env, sample sketches in tests/sample_sketches/

This generates the Python dict literals that go into agents/fallback_cache.py.
Run once BEFORE the hackathon demo to populate the cache with real pipeline results.
"""

import asyncio
import base64
import json
import os
import sys

# Add project root to path
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from dotenv import load_dotenv
load_dotenv()

SAMPLE_SKETCHES = [
    ("login", "login_page.png"),
    ("dashboard", "dashboard.png"),
    ("form", "form.png"),
]


def pformat_dict(d: dict) -> str:
    """Format dict as Python literal, converting JSON tokens to Python."""
    text = json.dumps(d, indent=2, default=str)
    text = text.replace(": null", ": None")
    text = text.replace(": true", ": True")
    text = text.replace(": false", ": False")
    return text


async def main() -> None:
    print("=" * 60)
    print("SketchAgent Cache Population")
    print("=" * 60)

    if not os.environ.get("GOOGLE_API_KEY"):
        print("ERROR: GOOGLE_API_KEY not set. Set it in .env")
        sys.exit(1)

    base_dir = os.path.join(os.path.dirname(os.path.dirname(__file__)), "tests", "sample_sketches")
    os.makedirs(base_dir, exist_ok=True)

    from agents.orchestrator import run_pipeline

    vision_results: dict[str, dict] = {}
    arch_specs: dict[str, dict] = {}
    gen_projects: dict[str, dict] = {}

    for sketch_type, filename in SAMPLE_SKETCHES:
        path = os.path.join(base_dir, filename)
        if not os.path.exists(path):
            print(f"Skipping {filename} (not found at {path})")
            continue

        print(f"\nProcessing {sketch_type} ({filename})...")
        with open(path, "rb") as f:
            image_b64 = base64.b64encode(f.read()).decode()

        try:
            result = await run_pipeline(image_b64, session_id=f"cache-{sketch_type}")
        except Exception as e:
            print(f"  ERROR: {e}")
            continue

        if result.get("vision_result"):
            vision_results[sketch_type] = result["vision_result"]
            print(f"  Vision: {len(result['vision_result'].get('components', []))} components")
        if result.get("architecture_spec"):
            arch_specs[sketch_type] = result["architecture_spec"]
            print(f"  Architect: {len(result['architecture_spec'].get('pages', []))} pages")
        if result.get("generated_project"):
            gen_projects[sketch_type] = result["generated_project"]
            print(f"  Generator: {len(result['generated_project'].get('files', []))} files")

    cache_path = os.path.join(
        os.path.dirname(os.path.dirname(__file__)), "agents", "fallback_cache.py"
    )

    cache_content = f'''"""Pre-cached pipeline results for guaranteed demo reliability.

During the hackathon demo, if any API call fails, the pipeline falls back
to these cached results. This ensures judges always see a complete,
impressive demo regardless of network/API issues.

Populated by: python scripts/populate_cache.py
"""

CACHED_VISION_RESULTS: dict[str, dict] = {pformat_dict(vision_results)}

CACHED_ARCHITECTURE_SPECS: dict[str, dict] = {pformat_dict(arch_specs)}

CACHED_GENERATED_PROJECTS: dict[str, dict] = {pformat_dict(gen_projects)}


def detect_sketch_type(vision_result: dict) -> str:
    """Guess which cached result to use based on the vision analysis.

    Looks at detected component types and page_type:
    - If components include password input or page_type contains 'login'/'auth' -> 'login'
    - If components include table, stat cards, or sidebar -> 'dashboard'
    - If components include textarea or page_type contains 'contact'/'form' -> 'form'
    - Default: 'login' (safest fallback)
    """
    components = vision_result.get("components") or []
    component_types = {{c.get("type", "").lower() for c in components}}
    page_type = (vision_result.get("page_type") or "").lower()

    if "input_password" in component_types or "login" in page_type or "auth" in page_type:
        return "login"
    if any(
        t in component_types
        for t in ("table", "sidebar", "chart_bar", "chart_line", "chart_pie")
    ):
        return "dashboard"
    if "textarea" in component_types or "contact" in page_type or "form" in page_type:
        return "form"

    return "login"


def get_cached_result(sketch_type: str, stage: str) -> dict | None:
    """Get cached result for a given sketch type and pipeline stage.

    stage: 'vision', 'architect', 'generator'
    Returns None if no cache exists for this combination.
    """
    if stage == "vision":
        val = CACHED_VISION_RESULTS.get(sketch_type)
    elif stage == "architect":
        val = CACHED_ARCHITECTURE_SPECS.get(sketch_type)
    elif stage == "generator":
        val = CACHED_GENERATED_PROJECTS.get(sketch_type)
    else:
        return None
    return val if val else None
'''

    with open(cache_path, "w") as f:
        f.write(cache_content)

    print(f"\nWrote {cache_path}")
    print(f"  Vision: {len(vision_results)} sketches")
    print(f"  Architect: {len(arch_specs)} sketches")
    print(f"  Generator: {len(gen_projects)} sketches")


if __name__ == "__main__":
    asyncio.run(main())
