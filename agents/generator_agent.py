"""Generator Agent — Gemini Flash code generation from architecture spec."""

from __future__ import annotations

import asyncio
import json
import logging
import os
import re
import time

from agents.gemini_client import CODE_GEN_CONFIG, JSON_CONFIG, generate_content, generate_content_pro, with_timeout
from agents.generator_prompts import (
    API_ROUTE_PROMPT,
    CODE_REPAIR_PROMPT,
    COMPONENT_PROMPT,
    GENERATOR_SYSTEM_PROMPT,
    PAGE_PROMPT,
    TYPES_PROMPT,
)
from agents.generator_utils import (
    _unescape_json_string_content,
    ensure_use_client,
    fix_import_paths,
    generate_globals_css,
    generate_next_config,
    generate_package_json,
    generate_postcss_config,
    generate_root_layout,
    generate_tailwind_config,
    generate_tsconfig,
    sanitize_generated_code,
    strip_code_fences,
    validate_imports,
)
from agents.schemas import (
    APIRoute,
    ArchComponent,
    ArchitectureSpec,
    DataEntity,
    GeneratedFile,
    GeneratedProject,
    PageSpec,
)

logger = logging.getLogger(__name__)


def _call_gemini_text(prompt: str, config=None) -> str:
    """Synchronous Gemini text-only call (Flash) — runs in executor to avoid blocking."""
    return generate_content(prompt, config or CODE_GEN_CONFIG)


def _call_gemini_pro(prompt: str, config=None) -> str:
    """Synchronous Gemini Pro call for code generation — falls back to Flash on any error."""
    try:
        return generate_content_pro(prompt, config or CODE_GEN_CONFIG)
    except Exception as e:
        logger.warning("Pro model unavailable (%s), falling back to Flash", e)
        return generate_content(prompt, config or CODE_GEN_CONFIG)


def _safe_json_loads(text: str) -> dict:
    """Parse JSON text, fixing common issues from LLM responses."""
    text = text.strip()
    # Remove markdown code fences if present
    if text.startswith("```"):
        text = re.sub(r"^```(?:json)?\s*\n?", "", text)
        text = re.sub(r"\n?```\s*$", "", text)
    try:
        return json.loads(text)
    except json.JSONDecodeError:
        # Fix invalid backslash escapes — replace lone backslashes
        fixed = re.sub(r'(?<!\\)\\(?!["\\\\/bfnrtu])', r'\\\\', text)
        return json.loads(fixed)


def _normalize_component_path(file_path: str, name: str) -> str:
    """Ensure component path is app/components/Name.tsx."""
    if not file_path:
        return f"app/components/{name}.tsx"
    path = file_path.replace("\\", "/")
    if not path.startswith("app/"):
        if path.startswith("components/"):
            return f"app/{path}"
        return f"app/components/{path}" if not path.endswith(".tsx") else f"app/components/{path}"
    if not path.endswith(".tsx") and not path.endswith(".ts"):
        return f"{path}.tsx" if not path.endswith("/") else f"{path}{name}.tsx"
    return path


def _route_to_page_path(route: str) -> str:
    """Map route to Next.js page file path."""
    if route == "/" or not route:
        return "app/page.tsx"
    path = route.strip("/")
    return f"app/{path}/page.tsx"


def _api_path_to_route_file(path: str) -> str:
    """Map API path to Next.js route handler path. E.g. /api/auth/login -> app/api/auth/login/route.ts"""
    clean = path.strip("/")
    if not clean.startswith("api/"):
        clean = f"api/{clean}"
    return f"app/{clean}/route.ts"


async def _generate_single_component(
    comp: ArchComponent,
    spec: ArchitectureSpec,
    page_context: str,
    sibling_names: list[str],
    loop: asyncio.AbstractEventLoop,
) -> GeneratedFile:
    """Generate one component via Gemini."""
    styling = spec.styling
    styling_json = json.dumps(
        {
            "primary_color": styling.primary_color,
            "secondary_color": styling.secondary_color,
            "accent_color": styling.accent_color,
            "background_color": styling.background_color,
            "text_color": styling.text_color,
        },
        indent=2,
    )
    prompt = COMPONENT_PROMPT.format(
        component_name=comp.name,
        component_props_json=json.dumps([p.model_dump() for p in comp.props], indent=2),
        component_state_json=json.dumps(
            [s.model_dump() for s in comp.state], indent=2
        ),
        component_description=comp.description or f"{comp.name} component",
        children_names=", ".join(comp.children) if comp.children else "none",
        event_handlers=", ".join(comp.event_handlers) if comp.event_handlers else "none",
        styling_json=styling_json,
        page_context=page_context,
        sibling_components=", ".join(sibling_names) if sibling_names else "none",
        primary_color=styling.primary_color,
        secondary_color=styling.secondary_color,
        accent_color=styling.accent_color,
    )
    full_prompt = f"{GENERATOR_SYSTEM_PROMPT}\n\n{prompt}"

    last_response = ""
    last_error = ""
    response_text = ""
    for attempt in range(3):
        try:
            start = time.time()
            if attempt == 0:
                response_text = await loop.run_in_executor(
                    None,
                    lambda p=full_prompt: _call_gemini_pro(p, CODE_GEN_CONFIG),
                )
            else:
                repair_prompt = CODE_REPAIR_PROMPT.format(
                    errors=last_error,
                    original_response=last_response,
                )
                repair_full = f"{GENERATOR_SYSTEM_PROMPT}\n\n{repair_prompt}"
                response_text = await loop.run_in_executor(
                    None,
                    lambda p=repair_full: _call_gemini_text(p, CODE_GEN_CONFIG),
                )

            raw = _safe_json_loads(response_text)
            code = raw.get("code", "")
            if not code:
                raise ValueError("Response missing 'code' key")
            code = _unescape_json_string_content(code)
            code = strip_code_fences(code)
            file_path = _normalize_component_path(comp.file_path, comp.name)
            elapsed = time.time() - start
            logger.info(
                "Component %s generated in %.2fs (attempt %d)",
                comp.name,
                elapsed,
                attempt + 1,
            )
            return GeneratedFile(path=file_path, content=code, language="typescript")

        except (json.JSONDecodeError, KeyError, ValueError) as e:
            last_response = response_text
            last_error = str(e)
            logger.warning(
                "Component %s parse error (attempt %d): %s",
                comp.name,
                attempt + 1,
                e,
            )

    # Fallback: minimal component
    return GeneratedFile(
        path=_normalize_component_path(comp.file_path, comp.name),
        content=f'''"use client"

export default function {comp.name}() {{
  return <div className="p-4">{comp.name}</div>
}}
''',
        language="typescript",
    )


async def _generate_page(
    page: PageSpec,
    spec: ArchitectureSpec,
    component_paths: dict[str, str],
    loop: asyncio.AbstractEventLoop,
) -> GeneratedFile:
    """Generate one page file via Gemini."""
    styling = spec.styling
    styling_json = json.dumps(
        {
            "primary_color": styling.primary_color,
            "secondary_color": styling.secondary_color,
            "accent_color": styling.accent_color,
        },
        indent=2,
    )
    imports = []
    for ref in page.component_refs:
        path = component_paths.get(ref)
        if path:
            imports.append(f'import {ref} from "@/{(path)}"')
    component_imports = "\n".join(imports) if imports else "// No components"
    component_names = ", ".join(page.component_refs) if page.component_refs else ""

    prompt = PAGE_PROMPT.format(
        page_route=page.route or "/",
        page_title=page.title or page.name or "Page",
        page_meta_description=page.meta_description or "",
        component_imports=component_imports,
        component_names=component_names,
        styling_json=styling_json,
        primary_color=styling.primary_color,
        secondary_color=styling.secondary_color,
        accent_color=styling.accent_color,
    )
    full_prompt = f"{GENERATOR_SYSTEM_PROMPT}\n\n{prompt}"

    last_response = ""
    last_error = ""
    response_text = ""
    for attempt in range(3):
        try:
            if attempt == 0:
                response_text = await loop.run_in_executor(
                    None,
                    lambda p=full_prompt: _call_gemini_pro(p, CODE_GEN_CONFIG),
                )
            else:
                repair_prompt = CODE_REPAIR_PROMPT.format(
                    errors=last_error,
                    original_response=last_response,
                )
                repair_full = f"{GENERATOR_SYSTEM_PROMPT}\n\n{repair_prompt}"
                response_text = await loop.run_in_executor(
                    None,
                    lambda p=repair_full: _call_gemini_text(p, CODE_GEN_CONFIG),
                )

            raw = _safe_json_loads(response_text)
            code = raw.get("code", "")
            if not code:
                raise ValueError("Response missing 'code' key")
            code = _unescape_json_string_content(code)
            code = strip_code_fences(code)
            file_path = _route_to_page_path(page.route)
            return GeneratedFile(path=file_path, content=code, language="typescript")

        except (json.JSONDecodeError, KeyError, ValueError) as e:
            last_response = response_text
            last_error = str(e)
            logger.warning("Page %s parse error (attempt %d): %s", page.route, attempt + 1, e)

    # Fallback page
    comp_tags = " ".join(
        f"<{ref} />" for ref in page.component_refs[:5]
    )
    return GeneratedFile(
        path=_route_to_page_path(page.route),
        content=f'''export default function {page.name or "Page"}() {{
  return (
    <main className="min-h-screen p-8">
      <h1 className="text-2xl font-bold">{page.title or page.name}</h1>
      <div className="mt-4">
        {comp_tags or "<div>Content</div>"}
      </div>
    </main>
  )
}}
''',
        language="typescript",
    )


async def _generate_api_route(
    route: APIRoute,
    spec: ArchitectureSpec,
    loop: asyncio.AbstractEventLoop,
) -> GeneratedFile:
    """Generate one API route handler via Gemini."""
    entities_json = json.dumps(
        [e.model_dump() for e in spec.data_model],
        indent=2,
    )
    prompt = API_ROUTE_PROMPT.format(
        method=route.method,
        path=route.path,
        description=route.description or "",
        request_body=route.request_body or "{}",
        response_type=route.response_type or "{}",
        entities_json=entities_json,
    )
    full_prompt = f"{GENERATOR_SYSTEM_PROMPT}\n\n{prompt}"

    last_response = ""
    last_error = ""
    response_text = ""
    for attempt in range(3):
        try:
            if attempt == 0:
                response_text = await loop.run_in_executor(
                    None,
                    lambda p=full_prompt: _call_gemini_text(p, JSON_CONFIG),
                )
            else:
                repair_prompt = CODE_REPAIR_PROMPT.format(
                    errors=last_error,
                    original_response=last_response,
                )
                repair_full = f"{GENERATOR_SYSTEM_PROMPT}\n\n{repair_prompt}"
                response_text = await loop.run_in_executor(
                    None,
                    lambda p=repair_full: _call_gemini_text(p, JSON_CONFIG),
                )

            raw = _safe_json_loads(response_text)
            code = raw.get("code", "")
            if not code:
                raise ValueError("Response missing 'code' key")
            code = _unescape_json_string_content(code)
            code = strip_code_fences(code)
            file_path = _api_path_to_route_file(route.path)
            return GeneratedFile(path=file_path, content=code, language="typescript")

        except (json.JSONDecodeError, KeyError, ValueError) as e:
            last_response = response_text
            last_error = str(e)
            logger.warning(
                "API route %s %s parse error (attempt %d): %s",
                route.method,
                route.path,
                attempt + 1,
                e,
            )

    # Fallback: minimal route handler
    return GeneratedFile(
        path=_api_path_to_route_file(route.path),
        content=f'''import {{ NextResponse }} from "next/server"

export async function {route.method}(request: Request) {{
  return NextResponse.json({{ success: true }}, {{ status: 200 }})
}}
''',
        language="typescript",
    )


async def _generate_types(spec: ArchitectureSpec, loop: asyncio.AbstractEventLoop) -> list[GeneratedFile]:
    """Generate types/index.ts and lib/utils.ts."""
    files: list[GeneratedFile] = []
    # lib/utils.ts - deterministic, no extra deps
    files.append(
        GeneratedFile(
            path="lib/utils.ts",
            content="""export function cn(...inputs: (string | undefined | false)[]) {
  return inputs.filter(Boolean).join(" ")
}
""",
            language="typescript",
        )
    )
    if not spec.data_model:
        return files

    entities_json = json.dumps(
        [e.model_dump() for e in spec.data_model],
        indent=2,
    )
    prompt = TYPES_PROMPT.format(entities_json=entities_json)
    full_prompt = f"{GENERATOR_SYSTEM_PROMPT}\n\n{prompt}"

    last_response = ""
    last_error = ""
    response_text = ""
    for attempt in range(3):
        try:
            if attempt == 0:
                response_text = await loop.run_in_executor(
                    None,
                    lambda p=full_prompt: _call_gemini_text(p, JSON_CONFIG),
                )
            else:
                repair_prompt = CODE_REPAIR_PROMPT.format(
                    errors=last_error,
                    original_response=last_response,
                )
                repair_full = f"{GENERATOR_SYSTEM_PROMPT}\n\n{repair_prompt}"
                response_text = await loop.run_in_executor(
                    None,
                    lambda p=repair_full: _call_gemini_text(p, JSON_CONFIG),
                )

            raw = _safe_json_loads(response_text)
            code = raw.get("code", "")
            if not code:
                raise ValueError("Response missing 'code' key")
            code = _unescape_json_string_content(code)
            code = strip_code_fences(code)
            files.append(
                GeneratedFile(path="types/index.ts", content=code, language="typescript")
            )
            return files

        except (json.JSONDecodeError, KeyError, ValueError) as e:
            last_response = response_text
            last_error = str(e)
            logger.warning("Types parse error (attempt %d): %s", attempt + 1, e)

    # Fallback types
    interfaces = []
    for entity in spec.data_model:
        fields = ";\n  ".join(
            f"{f.name}{'?' if not f.required else ''}: {f.type}"
            for f in entity.fields
        )
        interfaces.append(f"export interface {entity.name} {{\n  {fields}\n}}")
    files.append(
        GeneratedFile(
            path="types/index.ts",
            content="\n\n".join(interfaces) if interfaces else "// No entities",
            language="typescript",
        )
    )
    return files


def _fallback_project(spec: ArchitectureSpec, error: str) -> GeneratedProject:
    """Generate minimal working project when generation fails."""
    title = spec.app_name or "Generated App"
    desc = spec.app_description or "Generated by SketchAgent"
    from agents.generator_utils import (
        generate_globals_css,
        generate_package_json,
        generate_root_layout,
        generate_tailwind_config,
    )

    return GeneratedProject(
        files=[
            GeneratedFile(
                path="package.json",
                content=generate_package_json(spec),
                language="json",
            ),
            GeneratedFile(
                path="tsconfig.json",
                content=generate_tsconfig(),
                language="json",
            ),
            GeneratedFile(
                path="tailwind.config.ts",
                content=generate_tailwind_config(spec.styling),
                language="typescript",
            ),
            GeneratedFile(
                path="next.config.mjs",
                content=generate_next_config(),
                language="javascript",
            ),
            GeneratedFile(
                path="postcss.config.mjs",
                content=generate_postcss_config(),
                language="javascript",
            ),
            GeneratedFile(
                path="app/globals.css",
                content=generate_globals_css(spec.styling),
                language="css",
            ),
            GeneratedFile(
                path="app/layout.tsx",
                content=generate_root_layout(spec.styling, title),
                language="typescript",
            ),
            GeneratedFile(
                path="app/page.tsx",
                content=f'''export default function Home() {{
  return (
    <main className="min-h-screen flex items-center justify-center bg-slate-50">
      <div className="bg-white p-8 rounded-2xl shadow-xl max-w-md w-full mx-4">
        <h1 className="text-3xl font-bold text-center mb-2 text-slate-800">{title}</h1>
        <p className="text-slate-500 text-center mb-8">{desc}</p>
        <p className="text-sm text-slate-400 text-center">Generation failed: {error}</p>
      </div>
    </main>
  )
}}
''',
                language="typescript",
            ),
        ],
        dependencies={"next": "^15.0.0", "react": "^19.0.0", "react-dom": "^19.0.0"},
        setup_commands=["npm install"],
    )


@with_timeout(180)
async def generate_code(spec: ArchitectureSpec) -> GeneratedProject:
    """Generate Next.js code from architecture spec.

    Args:
        spec: Architecture specification from Architect Agent

    Returns:
        GeneratedProject with files, dependencies, and setup commands
    """
    if not os.environ.get("GOOGLE_API_KEY"):
        logger.warning("GOOGLE_API_KEY not set; returning fallback project")
        return _fallback_project(spec, "GOOGLE_API_KEY not set")

    try:
        return await _generate_code_impl(spec)
    except Exception as e:
        logger.error("Generator agent failed after retries: %s", e)
        from agents.fallback_cache import get_cached_result

        sketch_type = "login"
        if spec and spec.pages:
            route = (spec.pages[0].route or "").lower()
            if "dash" in route:
                sketch_type = "dashboard"
            elif "contact" in route or "form" in route:
                sketch_type = "form"
        fallback = get_cached_result(sketch_type, "generator") or get_cached_result("login", "generator")
        if fallback:
            logger.warning("Using cached generator result (%s) as fallback", sketch_type)
            return GeneratedProject(**fallback)
        return _fallback_project(spec, str(e))


async def _generate_code_impl(spec: ArchitectureSpec) -> GeneratedProject:
    """Internal implementation of code generation."""
    loop = asyncio.get_running_loop()

    # Step 1: Scaffold (no Gemini)
    scaffold_files = [
        GeneratedFile(
            path="package.json",
            content=generate_package_json(spec),
            language="json",
        ),
        GeneratedFile(path="tsconfig.json", content=generate_tsconfig(), language="json"),
        GeneratedFile(
            path="tailwind.config.ts",
            content=generate_tailwind_config(spec.styling),
            language="typescript",
        ),
        GeneratedFile(
            path="next.config.mjs",
            content=generate_next_config(),
            language="javascript",
        ),
        GeneratedFile(
            path="postcss.config.mjs",
            content=generate_postcss_config(),
            language="javascript",
        ),
        GeneratedFile(
            path="app/globals.css",
            content=generate_globals_css(spec.styling),
            language="css",
        ),
        GeneratedFile(
            path="app/layout.tsx",
            content=generate_root_layout(spec.styling, spec.app_name or "SketchAgent App"),
            language="typescript",
        ),
    ]

    # Step 2: Components (parallelized for speed)
    component_names = [c.name for c in spec.components]
    page_context = (
        spec.pages[0].name if spec.pages else ""
    )

    async def _safe_generate_component(comp: ArchComponent) -> GeneratedFile:
        try:
            return await _generate_single_component(
                comp, spec, page_context, component_names, loop
            )
        except Exception as e:
            logger.error("Failed to generate component %s: %s", comp.name, e)
            return GeneratedFile(
                path=_normalize_component_path(comp.file_path, comp.name),
                content=f'export default function {comp.name}() {{ return <div>{comp.name}</div> }}',
                language="typescript",
            )

    component_files = list(await asyncio.gather(
        *[_safe_generate_component(comp) for comp in spec.components]
    ))

    component_paths = {f.path.split("/")[-1].replace(".tsx", ""): f.path for f in component_files}
    for comp in spec.components:
        component_paths[comp.name] = _normalize_component_path(comp.file_path, comp.name)

    # Step 3: Pages
    page_files: list[GeneratedFile] = []
    for page in spec.pages:
        try:
            pf = await _generate_page(page, spec, component_paths, loop)
            page_files.append(pf)
        except Exception as e:
            logger.error("Failed to generate page %s: %s", page.route, e)
            page_files.append(
                GeneratedFile(
                    path=_route_to_page_path(page.route),
                    content=f'export default function {page.name or "Page"}() {{ return <main><h1>{page.title or "Page"}</h1></main> }}',
                    language="typescript",
                )
            )

    # Ensure a root app/page.tsx ALWAYS exists
    has_root_page = any(f.path == "app/page.tsx" for f in page_files)
    if not has_root_page:
        if spec.pages:
            first_route = spec.pages[0].route or "/"
            if first_route != "/":
                # Create redirect page pointing to the first content page
                page_files.append(
                    GeneratedFile(
                        path="app/page.tsx",
                        content=f'import {{ redirect }} from "next/navigation"\n\nexport default function Home() {{\n  redirect("{first_route}")\n}}\n',
                        language="typescript",
                    )
                )
            else:
                # Route is "/" but no file was generated for it — create a simple landing
                title = spec.app_name or "Generated App"
                desc = spec.app_description or "Built with SketchAgent"
                page_files.append(
                    GeneratedFile(
                        path="app/page.tsx",
                        content=f'''export default function Home() {{
  return (
    <main className="min-h-screen flex items-center justify-center bg-slate-50">
      <div className="bg-white p-8 rounded-2xl shadow-xl max-w-md w-full mx-4 text-center">
        <h1 className="text-3xl font-bold mb-2 text-slate-800">{title}</h1>
        <p className="text-slate-500">{desc}</p>
      </div>
    </main>
  )
}}
''',
                        language="typescript",
                    )
                )
        else:
            # No pages at all — create a minimal landing page
            title = spec.app_name or "Generated App"
            page_files.append(
                GeneratedFile(
                    path="app/page.tsx",
                    content=f'''export default function Home() {{
  return (
    <main className="min-h-screen flex items-center justify-center bg-slate-50">
      <div className="bg-white p-8 rounded-2xl shadow-xl max-w-md w-full mx-4 text-center">
        <h1 className="text-3xl font-bold text-slate-800">{title}</h1>
      </div>
    </main>
  )
}}
''',
                    language="typescript",
                )
            )

    # Step 4: API routes
    api_files: list[GeneratedFile] = []
    for route in spec.api_routes:
        try:
            af = await _generate_api_route(route, spec, loop)
            api_files.append(af)
        except Exception as e:
            logger.error("Failed to generate API route %s: %s", route.path, e)

    # Step 5: Types
    type_files = await _generate_types(spec, loop)

    # Assemble and post-process
    all_files = scaffold_files + component_files + page_files + api_files + type_files
    all_files = [
        GeneratedFile(
            path=f.path,
            content=strip_code_fences(f.content),
            language=f.language,
        )
        for f in all_files
    ]
    all_files = ensure_use_client(all_files)
    all_files = sanitize_generated_code(all_files)
    all_files = fix_import_paths(all_files)
    warnings = validate_imports(all_files)
    for w in warnings:
        logger.warning("Import warning: %s", w)

    deps = json.loads(generate_package_json(spec))
    dep_dict = deps.get("dependencies", {})

    return GeneratedProject(
        files=all_files,
        dependencies=dep_dict,
        setup_commands=["npm install"],
    )
