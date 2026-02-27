"""Deployment helper utilities — subprocess runners, Vercel/npm helpers."""

from __future__ import annotations

import asyncio
import logging
import os
import re
import shutil
import socket
import time
from typing import Any

logger = logging.getLogger(__name__)

# Registry of active local dev server processes (session_id -> Process).
# api.main cleans these up on shutdown.
local_servers: dict[str, asyncio.subprocess.Process] = {}


def _augmented_env() -> dict[str, str]:
    """Return os.environ merged with extra PATH entries for npm/node/vercel on Windows."""
    env = dict(os.environ)
    if os.name == "nt":
        extra_paths: list[str] = []
        # Common Windows locations for Node.js / npm / vercel
        appdata = env.get("APPDATA", "")
        localappdata = env.get("LOCALAPPDATA", "")
        programfiles = env.get("ProgramFiles", r"C:\Program Files")
        userprofile = env.get("USERPROFILE", "")
        candidates = [
            os.path.join(appdata, "npm"),
            os.path.join(localappdata, "pnpm"),
            os.path.join(programfiles, "nodejs"),
            os.path.join(programfiles, "nodejs", "node_modules", ".bin"),
            os.path.join(userprofile, ".volta", "bin"),
            os.path.join(userprofile, "AppData", "Roaming", "npm"),
        ]
        for c in candidates:
            if os.path.isdir(c) and c not in env.get("PATH", ""):
                extra_paths.append(c)
        # Also look for npm.cmd / vercel.cmd via shutil.which
        for tool in ("npm", "vercel", "node", "npx"):
            found = shutil.which(tool)
            if found:
                tool_dir = os.path.dirname(found)
                if tool_dir not in env.get("PATH", "") and tool_dir not in extra_paths:
                    extra_paths.append(tool_dir)
        if extra_paths:
            env["PATH"] = ";".join(extra_paths) + ";" + env.get("PATH", "")
    return env


async def run_command(
    cmd: list[str],
    cwd: str,
    timeout: int = 120,
    env: dict[str, str] | None = None,
) -> tuple[int, str, str]:
    """Run a shell command asynchronously with timeout.

    Uses asyncio.create_subprocess_shell for Windows compatibility (npm/vercel
    are .cmd shims on Windows). Merges os.environ with any extra env vars provided.

    Args:
        cmd: Command and arguments as list (joined with spaces)
        cwd: Working directory
        timeout: Max seconds to wait
        env: Extra env vars to merge (None = use os.environ only)

    Returns:
        (return_code, stdout, stderr)

    Raises:
        asyncio.TimeoutError: If command exceeds timeout
    """
    cmd_str = " ".join(cmd)
    merged_env = _augmented_env()
    if env:
        merged_env.update(env)

    start = time.perf_counter()
    logger.info("Running command: %s (cwd=%s, timeout=%ds)", cmd_str[:80], cwd, timeout)

    proc = await asyncio.create_subprocess_shell(
        cmd_str,
        cwd=cwd,
        env=merged_env,
        stdout=asyncio.subprocess.PIPE,
        stderr=asyncio.subprocess.PIPE,
    )

    try:
        stdout_bytes, stderr_bytes = await asyncio.wait_for(
            proc.communicate(),
            timeout=timeout,
        )
    except asyncio.TimeoutError:
        proc.kill()
        await proc.wait()
        elapsed = time.perf_counter() - start
        logger.warning("Command timed out after %.1fs", elapsed)
        raise

    elapsed = time.perf_counter() - start
    stdout = stdout_bytes.decode("utf-8", errors="replace")
    stderr = stderr_bytes.decode("utf-8", errors="replace")
    logger.info(
        "Command finished in %.1fs: exit_code=%d",
        elapsed,
        proc.returncode or 0,
    )
    return (proc.returncode or 0, stdout, stderr)


async def check_vercel_cli() -> bool:
    """Check if the Vercel CLI is installed and accessible.

    Runs 'vercel --version', returns True if exit code 0.
    """
    try:
        code, stdout, stderr = await run_command(
            ["vercel", "--version"],
            cwd=os.getcwd(),
            timeout=15,
        )
        if code == 0:
            logger.info("Vercel CLI found: %s", stdout.strip())
            return True
        logger.warning("Vercel CLI check failed (exit %d): %s", code, stderr[:200])
        return False
    except (asyncio.TimeoutError, OSError) as e:
        logger.warning("Vercel CLI not found: %s", e)
        return False


async def check_npm() -> bool:
    """Check if npm is installed and accessible.

    Runs 'npm --version', returns True if exit code 0.
    """
    try:
        code, stdout, stderr = await run_command(
            ["npm", "--version"],
            cwd=os.getcwd(),
            timeout=15,
        )
        if code == 0:
            logger.info("npm found: %s", stdout.strip())
            return True
        logger.warning("npm check failed (exit %d): %s", code, stderr[:200])
        return False
    except (asyncio.TimeoutError, OSError) as e:
        logger.warning("npm not found: %s", e)
        return False


async def npm_install(project_dir: str) -> tuple[bool, str]:
    """Run npm install in the project directory.

    Tries 'npm install' first. If it fails with peer dependency errors,
    retries with 'npm install --legacy-peer-deps'.

    Returns:
        (success: bool, error_message: str)
    Timeout: 120 seconds.
    """
    code, stdout, stderr = await run_command(
        ["npm", "install"],
        cwd=project_dir,
        timeout=120,
    )
    if code == 0:
        return True, ""

    err = stderr or stdout
    if "ERESOLVE" in err or "peer dep" in err.lower():
        logger.info("Retrying npm install with --legacy-peer-deps")
        code2, stdout2, stderr2 = await run_command(
            ["npm", "install", "--legacy-peer-deps"],
            cwd=project_dir,
            timeout=120,
        )
        if code2 == 0:
            return True, ""
        return False, stderr2 or stdout2 or f"npm install failed (exit {code2})"

    return False, err or f"npm install failed (exit {code})"


async def npm_build(project_dir: str) -> tuple[bool, str]:
    """Run npm run build in the project directory.

    Returns:
        (success: bool, error_output: str)
    Timeout: 180 seconds.
    """
    code, stdout, stderr = await run_command(
        ["npm", "run", "build"],
        cwd=project_dir,
        timeout=180,
    )
    if code == 0:
        logger.info("npm build succeeded in %s", project_dir)
        return True, ""
    err = stderr or stdout or f"npm run build failed (exit {code})"
    logger.warning("npm build failed in %s: %s", project_dir, err[:500])
    return False, err


async def vercel_deploy(project_dir: str, token: str | None = None) -> tuple[bool, str]:
    """Deploy the project to Vercel.

    If token is provided, uses --token flag.
    Otherwise attempts deployment without token (requires prior 'vercel login').

    Parses the deployment URL from Vercel CLI stdout.

    Returns:
        (success: bool, url_or_error: str)
    Timeout: 240 seconds.
    """
    # Remove stale .vercel directory to avoid project linking issues
    vercel_dir = os.path.join(project_dir, ".vercel")
    if os.path.isdir(vercel_dir):
        import shutil
        shutil.rmtree(vercel_dir, ignore_errors=True)

    cmd = ["vercel", "deploy", "--prod", "--yes"]
    if token:
        cmd.extend(["--token", token])

    logger.info("Deploying to Vercel: %s (token=%s)", project_dir, "yes" if token else "no")

    try:
        code, stdout, stderr = await run_command(
            cmd,
            cwd=project_dir,
            timeout=240,
        )
    except asyncio.TimeoutError:
        logger.error("Vercel deploy timed out after 240s")
        return False, "Vercel deploy timed out after 240 seconds"

    logger.info("Vercel deploy exit_code=%d stdout_len=%d stderr_len=%d", code, len(stdout), len(stderr))
    if stdout:
        logger.info("Vercel stdout: %s", stdout[:500])
    if stderr:
        logger.info("Vercel stderr: %s", stderr[:500])

    if code != 0:
        return False, stderr or stdout or f"vercel deploy failed (exit {code})"

    # Parse URL from stdout — Vercel prints https://...vercel.app
    url_match = re.search(r"https://[^\s]+vercel\.app", stdout)
    if url_match:
        url = url_match.group(0).rstrip(")")
        logger.info("Deployed successfully: %s", url)
        return True, url

    # Also check stderr — some versions print URL there
    url_match = re.search(r"https://[^\s]+vercel\.app", stderr)
    if url_match:
        url = url_match.group(0).rstrip(")")
        logger.info("Deployed successfully (from stderr): %s", url)
        return True, url

    for line in (stdout + "\n" + stderr).splitlines():
        line = line.strip()
        if line.startswith("https://") and "vercel" in line:
            return True, line.split()[0] if line.split() else line

    return False, "Could not parse deployment URL from Vercel output"


async def start_local_dev_server(
    project_dir: str,
) -> tuple[str, asyncio.subprocess.Process]:
    """Start a local Next.js dev server on a random available port.

    Finds a free port, runs 'npx next dev -p {port}'.
    Waits up to 30 seconds for the server to be ready (polls localhost).

    Returns:
        (url: str, process: Process)
    Store the process for later cleanup.
    """
    port = find_free_port()
    url = f"http://localhost:{port}"

    proc = await asyncio.create_subprocess_shell(
        f"npx next dev -p {port}",
        cwd=project_dir,
        env=dict(os.environ),
        stdout=asyncio.subprocess.DEVNULL,
        stderr=asyncio.subprocess.DEVNULL,
    )

    # Poll until server is ready
    for _ in range(30):
        await asyncio.sleep(1)
        try:
            reader, writer = await asyncio.wait_for(
                asyncio.open_connection("127.0.0.1", port),
                timeout=2,
            )
            writer.close()
            await writer.wait_closed()
            logger.info("Local dev server ready at %s", url)
            return url, proc
        except (OSError, asyncio.TimeoutError):
            if proc.returncode is not None:
                raise RuntimeError("Next.js dev server exited before ready")
            continue

    proc.terminate()
    await proc.wait()
    raise RuntimeError("Next.js dev server did not become ready within 30s")


def find_free_port() -> int:
    """Find a free TCP port on localhost.

    Uses socket to bind to port 0 and return the assigned port.
    """
    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as s:
        s.bind(("", 0))
        s.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
        return s.getsockname()[1]


def get_vercel_token() -> str | None:
    """Read VERCEL_TOKEN from environment.

    Returns None if not set.
    """
    return os.environ.get("VERCEL_TOKEN") or None
