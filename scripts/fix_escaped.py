"""Fix JSON-escaped file content in generated projects."""
import json
import os
import sys

target_dir = sys.argv[1] if len(sys.argv) > 1 else "."

def fix_file(path):
    with open(path, "r", encoding="utf-8") as f:
        content = f.read()
    real_nl = content.count("\n")
    esc_nl = content.count("\\n")
    if esc_nl > 3 and real_nl <= 2:
        try:
            fixed = json.loads('"' + content + '"')
        except Exception:
            fixed = content.replace("\\n", "\n").replace('\\"', '"').replace("\\t", "\t")
        with open(path, "w", encoding="utf-8") as f:
            f.write(fixed)
        print(f"  FIXED: {path}")
    else:
        print(f"  OK:    {path}")

for root, dirs, files in os.walk(target_dir):
    dirs[:] = [d for d in dirs if d not in ("node_modules", ".next", ".vercel")]
    for fn in files:
        if fn.endswith((".tsx", ".ts", ".jsx", ".js", ".css", ".mjs")):
            fix_file(os.path.join(root, fn))

print("\nDone.")
