# !/usr/bin/env python
# encoding: utf-8
"""
@Author: h.jin
@File: session_router.py
@Time: 2025/11/19
@Desc: 会话记录路由
"""
from fastapi import APIRouter, Request
from fastapi.responses import JSONResponse
from handlers.exception_handler import RouteExceptionHandler
from services.session_service import SessionService

router = APIRouter()
router.route_class = RouteExceptionHandler


@router.get("/feed-copilot/admin/v1/sessions")
async def list_sessions(request: Request) -> JSONResponse:
    """List all sessions.

    Args:
        request (Request): The list sessions request.

    Returns:
        JSONResponse: The list sessions response.
    """

    return await SessionService.list_sessions(request)


@router.get("/feed-copilot/admin/v1/sessions/{session_id}/events")
async def get_session_events(session_id: str, request: Request) -> JSONResponse:
    """Get all events for a specified session.

    Args:
        session_id (str): The session ID.
        request (Request): The get session events request.

    Returns:
        JSONResponse: The get session events response.
    """

    return await SessionService.get_session_events(session_id, request)
