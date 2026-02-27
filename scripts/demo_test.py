"""Full demo validation script.

Run this BEFORE the hackathon demo to verify everything works.
Tests the complete flow: upload -> vision -> architect -> generator -> deploy.

Usage: python scripts/demo_test.py
"""

import asyncio
import io
import base64
import os
import sys
import time

# Add project root to path
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from dotenv import load_dotenv
load_dotenv()

# Use ASCII-safe output on Windows (avoids UnicodeEncodeError with cp1252)
if sys.platform == "win32":
    sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8", errors="replace")

async def main() -> None:
    print("=" * 60)
    print("SketchAgent Demo Validation")
    print("=" * 60)

    # Test 1: Load sample sketch
    sketch_path = os.path.join(
        os.path.dirname(os.path.dirname(__file__)),
        "tests",
        "sample_sketches",
        "login_page.png",
    )
    if not os.path.exists(sketch_path):
        print(f"Sample sketch not found: {sketch_path}")
        print("Create tests/sample_sketches/login_page.png or use another image path.")
        sys.exit(1)

    with open(sketch_path, "rb") as f:
        image_b64 = base64.b64encode(f.read()).decode()
    print(f"✓ Loaded sketch ({len(image_b64)} chars base64)")

    # Test 2: Run pipeline
    from agents.orchestrator import run_pipeline

    start = time.time()
    result = await run_pipeline(image_b64, session_id="demo-test")
    elapsed = time.time() - start

    print(f"\n--- Pipeline Results ({elapsed:.1f}s) ---")
    print(f"Step: {result['current_step']}")
    print(f"Error: {result.get('error', 'None')}")

    # Test 3: Check vision result
    vision = result.get("vision_result")
    if not vision:
        print("❌ Vision result is empty!")
        sys.exit(1)
    components = vision.get("components", [])
    print(f"✓ Vision: {len(components)} components detected")

    # Test 4: Check architecture
    arch = result.get("architecture_spec")
    if not arch:
        print("❌ Architecture spec is empty!")
        sys.exit(1)
    print(f"✓ Architect: {len(arch.get('components', []))} components designed")

    # Test 5: Check generated files
    project = result.get("generated_project")
    if not project:
        print("❌ Generated project is empty!")
        sys.exit(1)
    files = project.get("files", [])
    print(f"✓ Generator: {len(files)} files generated")
    for f in files[:5]:
        print(f"  - {f['path']} ({len(f.get('content', ''))} chars)")
    if len(files) > 5:
        print(f"  ... and {len(files) - 5} more")

    # Test 6: Check deployment
    url = result.get("deployment_url")
    print(f"✓ Deploy: {url or 'No deployment (fallback)'}")

    # Test 7: Check output directory
    output_dir = os.path.join(
        os.path.dirname(os.path.dirname(__file__)), "output", "demo-test"
    )
    if os.path.exists(output_dir):
        file_count = sum(len(files) for _, _, files in os.walk(output_dir))
        print(f"✓ Output: {file_count} files on disk at {output_dir}")

    # Summary
    print(f"\n{'=' * 60}")
    if result["current_step"] == "complete" and not result.get("error"):
        print(f"✅ DEMO READY — Pipeline completed in {elapsed:.1f}s")
    elif result["current_step"] == "complete" and result.get("error"):
        print(f"⚠️  DEMO OK WITH WARNINGS — {result['error']}")
    else:
        print(f"❌ DEMO NOT READY — Pipeline stopped at {result['current_step']}")
        sys.exit(1)


if __name__ == "__main__":
    asyncio.run(main())
