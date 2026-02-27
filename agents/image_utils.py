"""Image preprocessing utilities for wireframe analysis."""
from __future__ import annotations

import base64
import io
import re
from typing import Tuple

from PIL import Image


def decode_base64_image(image_base64: str) -> Tuple[bytes, str]:
    """Decode base64 string to bytes and detect mime type.

    Handles both raw base64 and data URI format (data:image/png;base64,...).
    Returns (image_bytes, mime_type).
    """
    data_uri_match = re.match(r"^data:image/(\w+);base64,(.+)$", image_base64, re.DOTALL)
    if data_uri_match:
        mime_subtype = data_uri_match.group(1).lower()
        b64_data = data_uri_match.group(2)
        mime_map = {"png": "image/png", "jpeg": "image/jpeg", "jpg": "image/jpeg", "webp": "image/webp"}
        mime_type = mime_map.get(mime_subtype, f"image/{mime_subtype}")
    else:
        b64_data = image_base64
        mime_type = "image/png"

    image_bytes = base64.b64decode(b64_data)

    if data_uri_match:
        return image_bytes, mime_type

    if image_bytes[:8] == b"\x89PNG\r\n\x1a\n":
        return image_bytes, "image/png"
    if image_bytes[:3] == b"\xff\xd8\xff":
        return image_bytes, "image/jpeg"
    if image_bytes[:4] == b"RIFF" and image_bytes[8:12] == b"WEBP":
        return image_bytes, "image/webp"

    return image_bytes, mime_type


def resize_if_needed(image_bytes: bytes, max_dimension: int = 2048) -> bytes:
    """Resize image if either dimension exceeds max_dimension.

    Gemini has input limits. Large images waste tokens and slow down processing.
    Preserve aspect ratio. Use Pillow (PIL).
    Returns resized image bytes in original format.
    """
    img = Image.open(io.BytesIO(image_bytes)).convert("RGB")

    width, height = img.size
    if max(width, height) <= max_dimension:
        return image_bytes

    if width > height:
        new_width = max_dimension
        new_height = int(height * max_dimension / width)
    else:
        new_height = max_dimension
        new_width = int(width * max_dimension / height)

    resized = img.resize((new_width, new_height), Image.Resampling.LANCZOS)

    output = io.BytesIO()
    is_png = image_bytes[:8] == b"\x89PNG\r\n\x1a\n"
    resized.save(output, format="PNG" if is_png else "JPEG", quality=85)
    return output.getvalue()


def validate_image(image_bytes: bytes) -> bool:
    """Check that image_bytes is a valid image (PNG, JPEG, WEBP).

    Use Pillow to try opening. Return False if corrupt or unsupported format.
    """
    try:
        img = Image.open(io.BytesIO(image_bytes))
        img.verify()
        return True
    except Exception:
        return False
