"""Chat router factory — creates parameterized chat endpoint for any Sub Agent."""
from typing import Awaitable, Callable, Optional

from ag_ui.core import RunAgentInput
from ag_ui_adk import ADKAgent
from fastapi import APIRouter, Request
from fastapi.responses import StreamingResponse

from agent_framework.handlers.exception_handler import RouteExceptionHandler
from agent_framework.services.chat_service import ChatService


def create_chat_router(
    prefix: str,
    agent: ADKAgent,
    feature_verify_fn: Optional[Callable[[Request], Awaitable[None]]] = None,
) -> APIRouter:
    """Create a chat router for a Sub Agent.

    Per D-09: Factory function with prefix parameter.
    Per D-10: route_class = RouteExceptionHandler.
    Per D-12: Sub Agent passes its own prefix (e.g., '/feed-copilot/admin/v1').

    Args:
        prefix: URL path prefix (e.g., '/feed-copilot/admin/v1').
            Final endpoint will be '{prefix}/chat'.
        agent: ADKAgent instance (created via create_adk_agent).
        feature_verify_fn: Optional async callback for business feature verification.

    Returns:
        APIRouter: Configured router ready to include in FastAPI app.
    """
    router = APIRouter()
    router.route_class = RouteExceptionHandler

    @router.post(f"{prefix}/chat")
    async def chat(input_data: RunAgentInput, request: Request) -> StreamingResponse:
        return await ChatService.do_service(input_data, request, agent, feature_verify_fn)

    return router
