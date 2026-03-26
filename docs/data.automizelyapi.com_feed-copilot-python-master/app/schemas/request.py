# !/usr/bin/env python
# encoding: utf-8
"""
@Author: k.liang
@File: request.py
@Time: 2025/12/17
@Desc: 请求体
"""
from typing import Optional

from pydantic import BaseModel


class FeedbackRequestData(BaseModel):
    thread_id: Optional[str] = None
    run_id: Optional[str] = None
    score: Optional[float] = None  # 0-1 float for LLM evaluation regression
    comment: Optional[str] = None


class RecommendAttributesRequestData(BaseModel):
    product_listing_ids: list[str]
