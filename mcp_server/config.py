"""Configuration for the SketchAgent MCP server."""

from pathlib import Path

# Server metadata
SERVER_NAME = "sketchagent"
SERVER_VERSION = "1.0.0"
SERVER_DESCRIPTION = "Transform hand-drawn wireframes into deployed Next.js applications"

# Pipeline configuration
DEFAULT_OUTPUT_DIR = str(
    Path(__file__).resolve().parent.parent / "output"
)
MAX_IMAGE_SIZE_MB = 10
SUPPORTED_EXTENSIONS = {".png", ".jpg", ".jpeg", ".webp"}

# Whether to attempt Vercel deployment in MCP mode
ENABLE_DEPLOYMENT = True
