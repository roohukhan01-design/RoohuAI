# RoohuAI v2.1.0 — Autonomous AI Assistant

A multi-agent AI assistant with a desktop GUI, task execution engine, voice control, and plugin system.

## Features

### v2.1 Highlights
- **Desktop GUI** — PySide6 interface with chat, task progress, live logs, timeline, agent status, and notifications
- **Task Execution Engine** — Autonomous multi-step plan execution with parallel step support
- **Agent Communication** — Typed messaging (request/response/broadcast/handoff) between agents
- **Approval System** — Risk-level approvals for destructive actions (file delete, terminal commands)
- **Model Manager** — Multi-provider support: OpenRouter, OpenAI, Anthropic, Gemini, Ollama
- **Plugin System** — Auto-discovered plugins with manifest configuration
- **Task Memory** — SQLite-persisted execution history with query support
- **Live Streaming** — Real-time execution updates via callbacks to GUI

### Core Capabilities
- **12 Specialized Agents**: Coding, Research, Browser, Voice, Vision, Image, Video, Social, Planner, Orchestrator, Manager, Voice Assistant
- **9 Tools**: Web Search, File Manager, Desktop Automation, Vision/OCR, Python Executor, Terminal, Speech-to-Text, Text-to-Speech, Browser Control
- **Memory System**: User profiles, conversation history, task history persistence

## Quick Start

```bash
# Clone and enter
git clone <url>
cd RoohuAI

# Create virtual environment
python -m venv venv
venv\Scripts\activate  # Windows

# Install dependencies
pip install -r requirements.txt

# Configure API keys
copy .env.example .env

# Run GUI (recommended)
python main.py --gui

# Or run CLI
python main.py
```

## Project Stats

| Metric | Count |
|--------|-------|
| Python files | 48 |
| Lines of code | 5,821 |
| Agents | 12 |
| Tools | 9 |
| Tests | 4 test files |
| AI providers | 5 (OpenRouter, OpenAI, Anthropic, Gemini, Ollama) |
| Voice features | STT (faster-whisper), TTS (edge-tts) |
| Browser features | Navigation, fill, click, scroll, screenshot, JS execution |
| File formats | txt, py, json, csv, md, html, css, js |
| Desktop features | Mouse control, keyboard, screenshot, OCR, file manager |
