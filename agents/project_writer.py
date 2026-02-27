"""Project writer — write GeneratedProject to disk and create ZIP archives."""

from __future__ import annotations

import os
import shutil
import zipfile
from pathlib import Path

from agents.schemas import GeneratedProject


def write_project_to_disk(project: GeneratedProject, output_dir: str) -> str:
    """Write all generated files to the output directory.

    - Creates output_dir if it doesn't exist
    - If output_dir already exists, clears it first (clean slate)
    - Creates all subdirectories as needed
    - Writes each file with UTF-8 encoding

    Returns:
        The absolute path to the output directory
    """
    output_path = Path(output_dir).resolve()
    if output_path.exists():
        shutil.rmtree(output_path)
    output_path.mkdir(parents=True, exist_ok=True)

    for f in project.files:
        file_path = output_path / f.path.replace("\\", "/")
        file_path.parent.mkdir(parents=True, exist_ok=True)
        file_path.write_text(f.content, encoding="utf-8")

    return str(output_path)


def create_project_zip(output_dir: str, zip_path: str) -> str:
    """Create a ZIP archive of the generated project.

    Useful for download endpoint and deployment.

    Returns:
        The absolute path to the ZIP file
    """
    output_path = Path(output_dir).resolve()
    zip_path_resolved = Path(zip_path).resolve()
    if not zip_path_resolved.suffix:
        zip_path_resolved = zip_path_resolved.with_suffix(".zip")

    with zipfile.ZipFile(zip_path_resolved, "w", zipfile.ZIP_DEFLATED) as zf:
        for root, _dirs, files in os.walk(output_path):
            for name in files:
                full_path = Path(root) / name
                arcname = full_path.relative_to(output_path)
                zf.write(full_path, arcname)

    return str(zip_path_resolved)
