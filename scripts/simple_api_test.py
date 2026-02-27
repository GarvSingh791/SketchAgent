"""Simple API upload test — prints session ID then polls."""
import sys, io, os, time
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

if sys.platform == "win32":
    sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8", errors="replace")
    sys.stderr = io.TextIOWrapper(sys.stderr.buffer, encoding="utf-8", errors="replace")

import urllib.request
import urllib.error
import json
import mimetypes

def upload_file(url, filepath):
    """Upload a file using urllib (no requests dependency needed)."""
    boundary = "----PythonBoundary12345"
    filename = os.path.basename(filepath)
    with open(filepath, "rb") as f:
        file_data = f.read()
    
    body = (
        f"--{boundary}\r\n"
        f'Content-Disposition: form-data; name="file"; filename="{filename}"\r\n'
        f"Content-Type: image/png\r\n\r\n"
    ).encode() + file_data + f"\r\n--{boundary}--\r\n".encode()
    
    req = urllib.request.Request(
        url,
        data=body,
        headers={"Content-Type": f"multipart/form-data; boundary={boundary}"},
        method="POST",
    )
    with urllib.request.urlopen(req, timeout=30) as resp:
        return json.loads(resp.read().decode())


def get_status(session_id):
    url = f"http://localhost:8000/status/{session_id}"
    req = urllib.request.Request(url)
    with urllib.request.urlopen(req, timeout=10) as resp:
        return json.loads(resp.read().decode())


print("=" * 60)
print("SketchAgent API Pipeline Test")
print("=" * 60)

sketch = os.path.join(os.path.dirname(os.path.dirname(__file__)), "tests", "sample_sketches", "login_page.png")
print(f"\nUploading {sketch}...")
result = upload_file("http://localhost:8000/generate", sketch)
session_id = result["session_id"]
print(f"Session: {session_id}")
print(f"Status:  {result['status']}")

print("\nPolling pipeline status...")
start = time.time()
last_step = ""
while True:
    time.sleep(5)
    try:
        status = get_status(session_id)
    except Exception as e:
        print(f"  Poll error: {e}")
        continue
    
    step = status.get("current_step", "unknown")
    error = status.get("error")
    elapsed = time.time() - start
    
    if step != last_step:
        print(f"  [{elapsed:6.1f}s] Step: {step}")
        last_step = step

    if error:
        print(f"  ERROR: {error}")

    if status.get("is_complete"):
        print(f"\n--- PIPELINE COMPLETED in {elapsed:.1f}s ---")
        
        # Vision
        vision = status.get("vision_result")
        if vision:
            comps = vision.get("components", [])
            print(f"\nVision Agent: {len(comps)} components detected")
            for c in comps[:10]:
                print(f"  - {c.get('type','?')}: {c.get('label','?')}")
            page_type = vision.get("page_type", "?")
            print(f"  Page type: {page_type}")
        else:
            print("\nVision Agent: FAILED (no result)")
        
        # Architect
        arch = status.get("architecture_spec")
        if arch:
            arch_comps = arch.get("components", [])
            pages = [p.get("name", "?") for p in arch.get("pages", [])]
            print(f"\nArchitect Agent: {len(arch_comps)} components, {len(pages)} pages")
            print(f"  Pages: {pages}")
        else:
            print("\nArchitect Agent: FAILED (no result)")
        
        # Generator
        files = status.get("files", [])
        print(f"\nGenerator Agent: {len(files)} files")
        for f in files[:15]:
            print(f"  - {f}")
        if len(files) > 15:
            print(f"  ... and {len(files) - 15} more")
        
        # Deploy
        url = status.get("deployment_url")
        print(f"\nDeployer: {url or 'No URL'}")
        
        break
    
    if step == "error":
        print(f"\nPIPELINE FAILED after {elapsed:.1f}s")
        break
    
    if elapsed > 300:
        print("\nTIMEOUT (>5 min)")
        break

print("\n" + "=" * 60)
print("TEST COMPLETE")
print("=" * 60)
