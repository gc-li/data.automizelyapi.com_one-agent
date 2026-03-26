"""
@Author: h.jin
@File: product_listing_tools.py
@Time: 2025/11/04
@Desc: Product listing related tools
"""
import json
from typing import Optional

from core.clients.http_client import HttpClient
from core.constants.constant import KEY_DATA
from core.utils.context import (
    get_channel_key,
    get_channel_platform,
    get_organization_id,
    get_source_platform,
    get_source_store_key,
)
from feed_copilot.configs.config import (
    PRODUCT_LISTINGS_AUDIT_VERSIONS_URL,
    PRODUCT_LISTINGS_CATEGORIES_URL,
    PRODUCT_LISTINGS_CATEGORY_ATTRIBUTES_URL,
    PRODUCT_LISTINGS_CATEGORY_RULES_URL,
    PRODUCT_LISTINGS_IDS_URL,
    PRODUCT_LISTINGS_PERFORMANCE_URL,
    PRODUCT_LISTINGS_SEARCHABLE_IDS_URL,
    PRODUCT_LISTINGS_SETTINGS_URL,
)
from feed_copilot.tools.base_query import _build_headers, get_product_listing_by_id
from feed_copilot.tools.helpers import extract_essential_product_listing_info


def get_searchable_product_ids(
    source_ids: Optional[str] = None,
    source_types: Optional[str] = None,
    status: Optional[str] = None,
    ids: Optional[str] = None,
    products_center_variant_ids: Optional[str] = None,
    categories: Optional[str] = None,
    tags: Optional[str] = None,
    skus: Optional[str] = None,
    query: Optional[str] = None,
    product_types: Optional[str] = None,
    amazon_product_versions: Optional[str] = None,
    page: int = 1,
    limit: int = 10,
) -> str:
    """Get product IDs from the merchant's e-commerce store (Shopify, etc.) based on various criteria.

    This function queries the merchant's product database to retrieve product IDs that match the specified filters.
    It supports various filters including status, categories, tags, and more.

    Args:
        source_ids (str, optional): Comma-separated source IDs from the e-commerce store.
        source_types (str, optional): integration/admin, integration is imported from e-commerce store,
            admin is created at feed admin. Products of both types can be used for mapping.
        status (str, optional): Product status active/inactive/draft, draft is not ready to publish.
        ids (str, optional): Comma-separated products center product IDs.
        products_center_variant_ids (str, optional): Comma-separated product center variant IDs.
        categories (str, optional): Comma-separated categories, the name of the category in the e-commerce store.
        tags (str, optional): Comma-separated tags, the name of the tag in the e-commerce store.
        skus (str, optional): Comma-separated SKUs, the SKU of the product in the e-commerce store.
        query (str, optional): Search query string.
        product_types (str, optional): Comma-separated product types.
        amazon_product_versions (str, optional): Amazon product versions, the version of the product in Amazon, v1/v2.
        page (int, optional): Page number. Defaults to 1. Maximum 1000.
        limit (int, optional): Number of results per page. Defaults to 10. Maximum 1000.

    Returns:
        str: A JSON string containing the searchable product IDs, pagination info, and parameter string.
             Example: {"searchable_product_ids": [...], "pagination": {...}, "parameter_string": "..."}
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
                "searchable_product_ids": None,
            }
        )

    params = {
        "organization_id": organization_id,
        "source_store_key": source_store_key,
        "source_platform": source_platform,
    }

    if source_ids is not None:
        params["source_ids"] = source_ids
    if source_types is not None:
        params["source_types"] = source_types
    if status is not None:
        params["status"] = status
    if ids is not None:
        params["ids"] = ids
    if products_center_variant_ids is not None:
        params["products_center_variant_ids"] = products_center_variant_ids
    if categories is not None:
        params["categories"] = categories
    if tags is not None:
        params["tags"] = tags
    if skus is not None:
        params["skus"] = skus
    if query is not None:
        params["query"] = query
    if product_types is not None:
        params["product_types"] = product_types
    if amazon_product_versions is not None:
        params["amazon_product_versions"] = amazon_product_versions
    if page is not None:
        params["page"] = page
    if limit is not None:
        params["limit"] = limit

    try:
        resp_content = HttpClient.sync_get(PRODUCT_LISTINGS_SEARCHABLE_IDS_URL, _build_headers(), params)
        data = resp_content.get(KEY_DATA, {})
        result = {
            "searchable_product_ids": data.get("searchable_product_ids", []),
            "pagination": data.get("pagination", {}),
            "parameter_string": data.get("parameter_string", ""),
        }
        return json.dumps(result)
    except Exception as e:
        return json.dumps({"error": str(e), "searchable_product_ids": None})


def get_product_listing_ids(
    states: Optional[str] = None,
    category_ids: Optional[str] = None,
    sales_channel_product_ids: Optional[str] = None,
    products_center_product_ids: Optional[str] = None,
    skus: Optional[str] = None,
    query: Optional[str] = None,
    predefined_filters: Optional[str] = None,
    page: int = 1,
    limit: int = 10,
    ids: Optional[str] = None,
) -> str:
    """Get product listing IDs from the merchant's sales channel (TikTok Shop, Shein) based on various criteria.

    This function queries the sales channel's product listings to retrieve listing IDs that match the specified filters.
    Product listings represent products that are published/listed on sales channels (e.g., TikTok Shop, Shein).

    Args:
        states (str, optional): Comma-separated product listing states. Available states:
                            - "pending": Listing is pending approval or activation
                            - "active": Listing is active and available for sale
                            - "reviewing": Listing is under review by the sales channel
                            - "inactive": Listing is inactive in the sales channel
                            - "suspended": Listing has been suspended by the sales channel
                            - "deleted": Listing has been deleted in the sales channel
                            - "partially_active": Some variants are active, others are not
                            - "partially_reviewing": Some variants are under review
                            - "partially_suspended": Some variants are suspended
                            Example: "active,pending" or "active"
        category_ids (str, optional): Comma-separated category IDs in the sales channel.
        sales_channel_product_ids (str, optional): Comma-separated the product IDs in the sales channel.
        products_center_product_ids (str, optional): Comma-separated the product IDs in the products center.
        skus (str, optional): Comma-separated SKUs, the SKU of the product in the sales channel.
        query (str, optional): Search query string.
        predefined_filters (str, optional): Comma-separated predefined filter values. Available filters:
                            - "ready_to_publish": Products ready to be published to the sales channel
                            - "info_incomplete": Products with incomplete information, cannot be published
                            - "published_failed": Products that failed to publish to the sales channel
                            - "edits_under_review": Product edits published to the sales channel and under review
                            - "edits_not_approved": Product edits rejected by the sales channel review
                            - "review_failed": Products that failed initial sales channel review
                            - "frozen": Frozen products, sales channel is frozen, need to check the reason and fix it
                            Example: "ready_to_publish,info_incomplete" or "ready_to_publish"
        page (int, optional): Page number. Defaults to 1.
        limit (int, optional): Number of results per page. Defaults to 10.
        ids (str, optional): Comma-separated listing IDs, the id of the product listing.

    Returns:
        str: A JSON string containing the product listing IDs, pagination info, and parameter string.
            Example: {"product_listing_ids": [...], "pagination": {...}, "parameter_string": "..."}
            Returns error message if the request fails.
    """

    # Use header values from request context if not provided
    sales_channel_store_key = get_channel_key()
    sales_channel_platform = get_channel_platform()
    organization_id = get_organization_id()

    # validate required parameters
    if not sales_channel_store_key or not sales_channel_platform or not organization_id:
        return json.dumps(
            {
                "error": (
                    "Missing required parameters: sales_channel_store_key, sales_channel_platform, organization_id"
                ),
                "product_listing_ids": None,
            }
        )

    # Build query parameters
    params = {
        "organization_id": organization_id,
        "sales_channel_store_key": sales_channel_store_key,
        "sales_channel_platform": sales_channel_platform,
    }

    if states is not None:
        params["states"] = states
    if category_ids is not None:
        params["categories"] = category_ids
    if sales_channel_product_ids is not None:
        params["sales_channel_product_ids"] = sales_channel_product_ids
    if products_center_product_ids is not None:
        params["products_center_product_ids"] = products_center_product_ids
    if skus is not None:
        params["skus"] = skus
    if query is not None:
        params["query"] = query
    if predefined_filters is not None:
        params["predefined_filters"] = predefined_filters
    if page is not None:
        params["page"] = page
    if limit is not None:
        params["limit"] = limit
    if ids is not None:
        params["ids"] = ids

    try:
        resp_content = HttpClient.sync_get(PRODUCT_LISTINGS_IDS_URL, _build_headers(), params)
        data = resp_content.get(KEY_DATA, {})
        result = {
            "product_listing_ids": data.get("product_listing_ids", []),
            "pagination": data.get("pagination", {}),
            "parameter_string": data.get("parameter_string", ""),
        }
        return json.dumps(result)
    except Exception as e:
        return json.dumps({"error": str(e), "product_listing_ids": None})


def get_product_listing_detail(product_listing_id: str) -> str:
    """Get detailed information for a specific product listing by its ID.

    This function retrieves comprehensive details about a product listing, including:
    - Basic listing information (id, state, sync status, link status, publish state)
    - Sales channel and organization information
    - Product details (title, categories, brand, variants, etc.)
    - Pricing and inventory information for each variant
    - dimensions information for each variant
    - Ready status and validation errors
    - Settings for inventory sync, price sync, and product sync

    Args:
        product_listing_id (str): The unique identifier of the product listing (required).

    Returns:
        str: A JSON string containing the complete product listing details.
            Returns error message if the request fails or the listing is not found.

    Example:
        >>> get_product_listing_detail("66a11354859a406ca58efa29cfe338f8")
        Returns detailed product listing information including variants, settings, etc.
    """

    try:
        data = get_product_listing_by_id(product_listing_id)
        simplified_data = extract_essential_product_listing_info(data)
        return json.dumps(simplified_data)
    except ValueError as e:
        return json.dumps({"error": str(e), "product_listing": None})
    except Exception as e:
        return json.dumps({"error": str(e), "product_listing": None})


def get_product_listing_audit_versions(
    product_listing_id: str,
    page: int = 1,
    limit: int = 10,
) -> str:
    """Get audit history versions for a specific product listing.

    This function retrieves the historical audit versions for a listing that has already
    been submitted (non-pending listings). Use this to compare historical listing data
    and verify whether updates match expectations.

    Args:
        product_listing_id (str): The unique identifier of the product listing (required).
        page (int, optional): Page number. Defaults to 1.
        limit (int, optional): Number of results per page. Defaults to 10.

    Returns:
        str: A JSON string containing audit versions, paginator info, and parameter string.
            Example: {"audit_versions": [...], "paginator": {...}, "parameter_string": "..."}
            Returns error message if the request fails.

    Example:
        >>> get_product_listing_audit_versions("7853f20e2417488fa8ee859428ad8f0d", page=1, limit=1)
        Returns the latest audit version for the listing.
    """

    organization_id = get_organization_id()
    if not organization_id:
        return json.dumps({"error": "Missing required parameter: organization_id", "audit_versions": None})

    if not product_listing_id:
        return json.dumps({"error": "Missing required parameter: product_listing_id", "audit_versions": None})

    params = {"page": page, "limit": limit}
    url = f"{PRODUCT_LISTINGS_AUDIT_VERSIONS_URL}/{product_listing_id}/audit-versions"

    try:
        resp_content = HttpClient.sync_get(url, _build_headers(), params)
        data = resp_content.get(KEY_DATA, {})
        result = {
            "audit_versions": data.get("audit_versions", []),
            "paginator": data.get("paginator", {}),
            "parameter_string": data.get("parameter_string", ""),
        }
        return json.dumps(result)
    except Exception as e:
        return json.dumps({"error": str(e), "audit_versions": None})


def get_product_listing_performance(
    product_listing_id: str,
    start_date: str,
    end_date: str,
) -> str:
    """Get listing performance data for a specific date range.

    This function retrieves operational performance metrics (GMV, orders, units sold,
    impressions, page views, etc.) for a listing in a given date range.

    Args:
        product_listing_id (str): The unique identifier of the product listing (required).
        start_date (str): Start date in YYYY-MM-DD format (required).
        end_date (str): End date in YYYY-MM-DD format (required).

    Returns:
        str: A JSON string containing the listing performance data.
            Returns error message if the request fails.

    Example:
        >>> get_product_listing_performance(
        ...     "ecaedada20c94322a9544b36d1253b54",
        ...     start_date="2025-11-01",
        ...     end_date="2025-12-01",
        ... )
        Returns performance data for the listing between 2025-11-01 and 2025-12-01.
    """

    organization_id = get_organization_id()
    if not organization_id:
        return json.dumps({"error": "Missing required parameter: organization_id", "performance_data": None})

    if not product_listing_id:
        return json.dumps({"error": "Missing required parameter: product_listing_id", "performance_data": None})

    if not start_date or not end_date:
        return json.dumps({"error": "Missing required parameter: start_date or end_date", "performance_data": None})

    params = {"start_date": start_date, "end_date": end_date}
    url = f"{PRODUCT_LISTINGS_PERFORMANCE_URL}/{product_listing_id}/performance"

    try:
        headers = _build_headers()
        resp_content = HttpClient.sync_get(url, headers, params)
        data = resp_content.get(KEY_DATA, {})
        return json.dumps(data)
    except Exception as e:
        return json.dumps({"error": str(e), "performance_data": None})


def get_product_sync_settings() -> str:
    """Get organization-level settings for product synchronization.

    This function retrieves organization settings that define the configuration for product synchronization
    between source apps (e.g., Shopify, WooCommerce) and sales channels (e.g., TikTok Shop, Shein).
    Settings include inventory sync, price sync, product sync, auto-link, dimensions mapping, and more.

    Returns:
        str: A JSON string containing the settings list and parameter string.
        Example: {"settings": [...], "parameter_string": "organization_id=..."}
        Each setting includes:
        - id: Setting ID
        - sales_channel: Store key and platform information, the key of the sales channel store and
            the platform of the sales channel.
        - organization: Organization information, the id of the organization.
        - source: Source app information (platform, key)
        - inventory_sync: Auto sync settings, quantity percent, warehouse preferences
        - price_sync: Price synchronization rules and settings
        - product_sync: Product detail update settings, variant sync, ASIN priority rules
        - auto_link: product sku auto-link state (enabled/disabled)
        - dimensions_mapping: Length, width, height mappings
        - default_brand: Default brand ID for the sales channel
        - default_compliance: Manufacturer and responsible person info for the sales channel
        - product_ai: AI optimization settings for listing detail page
        - created_at, updated_at: Timestamps for the settings
        Returns error message if the request fails.

    Example:
        >>> get_product_sync_settings()
        Returns all settings for the organization.
    """

    organization_id = get_organization_id()
    source_app_platform = get_source_platform()
    source_app_key = get_source_store_key()

    if not organization_id or not source_app_platform or not source_app_key:
        return json.dumps(
            {
                "error": "Missing required parameters: organization_id, source_app_platform, source_app_key",
                "settings": None,
            }
        )

    sales_channel_platform = get_channel_platform()
    sales_channel_store_key = get_channel_key()

    # Build query parameters
    params = {
        "organization_id": organization_id,
        "source_app_platform": source_app_platform,
        "source_app_key": source_app_key,
        "sales_channel_platform": sales_channel_platform,
        "sales_channel_store_key": sales_channel_store_key,
    }

    try:
        resp_content = HttpClient.sync_get(PRODUCT_LISTINGS_SETTINGS_URL, _build_headers(), params)
        data = resp_content.get(KEY_DATA, {})
        result = {
            "settings": data.get("settings", []),
            "parameter_string": data.get("parameter_string", ""),
        }
        return json.dumps(result)
    except Exception as e:
        return json.dumps({"error": str(e), "settings": None})


def get_category_rules(external_category_id: str) -> str:
    """Get publishing rules and requirements for a specific category on a sales channel.

    This function retrieves the category-specific rules that define what information is required
    to publish products in that category. This includes product certifications, size charts,
    package dimensions, brand requirements, compliance requirements (EPR, responsible person, manufacturer),
    and whether COD (Cash on Delivery) is supported.

    Args:
        external_category_id (str): The external category ID on the sales channel (required).
            This is the category identifier used by the sales channel platform.

    Returns:
        str: A JSON string containing the category rules and requirements.
            Example response includes:
            - product_certifications: List of required/optional certifications (e.g., SDS, UN38.3)
            Each certification includes:
            * external_id: Certification ID
            * external_name: Certification name
            * is_required: Whether it's mandatory for the product to be published to the sales channel
            * requirement_conditions: Conditions when required (based on product attributes)
            - size_chart: Whether size chart is required/supported to publish the product to the sales channel
            - cod: Whether Cash on Delivery is supported to publish the product to the sales channel
            - package_dimension: Whether package dimensions are required to publish the product to the sales channel
            - epr: Whether EPR (Extended Producer Responsibility) is required to publish the product to sales channel
            - compliance: Responsible person and manufacturer requirements to publish the product to the sales channel
            - brand: Whether brand information is required/supported to publish the product to the sales channel
            Returns error message if the request fails.

    Example:
        >>> get_category_rules("855824")
        Returns detailed rules for category 855824, including which certifications are needed,
        whether size charts are required, package dimension requirements, etc.

    Note:
        - The external_category_id must match a valid category on the sales channel
        - Rules may vary by sales channel platform (TikTok Shop, Amazon, etc.)
        - Requirement conditions specify when certain certifications are needed based on product attributes
        - Use this information before publishing products to ensure all requirements are met
    """

    # Get required context from request
    organization_id = get_organization_id()
    sales_channel_store_key = get_channel_key()
    sales_channel_platform = get_channel_platform()

    # Validate required parameters
    if not organization_id or not sales_channel_store_key or not sales_channel_platform:
        return json.dumps(
            {
                "error": (
                    "Missing required parameters: organization_id, sales_channel_store_key, sales_channel_platform"
                ),
                "rule": None,
            }
        )

    if not external_category_id:
        return json.dumps({"error": "Missing required parameter: external_category_id", "rule": None})

    # Build query parameters
    params = {
        "organization_id": organization_id,
        "sales_channel_store_key": sales_channel_store_key,
        "sales_channel_platform": sales_channel_platform,
        "external_category_id": external_category_id,
    }

    try:
        resp_content = HttpClient.sync_get(PRODUCT_LISTINGS_CATEGORY_RULES_URL, _build_headers(), params)
        data = resp_content.get(KEY_DATA, {})
        return json.dumps(data)
    except Exception as e:
        return json.dumps({"error": str(e), "rule": None})


def get_category_attributes(external_category_id: str) -> str:
    """Get required and optional product attributes for publishing products in a specific category on a sales channel.

    This function retrieves all the product attributes (fields) that need to be filled when publishing
    a product in a specific category. Attributes include both required and optional fields such as
    product properties, dimensions, materials, certifications, and other category-specific information.

    Args:
        external_category_id (str): The external category ID on the sales channel (required).
            This is the category identifier used by the sales channel platform.

    Returns:
        str: A JSON string containing the category attributes and their details.
            Example response includes an array of attributes, each containing:
            - id: Attribute ID
            - name: Attribute name (e.g., "Aerosols", "Flammable Liquid", "Battery Type")
            - type: Attribute type (e.g., "PRODUCT_PROPERTY")
            - input_type: Type of input control
            - is_required: Whether this attribute is mandatory to publish the product to the sales channel
            - values: Array of possible values (if it's a selection field)
            Each value includes:
            * id: Value ID
            * name: Display name
            - is_multiple_selected: Whether multiple values can be selected
            - is_customizable: Whether custom values are allowed
            - value_data_type: Data type for custom values (e.g., "number", "string")
            - requirement_conditions: Conditions when this attribute is required
            Array of condition objects:
            * attribute_id: The attribute that triggers this requirement
            * attribute_value_id: The value that triggers this requirement
            Returns error message if the request fails.

    Example:
        >>> get_category_attributes("855824")
        Returns all attributes needed for category 855824, including:
        - Required fields like "Aerosols" (Yes/No/Not Sure)
        - Optional fields like "Battery Type" (Lithium Ion/Alkaline/etc.)
        - Conditional fields that appear based on other attribute values
        - Custom input fields like "Aerosol Liquid Volume In Ml"

    Note:
        - The external_category_id must match a valid category on the sales channel
        - Attributes vary by category and sales channel platform (TikTok Shop, Amazon, etc.)
        - Some attributes are conditionally required based on other attribute values
        - Use requirement_conditions to understand when optional fields become required
        - Check is_required field to identify mandatory attributes
        - For attributes with values array, merchants must select from the provided options
        - For attributes with is_customizable=true, merchants can input custom values
        - Use this information to build product listing forms and validation rules
    """

    # Get required context from request
    organization_id = get_organization_id()
    sales_channel_store_key = get_channel_key()
    sales_channel_platform = get_channel_platform()

    # Validate required parameters
    if not organization_id or not sales_channel_store_key or not sales_channel_platform:
        return json.dumps(
            {
                "error": (
                    "Missing required parameters: organization_id, sales_channel_store_key, sales_channel_platform"
                ),
                "attributes": None,
            }
        )

    if not external_category_id:
        return json.dumps({"error": "Missing required parameter: external_category_id", "attributes": None})

    # Build query parameters
    params = {
        "organization_id": organization_id,
        "sales_channel_store_key": sales_channel_store_key,
        "sales_channel_platform": sales_channel_platform,
        "external_category_id": external_category_id,
    }

    try:
        resp_content = HttpClient.sync_get(PRODUCT_LISTINGS_CATEGORY_ATTRIBUTES_URL, _build_headers(), params)
        data = resp_content.get(KEY_DATA, {})
        return json.dumps(data)
    except Exception as e:
        return json.dumps({"error": str(e), "attributes": None})


def get_sales_channel_category_ids_by_name(category_name: str) -> str:
    """Search for sales channel category IDs by name using fuzzy matching.

    This function retrieves categories for the current sales channel and filters them
    based on the provided name using case-insensitive fuzzy matching (substring match).
    This is useful for finding the correct category ID to use in other operations.

    Args:
        category_name (str): The name of the category to search for (required).

    Returns:
        str: A JSON string containing the matching category IDs and names.
             Example: {"categories": [{"id": "600001", "name": "Home Supplies"}], "count": 1}
             Returns error message if the request fails.

    Example:
        >>> get_sales_channel_category_ids_by_name("Home")
        Returns all categories with "Home" in their name.
    """

    # Get required context from request
    organization_id = get_organization_id()
    sales_channel_store_key = get_channel_key()
    sales_channel_platform = get_channel_platform()

    # Validate required parameters
    if not organization_id or not sales_channel_store_key or not sales_channel_platform:
        return json.dumps(
            {
                "error": (
                    "Missing required parameters: organization_id, sales_channel_store_key, sales_channel_platform"
                ),
                "categories": None,
            }
        )

    if not category_name:
        return json.dumps({"error": "Missing required parameter: category_name", "categories": None})

    # Build query parameters
    params = {
        "organization_id": organization_id,
        "sales_channel_store_key": sales_channel_store_key,
        "sales_channel_platform": sales_channel_platform,
    }

    try:
        resp_content = HttpClient.sync_get(PRODUCT_LISTINGS_CATEGORIES_URL, _build_headers(), params)
        data = resp_content.get(KEY_DATA, {})
        categories = data.get("categories", [])

        # Perform fuzzy matching
        matches = []
        search_name = category_name.lower()
        for cat in categories:
            local_name = cat.get("local_name", "")
            if search_name in local_name.lower():
                matches.append(
                    {
                        "id": cat.get("id"),
                        "name": local_name,
                        "is_leaf": cat.get("is_leaf", False),
                        "parent_id": cat.get("parent_id"),
                    }
                )

        return json.dumps({"categories": matches, "count": len(matches)})
    except Exception as e:
        return json.dumps({"error": str(e), "categories": None})


def build_listing_operation_query(
    module_name: str = "",
    states: Optional[str] = None,
    category_ids: Optional[str] = None,
    sales_channel_product_ids: Optional[str] = None,
    products_center_product_ids: Optional[str] = None,
    skus: Optional[str] = None,
    query: Optional[str] = None,
    predefined_filters: Optional[str] = None,
    ids: Optional[str] = None,
    page: int = 1,
    limit: int = 100,
) -> str:
    """Build query parameters and module information for frontend interactive operations on product listings.

    This function generates a structured response containing query parameters and the target module name,
    which the frontend can use to:
    1. Query and display matching product listings to the user
    2. Allow the user to review and select which listings to operate on
    3. Execute the desired operation (bulk edit, delete, publish, etc.) on the selected listings on the admin page

    This approach provides users with transparency and control by showing them exactly which listings
    will be affected before performing any operations.

    Args:
        module_name (str): The frontend module to invoke for the operation. Available modules:
            - "bulk_edit_attributes": Batch edit product attributes (category, brand, dimensions, etc.)

        Query Filter Parameters (used to find target listings):
            states (str, optional): Comma-separated product listing states. Available states:
                - "pending": Listing is pending approval or activation
                - "active": Listing is active and available for sale
                - "reviewing": Listing is under review by the sales channel
                - "inactive": Listing is inactive in the sales channel
                - "suspended": Listing has been suspended by the sales channel
                - "deleted": Listing has been deleted in the sales channel
                - "partially_active": Some variants are active, others are not
                - "partially_reviewing": Some variants are under review
                - "partially_suspended": Some variants are suspended
                Example: "active,pending" or "active"
            category_ids (str, optional): Comma-separated category IDs in the sales channel.
            sales_channel_product_ids (str, optional): Comma-separated the product IDs in the sales channel.
            products_center_product_ids (str, optional): Comma-separated the product IDs in the products center.
            skus (str, optional): Comma-separated SKUs, the SKU of the product in the sales channel.
            query (str, optional): Search query string for product title, description, etc.
            predefined_filters (str, optional): Comma-separated predefined filter values. Available filters:
                - "ready_to_publish": Products ready to be published to the sales channel
                - "info_incomplete": Products with incomplete information, cannot be published
                - "published_failed": Products that failed to publish to the sales channel
                - "edits_under_review": Product edits published to the sales channel and under review
                - "edits_not_approved": Product edits rejected by the sales channel review
                - "review_failed": Products that failed initial sales channel review
                - "frozen": Frozen products, sales channel is frozen, need to check the reason and fix it
                Example: "ready_to_publish,info_incomplete" or "ready_to_publish"
            ids (str, optional): Comma-separated listing IDs. When upstream specifies one or more listing IDs,
                pass them here so the frontend can filter and show only those listings for user confirmation.
            page (int, optional): Page number. Defaults to 1.
            limit (int, optional): Number of results per page. Defaults to 100.

    Returns:
        str: A JSON string containing the module name and query parameters for the frontend.
            Example:
            {
                "module_name": "bulk_edit_attributes",
                "query_params": {
                    "states": "pending",
                    "predefined_filters": "info_incomplete",
                    "category_ids": "600001",
                    "skus": "SKU-001,SKU-002",
                    "query": "smartphone",
                    "sales_channel_product_ids": null,
                    "products_center_product_ids": null,
                    "ids": "listing-id-1",
                    "page": 1,
                    "limit": 100
                },
                "message": "..."
            }

    Example:
        >>> # Prepare bulk edit for all incomplete pending listings
        >>> build_listing_operation_query(
        ...     module_name="bulk_edit_attributes",
        ...     states="pending",
        ...     predefined_filters="info_incomplete"
        ... )

        >>> # Prepare deletion of specific SKUs
        >>> build_listing_operation_query(
        ...     module_name="delete_product_listing",
        ...     skus="SKU-001,SKU-002,SKU-003"
        ... )

        >>> # Prepare publishing ready-to-publish listings in a category
        >>> build_listing_operation_query(
        ...     module_name="publish_product_listing",
        ...     category_ids="600001",
        ...     predefined_filters="ready_to_publish"
        ... )

        >>> # Single listing: pass ids so frontend can filter and show only that listing
        >>> build_listing_operation_query(
        ...     module_name="bulk_edit_attributes",
        ...     ids="listing-id-123"
        ... )

    Frontend Workflow:
        1. Frontend receives the module_name and query_params from this function
        2. Frontend uses query_params to show the matching listings to the user for review
        3. Frontend displays the matching listings to the user for review
        4. User can review, adjust selection, and confirm the operation
        5. Frontend invokes the specified module_name with the confirmed listing IDs
        6. Operation is executed on the user-confirmed listings

    Note:
        - This function does NOT execute any operations, it only prepares parameters for the frontend
        - The actual operation is performed by the frontend after user confirmation
        - At least one query parameter should be provided to filter listings
        - Use appropriate module_name based on the desired operation
        - Combine multiple filters to precisely target the intended listings
        - The frontend handles user confirmation and final execution
    """

    try:
        # Build query parameters object, excluding None values for cleaner output
        query_params = {
            "states": states,
            "categories": category_ids,
            "sales_channel_product_ids": sales_channel_product_ids,
            "products_center_product_ids": products_center_product_ids,
            "skus": skus,
            "query": query,
            "predefined_filters": predefined_filters,
            "ids": ids,
            "page": page,
            "limit": limit,
        }

        # Build response with module name and query parameters
        result = {
            "module_name": module_name,
            "query_params": query_params,
            "message": (
                "Query parameters and module prepared for frontend. "
                "The frontend will display matching listings for user review and confirmation."
            ),
        }

        return json.dumps(result)
    except Exception as e:
        return json.dumps({"error": str(e), "module_name": None, "query_params": None})
