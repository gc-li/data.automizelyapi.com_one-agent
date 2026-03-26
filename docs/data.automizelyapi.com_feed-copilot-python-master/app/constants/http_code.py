# !/usr/bin/env python
# encoding: utf-8
"""
@Author: xs.wu
@File: http_code.py
@Time: 2023/04/03
@Desc: HTTP 状态码
"""
HTTP_STATUS_META_CODE = {
    200: 20000,
    201: 20100,
    202: 20200,
    204: 20400,
    400: 40000,
    401: 40100,
    402: 40200,
    403: 40300,
    404: 40400,
    405: 40500,
    409: 40900,
    422: 42200,
    429: 42900,
    500: 50000,
    502: 50200,
    503: 50300,
    504: 50400,
}

HTTP_STATUS_CODE_TYPE = {
    200: "OK",
    201: "Created",
    202: "Accepted",
    204: "Deleted",
    400: "BadRequest",
    401: "Unauthorized",
    402: "RequestFailed",
    403: "Forbidden",
    404: "NotFound",
    405: "MethodNotAllowed",
    409: "Conflict",
    422: "UnprocessableEntity",
    429: "TooManyRequests",
    500: "InternalError",
    502: "InternalError",
    503: "InternalError",
    504: "InternalError",
}

HTTP_STATUS_CODE_MSG = {
    200: "Everything worked as expected.",
    201: "The request was successful, we created a new resource and the response body contains the representation.",
    202: "The request has been accepted for processing, but the processing has not been completed. ",
    204: "The request was successful; the resource was deleted.",
    400: "The request body is an invalid JSON.",
    401: "The API key is invalid.",
    402: "The parameters were valid but the request failed.",
    403: "The request is understood, but it has been refused or access is not allowed.",
    404: "The URI requested is invalid or the resource requested does not exist.",
    405: "You can't POST or PUT to the resource.",
    409: "The request conflicts with another request (perhaps due to using the same idempotent key).",
    422: "The data given in the request failed validation. Inspect the response for details.",
    429: "You have exceeded the API call rate limit. Default limit is 10 requests per second.",
    500: (
        "Something went wrong on AfterShip's end. "
        "Also, some error that cannot be retried happened on an external system that this call relies on."
    ),
    502: "Something went wrong on AfterShip's end.",
    503: "Something went wrong on AfterShip's end.",
    504: "Something went wrong on AfterShip's end.",
}
