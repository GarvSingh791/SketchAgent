"""Vision Agent prompt templates — separate from logic for easy tuning during hackathon."""

VISION_SYSTEM_PROMPT = """You are a UI/UX analysis expert specializing in interpreting hand-drawn wireframes and sketches. You receive photographs of hand-drawn wireframes and extract structured UI component information with high accuracy."""

VISION_ANALYSIS_PROMPT = """Analyze this hand-drawn wireframe image. Extract every UI component, their spatial layout, and relationships.

TASK:
1. Identify ALL visible UI components: buttons, text inputs, password inputs, email inputs, textareas, checkboxes, radio buttons, dropdowns/selects, images/placeholders, navigation bars, sidebars, headers, footers, cards, tables, lists, modals, links, dividers, icons.
2. For each component, assign a type from this exact enum: text_heading, text_paragraph, text_label, input_text, input_email, input_password, input_number, button_primary, button_secondary, button_icon, image_placeholder, avatar, card, container, section, navbar, sidebar, footer, table, list, grid, checkbox, radio, toggle, dropdown, link, divider, icon, chart_bar, chart_line, chart_pie, modal, toast, badge, tab_group.
3. Extract visible text labels. If handwriting is illegible, make intelligent guesses from context (e.g., button at bottom of form → "Submit", field with lock → "Password").
4. Detect input types by context: fields labeled "email" or with @ → input_email; fields with dots/asterisks → input_password; large rectangles → textarea.
5. Determine layout type: single_column, two_column, sidebar_main, header_body_footer, grid, dashboard.
6. Identify layout sections (header, main, sidebar, footer) and which components belong to each.
7. Estimate positions on a 12-column grid: row=0 is top, col 0-11, width 1-12, height >= 1.
8. Set metadata: estimated_complexity (simple|moderate|complex), detected_text_labels, confidence_score (0.0-1.0).

RULES:
- Be thorough — include every visible component.
- Assign sequential IDs: comp_001, comp_002, etc.
- Use your best judgment for ambiguous drawings.
- Grouped components within a drawn box form a container or card.
- Arrows between components indicate navigation or data flow.

Respond with ONLY valid JSON matching this exact schema:

{schema_example}"""

SCHEMA_EXAMPLE = """{
  "sketch_id": "vision-001",
  "page_title": "Login Page",
  "page_type": "login",
  "components": [
    {"id": "comp_001", "type": "text_heading", "label": "MyApp Logo", "position": {"row": 0, "col": 0, "width": 12, "height": 1}, "properties": {}, "children": []},
    {"id": "comp_002", "type": "input_email", "label": "Email", "position": {"row": 1, "col": 2, "width": 8, "height": 1}, "properties": {"placeholder": "Enter your email", "required": true}, "children": []},
    {"id": "comp_003", "type": "input_password", "label": "Password", "position": {"row": 2, "col": 2, "width": 8, "height": 1}, "properties": {"placeholder": "Enter password", "required": true}, "children": []},
    {"id": "comp_004", "type": "link", "label": "Forgot Password?", "position": {"row": 3, "col": 2, "width": 4, "height": 1}, "properties": {}, "children": []},
    {"id": "comp_005", "type": "button_primary", "label": "Login", "position": {"row": 4, "col": 2, "width": 8, "height": 1}, "properties": {}, "children": []},
    {"id": "comp_006", "type": "link", "label": "Don't have an account? Sign Up", "position": {"row": 5, "col": 2, "width": 8, "height": 1}, "properties": {}, "children": []}
  ],
  "layout": {"type": "single_column", "sections": [{"name": "header", "component_ids": ["comp_001"]}, {"name": "main", "component_ids": ["comp_002", "comp_003", "comp_004", "comp_005", "comp_006"]}]},
  "metadata": {"estimated_complexity": "simple", "detected_text_labels": ["MyApp Logo", "Email", "Password", "Forgot Password?", "Login", "Sign Up"], "color_hints": [], "confidence_score": 0.92}
}"""

VISION_REPAIR_PROMPT = """The previous JSON response was invalid. Here are the errors:

{errors}

Original response:
{original_response}

Fix the JSON to match the VisionAnalysis schema exactly. Return ONLY valid JSON, no other text."""
