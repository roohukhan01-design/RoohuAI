# Changelog

## v2.1.0 (Release Candidate)

### New Features
- **Graphical User Interface**: Full PySide6 desktop GUI with chat, task progress, live logs, execution timeline, agent status cards, and notifications
- **Task Execution Engine**: Autonomous execution of multi-step plans with parallel step support
- **Agent Communication System**: Inter-agent messaging with typed messages (request, response, broadcast, handoff)
- **Approval System**: Risk-level based approval (low/medium/high/critical) for destructive actions
- **Model Manager**: Multi-provider support (OpenRouter, OpenAI, Anthropic, Gemini, Ollama) with easy switching
- **Plugin System**: Plugin discovery and loading with manifest-based configuration
- **Task Memory**: SQLite-based persistence for task execution history
- **Live Streaming**: Real-time execution updates via callback system for GUI integration
- **Voice Agent**: Speech-to-text (faster-whisper) and text-to-speech (edge-tts) capabilities
- **Desktop Control**: File manager, desktop automation, screenshot with OCR, and terminal tool

### Improvements
- Parallel step execution using ThreadPoolExecutor
- Color-coded execution log (blue=planning, yellow=working, green=success, red=error)
- Timeline view with step-by-step execution tracking
- Agent status cards with live status indicators (idle/working/waiting/error)
- Desktop notifications for task completion, failure, and approval requests
- Typing indicator during LLM response generation
- Stop generation and retry buttons in chat

### Bug Fixes
- Fixed circular imports between agents, brain, and router modules
- Fixed duplicate keyword lists in manager agent routing
- Removed unused browser_run duplicate import

### Security
- .env file ignored via .gitignore
- .env.example with placeholder values for reference
- Approval system prevents destructive actions without user consent

### Performance
- Task memory uses SQLite with indexed queries
- Plugin system lazy-loads plugins
- Thread pool with configurable max_parallel workers

### Breaking Changes
- None. Fully backward compatible with v2.0.

## v2.0.0

### Features
- Multi-agent system with specialized agents (coding, research, browser, voice, vision, image, video, social)
- Planner and orchestrator for multi-step task execution
- Tool manager with web search, file operations, browser automation, Python execution
- Memory store for user profile and conversation history
- Configuration via environment variables
