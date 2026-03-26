# !/usr/bin/env python
# encoding: utf-8
"""
@Author: h.jin
@File: recommend_service.py
@Time: 2026/03/19
@Desc: Attribute recommendation service
"""
import json

import newrelic.agent
from constants.constant import (
    AM_ACCOUNT_ID,
    AM_APP_KEY,
    AM_APP_PLATFORM,
    AM_CHANNEL_KEY,
    AM_CHANNEL_PLATFORM,
    AM_ORGANIZATION_ID,
    KEY_AUTHORIZATION,
    KEY_PRODUCT_LISTING_IDS,
)
from constants.http_code import (
    HTTP_STATUS_CODE_MSG,
    HTTP_STATUS_CODE_TYPE,
    HTTP_STATUS_META_CODE,
)
from exceptions.business_error_exception import (
    MissingHeaderException,
    MissingParameterException,
)
from fastapi import Request
from fastapi.encoders import jsonable_encoder
from fastapi.responses import JSONResponse
from schemas.request import RecommendAttributesRequestData
from schemas.response import Meta, StandardResponse
from starlette.status import HTTP_200_OK
from tools.product_listing_recommend_tools import recommend_bulk_edit_attributes
from utils.context import RequestContext, clear_request_context, set_request_context


class RecommendService:
    @classmethod
    def _check_parameters(cls, req: Request, req_data: RecommendAttributesRequestData) -> None:
        if not req.headers.get(AM_ORGANIZATION_ID):
            raise MissingHeaderException(AM_ORGANIZATION_ID)
        if not req.headers.get(AM_APP_PLATFORM):
            raise MissingHeaderException(AM_APP_PLATFORM)
        if not req.headers.get(AM_APP_KEY):
            raise MissingHeaderException(AM_APP_KEY)
        if not req_data.product_listing_ids:
            raise MissingParameterException(KEY_PRODUCT_LISTING_IDS)

    @classmethod
    @newrelic.agent.function_trace()
    async def do_service(cls, req: Request) -> JSONResponse:
        req_data = RecommendAttributesRequestData(**await req.json())
        cls._check_parameters(req, req_data)

        context = RequestContext(
            organization_id=req.headers.get(AM_ORGANIZATION_ID),
            channel_key=req.headers.get(AM_CHANNEL_KEY),
            channel_platform=req.headers.get(AM_CHANNEL_PLATFORM),
            app_platform=req.headers.get(AM_APP_PLATFORM),
            source_store_key=req.headers.get(AM_APP_KEY),
            source_platform=req.headers.get(AM_APP_PLATFORM),
            account_id=req.headers.get(AM_ACCOUNT_ID),
            authorization=req.headers.get(KEY_AUTHORIZATION),
        )
        set_request_context(context)

        try:
            product_listing_ids = ",".join(req_data.product_listing_ids)
            result = json.loads(recommend_bulk_edit_attributes(product_listing_ids))
        finally:
            clear_request_context()

        resp = StandardResponse(
            meta=Meta(
                code=HTTP_STATUS_META_CODE[HTTP_200_OK],
                type=HTTP_STATUS_CODE_TYPE[HTTP_200_OK],
                message=HTTP_STATUS_CODE_MSG[HTTP_200_OK],
            ),
            data=result,
        )

        return JSONResponse(content=jsonable_encoder(resp), status_code=HTTP_200_OK)
