"""
@File: request.py
@Desc: Request models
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
