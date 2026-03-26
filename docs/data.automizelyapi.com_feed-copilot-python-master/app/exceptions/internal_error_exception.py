# !/usr/bin/env python
# encoding: utf-8
"""
@Author: xs.wu
@File: internal_error_exception.py
@Time: 2023/04/03
@Desc: 内部异常处理
"""
from constants.http_code import HTTP_STATUS_META_CODE
from starlette.status import HTTP_500_INTERNAL_SERVER_ERROR


class InternalErrorException(Exception):
    def __init__(self) -> None:
        """Internal error exception.

        Raises:
            InternalErrorException: An internal error has occurred.
        """

        self.status_code = HTTP_500_INTERNAL_SERVER_ERROR
        self.meta_code = HTTP_STATUS_META_CODE[HTTP_500_INTERNAL_SERVER_ERROR]
        self.detail = "An internal error has occurred."

    def __str__(self) -> str:
        class_name = self.__class__.__name__

        return f"{class_name}(status_code={self.status_code!r}, meta_code={self.meta_code!r}, detail={self.detail!r})"
