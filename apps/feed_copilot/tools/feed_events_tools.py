"""
@Author: h.jin
@File: feed_events_tools.py
@Time: 2026/01/21
@Desc: Feed events related tools
"""
import json

from core.clients.http_client import HttpClient
from core.constants.constant import KEY_DATA
from core.utils.context import get_organization_id
from feed_copilot.configs.config import FEED_SERVICE_EVENTS_URL
from feed_copilot.tools.base_query import _build_headers


def get_feed_events_by_resource_id(
    resource_id: str,
    page: int = 1,
    limit: int = 10,
) -> str:
    """Query feed event logs by resource ID.

    This function retrieves feed events for a given resource ID (e.g. product_listing_id,
    sales_channel_variant_id, products_center_product_id) to help audit listing operations.

    Args:
        resource_id (str): The resource ID to query (required).
        page (int, optional): Page number. Defaults to 1.
        limit (int, optional): Number of results per page. Defaults to 10.

    Returns:
        str: A JSON string containing the events list and pagination info if available.
            Returns error message if the request fails.

    Example:
        >>> get_feed_events_by_resource_id("a93b78ba643a440aa2cfe7c6293e74d6", page=1, limit=1)
        Returns the latest event logs for the resource.
    """

    organization_id = get_organization_id()
    if not organization_id:
        return json.dumps({"error": "Missing required parameter: organization_id", "events": None})

    if not resource_id:
        return json.dumps({"error": "Missing required parameter: resource_id", "events": None})

    params = {
        "organization_id": organization_id,
        "resource_id": resource_id,
        "page": page,
        "limit": limit,
    }

    try:
        resp_content = HttpClient.sync_get(FEED_SERVICE_EVENTS_URL, _build_headers(), params)
        data = resp_content.get(KEY_DATA, {})
        return json.dumps(data)
    except Exception as e:
        return json.dumps({"error": str(e), "events": None})
