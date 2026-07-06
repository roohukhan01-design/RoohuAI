"""Agent Communication - Structured communication between agents."""

import asyncio
from collections.abc import Callable
from dataclasses import dataclass, field
from datetime import datetime
from enum import Enum
from typing import Any

from config.logging_config import logger


class MessageType(Enum):
    """Types of messages between agents."""
    REQUEST = "request"
    RESPONSE = "response"
    NOTIFICATION = "notification"
    ERROR = "error"
    HANDOFF = "handoff"


@dataclass
class AgentMessage:
    """Structured message between agents."""
    message_id: str
    sender: str
    recipient: str
    message_type: MessageType
    payload: dict[str, Any]
    timestamp: datetime = field(default_factory=datetime.now)
    correlation_id: str | None = None
    metadata: dict[str, Any] = field(default_factory=dict)


class AgentRegistry:
    """Registry of available agents and their capabilities."""

    def __init__(self):
        self.agents: dict[str, dict[str, Any]] = {}
        self.message_handlers: dict[str, list[Callable]] = {}

    def register_agent(self, name: str, capabilities: list[str], handler: Callable):
        """Register an agent with its capabilities."""
        self.agents[name] = {
            "name": name,
            "capabilities": capabilities,
            "handler": handler,
            "registered_at": datetime.now()
        }
        logger.info(f"Registered agent: {name} with capabilities: {capabilities}")

    def get_agent(self, name: str) -> dict[str, Any] | None:
        """Get agent info by name."""
        return self.agents.get(name)

    def find_agent_for_capability(self, capability: str) -> str | None:
        """Find an agent that has a specific capability."""
        for name, info in self.agents.items():
            if capability in info["capabilities"]:
                return name
        return None

    def list_agents(self) -> list[dict[str, Any]]:
        """List all registered agents."""
        return [
            {
                "name": name,
                "capabilities": info["capabilities"],
                "registered_at": info["registered_at"].isoformat()
            }
            for name, info in self.agents.items()
        ]


class AgentCommunicator:
    """Handles communication between agents."""

    def __init__(self, registry: AgentRegistry):
        self.registry = registry
        self.message_queue: asyncio.Queue = asyncio.Queue()
        self.running = False
        self.message_history: list[dict[str, Any]] = []

    async def send_message(self, message: AgentMessage) -> bool:
        """Send a message to an agent."""
        try:
            await self.message_queue.put(message)
            logger.debug(f"Message queued: {message.sender} -> {message.recipient}")
            return True
        except Exception as e:
            logger.error(f"Failed to queue message: {e}")
            return False

    async def send_request(
        self,
        sender: str,
        recipient: str,
        payload: dict[str, Any],
        correlation_id: str | None = None
    ) -> bool:
        """Send a request message."""
        message = AgentMessage(
            message_id=f"msg_{datetime.now().timestamp()}",
            sender=sender,
            recipient=recipient,
            message_type=MessageType.REQUEST,
            payload=payload,
            correlation_id=correlation_id
        )
        return await self.send_message(message)

    async def send_response(
        self,
        sender: str,
        recipient: str,
        payload: dict[str, Any],
        correlation_id: str
    ) -> bool:
        """Send a response message."""
        message = AgentMessage(
            message_id=f"msg_{datetime.now().timestamp()}",
            sender=sender,
            recipient=recipient,
            message_type=MessageType.RESPONSE,
            payload=payload,
            correlation_id=correlation_id
        )
        return await self.send_message(message)

    async def handoff(
        self,
        sender: str,
        recipient: str,
        payload: dict[str, Any],
        context: dict[str, Any]
    ) -> bool:
        """Handoff task to another agent with context."""
        message = AgentMessage(
            message_id=f"msg_{datetime.now().timestamp()}",
            sender=sender,
            recipient=recipient,
            message_type=MessageType.HANDOFF,
            payload=payload,
            metadata={"context": context}
        )
        return await self.send_message(message)

    async def process_messages(self):
        """Process messages from the queue."""
        self.running = True
        while self.running:
            try:
                message = await asyncio.wait_for(
                    self.message_queue.get(),
                    timeout=1.0
                )
                await self._deliver_message(message)
            except asyncio.TimeoutError:
                continue
            except Exception as e:
                logger.error(f"Error processing message: {e}")

    async def _deliver_message(self, message: AgentMessage):
        """Deliver message to recipient agent."""
        recipient_info = self.registry.get_agent(message.recipient)
        if not recipient_info:
            logger.warning(f"Agent not found: {message.recipient}")
            return

        handler = recipient_info["handler"]
        try:
            if asyncio.iscoroutinefunction(handler):
                await handler(message)
            else:
                handler(message)
        except Exception as e:
            logger.error(f"Error delivering message to {message.recipient}: {e}")

    def stop(self):
        """Stop processing messages."""
        self.running = False

    def get_message_history(self, limit: int = 100) -> list[dict[str, Any]]:
        """Get message history."""
        return self.message_history[-limit:]


# Global instances
agent_registry = AgentRegistry()
agent_communicator = AgentCommunicator(agent_registry)


# Default agent handlers
async def default_browser_handler(message: AgentMessage):
    """Default handler for browser agent."""
    logger.info(f"Browser agent received: {message.message_type.value}")


async def default_coding_handler(message: AgentMessage):
    """Default handler for coding agent."""
    logger.info(f"Coding agent received: {message.message_type.value}")


async def default_research_handler(message: AgentMessage):
    """Default handler for research agent."""
    logger.info(f"Research agent received: {message.message_type.value}")


async def default_vision_handler(message: AgentMessage):
    """Default handler for vision agent."""
    logger.info(f"Vision agent received: {message.message_type.value}")


async def default_voice_handler(message: AgentMessage):
    """Default handler for voice agent."""
    logger.info(f"Voice agent received: {message.message_type.value}")


async def default_file_manager_handler(message: AgentMessage):
    """Default handler for file manager agent."""
    logger.info(f"File manager agent received: {message.message_type.value}")


async def default_terminal_handler(message: AgentMessage):
    """Default handler for terminal agent."""
    logger.info(f"Terminal agent received: {message.message_type.value}")


# Register default agents
def register_default_agents():
    """Register default RoohuAI agents."""
    agent_registry.register_agent("browser", ["web_browsing", "search", "screenshot"], default_browser_handler)
    agent_registry.register_agent("coding", ["code_generation", "debugging", "refactoring"], default_coding_handler)
    agent_registry.register_agent("research", ["web_search", "information_gathering", "analysis"], default_research_handler)
    agent_registry.register_agent("vision", ["image_analysis", "screenshot", "ocr"], default_vision_handler)
    agent_registry.register_agent("voice", ["speech_to_text", "text_to_speech", "voice_commands"], default_voice_handler)
    agent_registry.register_agent("file_manager", ["file_operations", "search", "compression"], default_file_manager_handler)
    agent_registry.register_agent("terminal", ["command_execution", "scripting"], default_terminal_handler)


# Initialize default agents
register_default_agents()


# Convenience functions
async def send_agent_request(sender: str, recipient: str, payload: dict[str, Any]) -> bool:
    """Send a request from one agent to another."""
    return await agent_communicator.send_request(sender, recipient, payload)


async def send_agent_response(sender: str, recipient: str, payload: dict[str, Any], correlation_id: str) -> bool:
    """Send a response from one agent to another."""
    return await agent_communicator.send_response(sender, recipient, payload, correlation_id)


async def handoff_to_agent(sender: str, recipient: str, payload: dict[str, Any], context: dict[str, Any]) -> bool:
    """Handoff a task to another agent."""
    return await agent_communicator.handoff(sender, recipient, payload, context)


def get_available_agents() -> list[dict[str, Any]]:
    """Get list of available agents."""
    return agent_registry.list_agents()


def find_agent(capability: str) -> str | None:
    """Find agent with specific capability."""
    return agent_registry.find_agent_for_capability(capability)
