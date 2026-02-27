"""WebSocket connection manager for real-time pipeline progress streaming."""
import logging
from typing import Any, Optional

from fastapi import WebSocket

logger = logging.getLogger(__name__)


class ConnectionManager:
    """Manages WebSocket connections per session for progress updates."""

    def __init__(self) -> None:
        self.active_connections: dict[str, WebSocket] = {}

    async def connect(self, session_id: str, websocket: WebSocket) -> None:
        """Accept and store a WebSocket connection for the given session."""
        await websocket.accept()
        self.active_connections[session_id] = websocket
        logger.info("WebSocket connected for session %s", session_id)

    async def send_update(
        self,
        session_id: str,
        step: str,
        status: str,
        result: Optional[dict[str, Any]] = None,
    ) -> None:
        """Send a JSON update to the session's WebSocket. Silently catch errors."""
        try:
            ws = self.active_connections.get(session_id)
            if ws is None:
                return
            payload = {"step": step, "status": status}
            if result is not None:
                payload["result"] = result
            await ws.send_json(payload)
        except Exception as e:
            logger.debug("WebSocket send failed for session %s: %s", session_id, e)

    async def disconnect(self, session_id: str) -> None:
        """Remove the WebSocket connection for the given session."""
        self.active_connections.pop(session_id, None)
        logger.info("WebSocket disconnected for session %s", session_id)


manager = ConnectionManager()
