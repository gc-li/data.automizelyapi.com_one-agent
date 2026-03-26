# !/usr/bin/env python
# encoding: utf-8
"""
@Author: k.liang
@File: feedback_service.py
@Time: 2025/12/17
@Desc: 反馈服务
"""
from typing import Dict

import newrelic.agent
from configs.langfuse import langfuse
from constants.constant import (
    AM_APP_KEY,
    AM_APP_PLATFORM,
    AM_ORGANIZATION_ID,
    KEY_IS_SUCCESS,
    KEY_RUN_ID,
    KEY_SCORE,
    KEY_THREAD_ID,
)
from constants.http_code import (
    HTTP_STATUS_CODE_MSG,
    HTTP_STATUS_CODE_TYPE,
    HTTP_STATUS_META_CODE,
)
from exceptions.business_error_exception import (
    InvalidParameterException,
    MissingHeaderException,
    MissingParameterException,
)
from fastapi import Request
from fastapi.encoders import jsonable_encoder
from fastapi.responses import JSONResponse
from schemas.request import FeedbackRequestData
from schemas.response import Meta, StandardResponse
from services.chat_service import ChatService
from starlette.status import HTTP_201_CREATED


class FeedbackService:
    @classmethod
    def _check_parameters(cls, req: Request, req_data: FeedbackRequestData) -> None:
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
        meta = Meta(
            code=HTTP_STATUS_META_CODE[HTTP_201_CREATED],
            type=HTTP_STATUS_CODE_TYPE[HTTP_201_CREATED],
            message=HTTP_STATUS_CODE_MSG[HTTP_201_CREATED],
        )
        resp = StandardResponse(meta=meta, data=resp_data)

        return JSONResponse(content=jsonable_encoder(resp), status_code=HTTP_201_CREATED)

    @classmethod
    @newrelic.agent.function_trace()
    async def do_service(cls, req: Request) -> JSONResponse:
        req_data = FeedbackRequestData(**await req.json())
        cls._check_parameters(req, req_data)
        await ChatService._verify_copilot_feature(req)
        trace_id = ChatService._build_trace_id(req_data.thread_id, req_data.run_id)
        langfuse.create_score(
            trace_id=trace_id, score_id=trace_id, name="user_feedback", value=req_data.score, comment=req_data.comment
        )
        resp_data = {KEY_IS_SUCCESS: True}

        return cls._process_standard_response(resp_data)
