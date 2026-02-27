"""Architect Agent prompt templates — separate from logic for easy tuning."""

ARCHITECT_SYSTEM_PROMPT = """You are a senior frontend architect specializing in Next.js 15, React 19, and Tailwind CSS applications. You take UI component trees extracted from wireframes and design production-ready application architectures."""

ARCHITECT_DESIGN_PROMPT = """Transform this wireframe component analysis into a complete application architecture for a Next.js + Tailwind app.

Here is the component analysis from a hand-drawn wireframe:

{vision_json}

ARCHITECTURE DESIGN RULES:

Component mapping:
- Map each UIComponent from the vision analysis to a concrete React component with proper props and state
- Group related components into logical parent containers (e.g., email + password + submit button → LoginForm component)
- Identify reusable components that appear multiple times or follow common patterns
- Name components using PascalCase React conventions (e.g., LoginForm, NavBar, StatCard, DataTable)
- For each component specify: name, file_path, props (with TypeScript types), state (with types and initial values), children references, and description
- Every component must have at least one prop or one state field — no empty components

Page structure:
- Determine the page route (e.g., /login, /dashboard, /settings)
- Identify the page title and meta_description
- Specify the component tree for the page (component_refs: which components are rendered and in what order)
- Determine the page layout: sidebar, header, full-width or centered container

Data modeling:
- Identify data entities implied by the UI (e.g., user table → User entity; product card → Product entity)
- For each entity, define fields with names, TypeScript types, required/optional flags
- Form fields map to entity fields

API routes:
- Identify API endpoints the page would need (e.g., POST /api/auth/login, GET /api/dashboard/stats)
- For each route: path, method, request_body shape, response_type, description
- Keep it realistic and minimal — only include routes the UI actually implies

Styling specification:
- Determine color scheme: primary_color, secondary_color, accent_color, background_color, text_color
- If the sketch used colors, respect them; otherwise choose a modern, professional palette
- Specify font_family (sans-serif default), border_radius (e.g., 0.5rem), theme (light/dark)

Generation hints:
- framework: "nextjs-15"
- styling: "tailwind-css"
- typescript: true
- form_validation: "zod" if forms are present
- state_management: "react-hooks" for simple pages, "zustand" for complex state
- icon_library: "lucide-react"

Output quality:
- Component hierarchy must be logical (no orphan components, no circular references)
- Architecture must be implementable in a SINGLE Next.js page file plus component files
- Err on simplicity — code-generated apps work better with simpler architectures
- Total component count: 3–15 for a single page application

Respond with ONLY valid JSON matching this schema:

{schema_example}"""

ARCHITECT_REPAIR_PROMPT = """The previous JSON response was invalid. Here are the errors:

{errors}

Original response:
{original_response}

Fix the JSON to match the ArchitectureSpec schema exactly. Return ONLY valid JSON, no other text."""

ARCHITECT_SCHEMA_EXAMPLE = """{
  "spec_id": "arch-001",
  "app_name": "login-app",
  "app_description": "Login page application with email/password authentication",
  "pages": [
    {
      "route": "/login",
      "name": "LoginPage",
      "title": "Login | MyApp",
      "meta_description": "Sign in to your account",
      "layout": "default",
      "component_refs": ["PageContainer", "LoginCard", "AppLogo", "LoginForm", "EmailInput", "PasswordInput", "SubmitButton", "ForgotPasswordLink", "SignUpLink"],
      "data_requirements": ["User"]
    }
  ],
  "components": [
    {
      "name": "PageContainer",
      "file_path": "components/PageContainer.tsx",
      "props": [{"name": "children", "type": "React.ReactNode", "required": true}],
      "state": [],
      "event_handlers": [],
      "description": "Full-page centered container wrapper",
      "children": ["LoginCard"]
    },
    {
      "name": "LoginCard",
      "file_path": "components/LoginCard.tsx",
      "props": [{"name": "title", "type": "string", "required": false}],
      "state": [],
      "event_handlers": [],
      "description": "Card container for login form content",
      "children": ["AppLogo", "LoginForm"]
    },
    {
      "name": "AppLogo",
      "file_path": "components/AppLogo.tsx",
      "props": [{"name": "alt", "type": "string", "required": false}],
      "state": [],
      "event_handlers": [],
      "description": "Application logo/branding",
      "children": []
    },
    {
      "name": "LoginForm",
      "file_path": "components/LoginForm.tsx",
      "props": [{"name": "onSubmit", "type": "(data: { email: string; password: string }) => void", "required": true}],
      "state": [{"name": "email", "type": "string", "initial_value": "''"}, {"name": "password", "type": "string", "initial_value": "''"}],
      "event_handlers": ["onSubmit"],
      "description": "Form containing email and password inputs with submit",
      "children": ["EmailInput", "PasswordInput", "SubmitButton", "ForgotPasswordLink", "SignUpLink"]
    },
    {
      "name": "EmailInput",
      "file_path": "components/EmailInput.tsx",
      "props": [{"name": "value", "type": "string", "required": true}, {"name": "onChange", "type": "(value: string) => void", "required": true}, {"name": "placeholder", "type": "string", "required": false}],
      "state": [],
      "event_handlers": ["onChange"],
      "description": "Email input field with validation",
      "children": []
    },
    {
      "name": "PasswordInput",
      "file_path": "components/PasswordInput.tsx",
      "props": [{"name": "value", "type": "string", "required": true}, {"name": "onChange", "type": "(value: string) => void", "required": true}, {"name": "placeholder", "type": "string", "required": false}],
      "state": [],
      "event_handlers": ["onChange"],
      "description": "Password input field (masked)",
      "children": []
    },
    {
      "name": "SubmitButton",
      "file_path": "components/SubmitButton.tsx",
      "props": [{"name": "label", "type": "string", "required": false}, {"name": "loading", "type": "boolean", "required": false}],
      "state": [],
      "event_handlers": ["onClick"],
      "description": "Primary submit button for login",
      "children": []
    },
    {
      "name": "ForgotPasswordLink",
      "file_path": "components/ForgotPasswordLink.tsx",
      "props": [{"name": "href", "type": "string", "required": false}],
      "state": [],
      "event_handlers": [],
      "description": "Link to password recovery flow",
      "children": []
    },
    {
      "name": "SignUpLink",
      "file_path": "components/SignUpLink.tsx",
      "props": [{"name": "href", "type": "string", "required": false}],
      "state": [],
      "event_handlers": [],
      "description": "Link to registration page",
      "children": []
    }
  ],
  "data_model": [
    {
      "name": "User",
      "fields": [
        {"name": "email", "type": "string", "required": true, "validation": "email"},
        {"name": "password", "type": "string", "required": true, "validation": "min:8"},
        {"name": "name", "type": "string", "required": false}
      ]
    }
  ],
  "api_routes": [
    {"path": "/api/auth/login", "method": "POST", "description": "Authenticate user with email and password", "request_body": "{\\"email\\": \\"string\\", \\"password\\": \\"string\\"}", "response_type": "{\\"user\\": \\"User\\", \\"token\\": \\"string\\"}"},
    {"path": "/api/auth/register", "method": "POST", "description": "Register new user", "request_body": "{\\"email\\": \\"string\\", \\"password\\": \\"string\\", \\"name\\": \\"string\\"}", "response_type": "{\\"user\\": \\"User\\"}"}
  ],
  "styling": {
    "theme": "light",
    "primary_color": "#3b82f6",
    "secondary_color": "#64748b",
    "accent_color": "#f59e0b",
    "background_color": "#f8fafc",
    "text_color": "#0f172a",
    "font_family": "Inter, sans-serif",
    "border_radius": "0.5rem"
  },
  "generation_hints": {
    "use_server_components": false,
    "include_loading_states": true,
    "include_error_boundaries": false,
    "include_form_validation": true,
    "include_responsive_design": true,
    "framework": "nextjs-15",
    "styling": "tailwind-css",
    "typescript": true,
    "form_validation": "zod",
    "state_management": "react-hooks",
    "icon_library": "lucide-react",
    "additional_dependencies": []
  }
}"""
