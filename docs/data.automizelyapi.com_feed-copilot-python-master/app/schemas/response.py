# !/usr/bin/env python
# encoding: utf-8
"""
@Author: xs.wu
@File: response.py
@Time: 2023/04/03
@Desc: 响应体
"""
from typing import Generic, Optional, TypeVar

from pydantic import BaseModel

T = TypeVar("T")


class Error(BaseModel):
    path: Optional[str] = None
    info: Optional[str] = None


class Meta(BaseModel):
    code: Optional[int] = None
    type: Optional[str] = None
    message: Optional[str] = None
    errors: Optional[list[Error]] = None


class StandardResponse(BaseModel, Generic[T]):
    meta: Meta
    data: T = None
