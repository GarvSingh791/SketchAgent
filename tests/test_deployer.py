"""Deployer and deploy utils tests."""

from __future__ import annotations

import asyncio
import os
import socket
import tempfile
from unittest.mock import patch

import pytest

from agents.deploy_utils import (
    check_npm,
    check_vercel_cli,
    find_free_port,
    get_vercel_token,
    run_command,
)
from agents.deployer import deploy_project
from agents.schemas import GeneratedFile, GeneratedProject


def test_find_free_port() -> None:
    """find_free_port returns an integer > 1024 and the port is actually free."""
    port = find_free_port()
    assert isinstance(port, int)
    assert port > 1024
    # Verify the port is free by binding to it
    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as s:
        s.bind(("", port))
        s.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)


@pytest.mark.asyncio
async def test_run_command_success() -> None:
    """run_command runs a simple command and returns exit 0 with stdout."""
    code, stdout, stderr = await run_command(
        ["python", "-c", "print('hello')"],
        cwd=".",
        timeout=10,
    )
    assert code == 0
    assert "hello" in stdout


@pytest.mark.asyncio
async def test_run_command_timeout() -> None:
    """run_command raises TimeoutError when command exceeds timeout."""
    import sys
    # Single-element list so shell gets the full command; sleep 30 exceeds 2s timeout
    cmd = [f'"{sys.executable}" -c "import time; time.sleep(30)"']
    with pytest.raises((asyncio.TimeoutError, TimeoutError)):
        await run_command(cmd, cwd=".", timeout=2)


@pytest.mark.asyncio
async def test_run_command_failure() -> None:
    """run_command handles non-existent binary gracefully."""
    code, stdout, stderr = await run_command(
        ["nonexistent_binary_xyz_12345"],
        cwd=".",
        timeout=5,
    )
    assert code != 0


def test_get_vercel_token_from_env() -> None:
    """get_vercel_token returns value when VERCEL_TOKEN is set."""
    orig = os.environ.get("VERCEL_TOKEN")
    try:
        os.environ["VERCEL_TOKEN"] = "test_token"
        assert get_vercel_token() == "test_token"
    finally:
        if orig is not None:
            os.environ["VERCEL_TOKEN"] = orig
        else:
            os.environ.pop("VERCEL_TOKEN", None)


def test_get_vercel_token_missing() -> None:
    """get_vercel_token returns None when VERCEL_TOKEN is not set."""
    orig = os.environ.pop("VERCEL_TOKEN", None)
    try:
        assert get_vercel_token() is None
    finally:
        if orig is not None:
            os.environ["VERCEL_TOKEN"] = orig


@pytest.mark.asyncio
async def test_check_npm() -> None:
    """check_npm returns True when npm is available."""
    result = await check_npm()
    # npm should be available in dev environment; skip if not
    if not result:
        pytest.skip("npm not available in this environment")
    assert result is True


def _minimal_project() -> GeneratedProject:
    """Create a minimal deployable Next.js project for tests."""
    return GeneratedProject(
        files=[
            GeneratedFile(
                path="package.json",
                content='{"name":"test","version":"0.1.0","private":true,"scripts":{"dev":"next dev","build":"next build","start":"next start"},"dependencies":{"next":"^15.0.0","react":"^19.0.0","react-dom":"^19.0.0","typescript":"^5.0.0"}}',
            ),
            GeneratedFile(
                path="app/page.tsx",
                content="export default function Home() { return <div>Test</div>; }",
            ),
            GeneratedFile(
                path="app/layout.tsx",
                content='export default function RootLayout({ children }: { children: React.ReactNode }) { return <html><body>{children}</body></html>; }',
            ),
            GeneratedFile(
                path="tsconfig.json",
                content='{"compilerOptions":{"target":"ES2017","lib":["dom","dom.iterable","esnext"],"allowJs":true,"skipLibCheck":true,"strict":true,"noEmit":true,"esModuleInterop":true,"module":"esnext","moduleResolution":"bundler","resolveJsonModule":true,"isolatedModules":true,"jsx":"preserve","incremental":true,"plugins":[{"name":"next"}],"paths":{"@/*":["./*"]}},"include":["next-env.d.ts","**/*.ts","**/*.tsx",".next/types/**/*.ts"],"exclude":["node_modules"]}',
            ),
            GeneratedFile(
                path="next.config.ts",
                content="import type { NextConfig } from 'next'; const config: NextConfig = {}; export default config;",
            ),
        ]
    )


@pytest.mark.asyncio
async def test_deploy_project_writes_files() -> None:
    """deploy_project writes project files to output directory."""
    project = _minimal_project()
    session_id = "test-session-deploy-writes"

    with tempfile.TemporaryDirectory() as tmp:
        from pathlib import Path
        from agents import deployer as deployer_mod

        orig_get_output = deployer_mod._get_output_dir

        def _mock_output(sid: str) -> str:
            return str(Path(tmp) / sid)

        deployer_mod._get_output_dir = _mock_output

        # Mock npm_install and start_local_dev_server to fail fast (no real npm/next)
        async def _mock_npm_install(_: str) -> tuple[bool, str]:
            return False, "mocked failure"

        async def _mock_start_local(*_: object) -> None:
            raise RuntimeError("mocked: no local server")

        with (
            patch("agents.deployer.npm_install", new=_mock_npm_install),
            patch("agents.deployer.start_local_dev_server", side_effect=_mock_start_local),
        ):
            try:
                url = await deploy_project(project, session_id)
                out_dir = Path(tmp) / session_id
                assert out_dir.exists()
                assert (out_dir / "package.json").exists()
                assert (out_dir / "app" / "page.tsx").exists()
                assert (out_dir / "app" / "layout.tsx").exists()
                assert url
                assert "local://" in url or "localhost" in url
            finally:
                deployer_mod._get_output_dir = orig_get_output


@pytest.mark.asyncio
async def test_deploy_fallback_on_no_vercel() -> None:
    """deploy_project does not raise when Vercel CLI is unavailable."""
    project = _minimal_project()
    session_id = "test-session-fallback"

    with tempfile.TemporaryDirectory() as tmp:
        from pathlib import Path
        from agents import deployer as deployer_mod

        orig_get_output = deployer_mod._get_output_dir

        def _mock_output(sid: str) -> str:
            return str(Path(tmp) / sid)

        async def _mock_check_vercel() -> bool:
            return False

        async def _mock_npm_install(_: str) -> tuple[bool, str]:
            return True, ""

        async def _mock_start_local(*_: object) -> None:
            raise RuntimeError("mocked: no local server")

        deployer_mod._get_output_dir = _mock_output

        with (
            patch("agents.deployer.check_vercel_cli", new=_mock_check_vercel),
            patch("agents.deployer.npm_install", new=_mock_npm_install),
            patch("agents.deployer.start_local_dev_server", side_effect=_mock_start_local),
        ):
            try:
                url = await deploy_project(project, session_id)
                assert url
                assert "local://" in url or "localhost" in url
            finally:
                deployer_mod._get_output_dir = orig_get_output


@pytest.mark.integration
@pytest.mark.asyncio
async def test_deploy_project_integration() -> None:
    """Full deploy integration (requires npm, optionally VERCEL_TOKEN)."""
    project = _minimal_project()
    session_id = "integration-test"

    with tempfile.TemporaryDirectory() as tmp:
        from pathlib import Path
        from agents import deployer as deployer_mod
        from agents.deploy_utils import local_servers

        orig_get_output = deployer_mod._get_output_dir

        def _mock_output(sid: str) -> str:
            return str(Path(tmp) / sid)

        deployer_mod._get_output_dir = _mock_output

        try:
            url = await deploy_project(project, session_id)
            assert url
            assert "vercel.app" in url or "localhost" in url or "local://" in url
            # Cleanup local server if started
            if session_id in local_servers:
                proc = local_servers.pop(session_id)
                try:
                    proc.terminate()
                    await asyncio.wait_for(proc.wait(), timeout=5)
                except Exception:
                    proc.kill()
        finally:
            deployer_mod._get_output_dir = orig_get_output
