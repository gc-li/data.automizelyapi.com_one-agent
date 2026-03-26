"""Feedback router factory — creates feedback scoring endpoint for any Sub Agent."""
from typing import Awaitable, Callable, Optional

from fastapi import APIRouter, Request
from fastapi.responses import JSONResponse

from agent_framework.handlers.exception_handler import RouteExceptionHandler
from agent_framework.services.feedback_service import FeedbackService


def create_feedback_router(
    prefix: str,
    feature_verify_fn: Optional[Callable[[Request], Awaitable[None]]] = None,
) -> APIRouter:
    """Create a feedback router for a Sub Agent.

    Args:
        prefix: URL path prefix (e.g., '/feed-copilot/admin/v1').
        feature_verify_fn: Optional async callback for business feature verification.

    Returns:
        APIRouter: Configured router with feedback endpoint.
    """
    router = APIRouter()
    router.route_class = RouteExceptionHandler

    @router.post(f"{prefix}/feedback")
    async def feedback(request: Request) -> JSONResponse:
        return await FeedbackService.do_service(request, feature_verify_fn)

    return router
