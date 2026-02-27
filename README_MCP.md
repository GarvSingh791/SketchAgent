# SketchAgent MCP Server

Expose SketchAgent as a Cursor MCP (Model Context Protocol) server so you can trigger sketch-to-app generation directly from your editor.

## What the MCP Server Does

The SketchAgent MCP server exposes three tools:

1. **`generate_app_from_sketch`** — Run the full pipeline: analyze a wireframe, design architecture, generate Next.js code, and optionally deploy to Vercel. Returns the complete generated project with file contents.

2. **`analyze_sketch`** — Run only the vision agent. Get a structured analysis of UI components, layout, and page type without generating code. Useful for previewing what SketchAgent sees.

3. **`list_generated_projects`** — List previously generated projects in the `output/` directory.

## Prerequisites

- Python 3.11+
- `GOOGLE_API_KEY` — Set in `.env` or in the MCP server environment (required for vision and generation)

## Installation

1. Install dependencies:

   ```bash
   pip install -r requirements.txt
   ```

2. Set your Google API key in `.env`:

   ```
   GOOGLE_API_KEY=your_key_here
   ```

## Adding to Cursor MCP Settings

1. Open Cursor Settings → MCP (or edit your MCP config file).
2. Add the SketchAgent server. Replace `<path-to-Sketchagent>` with the absolute path to this project:

   ```json
   {
     "mcpServers": {
       "sketchagent": {
         "command": "python",
         "args": ["-m", "mcp_server"],
         "cwd": "d:\\UBC_Hack\\Sketchagent",
         "env": {
           "GOOGLE_API_KEY": "your_key_here"
         }
       }
     }
   }
   ```

3. Restart Cursor or reload the MCP servers.

## Example Usage in Cursor Chat

- **Analyze a wireframe:**  
  "Use SketchAgent to analyze the wireframe at `./my_sketch.png`"

- **Generate a full app:**  
  "Generate a Next.js app from the wireframe at `./designs/dashboard.png`"

- **List projects:**  
  "List my previously generated SketchAgent projects"

## Troubleshooting

- **"GOOGLE_API_KEY not set"** — Ensure the key is in `.env` or in the `env` block of the MCP config.
- **"Image file not found"** — Use an absolute path or a path relative to the project `cwd`.
- **"Unsupported image format"** — Use PNG, JPEG, or WEBP.
- **Module not found** — Run `pip install -r requirements.txt` and ensure you're using the correct Python environment (the one in `cwd`).
