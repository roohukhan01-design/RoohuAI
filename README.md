# Roohu AI

A multi-agent AI assistant with memory, tools, and orchestration capabilities.

## Features

- **Multi-Agent System**: Specialized agents for coding, research, image generation, video scripts, social media, voice, and vision
- **Manager Agent**: Routes user requests to appropriate specialized agents
- **Planner Agent**: Breaks complex tasks into clear, actionable steps
- **Orchestrator**: Executes multiple agents in sequence for complex workflows
- **Long-Term Memory**: User profile and conversation history persistence
- **Tool Manager**: Secure Python execution and web search capabilities
- **OpenRouter LLM Integration**: Access to multiple LLM models via OpenRouter

## Architecture

```
RoohuAI/
├── agents/           # Specialized agents
│   ├── manager.py    # Request routing
│   ├── orchestrator.py  # Multi-agent coordination
│   ├── planner.py    # Task planning
│   ├── coding.py     # Code generation
│   ├── research.py   # Research & analysis
│   ├── image.py      # Image prompt engineering
│   ├── video.py      # Video script writing
│   ├── social.py     # Social media content
│   ├── voice.py      # Voice assistant responses
│   └── vision.py     # Image analysis (placeholder)
├── brain/            # Core LLM & prompting
│   ├── llm.py        # OpenRouter client
│   ├── router.py     # Agent routing logic
│   └── prompts.py    # System prompts
├── config/           # Configuration
│   ├── settings.py   # Environment settings
│   ├── logging_config.py  # Logging setup
│   └── exceptions.py # Custom exceptions
├── memory/           # Long-term memory
│   └── store.py      # Profile & history storage
├── tools/            # External tools
│   ├── tool_manager.py    # Tool routing
│   ├── python_executor.py # Secure Python execution
│   └── web_search.py      # Tavily web search
├── tests/            # Unit tests
├── main.py           # Entry point
├── pyproject.toml    # Project configuration
└── requirements.txt  # Dependencies
```

## Installation

```bash
# Clone the repository
cd RoohuAI

# Create virtual environment
python -m venv venv
venv\Scripts\activate  # Windows
# source venv/bin/activate  # Linux/Mac

# Install dependencies
pip install -r requirements.txt
```

## Environment Setup

Copy `.env.example` to `.env`:

**Windows**
```cmd
copy .env.example .env
```

**Linux/macOS**
```bash
cp .env.example .env
```

Then edit `.env` and insert your own API keys.

Required variables:
- `OPENROUTER_API_KEY` — Your OpenRouter API key
- `TAVILY_API_KEY` — Your Tavily API key (optional, for web search)

Optional variables:
- `OPENROUTER_MODEL` — Model to use (default: `nvidia/nemotron-3-ultra-550b-a55b:free`)
- `OPENROUTER_BASE_URL` — API base URL (default: `https://openrouter.ai/api/v1`)

> **Note:** `.env` is intentionally ignored by Git (see `.gitignore`). Never commit your API keys.

## Usage

```bash
python main.py
```

Then chat with Roohu AI:

```
You: create a python script to fetch weather data
You: plan a website for my portfolio
You: search for latest AI news
You: run python\nprint("Hello World")
```

## Agents

| Agent | Purpose |
|-------|---------|
| Coding Agent | Write, debug, and explain code |
| Research Agent | Deep research and analysis |
| Image Agent | Generate image prompts for Midjourney/DALL-E |
| Video Agent | Write YouTube/Shorts/Reels scripts |
| Social Agent | Create social media posts and captions |
| Planner Agent | Create roadmaps and action plans |
| Voice Agent | Generate conversational responses |
| Vision Agent | Analyze images (placeholder) |

## Tools

| Tool | Trigger | Example |
|------|---------|---------|
| Python Executor | `run python` / `execute python` | `run python\nx = 2 + 2\nprint(x)` |
| Web Search | `search` / `latest` / `news` | `search python tutorials` |
| File Reader | `read file` | `read file test.txt` |
| Image Generator | `image` / `draw` / `logo` | `generate image logo` |

## Testing

```bash
# Run all tests
python -m pytest tests/ -v

# Run with coverage
python -m pytest tests/ --cov=agents --cov=brain --cov=memory --cov=tools

# Type checking
python -m mypy agents/ brain/ config/ memory/ tools/ main.py

# Linting
python -m ruff check .
```

## Development

### Code Quality

- **Type hints**: Full type annotations throughout
- **Docstrings**: All public functions documented
- **Logging**: Structured logging to `logs/roohu.log`
- **Exceptions**: Custom exception hierarchy
- **Security**: Sandboxed Python execution with deny-list

### Project Structure Conventions

- One class/function per file where practical
- Explicit imports (no `import *`)
- Type hints on all public APIs
- Logging instead of print statements
- Custom exceptions for error handling

## License

MIT License