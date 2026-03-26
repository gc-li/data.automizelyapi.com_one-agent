# !/usr/bin/env python
# encoding: utf-8
"""
@Author: xs.wu
@File: dataflow.py
@Time: 2023/04/04
@Desc: 数据流
"""
import json
from typing import Any

from fastapi.encoders import jsonable_encoder


class Dataflow:
    def __init__(self, trace_id: str, consumer_name: str, request: Any = None):
        self.trace_id = trace_id
        self.consumer_name = consumer_name
        self.request = request
        self.response = None

    def __str__(self):
        data_dict = self.__dict__
        for key, value in data_dict.items():
            data_dict[key] = jsonable_encoder(value)

        return json.dumps(data_dict, ensure_ascii=False)

    @classmethod
    def from_request(cls, header_context: tuple[str, str], request: Any):
        trace_id, consumer_name = header_context

        return cls(trace_id, consumer_name, request)
