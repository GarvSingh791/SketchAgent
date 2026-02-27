"""SketchAgent shared schemas — SINGLE SOURCE OF TRUTH for all agent contracts."""
from __future__ import annotations

import uuid
from enum import Enum
from typing import Optional

from pydantic import BaseModel, Field


class ComponentType(str, Enum):
    """All UI component types from the vision analysis JSON contract."""

    TEXT_HEADING = "text_heading"
    TEXT_PARAGRAPH = "text_paragraph"
    TEXT_LABEL = "text_label"
    INPUT_TEXT = "input_text"
    INPUT_EMAIL = "input_email"
    INPUT_PASSWORD = "input_password"
    INPUT_NUMBER = "input_number"
    BUTTON_PRIMARY = "button_primary"
    BUTTON_SECONDARY = "button_secondary"
    BUTTON_ICON = "button_icon"
    IMAGE_PLACEHOLDER = "image_placeholder"
    AVATAR = "avatar"
    CARD = "card"
    CONTAINER = "container"
    SECTION = "section"
    NAVBAR = "navbar"
    SIDEBAR = "sidebar"
    FOOTER = "footer"
    TABLE = "table"
    LIST = "list"
    GRID = "grid"
    CHECKBOX = "checkbox"
    RADIO = "radio"
    TOGGLE = "toggle"
    DROPDOWN = "dropdown"
    LINK = "link"
    DIVIDER = "divider"
    ICON = "icon"
    CHART_BAR = "chart_bar"
    CHART_LINE = "chart_line"
    CHART_PIE = "chart_pie"
    MODAL = "modal"
    TOAST = "toast"
    BADGE = "badge"
    TAB_GROUP = "tab_group"


class Position(BaseModel):
    """Relative position in the layout grid (12-column)."""

    row: int = 0
    col: int = 0
    width: int = 12
    height: int = 1


class ComponentProperties(BaseModel):
    """Component-specific properties."""

    placeholder: Optional[str] = None
    required: Optional[bool] = None
    variant: Optional[str] = None
    items: Optional[list[str]] = None


class UIComponent(BaseModel):
    """A single UI component identified in the wireframe sketch."""

    id: str = Field(default_factory=lambda: f"comp_{uuid.uuid4().hex[:8]}")
    type: ComponentType = ComponentType.CONTAINER
    label: str = ""
    position: Position = Field(default_factory=Position)
    properties: ComponentProperties = Field(default_factory=ComponentProperties)
    children: list[str] = Field(default_factory=list)


class LayoutSection(BaseModel):
    """A named section in the layout containing component IDs."""

    name: str = ""
    component_ids: list[str] = Field(default_factory=list)


class Layout(BaseModel):
    """Overall page layout structure."""

    type: str = "single_column"
    sections: list[LayoutSection] = Field(default_factory=list)


class VisionMetadata(BaseModel):
    """Metadata from the vision analysis."""

    estimated_complexity: str = "moderate"
    detected_text_labels: list[str] = Field(default_factory=list)
    color_hints: list[str] = Field(default_factory=list)
    confidence_score: float = 0.8


class VisionAnalysis(BaseModel):
    """Output of the Vision Agent — structured representation of a hand-drawn wireframe."""

    sketch_id: str = Field(default_factory=lambda: str(uuid.uuid4()))
    page_title: str = "Untitled Page"
    page_type: str = "custom"
    components: list[UIComponent] = Field(default_factory=list)
    layout: Layout = Field(default_factory=Layout)
    metadata: VisionMetadata = Field(default_factory=VisionMetadata)


# --- Architecture Spec ---


class ComponentProp(BaseModel):
    """A prop definition for an architecture component."""

    name: str = ""
    type: str = "string"
    required: bool = False


class ComponentState(BaseModel):
    """A state variable for an architecture component."""

    name: str = ""
    type: str = "string"
    initial_value: str = ""


class ArchComponent(BaseModel):
    """Reusable component definition in the architecture spec."""

    name: str = ""
    file_path: str = ""
    props: list[ComponentProp] = Field(default_factory=list)
    state: list[ComponentState] = Field(default_factory=list)
    event_handlers: list[str] = Field(default_factory=list)
    description: str = ""
    children: list[str] = Field(default_factory=list)


class PageSpec(BaseModel):
    """Page/route definition in the architecture spec."""

    route: str = "/"
    name: str = ""
    title: str = ""
    meta_description: str = ""
    layout: str = "default"
    component_refs: list[str] = Field(default_factory=list)
    data_requirements: list[str] = Field(default_factory=list)


class DataField(BaseModel):
    """A field in a data entity."""

    name: str = ""
    type: str = "string"
    required: bool = False
    validation: Optional[str] = None


class DataEntity(BaseModel):
    """Data entity definition for the application."""

    name: str = ""
    fields: list[DataField] = Field(default_factory=list)


class APIRoute(BaseModel):
    """API endpoint definition."""

    path: str = ""
    method: str = "GET"
    description: str = ""
    request_body: Optional[str] = None
    response_type: Optional[str] = None


class StylingSpec(BaseModel):
    """Styling configuration for the generated app."""

    theme: str = "light"
    primary_color: str = "#3b82f6"
    secondary_color: str = "#64748b"
    accent_color: str = "#f59e0b"
    background_color: str = "#ffffff"
    text_color: str = "#0f172a"
    font_family: str = "Inter, sans-serif"
    border_radius: str = "0.5rem"


class GenerationHints(BaseModel):
    """Hints for the Code Generator agent."""

    use_server_components: bool = False
    include_loading_states: bool = True
    include_error_boundaries: bool = False
    include_form_validation: bool = True
    include_responsive_design: bool = True
    framework: str = "nextjs-15"
    styling: str = "tailwind-css"
    typescript: bool = True
    form_validation: str = "zod"
    state_management: str = "react-hooks"
    icon_library: str = "lucide-react"
    additional_dependencies: list[str] = Field(default_factory=list)


class ArchitectureSpec(BaseModel):
    """Output of the Architect Agent — full application architecture derived from vision analysis."""

    spec_id: str = ""
    app_name: str = "generated-app"
    app_description: str = ""
    pages: list[PageSpec] = Field(default_factory=list)
    components: list[ArchComponent] = Field(default_factory=list)
    data_model: list[DataEntity] = Field(default_factory=list)
    api_routes: list[APIRoute] = Field(default_factory=list)
    styling: StylingSpec = Field(default_factory=StylingSpec)
    generation_hints: GenerationHints = Field(default_factory=GenerationHints)


# --- Generated Project ---


class GeneratedFile(BaseModel):
    """A single generated file in the project."""

    path: str = ""
    content: str = ""
    language: str = "typescript"


class GeneratedProject(BaseModel):
    """Output of the Generator Agent — complete generated project."""

    project_id: str = Field(default_factory=lambda: str(uuid.uuid4()))
    files: list[GeneratedFile] = Field(default_factory=list)
    dependencies: dict[str, str] = Field(default_factory=dict)
    setup_commands: list[str] = Field(default_factory=list)


# --- Pipeline State (for LangGraph) ---


class PipelineState(BaseModel):
    """Pipeline state model (Pydantic version for serialization)."""

    session_id: str = Field(default_factory=lambda: str(uuid.uuid4()))
    image_base64: str = ""
    vision_result: Optional[VisionAnalysis] = None
    architecture_spec: Optional[ArchitectureSpec] = None
    generated_project: Optional[GeneratedProject] = None
    deployment_url: Optional[str] = None
    current_step: str = "pending"
    error: Optional[str] = None
    progress_messages: list[str] = Field(default_factory=list)
