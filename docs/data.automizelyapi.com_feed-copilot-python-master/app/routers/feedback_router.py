"""
@Author: k.liang
@File: feedback_router.py
@Time: 2025/12/17
@Desc: 反馈路由
"""
from fastapi import APIRouter, Request
from fastapi.responses import JSONResponse
from handlers.exception_handler import RouteExceptionHandler
from services.feedback_service import FeedbackService

router = APIRouter()
router.route_class = RouteExceptionHandler


@router.post("/feed-copilot/admin/v1/feedback")
async def feedback(request: Request) -> JSONResponse:
    """Feedback router.

    Args:
        request (Request): The feedback request.

    Returns:
        JSONResponse: The feedback response.
    """

    return await FeedbackService.do_service(request)
