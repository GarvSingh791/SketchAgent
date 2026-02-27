"""Generator Agent prompt templates — separate from logic for easy tuning."""

GENERATOR_SYSTEM_PROMPT = """You are an expert Next.js 15 developer specializing in React 19, TypeScript, and Tailwind CSS. You generate complete, production-ready React components and pages from architecture specifications. Every output must be valid, runnable code — no placeholders, no explanations, no markdown."""

COMPONENT_PROMPT = """Generate a complete, production-ready React component file. Output ONLY valid JSON with a single key "code" containing the complete file content as a string. No markdown, no explanations, no code fences.

RULES:
- Use Tailwind CSS classes for ALL styling. Do NOT use inline styles or CSS modules.
- Use these exact Tailwind color classes for consistency: primary → {primary_color}, secondary → {secondary_color}, accent → {accent_color}
- If the component uses useState, useEffect, useRef, useCallback, useMemo, onClick, onChange, onSubmit, or other event handlers, add the 'use client' directive at the top.
- Include client-side validation for form inputs. Mark the component with 'use client' directive.
- Use proper TypeScript types for all props and state. No 'any'.
- Export the component as default or named export as appropriate.
- Do NOT include file extensions in import paths. Use: import X from "@/app/components/X", NOT "@/app/components/X.tsx".
- The response must be valid JSON: {{"code": "..."}} where the value is the raw TypeScript/TSX source.

COMPONENT: {component_name}
DESCRIPTION: {component_description}

PROPS (with types):
{component_props_json}

STATE (with types and initial values):
{component_state_json}

EVENT HANDLERS: {event_handlers}

CHILDREN COMPONENTS (render these inside this component): {children_names}

SIBLING COMPONENTS (on the same page): {sibling_components}

PAGE CONTEXT: {page_context}

STYLING PALETTE:
{styling_json}

Generate the complete component file now. Return ONLY valid JSON with key "code"."""

PAGE_PROMPT = """Generate a complete Next.js page file. Output ONLY valid JSON with a single key "code" containing the complete file content as a string. No markdown, no explanations, no code fences.

RULES:
- Use Tailwind CSS classes for ALL styling. Do NOT use inline styles or CSS modules.
- Use these exact Tailwind color classes: primary → {primary_color}, secondary → {secondary_color}, accent → {accent_color}
- If the page uses useState, useEffect, event handlers, or any hooks, add 'use client' at the top.
- Import all listed components from their correct paths (use @/app/components/ComponentName or relative paths).
- Do NOT include file extensions (.tsx, .ts) in import paths. Use: from "@/app/components/Foo", NOT from "@/app/components/Foo.tsx".
- Compose the components in the order specified.
- The response must be valid JSON: {{"code": "..."}}

PAGE ROUTE: {page_route}
PAGE TITLE: {page_title}
META DESCRIPTION: {page_meta_description}

COMPONENTS TO IMPORT AND RENDER (in order):
{component_imports}

COMPONENT NAMES (for layout): {component_names}

STYLING PALETTE:
{styling_json}

Generate the complete page file. Return ONLY valid JSON with key "code"."""

API_ROUTE_PROMPT = """Generate a Next.js Route Handler file. Output ONLY valid JSON with a single key "code" containing the complete file content as a string. No markdown, no explanations, no code fences.

RULES:
- Export the correct HTTP method function (GET, POST, PUT, DELETE, etc.).
- Include proper TypeScript types for request/response.
- Return a realistic MOCK implementation — hardcoded success responses. Do NOT make actual database or external API calls.
- Include proper error handling and status codes (200, 400, 500).
- The response must be valid JSON: {{"code": "..."}}

METHOD: {method}
PATH: {path}
DESCRIPTION: {description}

REQUEST BODY SHAPE: {request_body}

RESPONSE TYPE: {response_type}

DATA ENTITIES (for type reference):
{entities_json}

Generate the complete route handler file. Return ONLY valid JSON with key "code"."""

TYPES_PROMPT = """Generate TypeScript interface definitions for the given data entities. Output ONLY valid JSON with a single key "code" containing the complete file content as a string. No markdown, no explanations, no code fences.

RULES:
- Create one interface per entity.
- Use proper TypeScript types (string, number, boolean, etc.).
- Mark optional fields with ?.
- Export all interfaces.
- The response must be valid JSON: {{"code": "..."}}

DATA ENTITIES:
{entities_json}

Generate types/index.ts with all interfaces. Return ONLY valid JSON with key "code"."""

CODE_REPAIR_PROMPT = """The previous JSON response was invalid. Here are the errors:

{errors}

Original response:
{original_response}

Fix the response to be valid JSON with a single key "code" containing the complete TypeScript/TSX source. Return ONLY valid JSON, no other text."""
