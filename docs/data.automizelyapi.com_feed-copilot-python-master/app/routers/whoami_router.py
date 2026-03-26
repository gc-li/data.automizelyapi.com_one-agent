# !/usr/bin/env python
# encoding: utf-8
"""
@Author: zk.xu
@File: whoami_router.py
@Time: 2022/03/25
@Desc: 健康探查路由
"""
from constants.http_code import HTTP_STATUS_CODE_MSG, HTTP_STATUS_CODE_TYPE
from fastapi import APIRouter
from fastapi.encoders import jsonable_encoder
from fastapi.responses import JSONResponse
from schemas.response import Meta, StandardResponse
from starlette.status import HTTP_200_OK

router = APIRouter()


@router.get("/v1/whoami")
def whoami() -> JSONResponse:
    """Health check.

    Returns:
        JSONResponse: The response of health check.
    """

    return JSONResponse(
        content=jsonable_encoder(
            StandardResponse(
                meta=Meta(
                    code=HTTP_200_OK,
                    type=HTTP_STATUS_CODE_TYPE[HTTP_200_OK],
                    message=HTTP_STATUS_CODE_MSG[HTTP_200_OK],
                )
            )
        )
    )
