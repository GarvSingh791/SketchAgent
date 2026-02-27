"""Per-session JSONL pipeline logger for debugging during the hackathon."""

import json
import os
from datetime import datetime

LOG_DIR = "logs"


def log_pipeline_run(
    session_id: str,
    stage: str,
    status: str,
    duration_seconds: float,
    token_count: int | None = None,
    error: str | None = None,
) -> None:
    """Append a log entry for a pipeline stage.

    Writes to logs/{session_id}.jsonl — one JSON line per stage.
    Useful for debugging and cost tracking during the hackathon.
    """
    os.makedirs(LOG_DIR, exist_ok=True)
    entry = {
        "timestamp": datetime.now().isoformat(),
        "session_id": session_id,
        "stage": stage,
        "status": status,
        "duration_seconds": round(duration_seconds, 2),
        "token_count": token_count,
        "error": error,
    }
    with open(os.path.join(LOG_DIR, f"{session_id}.jsonl"), "a") as f:
        f.write(json.dumps(entry) + "\n")


def get_pipeline_log(session_id: str) -> list[dict]:
    """Read all log entries for a pipeline run."""
    log_file = os.path.join(LOG_DIR, f"{session_id}.jsonl")
    if not os.path.exists(log_file):
        return []
    with open(log_file) as f:
        return [json.loads(line) for line in f if line.strip()]
