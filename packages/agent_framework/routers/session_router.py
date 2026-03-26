"""Session router factory — creates session list/detail endpoints for any Sub Agent."""
from typing import Awaitable, Callable, Optional

from fastapi import APIRouter, Request
from fastapi.responses import JSONResponse

from agent_framework.handlers.exception_handler import RouteExceptionHandler
from agent_framework.services.session_service import SessionService


def create_session_router(
    prefix: str,
    app_name: str,
    feature_verify_fn: Optional[Callable[[Request], Awaitable[None]]] = None,
) -> APIRouter:
    """Create a session router for a Sub Agent.

    Args:
        prefix: URL path prefix (e.g., '/feed-copilot/admin/v1').
        app_name: Agent application name for session service queries.
        feature_verify_fn: Optional async callback for business feature verification.

    Returns:
        APIRouter: Configured router with list_sessions and get_session_events endpoints.
    """
    router = APIRouter()
    router.route_class = RouteExceptionHandler

    @router.get(f"{prefix}/sessions")
    async def list_sessions(request: Request) -> JSONResponse:
        return await SessionService.list_sessions(request, app_name, feature_verify_fn)

    @router.get(f"{prefix}/sessions/{{session_id}}/events")
    async def get_session_events(session_id: str, request: Request) -> JSONResponse:
        return await SessionService.get_session_events(session_id, request, app_name, feature_verify_fn)

    return router
