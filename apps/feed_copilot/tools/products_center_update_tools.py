"""
@Author: h.jin
@File: products_center_update_tools.py
@Time: 2025/12/15
@Desc: Products center update related tools
"""
import json
from typing import List, Optional

from core.clients.http_client import HttpClient
from feed_copilot.configs.config import (
    PRODUCTS_CENTER_BUNDLED_LISTINGS_URL,
    PRODUCTS_CENTER_COLLECTIONS_URL,
    PRODUCTS_CENTER_COMBINED_LISTINGS_URL,
)
from core.constants.constant import KEY_DATA
from feed_copilot.tools.base_query import _build_headers
from core.utils.context import get_organization_id, get_source_platform, get_source_store_key


def create_products_center_collection(
    name: str,
    description: str,
    collection_type: str = "manual",
    products_center_product_ids: Optional[List[str]] = None,
) -> str:
    """Create a new products center collection in the feed admin.

    This function creates a new products center collection to group products together. Collections can be used
    to organize products and create combined listings product.

    Args:
        name (str): Products center collection name (required).
        description (str): Products center collection description (required).
        collection_type (str, optional): Products center collection type. Defaults to "manual".
            Available types: "manual", "smart"
        product_ids (List[str], optional): List of products center product IDs to add to the collection.

    Returns:
        str: A JSON string containing the created products center collection details.
            Example: {"id": "...", "organization": {...}, "source": {...}, "name": "...", ...}
            Returns error message if the request fails.
    """

    # Build request parameters
    organization_id = get_organization_id()
    source_store_key = get_source_store_key()
    source_platform = get_source_platform()

    # validate required parameters
    if not organization_id or not source_store_key or not source_platform:
        return json.dumps(
            {
                "error": "Missing required parameters: organization_id, source_store_key, source_platform",
                "collection": None,
            }
        )

    if not name or not description:
        return json.dumps({"error": "Missing required parameters: name, description", "collection": None})

    payload = {
        "organization": {"id": organization_id},
        "source": {"key": source_store_key, "platform": source_platform},
        "name": name,
        "description": description,
        "type": collection_type,
    }

    if products_center_product_ids is not None:
        payload["product_ids"] = products_center_product_ids

    try:
        resp_content = HttpClient.sync_post(PRODUCTS_CENTER_COLLECTIONS_URL, _build_headers(), payload)
        data = resp_content.get(KEY_DATA, {})
        return json.dumps(data)
    except Exception as e:
        return json.dumps({"error": str(e), "collection": None})


def update_products_center_collection(
    collection_id: str,
    name: Optional[str] = None,
    description: Optional[str] = None,
    collection_type: Optional[str] = None,
    products_center_product_ids: Optional[List[str]] = None,
) -> str:
    """Update an existing products center collection in the feed admin.

    This function updates a products center collection's information and product associations.
    You can update the name, description, type, and the list of products center product IDs in the collection.

    Args:
        collection_id (str): Products center collection ID to update (required).
        name (str, optional): New products center collection name.
        description (str, optional): New products center collection description.
        collection_type (str, optional): New products center collection type ("manual" or "smart").
        products_center_product_ids (List[str], optional): New list of products center product IDs. This will replace
            the existing products center product IDs in the collection. The order of these IDs determines the order of
            the products in the collection. To reorder products, simply rearrange the IDs in this list.

    Returns:
        str: A JSON string containing the updated products center collection details.
            Example: {"id": "...", "organization": {...}, "source": {...}, "name": "...", ...}
            Returns error message if the request fails.
    """

    # Build request parameters
    organization_id = get_organization_id()
    source_store_key = get_source_store_key()
    source_platform = get_source_platform()

    # validate required parameters
    if not organization_id or not source_store_key or not source_platform:
        return json.dumps(
            {
                "error": "Missing required parameters: organization_id, source_store_key, source_platform",
                "collection": None,
            }
        )

    if not collection_id:
        return json.dumps({"error": "Missing required parameter: collection_id", "collection": None})

    payload = {
        "organization": {"id": organization_id},
        "source": {"key": source_store_key, "platform": source_platform},
    }

    if name is not None:
        payload["name"] = name
    if description is not None:
        payload["description"] = description
    if collection_type is not None:
        payload["type"] = collection_type
    if products_center_product_ids is not None:
        payload["product_ids"] = products_center_product_ids

    url = f"{PRODUCTS_CENTER_COLLECTIONS_URL}/{collection_id}"

    try:
        resp_content = HttpClient.sync_put(url, _build_headers(), payload)
        data = resp_content.get(KEY_DATA, {})
        return json.dumps(data)
    except Exception as e:
        return json.dumps({"error": str(e), "collection": None})


def create_products_center_consolidate_listing_rule(
    products_center_collection_id: str,
    title_source_fields: Optional[List[str]] = None,
    description_source_fields: Optional[List[str]] = None,
    media_source_fields: Optional[List[str]] = None,
    variant_options: Optional[List[dict]] = None,
) -> str:
    """Create a products center consolidate listing rule based on a products center collection.

    This function creates a products center consolidate listing rule that defines how multiple products
    center products from a collection are merged into a single consolidate listing product for sales
    channels. You can configure how the title, description, media, and variants are combined from
    the source products center products.

    Args:
        products_center_collection_id (str): The products center collection ID (required).
        title_source_fields (List[str], optional): Source fields for title.
            Defaults to ["first_product"]. Available options: ["first_product"]
        description_source_fields (List[str], optional): Source fields for description.
            Defaults to ["first_product"]. Available options: ["first_product"]
        media_source_fields (List[str], optional): Source fields for media.
            Defaults to ["first_product"]. Available options: ["first_product", "all_products"]
        variant_options (List[dict], optional): Variant option configurations.
            Each option should be a dict with variant combination rules.

    Returns:
        str: A JSON string containing the created consolidate listing rule details.
            Example: {"id": "...", "organization": {...}, "source": {...}, "setting": {...}, ...}
            Returns error message if the request fails.
    """

    # Build request parameters
    organization_id = get_organization_id()
    source_store_key = get_source_store_key()
    source_platform = get_source_platform()

    # validate required parameters
    if not organization_id or not source_store_key or not source_platform:
        return json.dumps(
            {
                "error": "Missing required parameters: organization_id, source_store_key, source_platform",
                "consolidate_listing_rule": None,
            }
        )

    if not products_center_collection_id:
        return json.dumps(
            {"error": "Missing required parameter: products_center_collection_id", "consolidate_listing_rule": None}
        )

    # Build setting with default values
    setting = {
        "title": {"source_fields": title_source_fields or ["first_product"]},
        "description": {"source_fields": description_source_fields or ["first_product"]},
        "media": {"source_fields": media_source_fields or ["first_product"]},
        "variant_options": variant_options or [],
    }

    payload = {
        "organization": {"id": organization_id},
        "source": {"key": source_store_key, "platform": source_platform},
        "setting": setting,
        "products_center_collection_id": products_center_collection_id,
    }

    try:
        resp_content = HttpClient.sync_post(PRODUCTS_CENTER_COMBINED_LISTINGS_URL, _build_headers(), payload)
        data = resp_content.get(KEY_DATA, {})
        return json.dumps(data)
    except Exception as e:
        return json.dumps({"error": str(e), "consolidate_listing_rule": None})


def create_products_center_bundled_listing_rule(
    bundle_components: List[dict],
    price_type: str = "percentage",
    price_value: int = 100,
    title: Optional[str] = None,
    description: Optional[str] = None,
) -> str:
    """Create a products center bundled listing rule to generate a bundle product.

    This function creates a bundled listing rule that defines how multiple source products are bundled
    into a single bundle product. Bundle products combine multiple items that are sold together.

    Args:
        bundle_components (List[dict]): List of bundle components (required). Each component defines
            how source products are bundled. Component structure:
            {
                "type": "simple_merge" or "simple_default",
                    - "simple_merge": Combines variants from source products into bundle variants
                    - "simple_default": Uses a fixed variant from the source product
                "product_ids": ["product_id_1", "product_id_2", ...],  # Source product IDs
                "option_values": [  # Variant mapping configurations
                    {
                        "state": "enabled",
                        "relations": [
                            {"product_id": "...", "variant_id": "...", "count": 1}
                        ]
                    }
                ],
                "option_name_mapping": [  # Optional, for simple_merge type
                    {"source_id": "option_id", "mapping_name": "Color"}
                ],
                "customize_option_name": "Color & Size"  # Optional custom option name
            }
        price_type (str, optional): Price calculation type. Defaults to "percentage".
            - "percentage": Bundle price = sum of component prices * (price_value / 100)
            - "fixed": Bundle price = fixed price_value
        price_value (int, optional): Price value. Defaults to 100.
            - For "percentage": 100 means 100% of total component prices
            - For "fixed": The absolute price value
        title (str, optional): Bundle product title. If not provided, auto-generated from components.
        description (str, optional): Bundle product description.

    Returns:
        str: A JSON string containing the created bundled listing rule details including:
            - id: Bundled listing rule ID
            - product_id: The created bundle product ID
            - setting: Bundle rule settings
            - bundled: Build status
            Returns error message if the request fails.
    """

    # Build request parameters
    organization_id = get_organization_id()
    source_store_key = get_source_store_key()
    source_platform = get_source_platform()

    # validate required parameters
    if not organization_id or not source_store_key or not source_platform:
        return json.dumps(
            {
                "error": "Missing required parameters: organization_id, source_store_key, source_platform",
                "bundled_listing_rule": None,
            }
        )

    if not bundle_components or len(bundle_components) == 0:
        return json.dumps(
            {
                "error": "Missing required parameter: bundle_components (at least one component required)",
                "bundled_listing_rule": None,
            }
        )

    # Build setting
    setting = {
        "price_setting": {
            "type": price_type,
            "value": price_value,
        },
        "bundle_rules": {
            "components": bundle_components,
        },
    }

    payload = {
        "organization_id": organization_id,
        "source_app_key": source_store_key,
        "source_app_platform": source_platform,
        "setting": setting,
    }

    # Add optional product base info
    product_base_info = {}
    if title is not None:
        product_base_info["title"] = title
    if description is not None:
        product_base_info["description"] = description

    if product_base_info:
        payload["product_base_info"] = product_base_info

    try:
        resp_content = HttpClient.sync_post(PRODUCTS_CENTER_BUNDLED_LISTINGS_URL, _build_headers(), payload)
        data = resp_content.get(KEY_DATA, {})
        return json.dumps(data)
    except Exception as e:
        return json.dumps({"error": str(e), "bundled_listing_rule": None})
