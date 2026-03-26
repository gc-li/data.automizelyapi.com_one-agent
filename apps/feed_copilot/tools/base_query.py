"""
@Author: h.jin
@File: base_query.py
@Time: 2025/12/18
@Desc: Base query layer for product listing and products center operations
"""
from typing import Any, Dict

from core.clients.http_client import HttpClient
from core.configs.config import JSON_CONTENT_TYPE
from core.constants.constant import (
    AM_LLM_SESSION_ID,
    AM_LLM_USER_ID,
    KEY_AUTHORIZATION,
    KEY_CONTENT_TYPE,
    KEY_DATA,
)
from core.utils.context import (
    get_authorization,
    get_organization_id,
    get_session_id,
    get_user_id,
)
from feed_copilot.configs.config import PRODUCT_LISTINGS_DETAIL_URL, PRODUCTS_CENTER_PRODUCTS_URL


def _build_headers() -> Dict[str, str]:
    """Build standard HTTP headers for API requests.

    Returns:
        Dict[str, str]: A dictionary of HTTP headers.
    """

    headers = {
        KEY_AUTHORIZATION: get_authorization(),
        AM_LLM_USER_ID: get_user_id(),
        AM_LLM_SESSION_ID: get_session_id(),
        KEY_CONTENT_TYPE: JSON_CONTENT_TYPE,
    }

    return {k: v for k, v in headers.items() if v is not None}


def get_product_listing_by_id(product_listing_id: str) -> Dict[str, Any]:
    """Get product listing details by ID.

    Args:
        product_listing_id (str): The unique identifier of the product listing.

    Returns:
        Dict[str, Any]: The product listing data.

    Raises:
        ValueError: If parameters are missing or resource doesn't belong to organization.
    """

    organization_id = get_organization_id()

    if not organization_id:
        raise ValueError("Missing required parameter: organization_id")

    if not product_listing_id:
        raise ValueError("Missing required parameter: product_listing_id")

    url = f"{PRODUCT_LISTINGS_DETAIL_URL}/{product_listing_id}"
    resp_content = HttpClient.sync_get(url, _build_headers())
    data = resp_content.get(KEY_DATA, {})

    # Verify organization ownership
    if data.get("organization", {}).get("id") != organization_id:
        raise ValueError("The product listing does not belong to the organization")

    return data


def get_products_center_product_by_id(products_center_product_id: str) -> Dict[str, Any]:
    """Get products center product details by ID.

    Args:
        products_center_product_id (str): The unique identifier of the products center product.

    Returns:
        Dict[str, Any]: The products center product data.

    Raises:
        ValueError: If parameters are missing or resource doesn't belong to organization.
    """

    organization_id = get_organization_id()

    if not organization_id:
        raise ValueError("Missing required parameter: organization_id")

    if not products_center_product_id:
        raise ValueError("Missing required parameter: products_center_product_id")

    url = f"{PRODUCTS_CENTER_PRODUCTS_URL}/{products_center_product_id}"
    resp_content = HttpClient.sync_get(url, _build_headers())
    data = resp_content.get(KEY_DATA, {})

    # Verify organization ownership
    if data.get("organization", {}).get("id") != organization_id:
        raise ValueError("The products center product does not belong to the organization")

    return data


def update_product_listing_by_id(
    product_listing_id: str,
    payload: Dict[str, Any],
) -> Dict[str, Any]:
    """Update product listing by ID.

    Args:
        product_listing_id (str): The unique identifier of the product listing.
        payload (Dict[str, Any]): The complete update payload (must include all required fields).

    Returns:
        Dict[str, Any]: The updated product listing data.

    Raises:
        ValueError: If parameters are missing.
        Exception: For API errors.
    """

    organization_id = get_organization_id()

    if not organization_id:
        raise ValueError("Missing required parameter: organization_id")

    if not product_listing_id:
        raise ValueError("Missing required parameter: product_listing_id")

    url = f"{PRODUCT_LISTINGS_DETAIL_URL}/{product_listing_id}"
    resp_content = HttpClient.sync_put(url, _build_headers(), payload)

    return resp_content.get(KEY_DATA, {})
