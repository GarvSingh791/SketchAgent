"""Generator agent and generator utils tests."""

from __future__ import annotations

import json
import os
import tempfile

import pytest

from agents.architect_prompts import ARCHITECT_SCHEMA_EXAMPLE
from agents.generator_utils import (
    ensure_use_client,
    fix_import_paths,
    generate_globals_css,
    generate_next_config,
    generate_package_json,
    generate_postcss_config,
    generate_root_layout,
    generate_tailwind_config,
    generate_tsconfig,
    strip_code_fences,
    validate_imports,
)
from agents.project_writer import create_project_zip, write_project_to_disk
from agents.schemas import ArchitectureSpec, GeneratedFile, GeneratedProject, StylingSpec


def test_strip_code_fences() -> None:
    """Strip markdown code fences from generated code."""
    # tsx variant
    code = "```tsx\nconst x = 1;\n```"
    assert strip_code_fences(code) == "const x = 1;"

    # typescript variant
    code = "```typescript\nconst y = 2;\n```"
    assert strip_code_fences(code) == "const y = 2;"

    # js variant
    code = "```js\nconst z = 3;\n```"
    assert strip_code_fences(code) == "const z = 3;"

    # bare ```
    code = "```\nconst a = 4;\n```"
    assert strip_code_fences(code) == "const a = 4;"

    # no fences
    code = "const b = 5;"
    assert strip_code_fences(code) == "const b = 5;"

    # ensure no ``` in output
    code = "```tsx\nconst App = () => <div/>;\n```"
    result = strip_code_fences(code)
    assert "```" not in result


def test_generate_package_json() -> None:
    """generate_package_json produces valid JSON with correct deps."""
    from agents.schemas import GenerationHints

    spec = ArchitectureSpec(
        app_name="test-app",
        components=[],
        pages=[],
        generation_hints=GenerationHints(
            form_validation="zod",
            icon_library="lucide-react",
        ),
    )
    result = generate_package_json(spec)
    pkg = json.loads(result)

    assert "next" in pkg["dependencies"]
    assert "zod" in pkg["dependencies"]
    assert "lucide-react" in pkg["dependencies"]
    assert "scripts" in pkg
    assert "dev" in pkg["scripts"]
    assert "build" in pkg["scripts"]
    assert "start" in pkg["scripts"]


def test_generate_tailwind_config() -> None:
    """generate_tailwind_config contains color and export default."""
    styling = StylingSpec(primary_color="#3b82f6")
    result = generate_tailwind_config(styling)
    assert "#3b82f6" in result
    assert "export default" in result


def test_ensure_use_client() -> None:
    """Files with useState get 'use client' prepended."""
    content = 'import {useState} from "react";\nconst App = () => { const [x, setX] = useState(0); return <div/>; };'
    files = [GeneratedFile(path="test.tsx", content=content)]
    result = ensure_use_client(files)
    assert "'use client'" in result[0].content or '"use client"' in result[0].content


def test_ensure_use_client_already_present() -> None:
    """No duplicate 'use client' when already present."""
    content = "'use client'\n\nconst App = () => <div/>;"
    files = [GeneratedFile(path="test.tsx", content=content)]
    result = ensure_use_client(files)
    count = result[0].content.count("'use client'") + result[0].content.count('"use client"')
    assert count == 1


def test_validate_imports() -> None:
    """validate_imports warns on unresolved imports."""
    files = [
        GeneratedFile(path="app/page.tsx", content='import { A } from "@/app/components/A"'),
        GeneratedFile(path="app/components/A.tsx", content="export const A = () => null"),
        GeneratedFile(path="app/page2.tsx", content='import { B } from "@/app/components/B"'),
    ]
    warnings = validate_imports(files)
    assert any("B" in w for w in warnings)
    assert not any("A" in w and "Unresolved" in w for w in warnings)


def test_fix_import_paths() -> None:
    """Relative imports converted to @/ paths."""
    files = [
        GeneratedFile(
            path="app/page.tsx",
            content='import { Button } from "../components/Button"',
        ),
        GeneratedFile(path="app/components/Button.tsx", content="export const Button = () => null"),
    ]
    result = fix_import_paths(files)
    assert "@/app/components/Button" in result[0].content


def test_scaffold_files_generated() -> None:
    """All scaffold generators return non-empty valid output."""
    styling = StylingSpec(primary_color="#3b82f6")
    spec = ArchitectureSpec(components=[], pages=[], styling=styling)

    pkg = generate_package_json(spec)
    assert pkg
    assert json.loads(pkg)

    tc = generate_tailwind_config(styling)
    assert tc and "export default" in tc

    ts = generate_tsconfig()
    assert ts and "compilerOptions" in ts

    nc = generate_next_config()
    assert nc

    pc = generate_postcss_config()
    assert pc

    gc = generate_globals_css(styling)
    assert gc and "@tailwind" in gc

    rl = generate_root_layout(styling, "Test")
    assert rl and "RootLayout" in rl


def test_write_project_to_disk() -> None:
    """Project files written to temp dir with correct content."""
    project = GeneratedProject(
        files=[
            GeneratedFile(path="package.json", content='{"name": "test"}'),
            GeneratedFile(path="app/page.tsx", content="export default function Home() { return <div/>; }"),
            GeneratedFile(path="app/components/Button.tsx", content="export const Button = () => <button/>;"),
        ]
    )
    with tempfile.TemporaryDirectory() as tmpdir:
        out = write_project_to_disk(project, os.path.join(tmpdir, "out"))
        assert os.path.exists(os.path.join(out, "package.json"))
        assert os.path.exists(os.path.join(out, "app", "page.tsx"))
        assert os.path.exists(os.path.join(out, "app", "components", "Button.tsx"))
        with open(os.path.join(out, "package.json")) as f:
            assert json.load(f)["name"] == "test"


def test_create_project_zip() -> None:
    """ZIP file created and contains expected files."""
    project = GeneratedProject(
        files=[
            GeneratedFile(path="package.json", content='{"name": "test"}'),
            GeneratedFile(path="app/page.tsx", content="export default function Home() { return <div/>; }"),
        ]
    )
    with tempfile.TemporaryDirectory() as tmpdir:
        out_dir = os.path.join(tmpdir, "project")
        write_project_to_disk(project, out_dir)
        zip_path = create_project_zip(out_dir, os.path.join(tmpdir, "project.zip"))
        assert os.path.exists(zip_path)
        assert os.path.getsize(zip_path) > 0
        import zipfile

        with zipfile.ZipFile(zip_path) as zf:
            names = zf.namelist()
            assert "package.json" in names
            assert "app/page.tsx" in names


@pytest.mark.integration
@pytest.mark.asyncio
async def test_generate_code_integration() -> None:
    """Integration: generate_code returns GeneratedProject (requires GOOGLE_API_KEY)."""
    if not os.environ.get("GOOGLE_API_KEY"):
        pytest.skip("GOOGLE_API_KEY not set")

    from agents.generator_agent import generate_code

    spec = ArchitectureSpec.model_validate(json.loads(ARCHITECT_SCHEMA_EXAMPLE))
    result = await generate_code(spec)

    assert isinstance(result, GeneratedProject)
    assert len(result.files) >= 5
    paths = [f.path for f in result.files]
    assert any("package.json" in p for p in paths)
    assert any("tailwind.config" in p for p in paths)
    assert any(p.endswith(".tsx") for p in paths)
    assert any("page.tsx" in p for p in paths)
    for f in result.files:
        assert f.content
        assert "```" not in f.content
