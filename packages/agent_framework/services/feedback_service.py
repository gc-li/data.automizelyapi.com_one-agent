# !/usr/bin/env python
# encoding: utf-8
"""
@File: feedback_service.py
@Desc: Generic feedback service — Langfuse score submission with graceful degradation (FWRK-07).
       Feature verification is injectable via feature_verify_fn callback.
"""
from typing import Awaitable, Callable, Dict, Optional

try:
    import newrelic.agent

    _nr_trace = newrelic.agent.function_trace()
except ImportError:
    _nr_trace = lambda f: f  # no-op decorator

from fastapi import Request
from fastapi.responses import JSONResponse
from starlette.status import HTTP_201_CREATED

from agent_framework.configs.langfuse import langfuse
from agent_framework.services.chat_service import ChatService
from core.constants.constant import (
    AM_APP_KEY,
    AM_APP_PLATFORM,
    AM_ORGANIZATION_ID,
    KEY_IS_SUCCESS,
    KEY_RUN_ID,
    KEY_SCORE,
    KEY_THREAD_ID,
)
from core.constants.http_code import (
    HTTP_STATUS_CODE_MSG,
    HTTP_STATUS_CODE_TYPE,
    HTTP_STATUS_META_CODE,
)
from core.exceptions.business_error_exception import (
    InvalidParameterException,
    MissingHeaderException,
    MissingParameterException,
)
from core.schemas.request import FeedbackRequestData
from core.schemas.response import Meta, StandardResponse


class FeedbackService:
    @classmethod
    def _check_parameters(cls, req: Request, req_data: FeedbackRequestData) -> None:
        """Validate required request headers and body parameters.

        Args:
            req: The incoming FastAPI request.
            req_data: The parsed feedback request payload.

        Raises:
            MissingHeaderException: If a required header is absent.
            MissingParameterException: If a required body field is absent.
            InvalidParameterException: If score is outside the valid range [0, 1].
        """
        if not req.headers.get(AM_ORGANIZATION_ID):
            raise MissingHeaderException(AM_ORGANIZATION_ID)
        if not req.headers.get(AM_APP_PLATFORM):
            raise MissingHeaderException(AM_APP_PLATFORM)
        if not req.headers.get(AM_APP_KEY):
            raise MissingHeaderException(AM_APP_KEY)
        if not req_data.thread_id:
            raise MissingParameterException(KEY_THREAD_ID)
        if not req_data.run_id:
            raise MissingParameterException(KEY_RUN_ID)
        if req_data.score is None:
            raise MissingParameterException(KEY_SCORE)
        if not (0 <= req_data.score <= 1):
            raise InvalidParameterException(KEY_SCORE)

    @classmethod
    def _process_standard_response(cls, resp_data: Dict) -> JSONResponse:
        """Build a standard 201 JSON response.

        Args:
            resp_data: The data payload to include in the response.

        Returns:
            JSONResponse: Standard response with meta and data.
        """
        meta = Meta(
            code=HTTP_STATUS_META_CODE[HTTP_201_CREATED],
            type=HTTP_STATUS_CODE_TYPE[HTTP_201_CREATED],
            message=HTTP_STATUS_CODE_MSG[HTTP_201_CREATED],
        )
        resp = StandardResponse(meta=meta, data=resp_data)
        return JSONResponse(content=resp.model_dump(), status_code=HTTP_201_CREATED)

    @classmethod
    @_nr_trace
    async def do_service(
        cls,
        req: Request,
        feature_verify_fn: Optional[Callable[[Request], Awaitable[None]]] = None,
    ) -> JSONResponse:
        """Submit user feedback score to Langfuse.

        Langfuse scoring is skipped gracefully when the client is None (e.g., local dev).
        Feature verification is injectable via callback (D-05, D-06, D-07).

        Args:
            req: The incoming FastAPI request containing feedback JSON body.
            feature_verify_fn: Optional async callable(Request) -> None for feature gating.

        Returns:
            JSONResponse: Standard 201 response indicating success.
        """
        req_data = FeedbackRequestData(**await req.json())
        cls._check_parameters(req, req_data)
        if feature_verify_fn is not None:
            await feature_verify_fn(req)
        trace_id = ChatService._build_trace_id(req_data.thread_id, req_data.run_id)
        if langfuse is not None:
            langfuse.create_score(
                trace_id=trace_id,
                score_id=trace_id,
                name="user_feedback",
                value=req_data.score,
                comment=req_data.comment,
            )
        resp_data = {KEY_IS_SUCCESS: True}
        return cls._process_standard_response(resp_data)
