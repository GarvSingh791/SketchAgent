"""SketchAgent FastAPI server — pipeline API and WebSocket endpoints."""
import asyncio
import base64
import json
import os
import tempfile
import uuid

from dotenv import load_dotenv

load_dotenv()

from fastapi import FastAPI, File, HTTPException, UploadFile, WebSocket
from starlette.background import BackgroundTask
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import FileResponse
from pydantic import BaseModel

from agents.deploy_utils import local_servers
from agents.image_utils import resize_if_needed, validate_image
from agents.orchestrator import (
    build_pipeline,
    run_pipeline as orchestrator_run_pipeline,
    _vision_node,
    _architect_node,
    _generator_node,
    _deploy_node,
)
from agents.project_writer import create_project_zip, write_project_to_disk
from agents.schemas import GeneratedProject
from api.websocket import manager as ws_manager

app = FastAPI(title="SketchAgent", version="0.1.0")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

sessions: dict[str, dict] = {}

OUTPUT_BASE = os.path.join(os.path.dirname(os.path.dirname(__file__)), "output")


class GenerateSyncRequest(BaseModel):
    """Request body for synchronous generate endpoint."""

    image_base64: str


MAX_WS_PAYLOAD_BYTES = 1_000_000  # 1 MB


def _prepare_ws_payload(state: dict) -> dict:
    """Build WS 'complete' payload, keeping it under the size limit.

    If the full state (with file contents) exceeds 1 MB, send only file paths
    so the dashboard uses the REST /status endpoint for full content.
    """
    payload = {k: v for k, v in state.items() if k != "image_base64"}
    try:
        size = len(json.dumps(payload, default=str))
    except (TypeError, ValueError):
        size = 0

    if size > MAX_WS_PAYLOAD_BYTES:
        # Strip file content to reduce payload — keep paths only
        project = payload.get("generated_project")
        if project and isinstance(project, dict):
            files = project.get("files", [])
            slim_files = [{"path": f.get("path", ""), "content": "", "language": f.get("language", "")} for f in files]
            payload["generated_project"] = {**project, "files": slim_files}
            payload["_files_stripped"] = True
    return payload


async def run_pipeline(session_id: str, image_base64: str) -> None:
    """Run the pipeline in the background and update session state.

    Calls orchestrator node functions directly (bypasses LangGraph ainvoke
    which hangs on some event-loop configurations).
    """
    import traceback

    print(f"[PIPELINE] Starting pipeline for session {session_id}")
    state = {
        "session_id": session_id,
        "image_base64": image_base64,
        "vision_result": None,
        "architecture_spec": None,
        "generated_project": None,
        "deployment_url": None,
        "current_step": "pending",
        "error": None,
    }
    sessions[session_id] = state

    try:
        nodes = [
            ("vision", _vision_node),
            ("architect", _architect_node),
            ("generator", _generator_node),
            ("deploy", _deploy_node),
        ]
        for name, node_fn in nodes:
            print(f"[PIPELINE] Running {name} for {session_id}")
            updates = await node_fn(state)
            state.update(updates)
            sessions[session_id] = dict(state)
            print(
                f"[PIPELINE] {name} done — step={state.get('current_step')}, "
                f"error={state.get('error')}"
            )
            if state.get("current_step") == "error":
                print(f"[PIPELINE] Stopping early due to error: {state.get('error')}")
                break

        # deploy node already sets current_step='complete', ensure it
        if state.get("current_step") != "error":
            state["current_step"] = "complete"
            sessions[session_id] = dict(state)

        print(f"[PIPELINE] Pipeline completed for {session_id}")

        project_data = state.get("generated_project")
        if project_data:
            try:
                project_dir = os.path.join(OUTPUT_BASE, session_id)
                # Only write if deployer hasn't already written files
                if not os.path.isfile(os.path.join(project_dir, "package.json")):
                    os.makedirs(OUTPUT_BASE, exist_ok=True)
                    project = GeneratedProject.model_validate(project_data)
                    write_project_to_disk(project, project_dir)
            except Exception as write_err:
                sessions[session_id]["write_error"] = str(write_err)

        await ws_manager.send_update(
            session_id, "complete", "done",
            result=_prepare_ws_payload(state),
        )
    except Exception as e:
        print(f"[PIPELINE] Pipeline FAILED for {session_id}: {e}")
        traceback.print_exc()
        sessions[session_id]["error"] = str(e)
        sessions[session_id]["current_step"] = "error"
        await ws_manager.send_update(session_id, "error", "failed", result={"error": str(e)})
    finally:
        await ws_manager.disconnect(session_id)


@app.get("/health")
async def health() -> dict:
    """Health check endpoint."""
    return {"status": "ok", "service": "sketchagent"}


@app.get("/logs/{session_id}")
async def get_logs(session_id: str) -> dict:
    """Get pipeline execution logs for debugging."""
    from agents.pipeline_logger import get_pipeline_log

    return {"session_id": session_id, "logs": get_pipeline_log(session_id)}


ALLOWED_EXTENSIONS = {".png", ".jpg", ".jpeg", ".webp"}


def _is_valid_image_upload(file: UploadFile) -> bool:
    """Check if uploaded file is a valid image."""
    content_type = (file.content_type or "").lower()
    if content_type.startswith("image/"):
        return True
    filename = (file.filename or "").lower()
    return any(filename.endswith(ext) for ext in ALLOWED_EXTENSIONS)


@app.post("/generate")
async def generate(file: UploadFile = File(...)) -> dict:
    """Accept file upload, start pipeline in background, return session ID."""
    if not _is_valid_image_upload(file):
        raise HTTPException(
            status_code=400,
            detail="Invalid file type. Use PNG, JPEG, or WEBP image.",
        )

    content = await file.read()
    if not validate_image(content):
        raise HTTPException(
            status_code=400,
            detail="Invalid or corrupted image file.",
        )

    content = resize_if_needed(content, max_dimension=2048)
    image_base64 = base64.b64encode(content).decode("utf-8")

    session_id = str(uuid.uuid4())
    task = asyncio.create_task(run_pipeline(session_id, image_base64))
    # Ensure any exception in the background task is logged
    task.add_done_callback(
        lambda t: print(f"Pipeline task for {session_id} failed: {t.exception()}")
        if t.exception() else None
    )

    return {"session_id": session_id, "status": "started"}


@app.get("/status/{session_id}")
async def status(session_id: str) -> dict:
    """Return current pipeline state for the given session."""
    if session_id not in sessions:
        raise HTTPException(status_code=404, detail="Session not found")
    data = dict(sessions[session_id])
    step = data.get("current_step", "pending")
    data["is_complete"] = step == "complete"
    if data.get("generated_project"):
        data["files"] = [f["path"] for f in data["generated_project"].get("files", [])]
        data["download_url"] = f"/download/{session_id}"
    return data


@app.post("/generate-sync")
async def generate_sync(request: GenerateSyncRequest) -> dict:
    """Synchronous generate for MCP — accepts JSON with image_base64, returns full result."""
    result = await orchestrator_run_pipeline(request.image_base64)
    session_id = result["session_id"]
    sessions[session_id] = result
    project_data = result.get("generated_project")
    if project_data:
        try:
            os.makedirs(OUTPUT_BASE, exist_ok=True)
            project = GeneratedProject.model_validate(project_data)
            write_project_to_disk(project, os.path.join(OUTPUT_BASE, session_id))
        except Exception:
            pass
    return result


@app.get("/download/{session_id}")
async def download(session_id: str) -> FileResponse:
    """Return the generated project as a ZIP file."""
    if session_id not in sessions:
        raise HTTPException(status_code=404, detail="Session not found")
    project_data = sessions[session_id].get("generated_project")
    if not project_data:
        raise HTTPException(
            status_code=404,
            detail="No generated project for this session",
        )
    output_dir = os.path.join(OUTPUT_BASE, session_id)
    if not os.path.isdir(output_dir):
        raise HTTPException(
            status_code=404,
            detail="Project files not found on disk",
        )
    with tempfile.NamedTemporaryFile(suffix=".zip", delete=False) as tmp:
        zip_path = create_project_zip(output_dir, tmp.name)
    return FileResponse(
        zip_path,
        media_type="application/zip",
        filename=f"sketchagent-{session_id}.zip",
        background=BackgroundTask(
            lambda p=zip_path: os.unlink(p) if os.path.exists(p) else None
        ),
    )


@app.on_event("shutdown")
async def cleanup_local_servers() -> None:
    """Kill any local dev servers started by the deployer."""
    for sid, proc in list(local_servers.items()):
        try:
            proc.terminate()
            await asyncio.wait_for(proc.wait(), timeout=5)
        except Exception:
            proc.kill()
    local_servers.clear()


@app.websocket("/ws/{session_id}")
async def websocket_endpoint(websocket: WebSocket, session_id: str) -> None:
    """WebSocket endpoint for real-time pipeline progress updates."""
    await ws_manager.connect(session_id, websocket)
    try:
        while True:
            await websocket.receive_text()
    except Exception:
        pass
    finally:
        await ws_manager.disconnect(session_id)
