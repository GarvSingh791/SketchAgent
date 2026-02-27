# 🎨 SketchAgent — AI-Powered Sketch-to-Website Generator

> **Transform hand-drawn sketches into fully deployed, production-ready websites using multi-agent AI architecture.**

[![Built with Gemini](https://img.shields.io/badge/Built%20with-Google%20Gemini-blue?style=flat-square)](https://ai.google.dev/)
[![Next.js Dashboard](https://img.shields.io/badge/Dashboard-Next.js%2015-black?style=flat-square)](https://nextjs.org/)
[![FastAPI Backend](https://img.shields.io/badge/Backend-FastAPI-009688?style=flat-square)](https://fastapi.tiangolo.com/)
[![Deploy on Vercel](https://img.shields.io/badge/Deploy-Vercel-000?style=flat-square)](https://vercel.com/)

---

## 📖 Table of Contents

- [Why SketchAgent?](#-why-sketchagent)
- [The Problem](#-the-problem)
- [The Solution](#-the-solution)
- [Architecture Overview](#-architecture-overview)
- [Tech Stack](#-tech-stack)
- [Project Structure](#-project-structure)
- [Getting Started](#-getting-started)
  - [Prerequisites](#prerequisites)
  - [Clone the Repository](#1-clone-the-repository)
  - [Backend Setup](#2-backend-setup)
  - [Dashboard Setup](#3-dashboard-setup)
  - [Environment Variables](#4-environment-variables)
  - [Running the Application](#5-running-the-application)
- [How It Works](#-how-it-works)
- [API Reference](#-api-reference)
- [Scalability](#-scalability)
- [Known Issues & Contributing](#-known-issues--where-you-can-help)
- [Roadmap](#-roadmap)
- [License](#-license)

---

## 🤔 Why SketchAgent?

The gap between **design** and **development** has always been a bottleneck. Designers sketch ideas on paper or whiteboards, and developers spend hours translating those sketches into code. This process is:

- **Slow** — Manual conversion takes hours to days
- **Error-prone** — Designs get lost in translation
- **Expensive** — Requires both design and development expertise
- **Inaccessible** — Non-technical founders can't prototype quickly

SketchAgent was built during **UBC Hacks** to bridge this gap using **multi-agent AI systems** that understand visual design and generate production-ready code.

---

## 🔴 The Problem

1. **Non-technical users** have website ideas but can't build them
2. **Designers** create mockups that take days to convert to code
3. **Developers** waste time on repetitive HTML/CSS boilerplate
4. **Startups** need rapid prototyping but lack resources
5. **Students & hackathon participants** need quick deployment pipelines

---

## 💡 The Solution

SketchAgent uses a **multi-agent AI pipeline** powered by Google Gemini to:

1. **Analyze** a hand-drawn sketch or wireframe image
2. **Understand** the layout, components, colors, and structure
3. **Generate** clean, responsive HTML/CSS/JavaScript code
4. **Refine** the code through iterative AI feedback loops
5. **Deploy** the generated website to Vercel automatically
6. **Provide** a live URL in seconds

All orchestrated through a beautiful **Next.js dashboard** with real-time progress tracking.

---

## 🏗 Architecture Overview

```
┌─────────────────────────────────────────────────────────┐
│                   Next.js Dashboard (Port 3000)          │
│  ┌─────────┐  ┌──────────┐  ┌────────────┐             │
│  │  Upload  │  │ Progress │  │  Live URL  │             │
│  │  Sketch  │──│ Tracker  │──│  Preview   │             │
│  └─────────┘  └──────────┘  └────────────┘             │
└──────────────────────┬──────────────────────────────────┘
                       │ REST API
                       ▼
┌─────────────────────────────────────────────────────────┐
│              FastAPI Backend (Port 8000)                  │
│  ┌──────────────────────────────────────────────┐       │
│  │            Orchestrator Agent                 │       │
│  │  ┌────────┐ ┌───────────┐ ┌───────────┐ ┌────────┐│       │
│  │  │ Vision │─│ Architect │─│ Generator │─│ Deploy ││       │
│  │  │ Agent  │ │   Agent   │ │   Agent   │ │ Agent  ││       │
│  │  │(Gemini)│ │ (Gemini)  │ │ (Gemini)  │ │(Vercel)││       │
│  │  └────────┘ └───────────┘ └───────────┘ └────────┘│       │
│  └──────────────────────────────────────────────┘       │
└─────────────────────────────────────────────────────────┘
                       │
                       ▼
            ┌─────────────────────┐
            │   Vercel Platform   │
            │   (Live Deployment) │
            └─────────────────────┘
```

### Agent Breakdown

| Agent | Role | Technology |
|-------|------|------------|
| **Orchestrator** | Coordinates the full pipeline, manages state & progress | Python, FastAPI, LangGraph |
| **Vision Agent** | Interprets sketch images, identifies UI components & layout | Google Gemini Vision |
| **Architect Agent** | Converts vision analysis into a detailed architecture specification | Google Gemini |
| **Generator Agent** | Generates a full Next.js project (multi-file) from the architecture spec | Google Gemini |
| **Deploy Agent** | Deploys generated project to Vercel, returns live URL | Vercel CLI |

---

## 🛠 Tech Stack

### Backend
- **Python 3.10+** — Core language
- **FastAPI** — High-performance async API framework
- **Google Gemini API** — Multi-modal AI (vision + text generation)
- **Uvicorn** — ASGI server
- **Pydantic** — Data validation

### Frontend Dashboard
- **Next.js 15** — React framework with App Router
- **TypeScript** — Type-safe frontend code
- **Tailwind CSS** — Utility-first styling
- **Radix UI** — Accessible component primitives
- **Lucide Icons** — Clean icon set

### Deployment
- **Vercel API** — Automated website deployment
- **Vercel CLI** — Programmatic deployment pipeline

---

## 📁 Project Structure

```
Sketchagent/
├── agents/                     # AI Agent modules
│   ├── vision_agent.py         # Sketch analysis (Gemini Vision)
│   ├── architect_agent.py      # Architecture design from analysis
│   ├── generator_agent.py      # Next.js code generation
│   ├── deployer.py             # Vercel deployment logic
│   ├── deploy_utils.py         # Deployment helper utilities
│   ├── orchestrator.py         # LangGraph pipeline orchestrator
│   ├── gemini_client.py        # Gemini API client wrapper
│   ├── schemas.py              # Pydantic data models
│   ├── image_utils.py          # Image validation & resizing
│   ├── project_writer.py       # Write generated files to disk
│   ├── rate_limiter.py         # Token-bucket rate limiter
│   └── fallback_cache.py       # Cached results for resilience
│
├── api/                        # FastAPI server
│   ├── main.py                 # API endpoints & pipeline runner
│   └── websocket.py            # WebSocket connection manager
│
├── dashboard/                  # Next.js 15 frontend
│   ├── app/                    # App Router
│   │   ├── layout.tsx          # Root layout
│   │   ├── page.tsx            # Main page (upload/progress/results)
│   │   └── components/         # React components
│   │       ├── SketchUpload.tsx
│   │       ├── PipelineProgress.tsx
│   │       ├── CodePreview.tsx
│   │       ├── AppPreview.tsx
│   │       ├── ResultsHeader.tsx
│   │       └── Confetti.tsx
│   ├── lib/                    # Utilities
│   │   ├── api.ts              # API client for backend
│   │   ├── types.ts            # TypeScript type definitions
│   │   └── preview-utils.ts    # In-browser preview rendering
│   └── .env.local              # NEXT_PUBLIC_API_URL=http://localhost:8000
│
├── output/                     # Generated project files (gitignored)
├── requirements.txt            # Python dependencies
├── .env                        # Environment variables (gitignored)
└── README.md                   # This file
```

---

## 🚀 Getting Started

### Prerequisites

- **Python 3.10+** — [Download](https://www.python.org/downloads/)
- **Node.js 18+** — [Download](https://nodejs.org/)
- **npm** or **pnpm** — Comes with Node.js
- **Google Gemini API Key** — [Get one free](https://aistudio.google.com/app/apikey)
- **Vercel Account + Token** — [Sign up](https://vercel.com/) → [Create token](https://vercel.com/account/tokens)
- **Git** — [Download](https://git-scm.com/)

---

### 1. Clone the Repository

```bash
git clone https://github.com/GarvSingh791/Sketchagent.git
cd Sketchagent
```

---

### 2. Backend Setup

```bash
# Create a virtual environment
python -m venv venv

# Activate it (Windows)
.\venv\Scripts\activate

# Activate it (macOS/Linux)
source venv/bin/activate

# Install dependencies
pip install -r requirements.txt
```

---

### 3. Dashboard Setup

```bash
cd dashboard

# Install Node.js dependencies
npm install

# Return to root
cd ..
```

---

### 4. Environment Variables

Create a `.env` file in the `Sketchagent/` root directory:

```bash
# filepath: Sketchagent/.env

# Google Gemini API Key (REQUIRED)
# Get yours at: https://aistudio.google.com/app/apikey
GOOGLE_API_KEY=your_google_gemini_api_key_here

# Vercel Token (REQUIRED for deployment feature)
# Get yours at: https://vercel.com/account/tokens
VERCEL_TOKEN=your_vercel_token_here
```

> ⚠️ **NEVER commit your `.env` file.** It's already in `.gitignore`.

#### How to get your API keys:

**Google Gemini API Key:**
1. Go to [Google AI Studio](https://aistudio.google.com/app/apikey)
2. Click "Create API Key"
3. Copy and paste into `.env`

**Vercel Token:**
1. Go to [Vercel Account Settings → Tokens](https://vercel.com/account/tokens)
2. Click "Create" → Name it `sketchagent` → Set scope
3. Copy and paste into `.env`

---

### 5. Running the Application

You need **two terminals** running simultaneously:

#### Terminal 1 — Backend API Server

```bash
cd Sketchagent
.\venv\Scripts\activate    # Windows
# source venv/bin/activate   # macOS/Linux

uvicorn api.main:app --host 0.0.0.0 --port 8000 --reload
```

The API server starts at **http://localhost:8000**

#### Terminal 2 — Frontend Dashboard

```bash
cd Sketchagent/dashboard
npm run dev
```

The dashboard starts at **http://localhost:3000**

#### Using the App

1. Open **http://localhost:3000** in your browser
2. Upload a sketch image (PNG, JPEG, or WEBP wireframe)
3. Click **"Generate"**
4. Watch the real-time progress as agents work (via WebSocket)
5. View generated code on the left and live preview on the right
6. Get a **live deployed URL** on Vercel (or download the project as ZIP)

---

## ⚙️ How It Works

### Step-by-Step Pipeline

```
[User uploads sketch]
        │
        ▼
[1. VISION] ──── Gemini Vision API examines the image
        │         → Identifies: layout, components, colors, text, structure
        │         → Outputs: structured JSON analysis (VisionAnalysis)
        ▼
[2. ARCHITECT] ─ Gemini converts analysis to architecture spec
        │         → Defines pages, routes, components, data flow
        │         → Outputs: ArchitectureSpec with component tree
        ▼
[3. GENERATOR] ─ Gemini generates full Next.js project
        │         → Creates multi-file project (TSX, CSS, config)
        │         → Outputs: GeneratedProject with all source files
        ▼
[4. DEPLOY] ──── Vercel CLI deploys the generated project
        │         → Runs vercel deploy --prod
        │         → Outputs: Live URL (e.g., https://app-xyz.vercel.app)
        ▼
[User receives live URL + code preview]
```

### Agent Communication Flow

1. **User** → Uploads sketch image to `/generate`
2. **Orchestrator** → Receives request, creates session ID, starts background pipeline
3. **Orchestrator** → Calls **Vision Agent** with the image
4. **Vision Agent** → Uses Gemini Vision to understand the sketch, returns structured analysis
5. **Orchestrator** → Passes analysis to **Architect Agent**
6. **Architect Agent** → Designs component architecture and page structure
7. **Orchestrator** → Passes architecture spec to **Generator Agent**
8. **Generator Agent** → Generates complete Next.js project with all files
9. **Orchestrator** → Passes generated project to **Deploy Agent**
10. **Deploy Agent** → Deploys to Vercel via CLI, returns live URL
11. **Orchestrator** → Sends completion via WebSocket to frontend
12. **Dashboard** → Displays code editor, live preview, and deployment link

---

## 📡 API Reference

### Base URL: `http://localhost:8000`

| Method | Endpoint | Description |
|--------|----------|-------------|
| `GET` | `/health` | API health status |
| `POST` | `/generate` | Upload sketch and start pipeline |
| `GET` | `/status/{session_id}` | Get current pipeline state |
| `GET` | `/download/{session_id}` | Download generated project as ZIP |
| `GET` | `/logs/{session_id}` | Get pipeline execution logs |
| `WS` | `/ws/{session_id}` | WebSocket for real-time progress |

### `POST /generate`

**Request** (multipart/form-data):
```
file: <image file> (PNG, JPG, JPEG, WEBP)
```

**Response:**
```json
{
  "session_id": "uuid-string",
  "status": "started"
}
```

### `GET /status/{session_id}`

**Response:**
```json
{
  "session_id": "uuid-string",
  "current_step": "complete",
  "is_complete": true,
  "vision_result": { ... },
  "architecture_spec": { ... },
  "generated_project": { "files": [...] },
  "deployment_url": "https://app-xyz.vercel.app",
  "files": ["app/page.tsx", "app/layout.tsx", ...],
  "download_url": "/download/{session_id}"
}
```

### WebSocket `/ws/{session_id}`

**Messages (JSON):**
```json
{
  "step": "vision | architect | generator | deploy | complete | error",
  "status": "running | complete | failed",
  "result": { ... }
}
```

---

## 📈 Scalability

SketchAgent is designed to scale in multiple dimensions:

### 1. **Horizontal Agent Scaling**
- Each agent (Analyzer, Builder, Deploy) is **stateless** and can be independently scaled
- The orchestrator can be extended to run agents **in parallel** for batch processing
- Add new agents (e.g., `AccessibilityAgent`, `SEOAgent`, `PerformanceAgent`) without modifying existing ones

### 2. **Model Flexibility**
- The `gemini_client.py` wrapper abstracts the AI model — swap Gemini for **OpenAI GPT-4V**, **Claude**, or **local models** with minimal code changes
- Support for different models per agent (e.g., fast model for analysis, powerful model for code gen)

### 3. **Multi-Framework Output**
- Currently generates vanilla HTML/CSS/JS
- Architecture supports generating **React**, **Vue**, **Svelte**, or **Next.js** projects by adding new builder agents

### 4. **Deployment Targets**
- Currently deploys to **Vercel**
- Easily extendable to **Netlify**, **AWS Amplify**, **GitHub Pages**, **Cloudflare Pages**
- Deploy agent is modular — add new deployment targets as plugins

### 5. **Queue-Based Processing**
- The job-based API design (`/generate` → `/status` → `/result`) naturally supports:
  - **Redis/Celery** task queues for production workloads
  - **WebSocket** connections for real-time progress
  - **Multiple concurrent users** without blocking

### 6. **Caching & Optimization**
- Similar sketches can be cached to avoid redundant AI calls
- Generated code templates can be reused as starting points
- Analysis results can be stored for iterative refinement

### 7. **Enterprise Scale Architecture**

```
                    ┌─────────────────┐
                    │   Load Balancer  │
                    └────────┬────────┘
                             │
              ┌──────────────┼──────────────┐
              ▼              ▼              ▼
        ┌──────────┐  ┌──────────┐  ┌──────────┐
        │ API Pod 1│  │ API Pod 2│  │ API Pod 3│
        └────┬─────┘  └────┬─────┘  └────┬─────┘
             │              │              │
             └──────────────┼──────────────┘
                            ▼
                    ┌───────────────┐
                    │  Redis Queue  │
                    └───────┬───────┘
                            │
              ┌─────────────┼─────────────┐
              ▼             ▼             ▼
        ┌──────────┐ ┌──────────┐ ┌──────────┐
        │ Worker 1 │ │ Worker 2 │ │ Worker 3 │
        │(Analyze) │ │ (Build)  │ │ (Deploy) │
        └──────────┘ └──────────┘ └──────────┘
```

---

## 🐛 Known Issues & Where You Can Help

### ✅ Resolved Issues

- ~~**CORS connection issues**~~ — CORS is configured to allow all origins
- ~~**Single file output**~~ — Now generates full multi-file Next.js projects
- ~~**WebSocket support**~~ — Real-time progress updates via WebSocket are implemented
- ~~**Image size handling**~~ — Images are auto-resized if they exceed 2048px

### 🟡 Medium Priority Issues

#### 1. **Generated Code Quality Variance**
- **Issue:** AI-generated code quality varies based on sketch clarity; sometimes produces TypeScript errors
- **Where to fix:** `agents/generator_agent.py` — Improve prompt engineering for code generation
- **Enhancement:** Add a `ValidatorAgent` that checks generated code before deployment

#### 2. **No Persistent Storage**
- **Issue:** Session results are stored in-memory and lost on server restart
- **Where to fix:** Add SQLite/PostgreSQL storage in `api/main.py`
- **Enhancement:** Store session history, generated code, and deployment URLs

#### 3. **Vercel Deployment Rate Limits**
- **Issue:** Vercel free tier has deployment limits; rapid testing can hit rate limits
- **Where to fix:** `agents/deploy_utils.py` — Add retry logic with exponential backoff

### 🟢 Low Priority / Enhancements

#### 4. **No Authentication**
- **Issue:** API endpoints are open; anyone can generate and deploy
- **Where to add:** Middleware in `api/main.py` for API key auth or OAuth

#### 5. **No Edit/Iterate Flow**
- **Issue:** Users can't refine the generated website; it's a one-shot generation
- **Where to add:** `agents/` — Add a `RefinerAgent` that takes user feedback and modifies code

#### 6. **Test Coverage**
- **Issue:** No automated tests for agents or API endpoints
- **Where to add:** Create `tests/` directory with pytest tests
- **Priority files to test:** `agents/vision_agent.py`, `agents/generator_agent.py`, `api/main.py`

---

## 🗺 Roadmap

### Phase 1 — Current (MVP) ✅
- [x] Sketch image analysis via Gemini Vision (Vision Agent)
- [x] Architecture design from analysis (Architect Agent)
- [x] Full Next.js project generation — multi-file TSX/CSS (Generator Agent)
- [x] Automated Vercel deployment via CLI (Deploy Agent)
- [x] Next.js 15 dashboard with real-time progress tracking
- [x] WebSocket real-time progress updates
- [x] REST API with session-based processing
- [x] Code preview with syntax highlighting
- [x] Live in-browser app preview (Babel + React CDN)
- [x] ZIP download of generated projects
- [x] Rate limiting for API protection

### Phase 2 — Next Steps 🔄
- [ ] Persistent session storage (SQLite/PostgreSQL)
- [ ] User authentication
- [ ] Code editor in dashboard for manual tweaks
- [ ] Iterative refinement with user feedback

### Phase 3 — Advanced Features 🔮
- [ ] Figma/design file import support
- [ ] Collaborative editing
- [ ] Template library from previous generations
- [ ] Custom domain support for deployments
- [ ] Mobile app generation (React Native)

### Phase 4 — Enterprise 🏢
- [ ] Team workspaces
- [ ] Version control for generated sites
- [ ] Custom AI model fine-tuning
- [ ] Self-hosted deployment options
- [ ] API rate limiting and usage analytics

---

## 🧪 Running Tests

```bash
cd Sketchagent
.\venv\Scripts\activate

# Run API tests
python scripts/api_test.py

# Run quick functionality test
python scripts/quick_test.py

# Run simple API connectivity test
python scripts/simple_api_test.py
```

---

## 🤝 Contributing

1. Fork the repository
2. Create a feature branch: `git checkout -b feature/amazing-feature`
3. Make your changes
4. Run tests to ensure nothing breaks
5. Commit: `git commit -m "Add amazing feature"`
6. Push: `git push origin feature/amazing-feature`
7. Open a Pull Request

### Priority Contribution Areas
- 🟡 Improve prompt engineering in `agents/generator_agent.py` (#1)
- 🟡 Add persistent storage (#2)
- 🟢 Add test coverage (#6)
- 🟢 Add iterative refinement flow (#5)

---

## 📄 License

This project is open source and available under the [MIT License](LICENSE).

---

## 🙏 Acknowledgments

- Built during **UBC Hacks 2026**
- Powered by [Google Gemini](https://ai.google.dev/) for multi-modal AI
- Deployed via [Vercel](https://vercel.com/)
- Dashboard built with [Next.js](https://nextjs.org/) + [shadcn/ui](https://ui.shadcn.com/)

---

<div align="center">

**⭐ Star this repo if you found it useful!**

*Built with ❤️ and AI*

</div>