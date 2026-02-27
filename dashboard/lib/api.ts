/**
 * API client for the SketchAgent backend.
 * All API calls go through this module — no raw fetch in components.
 */

import type { StatusResponse, WebSocketMessage } from "./types";

const API_BASE =
  (typeof process !== "undefined" &&
    process.env?.NEXT_PUBLIC_API_URL) ||
  "http://localhost:8000";

const WS_BASE = API_BASE.replace(/^http/, "ws");

/**
 * Upload a sketch image and start the pipeline.
 * POST multipart/form-data to /generate.
 * @returns Session ID and status
 */
export async function uploadSketch(
  file: File
): Promise<{ session_id: string; status: string }> {
  const formData = new FormData();
  formData.append("file", file);

  const res = await fetch(`${API_BASE}/generate`, {
    method: "POST",
    body: formData,
  });

  if (!res.ok) {
    const err = await res.json().catch(() => ({ detail: res.statusText }));
    throw new Error(
      typeof err.detail === "string" ? err.detail : JSON.stringify(err.detail)
    );
  }

  return res.json();
}

/**
 * Get current pipeline state for a session.
 * GET /status/{sessionId}
 */
export async function getStatus(sessionId: string): Promise<StatusResponse> {
  const res = await fetch(`${API_BASE}/status/${sessionId}`);

  if (!res.ok) {
    if (res.status === 404) {
      throw new Error("Session not found");
    }
    const err = await res.json().catch(() => ({ detail: res.statusText }));
    throw new Error(
      typeof err.detail === "string" ? err.detail : JSON.stringify(err.detail)
    );
  }

  return res.json();
}

export interface WebSocketConnection {
  close: () => void;
}

/**
 * Connect to the WebSocket for real-time pipeline updates.
 * Auto-reconnects once on close with 2s delay.
 * @returns Object with close() to disconnect
 */
export function connectWebSocket(
  sessionId: string,
  onMessage: (data: WebSocketMessage) => void,
  onError?: (error: Event) => void,
  onClose?: () => void
): WebSocketConnection {
  const url = `${WS_BASE}/ws/${sessionId}`;
  let currentWs: WebSocket | null = null;
  let hasReconnected = false;
  let timeoutId: ReturnType<typeof setTimeout> | null = null;

  const connect = () => {
    currentWs = new WebSocket(url);

    currentWs.onmessage = (event) => {
      try {
        const data = JSON.parse(event.data) as WebSocketMessage;
        onMessage(data);
      } catch {
        // Ignore malformed messages
      }
    };

    currentWs.onerror = (event) => {
      onError?.(event);
    };

    currentWs.onclose = () => {
      currentWs = null;
      if (!hasReconnected) {
        hasReconnected = true;
        timeoutId = setTimeout(connect, 2000);
      } else {
        onClose?.();
      }
    };
  };

  connect();

  return {
    close: () => {
      if (timeoutId) {
        clearTimeout(timeoutId);
        timeoutId = null;
      }
      if (currentWs) {
        currentWs.close();
        currentWs = null;
      }
      hasReconnected = true; // Prevent reconnect after explicit close
    },
  };
}

/**
 * Get the download URL for the generated project ZIP.
 */
export function getDownloadUrl(sessionId: string): string {
  return `${API_BASE}/download/${sessionId}`;
}
