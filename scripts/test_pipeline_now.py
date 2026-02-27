"""Quick pipeline test — sends a wireframe through the full API and monitors progress."""
import asyncio
import base64
import io
import os
import sys
import time

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from dotenv import load_dotenv
load_dotenv()

if sys.platform == "win32":
    sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8", errors="replace")


def create_login_wireframe() -> bytes:
    """Create a wireframe image that mimics the user's hand-drawn login page."""
    from PIL import Image, ImageDraw, ImageFont
    
    img = Image.new("RGB", (400, 600), "white")
    draw = ImageDraw.Draw(img)
    
    # Border
    draw.rectangle([10, 10, 390, 590], outline="black", width=3)
    
    # Title: LOGIN TEST PAGE
    draw.text((120, 40), "LOGIN", fill="black", font=None)
    draw.text((130, 70), "TEST", fill="black", font=None)
    draw.text((130, 100), "PAGE", fill="black", font=None)
    
    # ID input field
    draw.rectangle([60, 180, 340, 220], outline="black", width=2)
    draw.text((70, 190), "ID", fill="black", font=None)
    
    # Password input field
    draw.rectangle([60, 270, 340, 310], outline="black", width=2)
    draw.text((70, 280), "PASSWORD", fill="black", font=None)
    
    # Enter button
    draw.rectangle([140, 370, 260, 410], outline="black", width=2)
    draw.text((170, 380), "ENTER", fill="black", font=None)
    
    buf = io.BytesIO()
    img.save(buf, format="PNG")
    return buf.getvalue()


async def test_via_api():
    """Test through the HTTP API (requires server running on port 8000)."""
    import aiohttp
    
    print("=" * 60)
    print("SketchAgent Full Pipeline Test")
    print("=" * 60)
    
    # Create wireframe
    print("\n[1/5] Creating login wireframe image...")
    img_bytes = create_login_wireframe()
    print(f"  Created wireframe image ({len(img_bytes)} bytes)")
    
    # Also save it for reference
    save_path = os.path.join(os.path.dirname(os.path.dirname(__file__)), "tests", "sample_sketches", "login_test_page.png")
    with open(save_path, "wb") as f:
        f.write(img_bytes)
    print(f"  Saved to {save_path}")
    
    # Send to API
    print("\n[2/5] Sending to /generate endpoint...")
    start = time.time()
    
    import aiohttp
    async with aiohttp.ClientSession() as session:
        form = aiohttp.FormData()
        form.add_field("file", img_bytes, filename="login_wireframe.png", content_type="image/png")
        
        async with session.post("http://localhost:8000/generate", data=form) as resp:
            if resp.status != 200:
                print(f"  ERROR: {resp.status} - {await resp.text()}")
                return
            result = await resp.json()
            session_id = result["session_id"]
            print(f"  Session started: {session_id}")
        
        # Poll status
        print("\n[3/5] Monitoring pipeline progress...")
        last_step = ""
        while True:
            await asyncio.sleep(3)
            async with session.get(f"http://localhost:8000/status/{session_id}") as resp:
                if resp.status != 200:
                    print(f"  Status check failed: {resp.status}")
                    continue
                status = await resp.json()
            
            current_step = status.get("current_step", "unknown")
            error = status.get("error")
            
            if current_step != last_step:
                elapsed = time.time() - start
                print(f"  [{elapsed:5.1f}s] Step: {current_step}")
                last_step = current_step
            
            if error:
                print(f"  ERROR: {error}")
                break
            
            if status.get("is_complete"):
                elapsed = time.time() - start
                print(f"\n[4/5] Pipeline completed in {elapsed:.1f}s!")
                
                # Check results
                vision = status.get("vision_result")
                arch = status.get("architecture_spec")
                files = status.get("files", [])
                deploy_url = status.get("deployment_url")
                
                print(f"\n  Vision:     {'OK' if vision else 'MISSING'}")
                if vision:
                    components = vision.get("components", [])
                    print(f"    Components detected: {len(components)}")
                    for c in components[:10]:
                        print(f"      - {c.get('type', '?')}: {c.get('label', '?')}")
                
                print(f"  Architect:  {'OK' if arch else 'MISSING'}")
                if arch:
                    print(f"    Components designed: {len(arch.get('components', []))}")
                    print(f"    Pages: {[p.get('name', '?') for p in arch.get('pages', [])]}")
                
                print(f"  Generator:  {len(files)} files generated")
                for f in files[:10]:
                    print(f"    - {f}")
                if len(files) > 10:
                    print(f"    ... and {len(files) - 10} more")
                
                print(f"  Deploy URL: {deploy_url or 'None (local only)'}")
                
                # Try downloading the ZIP
                print(f"\n[5/5] Testing download endpoint...")
                download_url = status.get("download_url")
                if download_url:
                    async with session.get(f"http://localhost:8000{download_url}") as dl_resp:
                        if dl_resp.status == 200:
                            zip_data = await dl_resp.read()
                            print(f"  ZIP download OK ({len(zip_data)} bytes)")
                        else:
                            print(f"  ZIP download failed: {dl_resp.status}")
                else:
                    print("  No download URL available")
                
                break
            
            # Timeout after 3 minutes
            if time.time() - start > 180:
                print("  TIMEOUT: Pipeline took too long (>3 min)")
                break
    
    total = time.time() - start
    print(f"\n{'=' * 60}")
    if last_step == "complete":
        print(f"PIPELINE TEST PASSED  ({total:.1f}s total)")
    else:
        print(f"PIPELINE TEST FAILED  (stopped at: {last_step})")
    print("=" * 60)


async def test_direct():
    """Test pipeline directly (no HTTP server needed)."""
    print("=" * 60)
    print("SketchAgent Direct Pipeline Test")  
    print("=" * 60)
    
    # Create wireframe
    print("\n[1/4] Creating login wireframe image...")
    img_bytes = create_login_wireframe()
    image_b64 = base64.b64encode(img_bytes).decode()
    print(f"  Created wireframe ({len(image_b64)} chars base64)")
    
    # Run pipeline
    print("\n[2/4] Running pipeline...")
    from agents.orchestrator import run_pipeline
    
    start = time.time()
    result = await run_pipeline(image_b64, session_id="login-test")
    elapsed = time.time() - start
    
    # Check results
    print(f"\n[3/4] Results ({elapsed:.1f}s):")
    print(f"  Step: {result['current_step']}")
    print(f"  Error: {result.get('error', 'None')}")
    
    vision = result.get("vision_result")
    if vision:
        components = vision.get("components", [])
        print(f"  Vision: {len(components)} components")
        for c in components[:10]:
            print(f"    - {c.get('type','?')}: {c.get('label','?')}")
    
    arch = result.get("architecture_spec")
    if arch:
        print(f"  Architect: {len(arch.get('components', []))} components")
    
    project = result.get("generated_project")
    if project:
        files = project.get("files", [])
        print(f"  Generator: {len(files)} files")
        for f in files[:8]:
            print(f"    - {f['path']} ({len(f.get('content',''))} chars)")
    
    url = result.get("deployment_url")
    print(f"  Deploy: {url or 'None'}")
    
    # Write to disk
    print(f"\n[4/4] Output check:")
    output_dir = os.path.join(os.path.dirname(os.path.dirname(__file__)), "output", "login-test")
    if os.path.exists(output_dir):
        file_count = sum(len(fs) for _, _, fs in os.walk(output_dir))
        print(f"  {file_count} files written to {output_dir}")
    
    total = elapsed
    print(f"\n{'=' * 60}")
    if result["current_step"] == "complete":
        print(f"TEST PASSED ({total:.1f}s)")
    else:
        print(f"TEST FAILED (step: {result['current_step']}, error: {result.get('error')})")
    print("=" * 60)


if __name__ == "__main__":
    mode = sys.argv[1] if len(sys.argv) > 1 else "direct"
    if mode == "api":
        asyncio.run(test_via_api())
    else:
        asyncio.run(test_direct())
