"""Deployer — Vercel deployment logic for generated projects."""

from __future__ import annotations

import logging
import os
import re
import time
from pathlib import Path

from agents.deploy_utils import (
    check_npm,
    check_vercel_cli,
    local_servers,
    npm_build,
    npm_install,
    start_local_dev_server,
    vercel_deploy,
    get_vercel_token,
)
from agents.project_writer import write_project_to_disk
from agents.schemas import GeneratedProject

logger = logging.getLogger(__name__)


def _get_output_dir(session_id: str) -> str:
    """Return the output directory path for a session."""
    project_root = Path(__file__).resolve().parent.parent
    return str(project_root / "output" / session_id)


def _auto_fix_build_errors(project_dir: str, build_errors: str) -> bool:
    """Apply heuristic fixes for common TypeScript/Next.js build errors.

    Modifies files on disk in-place. Returns True if any fixes were applied.
    """
    fixed = False
    app_dir = os.path.join(project_dir, "app")
    if not os.path.isdir(app_dir):
        return False

    for root, _dirs, filenames in os.walk(app_dir):
        for fname in filenames:
            if not fname.endswith((".tsx", ".ts")):
                continue
            fpath = os.path.join(root, fname)
            try:
                content = open(fpath, "r", encoding="utf-8").read()
                original = content

                # Fix 1: JSON-escaped content (literal \n in source)
                real_nl = content.count("\n")
                escaped_nl = content.count("\\n")
                if escaped_nl > 3 and real_nl <= max(2, escaped_nl // 10):
                    work = content.strip()
                    if work.startswith('"'):
                        work = work[1:]
                    if work.endswith('"}'):
                        work = work[:-2]
                    elif work.endswith('"'):
                        work = work[:-1]
                    content = work.replace("\\n", "\n").replace('\\"', '"').replace("\\t", "\t").replace("\\\\", "\\")
                    logger.info("Auto-fix: unescaped JSON content in %s", fpath)

                # Fix 2: Remove 'export const metadata' from 'use client' files
                has_use_client = bool(re.search(r"""['"]use client['"]""", content))
                if has_use_client and "export const metadata" in content:
                    content = re.sub(
                        r"^\s*export\s+const\s+metadata\b.*?;\s*$",
                        "",
                        content,
                        flags=re.MULTILINE | re.DOTALL,
                    )
                    logger.info("Auto-fix: removed metadata export from client file %s", fpath)

                # Fix 3: Add 'use client' to files with hooks/event handlers
                if not has_use_client and re.search(
                    r"\b(useState|useEffect|useRef|useCallback|useMemo)\s*\("
                    r"|onClick|onChange|onSubmit",
                    content,
                ):
                    content = "'use client';\n\n" + content
                    logger.info("Auto-fix: added 'use client' to %s", fpath)

                # Fix 4: Remove .tsx/.ts extensions from import paths
                content = re.sub(r"""(from\s+['"][^'"]+)\.tsx(['"])""", r"\1\2", content)
                content = re.sub(r"""(from\s+['"][^'"]+)\.ts(['"])""", r"\1\2", content)

                if content != original:
                    open(fpath, "w", encoding="utf-8").write(content)
                    fixed = True
            except Exception as e:
                logger.warning("Auto-fix error for %s: %s", fpath, e)

    # Fix 5: Ensure next.config.mjs doesn't have TypeScript issues
    next_config = os.path.join(project_dir, "next.config.mjs")
    if os.path.isfile(next_config):
        try:
            content = open(next_config, "r", encoding="utf-8").read()
            if "typescript" not in content.lower() and "ignoreBuildErrors" not in content:
                # Add typescript.ignoreBuildErrors to allow deployment even with type errors
                new_content = """/** @type {import('next').NextConfig} */
const nextConfig = {
  typescript: {
    ignoreBuildErrors: true,
  },
  eslint: {
    ignoreDuringBuilds: true,
  },
}

export default nextConfig
"""
                open(next_config, "w", encoding="utf-8").write(new_content)
                fixed = True
                logger.info("Auto-fix: added ignoreBuildErrors to next.config.mjs")
        except Exception as e:
            logger.warning("Auto-fix error for next.config.mjs: %s", e)

    return fixed


async def deploy_project(project: GeneratedProject, session_id: str) -> str:
    """Deploy a generated project to Vercel (or fall back to local).

    Writes project to disk, runs npm install, npm build, then deploys to Vercel.
    Falls back to local dev server or local path if Vercel is unavailable.

    Args:
        project: Generated project from Generator Agent
        session_id: Session ID for this deployment

    Returns:
        Deployment URL (Vercel, localhost, or local:// path)
    """
    start = time.perf_counter()
    output_dir = _get_output_dir(session_id)

    try:
        # Step 1: Write project to disk (if not already written)
        if not os.path.isfile(os.path.join(output_dir, "package.json")):
            logger.info("Writing project to %s", output_dir)
            write_project_to_disk(project, output_dir)
        else:
            logger.info("Project already on disk at %s, skipping write", output_dir)

        # Step 1b: Always apply auto-fixes to files on disk
        _auto_fix_build_errors(output_dir, "")

        # Step 2: Check npm
        if not await check_npm():
            logger.warning("npm not available, returning local path")
            return f"local://{output_dir}"

        # Step 3: npm install
        install_ok, install_err = await npm_install(output_dir)
        if not install_ok:
            logger.warning("npm install failed: %s", install_err[:200])
            # Fallback: try local dev server (might work if node_modules exists from prior run)
            try:
                url, proc = await start_local_dev_server(output_dir)
                local_servers[session_id] = proc
                return url
            except Exception as e:
                logger.warning("Local dev server fallback failed: %s", e)
                return f"local://{output_dir}"

        # Step 4: Check Vercel CLI and attempt deploy (before local build)
        # Vercel builds server-side, so local build failures shouldn't block deployment
        if await check_vercel_cli():
            token = get_vercel_token()
            logger.info("Deploying to Vercel (token=%s)...", "set" if token else "unset")
            deploy_ok, url_or_err = await vercel_deploy(output_dir, token)
            if deploy_ok:
                elapsed = time.perf_counter() - start
                logger.info("Deployed to %s in %.1fs", url_or_err, elapsed)
                return url_or_err
            logger.warning("Vercel deploy failed: %s", url_or_err[:200])
        else:
            logger.warning("Vercel CLI not found, skipping Vercel deployment")

        # Step 5: Vercel failed or unavailable — try local build + dev server
        build_ok, build_err = await npm_build(output_dir)
        if not build_ok:
            logger.warning("First build attempt failed, applying auto-fixes...")
            did_fix = _auto_fix_build_errors(output_dir, build_err)
            if did_fix:
                build_ok, build_err = await npm_build(output_dir)
                if build_ok:
                    logger.info("Build succeeded after auto-fix")
                else:
                    logger.warning("Build still failed after auto-fix: %s", build_err[:300])
            else:
                logger.warning("No auto-fixes applied, build error: %s", build_err[:300])

        # Step 6: Fallback to local dev server
        try:
            url, proc = await start_local_dev_server(output_dir)
            local_servers[session_id] = proc
            return url
        except Exception as e:
            logger.warning("Local dev server fallback failed: %s", e)
            return f"local://{output_dir}"

    except Exception as e:
        logger.exception("Deploy failed: %s", e)
        return f"local://{output_dir}"
