# !/usr/bin/env python
# encoding: utf-8
"""
@Author: xs.wu
@File: log.py
@Time: 2023/04/03
@Desc: 日志相关工具
"""
import json
import logging.config
import traceback

from core.constants.constant import LOGGER_ACCESS, LOGGER_ERROR, PATH_LOG_CONFIG


class LogInfo:
    def __init__(
        self,
        request_ip=None,
        header_context=(None, None),
        request=None,
        response=None,
        latency=None,
        error_type=None,
        error_traceback=None,
        status_code=None,
    ):
        trace_id, consumer_name = header_context
        self.trace_id = trace_id
        self.request_ip = request_ip
        self.consumer_name = consumer_name
        self.request = request
        self.response = response
        self.latency = latency
        self.error_type = error_type
        self.error_traceback = error_traceback
        self.status_code = status_code

    def __str__(self):
        return json.dumps(self.__dict__, ensure_ascii=False)

    def set_error(self, exc: Exception):
        self.error_type = str(type(exc))
        self.error_traceback = "".join(traceback.format_exception(type(exc), value=exc, tb=exc.__traceback__))


class LogUtil:
    logging.config.fileConfig(PATH_LOG_CONFIG)

    logger_acc = logging.getLogger(LOGGER_ACCESS)
    logger_err = logging.getLogger(LOGGER_ERROR)

    @classmethod
    def debug(cls, message):
        cls.logger_acc.debug(message)

    @classmethod
    def info(cls, message):
        cls.logger_acc.info(message)

    @classmethod
    def warning(cls, message):
        cls.logger_acc.warning(message)

    @classmethod
    def error(cls, message, exception=None):
        if exception:
            cls.logger_err.error(message, exception)
        else:
            cls.logger_err.error(message)

    @classmethod
    def critical(cls, message, exception=None):
        if exception:
            cls.logger_err.critical(message, exception)
        else:
            cls.logger_err.critical(message)
