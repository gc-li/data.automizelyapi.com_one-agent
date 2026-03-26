"""
@Author: h.jin
@File: products_center_tools.py
@Time: 2025/12/03
@Desc: Products center related tools for collections, consolidate listing rules, and bundled listing rules
"""
import json
from typing import Optional

from core.clients.http_client import HttpClient
from feed_copilot.configs.config import (
    PRODUCTS_CENTER_BUNDLED_LISTINGS_URL,
    PRODUCTS_CENTER_COLLECTIONS_URL,
    PRODUCTS_CENTER_COMBINED_LISTINGS_URL,
)
from core.constants.constant import KEY_DATA
from feed_copilot.tools.base_query import _build_headers, get_products_center_product_by_id
from feed_copilot.tools.helpers import extract_essential_products_center_product_info
from core.utils.context import get_organization_id, get_source_platform, get_source_store_key


def get_products_center_collections(
    page: int = 1,
    limit: int = 10,
    name: Optional[str] = None,
    id: Optional[str] = None,
) -> str:
    """Get products center collections created in Feed.

    This function retrieves Feed-created product collections that group products together.
    These collections can be used to create consolidate listing rules and are editable via Feed tools.
    Note: Shopify collections are not included here; they are managed in Shopify.

    Args:
        page (int, optional): Page number. Defaults to 1.
        limit (int, optional): Number of results per page. Defaults to 10. Maximum 1000.
        name (str, optional): Name of the collection.
        id (str, optional): Collection ID.

    Returns:
        str: A JSON string containing the products center collections list, pagination info, and parameter string.
            Example: {"collections": [...], "pagination": {...}, "parameter_string": "..."}
            Each collection includes:
            - id: Collection ID
            - organization: Organization information (id)
            - source: Source app information (key, platform)
            - name: Collection name
            - description: Collection description
            - type: Collection type (manual/smart)
            - setting: Collection settings
            - relations: Array of product relations in the collection
            * collection_id: The collection ID
            * product_id: The products center product ID in the collection
            * position: Position of the product in the collection
            * created_at, updated_at: Timestamps
            - created_at, updated_at, deleted_at: Timestamps
            Returns error message if the request fails.
    """

    # Build query parameters
    organization_id = get_organization_id()
    source_store_key = get_source_store_key()
    source_platform = get_source_platform()

    # validate required parameters
    if not organization_id or not source_store_key or not source_platform:
        return json.dumps(
            {
                "error": "Missing required parameters: organization_id, source_store_key, source_platform",
                "collections": None,
            }
        )

    params = {
        "organization_id": organization_id,
        "source_app_key": source_store_key,
        "source_app_platform": source_platform,
        "page": page,
        "limit": limit,
    }

    if name is not None:
        params["name"] = name

    if id is not None:
        params["ids"] = id

    try:
        resp_content = HttpClient.sync_get(PRODUCTS_CENTER_COLLECTIONS_URL, _build_headers(), params)
        data = resp_content.get(KEY_DATA, {})
        result = {
            "collections": data.get("collections", []),
            "pagination": data.get("pagination", {}),
            "parameter_string": data.get("parameter_string", ""),
        }
        return json.dumps(result)
    except Exception as e:
        return json.dumps({"error": str(e), "collections": None})


def get_products_center_consolidate_listing_rules(
    page: int = 1,
    limit: int = 10,
    id: Optional[str] = None,
    products_center_collection_id: Optional[str] = None,
    products_center_product_id: Optional[str] = None,
) -> str:
    """Get products center consolidate listing rules from the feed admin.

    This function retrieves products center consolidate listing rules that are created from products center collections.
    Consolidate listing rules define how multiple source products are merged into a single consolidate listing product
    for sales channels.

    Use this to trace the source of a consolidate listing product:
    - Query by products_center_product_id to find the rule that created a specific consolidate listing.
    - If the rule contains products_center_collection_id → Collection created in Feed (editable via Feed tools).
    - If no products_center_collection_id → Collection from Shopify (guide merchant to adjust in Shopify).

    Args:
        page (int, optional): Page number. Defaults to 1.
        limit (int, optional): Number of results per page. Defaults to 10. Maximum 1000.
        id (str, optional): Consolidate listing rule ID.
        products_center_collection_id (str, optional): The products center collection ID used to
            create the consolidate listing rule.
        products_center_product_id (str, optional): The products center product ID (consolidate listing)
            to find its rule.

    Returns:
        str: A JSON string containing the products center consolidate listing rules list, pagination info,
            and parameter string.
            Example: {"consolidate_listing_rules": [...], "pagination": {...}, "parameter_string": "..."}
            Each consolidate listing rule includes:
            - id: Consolidate listing rule ID
            - organization: Organization information
            - source: Source app information
            - setting: Consolidate listing rule settings (title, description, media sources, variants)
            - products_center_collection_id: The collection ID (present if Feed-created, absent if from Shopify)
            - created_at, updated_at: Timestamps
            Returns error message if the request fails.
    """

    # Build query parameters
    organization_id = get_organization_id()
    source_store_key = get_source_store_key()
    source_platform = get_source_platform()

    # validate required parameters
    if not organization_id or not source_store_key or not source_platform:
        return json.dumps(
            {
                "error": "Missing required parameters: organization_id, source_store_key, source_platform",
                "consolidate_listing_rules": None,
            }
        )

    params = {
        "organization_id": organization_id,
        "source_app_key": source_store_key,
        "source_app_platform": source_platform,
        "page": page,
        "limit": limit,
    }

    if id is not None:
        params["ids"] = id

    if products_center_collection_id is not None:
        params["products_center_collection_id"] = products_center_collection_id

    if products_center_product_id is not None:
        params["product_id"] = products_center_product_id

    try:
        resp_content = HttpClient.sync_get(PRODUCTS_CENTER_COMBINED_LISTINGS_URL, _build_headers(), params)
        data = resp_content.get(KEY_DATA, {})
        result = {
            "consolidate_listing_rules": data.get("combined_listings", []),
            "pagination": data.get("pagination", {}),
            "parameter_string": data.get("parameter_string", ""),
        }
        return json.dumps(result)
    except Exception as e:
        return json.dumps({"error": str(e), "consolidate_listing_rules": None})


def get_products_center_bundled_listing_rules(
    page: int = 1,
    limit: int = 10,
    id: Optional[str] = None,
    products_center_product_id: Optional[str] = None,
) -> str:
    """Get products center bundled listing rules from the feed admin.

    This function retrieves bundled listing rules that define how multiple source products are bundled
    into a single bundle product. Bundle products combine multiple items that are sold together.

    Use this to trace the source of a bundle product:
    - Query by products_center_product_id (product_id field) to find the rule that created a specific bundle.
    - The rule contains bundle_rules.components showing which source products are included.
    - Bundle products are always created in Feed (source_type="admin", product_type="bundle").

    Args:
        page (int, optional): Page number. Defaults to 1.
        limit (int, optional): Number of results per page. Defaults to 10. Maximum 1000.
        id (str, optional): Bundled listing rule ID.
        products_center_product_id (str, optional): The products center product ID (bundle product) to find its rule.

    Returns:
        str: A JSON string containing the bundled listing rules list, pagination info, and parameter string.
            Example: {"bundled_listing_rules": [...], "pagination": {...}, "parameter_string": "..."}
            Each bundled listing rule includes:
            - id: Bundled listing rule ID
            - organization: Organization information (id)
            - source: Source app information (key, platform)
            - product_id: The bundle product ID created by this rule
            - setting: Bundle rule settings including:
                - price_setting: Price calculation (type: "percentage"/"fixed", value)
                - bundle_rules.components: Array of bundle components, each with:
                    - component_id: Component identifier
                    - type: Component type ("simple_merge", "simple_default")
                    - product_ids: Source product IDs included in this component
                    - option_values: Variant mapping relations
            - bundled: Bundle build status (status: "succeeded"/"failed", failed_reasons)
            - relations: Array of variant-level mappings between source and bundle products
            - created_at, updated_at: Timestamps
            Returns error message if the request fails.
    """

    # Build query parameters
    organization_id = get_organization_id()

    # validate required parameters
    if not organization_id:
        return json.dumps(
            {
                "error": "Missing required parameter: organization_id",
                "bundled_listing_rules": None,
            }
        )

    params = {
        "organization_id": organization_id,
        "page": page,
        "limit": limit,
    }

    if id is not None:
        params["ids"] = id

    if products_center_product_id is not None:
        params["product_id"] = products_center_product_id

    try:
        resp_content = HttpClient.sync_get(PRODUCTS_CENTER_BUNDLED_LISTINGS_URL, _build_headers(), params)
        data = resp_content.get(KEY_DATA, {})
        result = {
            "bundled_listing_rules": data.get("bundled_listings", []),
            "pagination": data.get("pagination", {}),
            "parameter_string": data.get("parameter_string", ""),
        }
        return json.dumps(result)
    except Exception as e:
        return json.dumps({"error": str(e), "bundled_listing_rules": None})


def get_products_center_product_detail(products_center_product_id: str) -> str:
    """Get detailed information for a specific products center product by its ID.

    This function retrieves comprehensive details about a product in the products center, including:
    - Basic product information (id, title, description, status)
    - Organization and source information
    - Source type (source.type): "integration" for imported products, "admin" for Feed-created products
    - Product types (product_types): Array containing "combined" for consolidate listing, "bundle" for bundle product
    - Categories, product types, and tags
    - Variants information (sku, barcode, prices, inventory, options)
    - Media assets (images, videos)
    - Product attributes and specifications

    Use source.type and product_types to identify the product origin:
    - source.type="integration" → Product imported from Shopify/WooCommerce
    - source.type="admin" + product_types=["combined"] → Consolidate Listing created in Feed
    - source.type="admin" + product_types=["bundle"] → Bundle Product created in Feed

    Args:
        products_center_product_id (str): The unique identifier of the products center product (required).

    Returns:
        str: A JSON string containing the complete product details including:
            - id: Product ID
            - source: Source information (type, app.key, app.platform, id)
            - organization: Organization information (id)
            - title, description, status, vendor
            - product_types: Array of product types
            - variants: Array of variant details (id, sku, price, inventory, options)
            - options: Array of product options
            - media: Array of media assets
            Returns error message if the request fails or the product is not found.
    """
    try:
        data = get_products_center_product_by_id(products_center_product_id)
        simplified_data = extract_essential_products_center_product_info(data)
        return json.dumps(simplified_data)
    except ValueError as e:
        return json.dumps({"error": str(e), "product": None})
    except Exception as e:
        return json.dumps({"error": str(e), "product": None})
