# !/usr/bin/env python
# encoding: utf-8
"""
@Author: h.jin
@File: recommend_router.py
@Time: 2026/03/19
@Desc: Attribute recommendation router
"""
from fastapi import APIRouter, Request
from fastapi.responses import JSONResponse
from agent_framework.handlers.exception_handler import RouteExceptionHandler
from feed_copilot.services.recommend_service import RecommendService

router = APIRouter()
router.route_class = RouteExceptionHandler


@router.post("/feed-copilot/admin/v1/recommend-attributes")
async def recommend_attributes(request: Request) -> JSONResponse:
    """Recommend attribute values for a list of product listings.

    Args:
        request (Request): The request containing product_listing_ids in the body.

    Returns:
        JSONResponse: Recommendations for each listing including attributes and shipping info.
    """

    return await RecommendService.do_service(request)
