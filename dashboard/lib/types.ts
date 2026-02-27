/**
 * Frontend TypeScript types mirroring the backend API and WebSocket contracts.
 */

/** WebSocket message format sent by the backend during pipeline execution. */
export interface WebSocketMessage {
  step: "vision" | "architect" | "generator" | "deploy" | "complete" | "error";
  status: "running" | "complete" | "done" | "failed" | "pending";
  result?: Record<string, unknown> | null;
}

/** Response from GET /status/{session_id} */
export interface StatusResponse {
  session_id: string;
  image_base64?: string;
  vision_result: VisionResult | null;
  architecture_spec: ArchitectResult | null;
  generated_project: GeneratedProjectResult | null;
  deployment_url: string | null;
  current_step: string;
  error: string | null;
  is_complete: boolean;
  files?: string[];
  download_url?: string;
  progress_messages?: string[];
  write_error?: string;
}

/** Vision agent output — components and layout from sketch analysis. */
export interface VisionResult {
  sketch_id?: string;
  page_title?: string;
  page_type?: string;
  components: VisionComponent[];
  layout: VisionLayout;
  metadata: VisionMetadata;
}

export interface VisionComponent {
  id: string;
  type: string;
  label: string;
  position?: { row: number; col: number; width: number; height: number };
  properties?: Record<string, unknown>;
  children?: string[];
}

export interface VisionLayout {
  type?: string;
  sections?: { name: string; component_ids: string[] }[];
}

export interface VisionMetadata {
  estimated_complexity?: string;
  detected_text_labels?: string[];
  color_hints?: string[];
  confidence_score?: number;
}

/** Architect agent output — application structure and styling. */
export interface ArchitectResult {
  spec_id?: string;
  app_name?: string;
  app_description?: string;
  pages: PageSpec[];
  components: ArchComponent[];
  data_model?: DataEntity[];
  api_routes?: APIRoute[];
  styling: StylingSpec;
  generation_hints?: GenerationHints;
}

export interface PageSpec {
  route: string;
  name?: string;
  title?: string;
  meta_description?: string;
  layout?: string;
  component_refs?: string[];
  data_requirements?: string[];
}

export interface ArchComponent {
  name: string;
  file_path?: string;
  props?: ComponentProp[];
  state?: ComponentState[];
  event_handlers?: string[];
  description?: string;
  children?: string[];
}

export interface ComponentProp {
  name: string;
  type: string;
  required?: boolean;
}

export interface ComponentState {
  name: string;
  type: string;
  initial_value?: string;
}

export interface DataEntity {
  name: string;
  fields?: DataField[];
}

export interface DataField {
  name: string;
  type: string;
  required?: boolean;
  validation?: string;
}

export interface APIRoute {
  path: string;
  method: string;
  description?: string;
  request_body?: string;
  response_type?: string;
}

export interface StylingSpec {
  theme?: string;
  primary_color?: string;
  secondary_color?: string;
  accent_color?: string;
  background_color?: string;
  text_color?: string;
  font_family?: string;
  border_radius?: string;
}

export interface GenerationHints {
  use_server_components?: boolean;
  include_loading_states?: boolean;
  include_error_boundaries?: boolean;
  include_form_validation?: boolean;
  include_responsive_design?: boolean;
  framework?: string;
  styling?: string;
  typescript?: boolean;
  form_validation?: string;
  state_management?: string;
  icon_library?: string;
  additional_dependencies?: string[];
}

/** Generated project from status response — includes full file contents. */
export interface GeneratedProjectResult {
  project_id?: string;
  files: GeneratedFile[];
  dependencies?: Record<string, string>;
  setup_commands?: string[];
}

/** Generator WebSocket result payload — file paths only. */
export interface GeneratorWSResult {
  file_count: number;
  files: string[];
}

/** Deploy WebSocket result payload. */
export interface DeployResult {
  deployment_url: string;
}

/** A single generated file with path and content. */
export interface GeneratedFile {
  path: string;
  content: string;
  language?: string;
}

/** App state for the main page orchestrator. */
export type AppState = "upload" | "processing" | "results";
