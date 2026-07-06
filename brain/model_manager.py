"""Model Manager - Support multiple AI providers with easy switching."""

import os
from dataclasses import dataclass, field
from enum import Enum
from typing import Any

from config.logging_config import logger


class ModelProvider(Enum):
    """Supported AI model providers."""
    OPENROUTER = "openrouter"
    OPENAI = "openai"
    ANTHROPIC = "anthropic"
    GEMINI = "gemini"
    OLLAMA = "ollama"


@dataclass
class ModelConfig:
    """Configuration for a specific model."""
    provider: ModelProvider
    model_name: str
    api_key: str | None = None
    base_url: str | None = None
    temperature: float = 0.7
    max_tokens: int = 4096
    extra_params: dict[str, Any] = field(default_factory=dict)

    def to_dict(self) -> dict[str, Any]:
        """Convert to dictionary."""
        return {
            "provider": self.provider.value,
            "model_name": self.model_name,
            "api_key": self.api_key,
            "base_url": self.base_url,
            "temperature": self.temperature,
            "max_tokens": self.max_tokens,
            "extra_params": self.extra_params
        }

    @classmethod
    def from_dict(cls, data: dict[str, Any]) -> 'ModelConfig':
        """Create from dictionary."""
        return cls(
            provider=ModelProvider(data["provider"]),
            model_name=data["model_name"],
            api_key=data.get("api_key"),
            base_url=data.get("base_url"),
            temperature=data.get("temperature", 0.7),
            max_tokens=data.get("max_tokens", 4096),
            extra_params=data.get("extra_params", {})
        )


class ModelManager:
    """Manages multiple AI model configurations and providers."""

    # Predefined model configurations
    PREDEFINED_MODELS = {
        ModelProvider.OPENROUTER: [
            "nvidia/nemotron-3-ultra-550b-a55b:free",
            "google/gemini-flash-1.5",
            "anthropic/claude-3.5-sonnet",
            "openai/gpt-4o",
            "meta-llama/llama-3.1-405b-instruct",
        ],
        ModelProvider.OPENAI: [
            "gpt-4o",
            "gpt-4o-mini",
            "gpt-4-turbo",
            "gpt-3.5-turbo",
        ],
        ModelProvider.ANTHROPIC: [
            "claude-3.5-sonnet",
            "claude-3-opus",
            "claude-3-haiku",
        ],
        ModelProvider.GEMINI: [
            "gemini-1.5-pro",
            "gemini-1.5-flash",
        ],
        ModelProvider.OLLAMA: [
            "llama3.1:70b",
            "llama3.1:8b",
            "codellama:34b",
            "mistral:7b",
        ],
    }

    def __init__(self):
        self.configs: dict[str, ModelConfig] = {}
        self.active_config: str | None = None
        self._load_from_env()

    def _load_from_env(self):
        """Load model configuration from environment variables."""
        # OpenRouter (existing)
        openrouter_key = os.getenv("OPENROUTER_API_KEY")
        if openrouter_key:
            self.add_config(
                "openrouter-default",
                ModelConfig(
                    provider=ModelProvider.OPENROUTER,
                    model_name=os.getenv("OPENROUTER_MODEL", "nvidia/nemotron-3-ultra-550b-a55b:free"),
                    api_key=openrouter_key,
                    base_url=os.getenv("OPENROUTER_BASE_URL", "https://openrouter.ai/api/v1"),
                )
            )
            self.active_config = "openrouter-default"

        # OpenAI
        openai_key = os.getenv("OPENAI_API_KEY")
        if openai_key:
            self.add_config(
                "openai-default",
                ModelConfig(
                    provider=ModelProvider.OPENAI,
                    model_name="gpt-4o-mini",
                    api_key=openai_key,
                )
            )

        # Anthropic
        anthropic_key = os.getenv("ANTHROPIC_API_KEY")
        if anthropic_key:
            self.add_config(
                "anthropic-default",
                ModelConfig(
                    provider=ModelProvider.ANTHROPIC,
                    model_name="claude-3.5-sonnet",
                    api_key=anthropic_key,
                )
            )

        # Gemini
        gemini_key = os.getenv("GEMINI_API_KEY")
        if gemini_key:
            self.add_config(
                "gemini-default",
                ModelConfig(
                    provider=ModelProvider.GEMINI,
                    model_name="gemini-1.5-flash",
                    api_key=gemini_key,
                )
            )

        # Ollama (local)
        ollama_url = os.getenv("OLLAMA_BASE_URL", "http://localhost:11434")
        self.add_config(
            "ollama-default",
            ModelConfig(
                provider=ModelProvider.OLLAMA,
                model_name="llama3.1:8b",
                base_url=ollama_url,
            )
        )

    def add_config(self, name: str, config: ModelConfig):
        """Add a model configuration."""
        self.configs[name] = config
        if not self.active_config:
            self.active_config = name
        logger.info(f"Added model config: {name} ({config.provider.value}/{config.model_name})")

    def remove_config(self, name: str) -> bool:
        """Remove a model configuration."""
        if name in self.configs:
            del self.configs[name]
            if self.active_config == name:
                self.active_config = next(iter(self.configs)) if self.configs else None
            return True
        return False

    def set_active(self, name: str) -> bool:
        """Set the active model configuration."""
        if name in self.configs:
            self.active_config = name
            logger.info(f"Active model changed to: {name}")
            return True
        return False

    def get_active(self) -> ModelConfig | None:
        """Get the active model configuration."""
        if self.active_config and self.active_config in self.configs:
            return self.configs[self.active_config]
        return None

    def get_config(self, name: str) -> ModelConfig | None:
        """Get a specific model configuration."""
        return self.configs.get(name)

    def list_configs(self) -> list[dict[str, Any]]:
        """List all model configurations."""
        return [
            {
                "name": name,
                "provider": config.provider.value,
                "model": config.model_name,
                "active": name == self.active_config
            }
            for name, config in self.configs.items()
        ]

    def get_available_models(self, provider: ModelProvider) -> list[str]:
        """Get available models for a provider."""
        return self.PREDEFINED_MODELS.get(provider, [])

    def create_client(self, config: ModelConfig | None = None) -> Any:
        """Create an API client for the given configuration."""
        config = config or self.get_active()
        if not config:
            raise ValueError("No model configuration available")

        if config.provider == ModelProvider.OPENROUTER:
            from openai import OpenAI
            return OpenAI(
                api_key=config.api_key,
                base_url=config.base_url
            )
        elif config.provider == ModelProvider.OPENAI:
            from openai import OpenAI
            return OpenAI(api_key=config.api_key)
        elif config.provider == ModelProvider.ANTHROPIC:
            import anthropic
            return anthropic.Anthropic(api_key=config.api_key)
        elif config.provider == ModelProvider.GEMINI:
            import google.generativeai as genai
            genai.configure(api_key=config.api_key)
            return genai
        elif config.provider == ModelProvider.OLLAMA:
            import ollama
            return ollama.Client(host=config.base_url)
        else:
            raise ValueError(f"Unsupported provider: {config.provider}")

    def chat(self, messages: list[dict[str, str]], config: ModelConfig | None = None, **kwargs) -> str:
        """Send a chat completion request."""
        config = config or self.get_active()
        if not config:
            raise ValueError("No model configuration available")

        client = self.create_client(config)

        if config.provider == ModelProvider.OPENROUTER:
            response = client.chat.completions.create(
                model=config.model_name,
                messages=messages,
                temperature=config.temperature,
                max_tokens=config.max_tokens,
                **kwargs
            )
            return response.choices[0].message.content

        elif config.provider == ModelProvider.OPENAI:
            response = client.chat.completions.create(
                model=config.model_name,
                messages=messages,
                temperature=config.temperature,
                max_tokens=config.max_tokens,
                **kwargs
            )
            return response.choices[0].message.content

        elif config.provider == ModelProvider.ANTHROPIC:
            response = client.messages.create(
                model=config.model_name,
                messages=messages,
                max_tokens=config.max_tokens,
                temperature=config.temperature,
                **kwargs
            )
            return response.content[0].text

        elif config.provider == ModelProvider.GEMINI:
            model = client.GenerativeModel(config.model_name)
            response = model.generate_content(
                messages[-1]["content"],
                generation_config={
                    "temperature": config.temperature,
                    "max_output_tokens": config.max_tokens,
                }
            )
            return response.text

        elif config.provider == ModelProvider.OLLAMA:
            response = client.chat(
                model=config.model_name,
                messages=messages,
                options={
                    "temperature": config.temperature,
                    "num_predict": config.max_tokens,
                }
            )
            return response["message"]["content"]

        raise ValueError(f"Unsupported provider: {config.provider}")


# Global model manager instance
model_manager = ModelManager()


def get_active_model() -> ModelConfig | None:
    """Get the currently active model."""
    return model_manager.get_active()


def set_active_model(name: str) -> bool:
    """Set the active model."""
    return model_manager.set_active(name)


def list_models() -> list[dict[str, Any]]:
    """List all available models."""
    return model_manager.list_configs()


def chat_with_model(messages: list[dict[str, str]], model_name: str | None = None, **kwargs) -> str:
    """Send a chat message using the active or specified model."""
    config = model_manager.get_config(model_name) if model_name else None
    return model_manager.chat(messages, config, **kwargs)
