"""Send a wireframe to the API and poll for status."""
import base64
import sys
import time
import io

if sys.platform == "win32":
    sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8", errors="replace")

import requests

# Read the test wireframe
with open("tests/sample_sketches/login_page.png", "rb") as f:
    img = f.read()
print(f"Image size: {len(img)} bytes")

# Upload via API
resp = requests.post("http://localhost:8000/generate", files={"file": ("login.png", img, "image/png")})
print(f"Upload response: {resp.status_code}")
data = resp.json()
session_id = data["session_id"]
print(f"Session ID: {session_id}")

# Poll for status
start = time.time()
last_step = ""
while True:
    time.sleep(4)
    try:
        status = requests.get(f"http://localhost:8000/status/{session_id}").json()
    except Exception as e:
        print(f"  Status poll error: {e}")
        continue
    
    step = status.get("current_step", "unknown")
    error = status.get("error")
    elapsed = time.time() - start
    
    if step != last_step:
        print(f"  [{elapsed:5.1f}s] Step: {step}")
        last_step = step
    
    if error:
        print(f"  ERROR: {error}")
    
    if status.get("is_complete"):
        print(f"\nPipeline completed in {elapsed:.1f}s!")
        
        vision = status.get("vision_result")
        if vision:
            comps = vision.get("components", [])
            print(f"  Vision: {len(comps)} components detected")
            for c in comps[:8]:
                print(f"    - {c.get('type','?')}: {c.get('label','?')}")
        
        arch = status.get("architecture_spec")
        if arch:
            print(f"  Architect: {len(arch.get('components', []))} components designed")
            pages = [p.get("name", "?") for p in arch.get("pages", [])]
            print(f"  Pages: {pages}")
        
        files = status.get("files", [])
        print(f"  Generator: {len(files)} files")
        for f in files[:10]:
            print(f"    - {f}")
        
        url = status.get("deployment_url")
        print(f"  Deploy URL: {url or 'None'}")
        break
    
    if step == "error":
        print(f"\nPipeline FAILED at {elapsed:.1f}s")
        break
    
    if elapsed > 300:
        print("\nTIMEOUT (>5 min)")
        break

print("\nDone.")
