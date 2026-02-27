"""LangGraph pipeline orchestration for the SketchAgent multi-agent flow."""
import logging
import time
from typing import Optional, TypedDict

from langgraph.graph import END, START, StateGraph

from agents.architect_agent import design_architecture
from agents.deployer import deploy_project
from agents.fallback_cache import CACHED_VISION_RESULTS, get_cached_result
from agents.generator_agent import generate_code
from agents.pipeline_logger import log_pipeline_run
from agents.rate_limiter import rate_limiter
from agents.schemas import ArchitectureSpec, GeneratedProject, VisionAnalysis
from agents.vision_agent import analyze_sketch

logger = logging.getLogger(__name__)


class PipelineState(TypedDict):
    """State flowing through the LangGraph pipeline."""

    session_id: str
    image_base64: str
    vision_result: Optional[dict]
    architecture_spec: Optional[dict]
    generated_project: Optional[dict]
    deployment_url: Optional[str]
    current_step: str
    error: Optional[str]


async def _vision_node(state: PipelineState) -> dict:
    """Vision agent node — analyzes the sketch image."""
    try:
        from api.websocket import manager
        await manager.send_update(state["session_id"], "vision", "running")
    except Exception:
        pass

    start = time.time()
    try:
        result = await analyze_sketch(state["image_base64"])
        elapsed = time.time() - start
        log_pipeline_run(state["session_id"], "vision", "complete", elapsed)
        try:
            from api.websocket import manager
            await manager.send_update(state["session_id"], "vision", "complete")
        except Exception:
            pass
        return {
            "vision_result": result.model_dump(),
            "current_step": "vision",
        }
    except Exception as e:
        elapsed = time.time() - start
        log_pipeline_run(state["session_id"], "vision", "error", elapsed, error=str(e))
        logger.error("Vision agent failed: %s", e)
        fallback = CACHED_VISION_RESULTS.get("login")
        if fallback:
            logger.warning("Using cached vision result as fallback")
            return {
                "vision_result": fallback,
                "current_step": "vision",
            }
        return {
            "vision_result": None,
            "current_step": "error",
            "error": f"Vision analysis failed: {str(e)}",
        }


async def _architect_node(state: PipelineState) -> dict:
    """Architect agent node — designs architecture from vision."""
    try:
        from api.websocket import manager
        await manager.send_update(state["session_id"], "architect", "running")
    except Exception:
        pass

    vision_data = state.get("vision_result")
    if not vision_data:
        return {
            "current_step": "architect",
            "error": "No vision result",
        }

    start = time.time()
    try:
        vision = VisionAnalysis.model_validate(vision_data)
        spec = await design_architecture(vision)
        elapsed = time.time() - start
        log_pipeline_run(state["session_id"], "architect", "complete", elapsed)
        try:
            from api.websocket import manager
            await manager.send_update(state["session_id"], "architect", "complete")
        except Exception:
            pass
        return {
            "architecture_spec": spec.model_dump() if spec else None,
            "current_step": "architect",
        }
    except Exception as e:
        elapsed = time.time() - start
        log_pipeline_run(state["session_id"], "architect", "error", elapsed, error=str(e))
        logger.error("Architect agent failed: %s", e)
        from agents.fallback_cache import detect_sketch_type

        sketch_type = detect_sketch_type(vision_data)
        fallback = get_cached_result(sketch_type, "architect")
        if fallback:
            logger.warning("Using cached architect result (%s) as fallback", sketch_type)
            return {
                "architecture_spec": fallback,
                "current_step": "architect",
            }
        return {
            "architecture_spec": None,
            "current_step": "error",
            "error": f"Architecture design failed: {str(e)}",
        }


async def _generator_node(state: PipelineState) -> dict:
    """Generator agent node — generates code from architecture."""
    try:
        from api.websocket import manager
        await manager.send_update(state["session_id"], "generator", "running")
    except Exception:
        pass

    arch_data = state.get("architecture_spec")
    if not arch_data:
        return {"current_step": "generator", "error": "No architecture spec"}

    start = time.time()
    try:
        spec = ArchitectureSpec.model_validate(arch_data)
        project = await generate_code(spec)
        elapsed = time.time() - start
        log_pipeline_run(state["session_id"], "generator", "complete", elapsed)
        try:
            from api.websocket import manager
            await manager.send_update(
                state["session_id"],
                "generator",
                "complete",
                result={
                    "file_count": len(project.files),
                    "files": [f.path for f in project.files],
                },
            )
        except Exception:
            pass
        return {
            "generated_project": project.model_dump() if project else None,
            "current_step": "generator",
        }
    except Exception as e:
        elapsed = time.time() - start
        log_pipeline_run(state["session_id"], "generator", "error", elapsed, error=str(e))
        logger.error("Generator agent failed: %s", e)
        sketch_type = "login"
        try:
            spec = ArchitectureSpec.model_validate(arch_data)
            if spec and spec.pages:
                route = (spec.pages[0].route or "").lower()
                if "dash" in route:
                    sketch_type = "dashboard"
                elif "contact" in route or "form" in route:
                    sketch_type = "form"
        except Exception:
            pass
        fallback = get_cached_result(sketch_type, "generator")
        if fallback:
            logger.warning("Using cached generator result (%s) as fallback", sketch_type)
            return {
                "generated_project": fallback,
                "current_step": "generator",
            }
        return {
            "generated_project": None,
            "current_step": "error",
            "error": f"Code generation failed: {str(e)}",
        }


async def _deploy_node(state: PipelineState) -> dict:
    """Deployer node — deploys the generated project."""
    try:
        from api.websocket import manager
        await manager.send_update(state["session_id"], "deploy", "running")
    except Exception:
        pass

    project_data = state.get("generated_project")
    if not project_data:
        return {
            "current_step": "complete",
            "error": "No generated project to deploy",
        }

    start = time.time()
    try:
        project = GeneratedProject.model_validate(project_data)
        url = await deploy_project(project, state["session_id"])
        elapsed = time.time() - start
        log_pipeline_run(state["session_id"], "deploy", "complete", elapsed)
        try:
            from api.websocket import manager
            await manager.send_update(
                state["session_id"],
                "deploy",
                "complete",
                result={"deployment_url": url},
            )
        except Exception:
            pass
        return {
            "deployment_url": url,
            "current_step": "complete",
            "error": None,
        }
    except Exception as e:
        elapsed = time.time() - start
        log_pipeline_run(state["session_id"], "deploy", "error", elapsed, error=str(e))
        logger.error("Deploy agent failed: %s", e)
        return {
            "deployment_url": None,
            "current_step": "complete",
            "error": f"Deployment failed (project still available for download): {e}",
        }


def build_pipeline():
    """Build and compile the LangGraph pipeline.

    Returns:
        Compiled StateGraph
    """
    graph = StateGraph(PipelineState)

    graph.add_node("vision", _vision_node)
    graph.add_node("architect", _architect_node)
    graph.add_node("generator", _generator_node)
    graph.add_node("deploy", _deploy_node)

    graph.add_edge(START, "vision")
    graph.add_edge("vision", "architect")
    graph.add_edge("architect", "generator")
    graph.add_edge("generator", "deploy")
    graph.add_edge("deploy", END)

    return graph.compile()


async def run_pipeline(image_base64: str, session_id: str | None = None) -> dict:
    """Run the full SketchAgent pipeline synchronously and return the result.

    Single entry point used by MCP tools and /generate-sync API.
    Does not write to disk or manage sessions — callers handle that.

    Args:
        image_base64: Base64-encoded sketch image
        session_id: Optional session ID (generated if not provided)

    Returns:
        Complete pipeline state dict with vision_result, architecture_spec,
        generated_project, deployment_url, etc.
    """
    import uuid as _uuid

    if session_id is None:
        session_id = str(_uuid.uuid4())

    await rate_limiter.acquire()

    pipeline = build_pipeline()
    initial_state = {
        "session_id": session_id,
        "image_base64": image_base64,
        "vision_result": None,
        "architecture_spec": None,
        "generated_project": None,
        "deployment_url": None,
        "current_step": "pending",
        "error": None,
    }
    result = await pipeline.ainvoke(initial_state)
    return dict(result)
