# !/usr/bin/env python
# encoding: utf-8
"""
@Author: k.liang
@File: chat_router.py
@Time: 2025/11/06
@Desc: 对话路由
"""
from ag_ui.core import RunAgentInput
from fastapi import APIRouter, Request
from fastapi.responses import StreamingResponse
from handlers.exception_handler import RouteExceptionHandler
from services.chat_service import ChatService

router = APIRouter()
router.route_class = RouteExceptionHandler


@router.post("/feed-copilot/admin/v1/chat")
async def chat(input_data: RunAgentInput, request: Request) -> StreamingResponse:
    """Chat router.

    Args:
        input_data (RunAgentInput): The AG-UI agent input.
        request (Request): The chat request.

    Returns:
        StreamingResponse: The chat response.
    """

    return await ChatService.do_service(input_data, request)
