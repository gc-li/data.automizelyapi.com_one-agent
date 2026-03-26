# !/usr/bin/env python
# encoding: utf-8
"""
@Author: h.jin
@File: session_service.py
@Time: 2025/11/19
@Desc: 会话记录服务
"""
from datetime import datetime, timezone
from typing import Dict, Optional

import newrelic.agent
from configs.config import AGENT_NAME
from constants.constant import AM_APP_KEY, AM_APP_PLATFORM, AM_ORGANIZATION_ID
from constants.http_code import (
    HTTP_STATUS_CODE_MSG,
    HTTP_STATUS_CODE_TYPE,
    HTTP_STATUS_META_CODE,
)
from exceptions.business_error_exception import (
    MissingHeaderException,
    NotFoundException,
)
from fastapi import Request
from fastapi.encoders import jsonable_encoder
from fastapi.responses import JSONResponse
from handlers.chat_handler import session_service
from schemas.response import Meta, StandardResponse
from services.chat_service import ChatService
from starlette.status import HTTP_200_OK
from utils.log import LogUtil


class SessionService:
    @classmethod
    def _timestamp_to_utc(cls, timestamp: Optional[float]) -> Optional[str]:
        """Convert Unix timestamp to UTC formatted string.

        Args:
            timestamp (float, optional): Unix timestamp.

        Returns:
            Optional[str]: UTC formatted string, e.g., "2025-11-19T00:54:33Z".
        """

        if timestamp is None:
            return None

        try:
            dt = datetime.fromtimestamp(timestamp, tz=timezone.utc)

            return dt.strftime("%Y-%m-%dT%H:%M:%SZ")
        except Exception as e:
            LogUtil.error(f"Failed to convert timestamp {timestamp} to UTC: {e}", exception=e)

            return None

    @classmethod
    def _check_parameters(cls, req: Request) -> None:
        if not req.headers.get(AM_ORGANIZATION_ID):
            raise MissingHeaderException(AM_ORGANIZATION_ID)
        if not req.headers.get(AM_APP_PLATFORM):
            raise MissingHeaderException(AM_APP_PLATFORM)
        if not req.headers.get(AM_APP_KEY):
            raise MissingHeaderException(AM_APP_KEY)

    @classmethod
    def _process_standard_response(cls, resp_data: Dict) -> JSONResponse:
        meta = Meta(
            code=HTTP_STATUS_META_CODE[HTTP_200_OK],
            type=HTTP_STATUS_CODE_TYPE[HTTP_200_OK],
            message=HTTP_STATUS_CODE_MSG[HTTP_200_OK],
        )
        resp = StandardResponse(meta=meta, data=resp_data)

        return JSONResponse(content=jsonable_encoder(resp), status_code=HTTP_200_OK)

    @classmethod
    @newrelic.agent.function_trace()
    async def list_sessions(cls, req: Request) -> JSONResponse:
        """Get the list of user sessions."""

        cls._check_parameters(req)
        await ChatService._verify_copilot_feature(req)
        user_id = ChatService._build_user_id(req)
        app_name = AGENT_NAME
        list_sessions_response = await session_service.list_sessions(app_name=app_name, user_id=user_id)
        sessions = []
        for session in list_sessions_response.sessions:
            session_dict = {
                "id": session.id,
                "app_name": session.app_name,
                "user_id": session.user_id,
                "state": session.state,
                "updated_at": cls._timestamp_to_utc(session.last_update_time),
            }
            sessions.append(session_dict)
        resp_data = {
            "sessions": sessions,
            "pagination": {
                "page": 1,
                "total": len(sessions),
            },
        }

        return cls._process_standard_response(resp_data)

    @classmethod
    @newrelic.agent.function_trace()
    async def get_session_events(cls, session_id: str, req: Request) -> JSONResponse:
        """Get events for a specific session."""

        cls._check_parameters(req)
        await ChatService._verify_copilot_feature(req)
        user_id = ChatService._build_user_id(req)
        app_name = AGENT_NAME
        session = await session_service.get_session(app_name=app_name, user_id=user_id, session_id=session_id)
        if not session:
            raise NotFoundException("session", session_id)
        events = []
        for event in session.events:
            event_dict = {
                "id": event.id,
                "invocation_id": event.invocation_id,
                "author": event.author,
                "created_at": cls._timestamp_to_utc(event.timestamp),
                "turn_complete": event.turn_complete,
                "partial": event.partial,
            }
            if event.content:
                content_dict = {
                    "role": event.content.role if hasattr(event.content, "role") else None,
                    "parts": [],
                }
                if hasattr(event.content, "parts") and event.content.parts:
                    for part in event.content.parts:
                        if hasattr(part, "text") and part.text:
                            content_dict["parts"].append({"text": part.text})
                        elif hasattr(part, "data"):
                            content_dict["parts"].append(
                                {
                                    "data_type": part.mime_type if hasattr(part, "mime_type") else None,
                                    "data_size": len(part.data) if part.data else 0,
                                }
                            )
                event_dict["content"] = content_dict
            if event.actions:
                actions_dict = {}
                if event.actions.state_delta:
                    actions_dict["state_delta"] = event.actions.state_delta
                if event.actions.artifact_delta:
                    actions_dict["artifact_delta"] = event.actions.artifact_delta
                if event.actions.transfer_to_agent:
                    actions_dict["transfer_to_agent"] = event.actions.transfer_to_agent
                if event.actions.escalate:
                    actions_dict["escalate"] = event.actions.escalate
                event_dict["actions"] = actions_dict
            if event.error_code:
                event_dict["error_code"] = event.error_code
            if event.error_message:
                event_dict["error_message"] = event.error_message
            if event.interrupted:
                event_dict["interrupted"] = event.interrupted
            if event.custom_metadata:
                event_dict["custom_metadata"] = event.custom_metadata
            events.append(event_dict)
        resp_data = {
            "session": {
                "id": session.id,
                "app_name": session.app_name,
                "user_id": session.user_id,
                "state": session.state,
                "updated_at": cls._timestamp_to_utc(session.last_update_time),
            },
            "events": events,
            "pagination": {
                "page": 1,
                "total": len(events),
            },
        }

        return cls._process_standard_response(resp_data)
