# !/usr/bin/env python
# encoding: utf-8
"""
@Author: xs.xu
@File: exception_handler.py
@Time: 2023/04/03
@Desc: 异常处理
"""
import datetime
import json
from typing import Callable

from core.constants.http_code import (
    HTTP_STATUS_CODE_MSG,
    HTTP_STATUS_CODE_TYPE,
    HTTP_STATUS_META_CODE,
)
from core.exceptions.business_error_exception import (
    BusinessErrorException,
    InvalidJsonPayloadException,
)
from core.exceptions.internal_error_exception import InternalErrorException
from fastapi import HTTPException, Request, Response
from fastapi.encoders import jsonable_encoder
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse, StreamingResponse
from fastapi.routing import APIRoute
from pydantic import ValidationError
from core.schemas.response import Error, Meta, StandardResponse
from starlette.status import HTTP_422_UNPROCESSABLE_ENTITY
from core.utils.header import get_header_context
from core.utils.log import LogInfo, LogUtil


class RouteExceptionHandler(APIRoute):
    def get_route_handler(self) -> Callable:
        original_route_handler = super().get_route_handler()

        async def exception_handler(req: Request) -> Response:
            response = None
            start_time = datetime.datetime.now()
            try:
                log_info = LogInfo(
                    header_context=get_header_context(req),
                    request=await req.json() if req.method in ["POST", "PUT", "PATCH"] else None,
                )
            except json.JSONDecodeError:
                response = business_error_exception_handler(InvalidJsonPayloadException())
                return response
            try:
                response = await original_route_handler(req)
            except HTTPException as hexc:
                response = http_exception_handler(hexc)
                log_info.set_error(hexc)
            except ValidationError as vexc:
                response = request_validation_error_handler(vexc)
                log_info.set_error(vexc)
            except RequestValidationError as rveexc:
                response = request_validation_error_handler(rveexc)
                log_info.set_error(rveexc)
            except BusinessErrorException as bexc:
                response = business_error_exception_handler(bexc)
                log_info.set_error(bexc)
            except InternalErrorException as iexc:
                response = internal_error_exception_handler(iexc)
                log_info.set_error(iexc)
            except Exception as exc:
                try:
                    raise InternalErrorException from exc
                except InternalErrorException as iexc:
                    response = internal_error_exception_handler(iexc)
                    log_info.set_error(iexc)
            finally:
                if isinstance(response, JSONResponse):
                    end_time = datetime.datetime.now()
                    log_info.latency = round((end_time - start_time).total_seconds() * 1000, 2)
                    log_info.response = json.loads(response.body.decode("utf-8"))
                    log_info.status_code = response.status_code
                    if log_info.error_traceback:
                        LogUtil.error(log_info)
                    else:
                        LogUtil.info(log_info)
                elif isinstance(response, StreamingResponse):
                    original_body_iterator = response.body_iterator

                    async def _wrapped_body_iterator():
                        try:
                            collected_events = []
                            async for chunk in original_body_iterator:
                                collected_events.append(chunk)
                                yield chunk
                            log_info.response = collected_events
                            log_info.status_code = response.status_code
                        except Exception as exc:
                            try:
                                raise InternalErrorException from exc
                            except InternalErrorException as iexc:
                                error_response = internal_error_exception_handler(iexc)
                                log_info.response = json.loads(error_response.body.decode("utf-8"))
                                log_info.status_code = error_response.status_code
                                log_info.set_error(iexc)
                        finally:
                            end_time = datetime.datetime.now()
                            log_info.latency = round((end_time - start_time).total_seconds() * 1000, 2)
                            if log_info.error_traceback:
                                LogUtil.error(log_info)
                            else:
                                LogUtil.info(log_info)

                    response.body_iterator = _wrapped_body_iterator()

            return response

        return exception_handler


def http_exception_handler(exc: HTTPException) -> JSONResponse:
    resp = StandardResponse(
        meta=Meta(
            code=HTTP_STATUS_META_CODE[exc.status_code],
            type=HTTP_STATUS_CODE_TYPE[exc.status_code],
            message=HTTP_STATUS_CODE_MSG[exc.status_code],
        ),
        data=dict(),
    )

    return JSONResponse(content=jsonable_encoder(resp), status_code=exc.status_code)


def internal_error_exception_handler(exc: InternalErrorException) -> JSONResponse:
    resp = StandardResponse(
        meta=Meta(
            code=exc.meta_code,
            type=HTTP_STATUS_CODE_TYPE[exc.status_code],
            message=HTTP_STATUS_CODE_MSG[exc.status_code],
        ),
        data=dict(),
    )

    return JSONResponse(content=jsonable_encoder(resp), status_code=exc.status_code)


def request_validation_error_handler(exc: RequestValidationError) -> JSONResponse:
    resp = StandardResponse(
        meta=Meta(
            code=HTTP_STATUS_META_CODE[HTTP_422_UNPROCESSABLE_ENTITY],
            type=HTTP_STATUS_CODE_TYPE[HTTP_422_UNPROCESSABLE_ENTITY],
            message=HTTP_STATUS_CODE_MSG[HTTP_422_UNPROCESSABLE_ENTITY],
            errors=[Error(path=str(err["loc"]), info=err["msg"]) for err in exc.errors()],
        ),
        data=dict(),
    )

    return JSONResponse(content=jsonable_encoder(resp), status_code=HTTP_422_UNPROCESSABLE_ENTITY)


def business_error_exception_handler(exc: BusinessErrorException) -> JSONResponse:
    resp = StandardResponse(
        meta=Meta(
            code=exc.meta_code,
            type=HTTP_STATUS_CODE_TYPE[exc.status_code],
            message=HTTP_STATUS_CODE_MSG[exc.status_code],
            errors=[Error(path=exc.field, info=exc.detail)],
        ),
        data=dict(),
    )

    return JSONResponse(content=jsonable_encoder(resp), status_code=exc.status_code)
