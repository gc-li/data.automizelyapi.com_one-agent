"""
@Author: h.jin
@File: helpers.py
@Time: 2025/11/27
@Desc: Shared helper functions for product listing tools
"""
from typing import Any, Dict


def extract_essential_product_listing_info(product_listing_data: Dict[str, Any]) -> Dict[str, Any]:
    """Extract only essential information from product listing to reduce payload size.

    This function is shared across product listing tools to ensure consistent
    response format and minimize LLM token costs.

    Args:
        product_listing_data (Dict): Full product listing data as returned by the API.

    Returns:
        Dict: Simplified product listing data with only essential fields.
    """

    if not product_listing_data:
        return None

    # Extract product data
    product = product_listing_data.get("product", {})
    variants = product.get("variants", [])

    # Simplified variant info - only critical fields
    simplified_variants = []
    for variant in variants:
        simplified_variants.append(
            {
                "id": variant.get("id"),
                "position": variant.get("position"),
                "sku": variant.get("sku"),
                "title": variant.get("title"),
                "price": variant.get("price"),
                "inventory_quantity": variant.get("inventory_quantity"),
                "length": variant.get("length"),
                "width": variant.get("width"),
                "height": variant.get("height"),
                "weight": variant.get("weight"),
            }
        )

    # Extract settings with only preference info (not the full customized objects)
    settings = product_listing_data.get("settings", {})
    simplified_settings = {
        "inventory_sync": {
            "preference": settings.get("inventory_sync", {}).get("preference"),
        },
        "price_sync": {
            "preference": settings.get("price_sync", {}).get("preference"),
        },
        "product_sync": {
            "preference": settings.get("product_sync", {}).get("preference"),
        },
    }

    # Extract ready status
    ready = product_listing_data.get("ready", {})
    simplified_ready = {
        "status": ready.get("status"),
        "failed_reasons": ready.get("failed_reasons", []),
    }

    # Extract audit info
    audit = product_listing_data.get("audit", {})
    simplified_audit = {
        "state": audit.get("state"),
        "failed_reasons": audit.get("failed_reasons", []),
    }

    # Extract publish info
    publish = product_listing_data.get("publish", {})
    simplified_publish = {
        "last_reference_id": publish.get("last_reference_id"),
        "state": publish.get("state"),
        "error": {
            "code": publish.get("error", {}).get("code"),
            "msg": publish.get("error", {}).get("msg"),
        },
    }

    essential_info = {
        "id": product_listing_data.get("id"),
        "state": product_listing_data.get("state"),
        "link_status": product_listing_data.get("link_status"),
        "sync_status": product_listing_data.get("sync_status"),
        "organization": {
            "id": product_listing_data.get("organization", {}).get("id"),
        },
        "sales_channel": {
            "store_key": product_listing_data.get("sales_channel", {}).get("store_key"),
            "platform": product_listing_data.get("sales_channel", {}).get("platform"),
            "country_region": product_listing_data.get("sales_channel", {}).get("country_region"),
        },
        "products_center_product": {
            "id": product_listing_data.get("products_center_product", {}).get("id"),
            "publish_state": product_listing_data.get("products_center_product", {}).get("publish_state"),
        },
        "ready": simplified_ready,
        "audit": simplified_audit,
        "publish": simplified_publish,
        "settings": simplified_settings,
        "product": {
            "title": product.get("title"),
            "categories": product.get("categories", []),
            "brand": product.get("brand"),
            "variants": simplified_variants,
            "variants_count": len(variants),
        },
        "relations": product_listing_data.get("relations", []),
    }

    return essential_info


def extract_essential_products_center_product_info(product_data: Dict[str, Any]) -> Dict[str, Any]:
    """Extract only essential information from products center product to reduce payload size.

    Args:
        product_data (Dict): Full products center product data as returned by the API.

    Returns:
        Dict: Simplified product data with only essential fields.
    """

    if not product_data:
        return None

    variants = product_data.get("variants", [])
    simplified_variants = []
    for variant in variants:
        simplified_variants.append(
            {
                "id": variant.get("id"),
                "sku": variant.get("sku"),
                "barcode": variant.get("barcode"),
                "title": variant.get("title"),
                "price": variant.get("price"),
                "inventory_quantity": variant.get("inventory_quantity"),
                "options": variant.get("options"),
            }
        )

    # Simplify media - only keep type and url
    media = product_data.get("media", [])
    simplified_media = []
    for item in media:
        simplified_media.append(
            {
                "type": item.get("type"),
                "url": item.get("url"),
                "position": item.get("position"),
            }
        )

    return {
        "id": product_data.get("id"),
        "organization": {"id": product_data.get("organization", {}).get("id")},
        "source": product_data.get("source"),
        "title": product_data.get("title"),
        "description": product_data.get("description"),
        "status": product_data.get("status"),
        "categories": product_data.get("categories"),
        "product_types": product_data.get("product_types"),
        "tags": product_data.get("tags"),
        "options": product_data.get("options"),
        "attributes": product_data.get("attributes"),
        "variants": simplified_variants,
        "media": simplified_media,
        "created_at": product_data.get("created_at"),
        "updated_at": product_data.get("updated_at"),
    }
