# RoohuAI v2.1.0

A multi-agent AI assistant with desktop GUI, voice control, task execution engine, and plugin system.

## Features

- **Desktop GUI** — PySide6 interface with chat, task progress bar, live execution logs, execution timeline, agent status cards, and desktop notifications
- **Task Execution Engine** — Autonomous execution of multi-step plans with parallel step support and live streaming callbacks
- **12 Specialized Agents** — Coding, Research, Browser, Voice, Vision, Image, Video, Social, Planner, Orchestrator, Manager, Voice Assistant
- **9 Tools** — Web Search, File Manager, Desktop Automation, Vision/OCR, Python Executor, Terminal, Speech-to-Text, Text-to-Speech, Browser Control
- **Model Manager** — Multi-provider support (OpenRouter, OpenAI, Anthropic, Gemini, Ollama) with easy switching
- **Approval System** — Risk-level approvals for destructive actions
- **Plugin System** — Auto-discovered plugins with manifest-based configuration
- **Task Memory** — SQLite-persisted task execution history
- **Agent Communication** — Typed messaging between agents
- **Voice Agent** — Speech-to-text (faster-whisper) and text-to-speech (edge-tts)

## Architecture

```
GUI (PySide6) ──► Manager Agent ──► Planner ──► Task Engine
                         │                        │
                    ┌────┴────┐         ┌─────────┴─────────┐
                    │ Agents  │         │      Tools        │
                    │ Coding  │         │  Web Search       │
                    │ Browser │         │  File Manager     │
                    │ Research│         │  Terminal         │
                    │ Voice   │         │  Python Executor  │
                    │ Vision  │         │  Desktop Control  │
                    │ Image   │         │  Vision/OCR       │
                    │ Video   │         │  STT / TTS        │
                    │ Social  │         └───────────────────┘
                    └─────────┘
                         │
                    ┌────┴────┐
                    │  Brain  │
                    │  LLM    │
                    │  Router │
                    │  Memory │
                    │  Plugins│
                    └─────────┘
```

## Installation

```bash
# Clone the repository
git clone <url>
cd RoohuAI

# Create virtual environment
python -m venv venv
venv\Scripts\activate  # Windows

# Install dependencies
pip install -r requirements.txt

# Additional dependencies for full feature set
pip install PySide6 faster-whisper edge-tts pytesseract pyautogui playwright
playwright install
```

## Environment Setup

Copy `.env.example` to `.env` and add your API keys:

```
OPENROUTER_API_KEY=your_key_here
OPENROUTER_MODEL=nvidia/nemotron-3-ultra-550b-a55b:free
OPENROUTER_BASE_URL=https://openrouter.ai/api/v1
TAVILY_API_KEY=your_key_here (optional)
```

## Quick Start

```bash
# Launch GUI
python main.py --gui

# Or use CLI
python main.py
```

### GUI Controls
- **Chat Panel** — Send messages, view streaming responses, stop/retry/copy/regenerate
- **Task Progress** — Progress bar, current agent/tool, elapsed time
- **Execution Log** — Color-coded log (blue=planning, yellow=working, green=success, red=error)
- **Execution Timeline** — Step-by-step completion tracking
- **Agent Status Cards** — Live agent status (idle/working/waiting/error)
- **Notifications** — Desktop alerts for task completion/failure/approval

## Examples

```
You: write a python script to fetch weather data
You: plan a portfolio website for me
You: search for latest AI breakthroughs
You: take a screenshot of my desktop
You: speak "Hello, I am Roohu AI"
You: browse to github.com and take a screenshot
```

## Testing

```bash
# Run all tests
python -m pytest -v

# With coverage
python -m pytest --cov=agents --cov=brain --cov=memory --cov=tools

# Type checking
python -m mypy .

# Linting
python -m ruff check .
```

## Project Structure

```
RoohuAI/
├── agents/        # 12 specialized agents
├── brain/         # Core engine (LLM, router, task engine, model manager, approval, comms)
├── config/        # Settings, logging, exceptions
├── docs/          # Architecture documentation
├── memory/        # SQLite/JSON persistence
├── plugins/       # Plugin system with example plugin
├── tools/         # 9 tools (web, file, desktop, terminal, voice, vision)
├── ui/            # PySide6 desktop GUI
├── tests/         # Unit tests
├── main.py        # Entry point (--gui or --cli)
├── pyproject.toml # Project configuration
└── CHANGELOG.md   # Release history
```

## Requirements

- Python 3.10+
- OpenRouter API key (free tier available)
- Optional: Tavily API key for web search

## License

MIT License
