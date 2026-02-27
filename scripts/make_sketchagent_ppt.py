"""
Generate SketchAgent pitch deck as .pptx.
Requires: pip install python-pptx
Run from repo root: python scripts/make_sketchagent_ppt.py
"""
from pathlib import Path

try:
    from pptx import Presentation
    from pptx.util import Inches, Pt
    from pptx.dml.color import RGBColor
    from pptx.enum.text import PP_ALIGN
except ImportError:
    print("Install python-pptx first: pip install python-pptx")
    raise

OUTPUT = Path(__file__).resolve().parent.parent / "SketchAgent_Pitch.pptx"

SLIDES = [
    ("SketchAgent", "Hand-Drawn Wireframes → Deployable Apps in Under a Minute\n\n[Your name / team name]\n[Event name, date]", True),
    ("The problem", "• Designers and founders sketch UIs on paper or whiteboards\n• Turning sketches into code is slow: handoff, Figma, dev cycles\n• Gap: Idea on paper doesn't become a working app quickly enough", False),
    ("Our solution", "SketchAgent — Upload a photo of a wireframe → get a live Next.js app.\n\n• No manual coding of the UI\n• Multi-agent AI pipeline (Vision → Architect → Generator → Deploy)\n• Works in the browser and inside Cursor via MCP", False),
    ("How it works", "1. Vision — AI reads the sketch and detects components (inputs, buttons, layout).\n2. Architect — Designs app structure: pages, components, API routes, styling.\n3. Generator — Writes real Next.js 15 + React + TypeScript + Tailwind code.\n4. Deploy — Runs the app locally or deploys to Vercel; you get a URL.\n\nSketch → Structure → Code → Live app.", False),
    ("Tech stack", "• Backend: FastAPI, LangGraph, Google Gemini (vision + text)\n• Frontend: Next.js dashboard with upload, live pipeline progress, code preview, app preview\n• Integration: Cursor MCP — \"Generate app from this sketch\" in the editor\n• Output: Next.js 15, React 19, TypeScript, Tailwind CSS", False),
    ("Demo flow", "1. Open SketchAgent dashboard (or use Cursor MCP).\n2. Upload a photo of a hand-drawn wireframe (e.g. login, dashboard, form).\n3. Watch the 4-stage pipeline with live timers.\n4. View generated code and live app preview; confetti when done.\n5. Download ZIP or open live app / use in Cursor.", False),
    ("Real-world use cases", "• Startups / MVPs — Validate ideas with a working UI in minutes\n• Design–dev handoff — Designers hand off a sketch; engineers get code to refine\n• Hackathons — Go from paper sketch to deployable app in one flow\n• Internal tools — Non-coders sketch; devs get a real codebase to connect to APIs\n• Education — Show how a sketch maps to components and routes in real code", False),
    ("What we built", "• 4 AI agents (Vision, Architect, Generator, Deploy) orchestrated with LangGraph\n• Web dashboard: upload, real-time progress, code preview, app preview\n• Cursor MCP: 3 tools (generate app, analyze sketch, list projects)\n• Demo hardening: fallback cache, rate limiting, pipeline logging\n• 40+ unit tests; full pipeline tested end-to-end", False),
    ("Try it yourself", "• GitHub: github.com/GarvSingh791/SketchAgent\n• Run locally: pip install -r requirements.txt, set GOOGLE_API_KEY, run backend + dashboard\n• Demo: Upload any hand-drawn wireframe (login, form, dashboard) and watch it become an app", False),
    ("Thank you", "SketchAgent — From sketch to deployed app in under a minute.\n\nQuestions?\n\n[Contact / GitHub / LinkedIn]", True),
]


def add_slide(prs, title: str, body: str, is_title_slide: bool):
    layout = prs.slide_layouts[6]  # blank
    slide = prs.slides.add_slide(layout)
    left, top, width, height = Inches(0.75), Inches(0.75), Inches(8.5), Inches(1.2)
    title_box = slide.shapes.add_textbox(left, top, width, height)
    tf = title_box.text_frame
    tf.word_wrap = True
    p = tf.paragraphs[0]
    p.text = title
    p.font.size = Pt(32 if is_title_slide else 28)
    p.font.bold = True
    p.font.color.rgb = RGBColor(0x1a, 0x1a, 0x2e)

    body_box = slide.shapes.add_textbox(left, Inches(2.0), width, Inches(5.0))
    bf = body_box.text_frame
    bf.word_wrap = True
    for i, line in enumerate(body.split("\n")):
        if i == 0:
            p = bf.paragraphs[0]
        else:
            p = bf.add_paragraph()
        p.text = line
        p.font.size = Pt(18)
        p.space_after = Pt(6)
        p.font.color.rgb = RGBColor(0x2d, 0x2d, 0x44)
    return slide


def main():
    prs = Presentation()
    prs.slide_width = Inches(10)
    prs.slide_height = Inches(7.5)
    for title, body, is_title in SLIDES:
        add_slide(prs, title, body, is_title)
    OUTPUT.parent.mkdir(parents=True, exist_ok=True)
    prs.save(str(OUTPUT))
    print(f"Saved: {OUTPUT}")


if __name__ == "__main__":
    main()
