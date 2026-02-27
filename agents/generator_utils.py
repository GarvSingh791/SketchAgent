"""Generator Agent post-processing utilities and deterministic scaffold generators."""

from __future__ import annotations

import json
import re
from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from agents.schemas import ArchitectureSpec, GeneratedFile, StylingSpec


def strip_code_fences(code: str) -> str:
    """Remove markdown code fences from generated code.

    Gemini sometimes wraps code in fences even in JSON mode.
    Handles: ```tsx\n...\n```, ```typescript\n...\n```, ```js\n...\n```, ```\n...\n```
    """
    if not code or not isinstance(code, str):
        return code
    stripped = code.strip()
    # Match opening fence: ```tsx, ```typescript, ```js, ```javascript, or bare ```
    match = re.match(r"^```(?:\w*)\s*\n?(.*)\n?```\s*$", stripped, re.DOTALL)
    if match:
        return match.group(1).strip()
    # Also handle just opening fence at start
    if stripped.startswith("```"):
        lines = stripped.split("\n")
        # Remove first line (the ```...)
        lines = lines[1:]
        # Remove trailing ```
        if lines and lines[-1].strip() == "```":
            lines = lines[:-1]
        return "\n".join(lines).strip()
    return stripped


def fix_import_paths(
    files: list["GeneratedFile"], base_dir: str = "app"
) -> list["GeneratedFile"]:
    """Ensure all import paths between generated files are correct.

    - Scan each file for import statements
    - Fix relative paths to use @/ alias (standard Next.js convention)
    - Resolve broken @/ imports by looking up actual file names
    """
    from agents.schemas import GeneratedFile

    path_set = {f.path.replace("\\", "/") for f in files}

    # Build a lookup from filename (without extension) to full path
    # e.g. "UsernameInput" -> "app/components/forms/UsernameInput"
    filename_to_path: dict[str, str] = {}
    for p in path_set:
        name = p.rsplit("/", 1)[-1].rsplit(".", 1)[0]
        # Prefer shorter/shallower paths for collisions
        if name not in filename_to_path or len(p) < len(filename_to_path[name]):
            filename_to_path[name] = p.rsplit(".", 1)[0]  # without extension

    def _resolve_alias_import(match: re.Match) -> str:
        """Fix a broken @/ import by finding the actual file by name."""
        prefix = match.group(1)  # 'from ' or 'import '
        quote = match.group(2)
        imp_path = match.group(3)
        end_quote = match.group(4)

        # Already resolves?
        check = imp_path.replace("@/", "")
        for ext in ("", ".tsx", ".ts", ".jsx", ".js"):
            if check + ext in path_set:
                return f'{prefix}{quote}{imp_path}{end_quote}'

        # Try to find by filename
        name = imp_path.rsplit("/", 1)[-1]
        actual = filename_to_path.get(name)
        if actual:
            return f'{prefix}{quote}@/{actual}{end_quote}'

        return match.group(0)  # unchanged

    result: list[GeneratedFile] = []
    for f in files:
        content = f.content

        # Strip .tsx/.ts/.jsx/.js extensions from import paths (Next.js forbids them)
        content = re.sub(r'(from\s+["\'][^"\']+)\.tsx(["\'])', r"\1\2", content)
        content = re.sub(r'(from\s+["\'][^"\']+)\.ts(["\'])', r"\1\2", content)
        content = re.sub(r'(from\s+["\'][^"\']+)\.jsx(["\'])', r"\1\2", content)
        content = re.sub(r'(from\s+["\'][^"\']+)\.js(["\'])', r"\1\2", content)
        content = re.sub(r'(import\s+["\'][^"\']+)\.tsx(["\'])', r"\1\2", content)
        content = re.sub(r'(import\s+["\'][^"\']+)\.ts(["\'])', r"\1\2", content)

        # Replace common relative patterns with @/ paths
        replacements = [
            (r'from ["\']\.\./components/(\w+)["\']', 'from "@/app/components/\\1"'),
            (r'from ["\']\./components/(\w+)["\']', 'from "@/app/components/\\1"'),
            (r'from ["\']\.\./lib/(\w+)["\']', 'from "@/lib/\\1"'),
            (r'from ["\']\./lib/(\w+)["\']', 'from "@/lib/\\1"'),
            (r'from ["\']\.\./types["\']', 'from "@/types"'),
            (r'from ["\']\./types["\']', 'from "@/types"'),
            (r'from ["\']\.\./(\w+)["\']', 'from "@/app/\\1"'),
            (r'from ["\']\./(\w+)["\']', 'from "@/app/\\1"'),
        ]
        for pattern, repl in replacements:
            content = re.sub(pattern, repl, content)

        # Fix broken @/ alias imports by resolving to actual file paths
        content = re.sub(
            r'(from\s+|import\s+)([\"\'])(@/[^"\']+)([\"\'])',
            _resolve_alias_import,
            content,
        )

        result.append(
            GeneratedFile(path=f.path, content=content, language=f.language)
        )
    return result


def validate_imports(files: list["GeneratedFile"]) -> list[str]:
    """Check that every import resolves to a generated file, package, or built-in.

    Returns list of warning messages for unresolved imports.
    """
    path_set = {f.path.replace("\\", "/") for f in files}
    warnings: list[str] = []

    # Extract package.json dependencies if present
    deps: set[str] = set()
    for f in files:
        if f.path.endswith("package.json"):
            try:
                pkg = json.loads(f.content)
                deps = set((pkg.get("dependencies") or {}).keys())
                break
            except json.JSONDecodeError:
                pass

    builtins = {
        "react",
        "react-dom",
        "next",
        "next/image",
        "next/link",
        "next/navigation",
        "next/font/google",
    }

    import_re = re.compile(r'from\s+["\']([^"\']+)["\']|import\s+["\']([^"\']+)["\']')

    for f in files:
        for match in import_re.finditer(f.content):
            imp = match.group(1) or match.group(2)
            if not imp:
                continue
            # Resolve @/app/... to app/...
            check = imp.replace("@/", "") if imp.startswith("@/") else imp
            # Add common extensions
            for ext in ["", ".tsx", ".ts", ".jsx", ".js"]:
                candidate = check + ext
                if candidate in path_set:
                    break
            else:
                # Check if it's a package (first segment only)
                pkg_name = imp.split("/")[0]
                if pkg_name in deps or pkg_name in builtins or imp.startswith("next/"):
                    continue
                warnings.append(f"Unresolved import '{imp}' in {f.path}")

    return warnings


def ensure_use_client(files: list["GeneratedFile"]) -> list["GeneratedFile"]:
    """Add 'use client' directive to files that need it.

    Detect files using: useState, useEffect, useRef, useCallback, useMemo,
    onClick, onChange, onSubmit, or other event handlers.

    Also removes metadata exports from 'use client' files (Next.js disallows this).
    """
    from agents.schemas import GeneratedFile

    client_pattern = re.compile(
        r"\b(useState|useEffect|useRef|useCallback|useMemo)\s*\("
        r"|onClick|onChange|onSubmit|onBlur|onFocus|onKeyDown|onKeyUp"
    )
    use_client_pattern = re.compile(r"['\"]use client['\"]", re.IGNORECASE)
    # Matches: export const metadata = { ... };  or  export const metadata: Metadata = { ... };
    metadata_export_re = re.compile(
        r"^\s*export\s+const\s+metadata\b.*?(?:;\s*$|\}\s*;\s*$)", re.MULTILINE | re.DOTALL
    )

    result: list[GeneratedFile] = []
    for f in files:
        if not f.path.endswith((".tsx", ".ts")):
            result.append(f)
            continue
        content = f.content

        is_client = use_client_pattern.search(content)

        if not is_client and client_pattern.search(content):
            # Prepend 'use client' at the top (after any existing directives/comments)
            lines = content.split("\n")
            insert_at = 0
            for i, line in enumerate(lines):
                stripped = line.strip()
                if stripped.startswith("//") or stripped.startswith("/*") or not stripped:
                    insert_at = i + 1
                else:
                    break
            has_use_client = any(
                "'use client'" in l or '"use client"' in l for l in lines[:5]
            )
            if not has_use_client:
                lines.insert(insert_at, "'use client'")
                lines.insert(insert_at + 1, "")
                content = "\n".join(lines)
            is_client = True

        # Strip metadata exports from 'use client' files (Next.js disallows this)
        if is_client and "metadata" in content:
            content = metadata_export_re.sub("", content)

        result.append(GeneratedFile(path=f.path, content=content, language=f.language))
    return result


def _unescape_json_string_content(content: str) -> str:
    """Unescape content that is still JSON-encoded (literal \\n, \\", etc.).

    Gemini sometimes returns code with literal backslash-n instead of real
    newlines, especially when the code key value is double-serialized.
    Detects this by checking if the content has literal \\n but no real newlines.
    """
    if not content or not isinstance(content, str):
        return content

    stripped = content.strip()

    # Case 1: Content is wrapped in quotes (actual JSON string literal)
    if (stripped.startswith('"') and stripped.endswith('"')) and len(stripped) > 2:
        try:
            unescaped = json.loads(stripped)
            if isinstance(unescaped, str) and "\n" in unescaped:
                return unescaped
        except (json.JSONDecodeError, ValueError):
            pass

    # Case 2: Content ends with "} (JSON wrapper artifact from incomplete parsing)
    if stripped.endswith('"}') and "\\n" in stripped:
        stripped = stripped[:-2].rstrip()
        if stripped.startswith('"'):
            stripped = stripped[1:]
        content = stripped

    # Heuristic: if the content contains literal \n sequences but very few
    # actual newlines, it's likely still JSON-escaped.
    real_newlines = content.count("\n")
    escaped_newlines = content.count("\\n")

    # Trigger unescape if there are many escaped newlines relative to real ones
    if escaped_newlines > 3 and real_newlines <= max(2, escaped_newlines // 10):
        # Content looks JSON-escaped — unescape it
        work = content.strip()
        # Strip leading/trailing quote chars if present
        if work.startswith('"'):
            work = work[1:]
        if work.endswith('"'):
            work = work[:-1]

        try:
            # Wrap in quotes and parse as a JSON string to unescape properly
            unescaped = json.loads(f'"{work}"')
            return unescaped
        except (json.JSONDecodeError, ValueError):
            # Fallback: manual unescape of common sequences
            result = work.replace("\\n", "\n")
            result = result.replace('\\"', '"')
            result = result.replace("\\t", "\t")
            result = result.replace("\\'", "'")
            result = result.replace("\\\\", "\\")
            return result
    return content


def sanitize_generated_code(files: list["GeneratedFile"]) -> list["GeneratedFile"]:
    """Fix common LLM-generated code issues.

    - Unescape JSON-encoded content (literal \\n, \\", etc.)
    - Replace bare `use client;` (no quotes) with `'use client';`
    - Replace Python `None` with JS `null` in JSX/TSX
    - Fix Python booleans True/False in JSON files
    """
    from agents.schemas import GeneratedFile

    result: list[GeneratedFile] = []
    for f in files:
        content = f.content

        # First: unescape any JSON-encoded content from Gemini
        content = _unescape_json_string_content(content)

        if f.path.endswith((".tsx", ".ts", ".jsx", ".js")):
            # Fix bare use client (without quotes) — also catches trailing " or ; variants
            content = re.sub(r"^\s*use\s+client[\s;\"]*$", "'use client';", content, flags=re.MULTILINE)
            # Deduplicate 'use client' — keep only the first occurrence at top
            uc_lines = [i for i, l in enumerate(content.splitlines()) if re.match(r"\s*['\"]use client['\"]\s*;?\s*$", l)]
            if len(uc_lines) > 1:
                lines = content.splitlines(keepends=True)
                # Remove all but first occurrence
                for idx in reversed(uc_lines[1:]):
                    lines.pop(idx)
                content = "".join(lines)
            # Fix Python None -> null in code
            content = re.sub(r'\bNone\b', 'null', content)
            # Fix Python True/False -> true/false in code (outside strings)
            content = re.sub(r'(?<!["\w])True(?!["\w])', 'true', content)
            content = re.sub(r'(?<!["\w])False(?!["\w])', 'false', content)

        if f.path.endswith(".json"):
            # Fix Python booleans in JSON
            content = content.replace(': True', ': true')
            content = content.replace(': False', ': false')
            content = content.replace(': None', ': null')

        result.append(GeneratedFile(path=f.path, content=content, language=f.language))
    return result


def generate_package_json(spec: "ArchitectureSpec") -> str:
    """Generate a complete package.json from the ArchitectureSpec."""
    deps: dict[str, str] = {
        "next": "^15.0.0",
        "react": "^19.0.0",
        "react-dom": "^19.0.0",
        "typescript": "^5.0.0",
        "@types/react": "^19.0.0",
        "@types/node": "^22.0.0",
        "tailwindcss": "^3.4.0",
        "postcss": "^8.4.0",
        "autoprefixer": "^10.4.0",
    }
    hints = spec.generation_hints
    if hints.form_validation == "zod":
        deps["zod"] = "^3.23.0"
    if hints.icon_library == "lucide-react":
        deps["lucide-react"] = "^0.460.0"
    for add in hints.additional_dependencies or []:
        if ":" in add:
            pkg, ver = add.split(":", 1)
            deps[pkg.strip()] = ver.strip()
        else:
            deps[add] = "latest"

    pkg = {
        "name": spec.app_name or "generated-app",
        "version": "0.1.0",
        "private": True,
        "scripts": {
            "dev": "next dev",
            "build": "next build",
            "start": "next start",
            "lint": "next lint",
        },
        "dependencies": deps,
    }
    return json.dumps(pkg, indent=2)


def generate_tailwind_config(styling: "StylingSpec") -> str:
    """Generate tailwind.config.ts with custom color scheme."""
    return f'''import type {{ Config }} from "tailwindcss"

const config: Config = {{
  content: [
    "./app/**/*.{{js,ts,jsx,tsx,mdx}}",
    "./components/**/*.{{js,ts,jsx,tsx,mdx}}",
  ],
  theme: {{
    extend: {{
      colors: {{
        primary: {{ DEFAULT: "{styling.primary_color}" }},
        secondary: {{ DEFAULT: "{styling.secondary_color}" }},
        accent: {{ DEFAULT: "{styling.accent_color}" }},
      }},
    }},
  }},
  plugins: [],
}}
export default config
'''


def generate_globals_css(styling: "StylingSpec") -> str:
    """Generate app/globals.css with Tailwind directives and CSS variables."""
    return f'''@tailwind base;
@tailwind components;
@tailwind utilities;

:root {{
  --primary: {styling.primary_color};
  --secondary: {styling.secondary_color};
  --accent: {styling.accent_color};
  --background: {styling.background_color};
  --foreground: {styling.text_color};
}}
'''


def generate_root_layout(
    styling: "StylingSpec", page_title: str = "SketchAgent App"
) -> str:
    """Generate app/layout.tsx with metadata, font, and global styles."""
    return f'''import "./globals.css"
import {{ Inter }} from "next/font/google"

const inter = Inter({{ subsets: ["latin"] }})

export const metadata = {{
  title: "{page_title}",
  description: "Generated by SketchAgent",
}}

export default function RootLayout({{
  children,
}}: {{
  children: React.ReactNode
}}) {{
  return (
    <html lang="en">
      <body className={{inter.className}}>{{children}}</body>
    </html>
  )
}}
'''


def generate_tsconfig() -> str:
    """Generate standard Next.js 15 tsconfig.json."""
    return '''{
  "compilerOptions": {
    "lib": ["dom", "dom.iterable", "esnext"],
    "allowJs": true,
    "skipLibCheck": true,
    "strict": true,
    "noEmit": true,
    "esModuleInterop": true,
    "module": "esnext",
    "moduleResolution": "bundler",
    "resolveJsonModule": true,
    "isolatedModules": true,
    "jsx": "preserve",
    "incremental": true,
    "plugins": [{ "name": "next" }],
    "paths": { "@/*": ["./*"] }
  },
  "include": ["next-env.d.ts", "**/*.ts", "**/*.tsx", ".next/types/**/*.ts"],
  "exclude": ["node_modules"]
}
'''


def generate_next_config() -> str:
    """Generate minimal next.config.mjs."""
    return """/** @type {import('next').NextConfig} */
const nextConfig = {}

export default nextConfig
"""


def generate_postcss_config() -> str:
    """Generate postcss.config.mjs for Tailwind."""
    return """const config = {
  plugins: {
    tailwindcss: {},
    autoprefixer: {},
  },
}

export default config
"""
