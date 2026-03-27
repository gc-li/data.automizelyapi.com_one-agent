"""One Agent Framework — reusable ADK framework layer.

Public API:
    BaseAgent: Base class for all Sub Agent implementations.
    create_agent: Factory function to create LlmAgent for a Sub Agent.
    create_adk_agent: Wrap LlmAgent into ADKAgent with App and session service.
    ChatService: Generic chat service with SSE streaming.
    SessionService: Session list and event query service.
    FeedbackService: User feedback scoring service.
    create_chat_router: Router factory for chat endpoint.
    create_session_router: Router factory for session endpoints.
    create_feedback_router: Router factory for feedback endpoint.
    CustomGemini: Custom Gemini model adapter for LLM Gateway proxy.
    load_agent_prompt: Load agent instruction from Langfuse or local file.
"""
from agent_framework.base_agent import BaseAgent
from agent_framework.handlers.agent_factory import create_agent
from agent_framework.services.chat_service import ChatService, create_adk_agent
from agent_framework.services.session_service import SessionService
from agent_framework.services.feedback_service import FeedbackService
from agent_framework.routers.chat_router import create_chat_router
from agent_framework.routers.session_router import create_session_router
from agent_framework.routers.feedback_router import create_feedback_router
from agent_framework.models.custom_gemini import CustomGemini
from agent_framework.configs.prompt_loader import load_agent_prompt

__all__ = [
    "BaseAgent",
    "create_agent",
    "create_adk_agent",
    "ChatService",
    "SessionService",
    "FeedbackService",
    "create_chat_router",
    "create_session_router",
    "create_feedback_router",
    "CustomGemini",
    "load_agent_prompt",
]
