# !/usr/bin/env python
# encoding: utf-8
"""
@Author: xs.wu
@File: header.py
@Time: 2023/04/03
@Desc: Header 相关工具
"""
from core.constants.constant import AM_CONSUMER_USERNAME, AM_TRACE_CONTEXT


def process_trace_context(req):
    """Get trace context and consumer name from request.

    Args:
        req (Request): The request object.

    Returns:
        Tuple[str, str]: The trace context and consumer name.
    """

    trace_context = req.headers.get(AM_TRACE_CONTEXT, None)
    consumer_name = req.headers.get(AM_CONSUMER_USERNAME, None)

    return trace_context, consumer_name


def get_header_context(req):
    """Get trace id and consumer name from request.

    Args:
        req (Request): The request object.

    Returns:
        Tuple[str, str]: The trace id and consumer name.
    """

    trace_context, consumer_name = process_trace_context(req)
    if trace_context:
        try:
            trace_id = trace_context.split("/")[0]
        except Exception:
            trace_id = None
    else:
        trace_id = None

    return trace_id, consumer_name
