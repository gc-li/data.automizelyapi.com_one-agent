"""
@Author: h.jin
@File: product_listing_update_tools.py
@Time: 2025/11/11
@Desc: Product listing update related tools - focused functions to avoid AI hallucination
"""
import json
from typing import Optional

from core.utils.context import get_organization_id
from feed_copilot.tools.base_query import (
    get_product_listing_by_id,
    get_products_center_product_by_id,
    update_product_listing_by_id,
)
from feed_copilot.tools.helpers import extract_essential_product_listing_info


def update_product_listing_settings(
    product_listing_id: str,
    inventory_sync_preference: Optional[str] = None,
    inventory_auto_sync: Optional[str] = None,
    inventory_quantity_percent: Optional[float] = None,
    price_sync_preference: Optional[str] = None,
    price_auto_sync: Optional[str] = None,
    price_source_field: Optional[str] = None,
    price_adjustment_type: Optional[str] = None,
    price_adjustment_value: Optional[str] = None,
    product_sync_preference: Optional[str] = None,
    product_update_auto_sync: Optional[str] = None,
    product_update_fields: Optional[str] = None,
    product_variants_auto_sync: Optional[str] = None,
) -> str:
    """Update sync settings for a single listing.

    This function updates the settings that control how product information syncs between
    the source e-commerce platform and the sales channel. Settings include inventory sync,
    price sync, and product detail sync configurations.

    Args:
        product_listing_id (str): The unique identifier of the product listing (required).
        inventory_sync_preference (str, optional): Inventory sync preference ("store" or "customized").
        inventory_auto_sync (str, optional): Auto sync state ("enabled" or "disabled").
        inventory_quantity_percent (float, optional): Available quantity percentage (e.g., 0.7 for 70%).
        price_sync_preference (str, optional): Price sync preference ("store" or "customized").
        price_auto_sync (str, optional): Price auto sync state ("enabled" or "disabled").
        price_source_field (str, optional): Source price field ("sale_price" or "compare_at_price").
        price_adjustment_type (str, optional): Price adjustment type ("percentage" or "fixed").
        price_adjustment_value (str, optional): Price adjustment value (e.g., "10" for 10% or $10).
        product_sync_preference (str, optional): Product sync preference ("store" or "customized").
        product_update_auto_sync (str, optional): Product update auto sync ("enabled" or "disabled").
        product_update_fields (str, optional): Comma-separated fields to sync (e.g., "title,description,media").
        product_variants_auto_sync (str, optional): Variants auto sync ("enabled" or "disabled").

    Returns:
        str: A JSON string containing the updated product listing details.
             Returns error message if the request fails.

    Example:
        >>> update_product_listing_settings(
        ...     product_listing_id="34fb360e54764dd09b90893eeb87d51e",
        ...     inventory_auto_sync="enabled",
        ...     inventory_quantity_percent=0.8,
        ...     price_auto_sync="enabled",
        ...     price_adjustment_type="percentage",
        ...     price_adjustment_value="10"
        ... )
        Updates inventory to sync 80% of available quantity and adds 10% to prices.

    Note:
        - Only provided parameters will be updated; others remain unchanged
        - The function first retrieves the current product listing to preserve existing data
        - Settings control automatic synchronization behavior between platforms
        - Use "store" preference to use organization-level settings
        - Use "customized" preference to use listing-specific settings
    """

    try:
        # Step 1: Get current product listing
        current_data = get_product_listing_by_id(product_listing_id)

        # Step 2: Build update payload with only settings
        payload = {
            "id": product_listing_id,
            "products_center_product": current_data.get("products_center_product", {}),
            "settings": current_data.get("settings", {}),
            "product": current_data.get("product", {}),
            "relations": current_data.get("relations", []),
        }

        # Update inventory sync settings
        if inventory_sync_preference is not None:
            payload["settings"]["inventory_sync"]["preference"] = inventory_sync_preference
        if inventory_auto_sync is not None:
            payload["settings"]["inventory_sync"]["customized"]["auto_sync"] = inventory_auto_sync
        if inventory_quantity_percent is not None:
            payload["settings"]["inventory_sync"]["customized"][
                "available_quantity_percent"
            ] = inventory_quantity_percent

        # Update price sync settings
        if price_sync_preference is not None:
            payload["settings"]["price_sync"]["preference"] = price_sync_preference
        if price_auto_sync is not None:
            payload["settings"]["price_sync"]["customized"]["auto_sync"] = price_auto_sync
        if price_source_field is not None:
            payload["settings"]["price_sync"]["customized"]["source_field"] = price_source_field
        if price_adjustment_type is not None or price_adjustment_value is not None:
            if "rules" not in payload["settings"]["price_sync"]["customized"]:
                payload["settings"]["price_sync"]["customized"]["rules"] = [{}]
            if price_adjustment_type is not None:
                payload["settings"]["price_sync"]["customized"]["rules"][0]["value_type"] = price_adjustment_type
            if price_adjustment_value is not None:
                payload["settings"]["price_sync"]["customized"]["rules"][0]["value"] = price_adjustment_value

        # Update product sync settings
        if product_sync_preference is not None:
            payload["settings"]["product_sync"]["preference"] = product_sync_preference
        if product_update_auto_sync is not None:
            payload["settings"]["product_sync"]["customized"]["update_detail"]["auto_sync"] = product_update_auto_sync
        if product_update_fields is not None:
            fields_list = [field.strip() for field in product_update_fields.split(",")]
            payload["settings"]["product_sync"]["customized"]["update_detail"]["fields"] = fields_list
        if product_variants_auto_sync is not None:
            payload["settings"]["product_sync"]["customized"]["update_variants"][
                "auto_sync"
            ] = product_variants_auto_sync

        # Step 3: Update
        updated_data = update_product_listing_by_id(product_listing_id, payload)

        return json.dumps(
            {
                "message": "Product listing settings updated successfully",
                "product_listing": extract_essential_product_listing_info(updated_data),
            }
        )

    except ValueError as e:
        return json.dumps({"error": str(e), "product_listing": None})
    except Exception as e:
        return json.dumps({"error": str(e), "product_listing": None})


def update_product_listing_attributes(
    product_listing_id: str,
    attributes: str,
) -> str:
    """Update category-specific attributes for a listing.

    This function updates the product attributes for a specific product listing. Attributes
    are category-specific fields that define product properties (e.g., material, color, size type).

    Args:
        product_listing_id (str): The unique identifier of the product listing (required).
        attributes (str): JSON string of attributes array (required).
                        Format: [{"sales_channel_id": "101619", "name": "Dangerous Goods",
                        "values": [{"sales_channel_id": "1000059", "name": "No", "value": "No"}]}]
                        Each attribute should include:
                        - sales_channel_id: The attribute ID from the sales channel
                        - name: The attribute name (optional, for reference)
                        - values: Array of selected values with id and name

    Returns:
        str: A JSON string containing the updated product listing details.
             Returns error message if the request fails.

    Example:
        >>> attributes_json = json.dumps([
        ...     {"sales_channel_id": "101619", "name": "Dangerous Goods Or Hazardous Materials",
            "values": [{"sales_channel_id": "1000059", "name": "No", "value": "No"}]},
        ...     {"sales_channel_id": "101395", "name": "CA Prop 65: Repro. Chems",
            "values": [{"sales_channel_id": "1000059", "name": "No", "value": "No"}]},
        ...     {"sales_channel_id": "101400", "name": "CA Prop 65: Carcinogens",
            "values": [{"sales_channel_id": "1000059", "name": "No", "value": "No"}]}
        ... ])
        >>> update_product_listing_attributes(
        ...     product_listing_id="34fb360e54764dd09b90893eeb87d51e",
        ...     attributes=attributes_json
        ... )
        Updates the product listing with the specified attributes.

    Note:
        - Attributes must match the category requirements for the product listing
        - Use get_category_attributes() to find valid attribute IDs and values
        - Required attributes must be filled to make the product listing ready for publishing
        - The function preserves all other product listing data
        - Attribute values must use the sales_channel_id and value id from the category
    """

    organization_id = get_organization_id()

    if not organization_id:
        return json.dumps({"error": "Missing required parameter: organization_id", "product_listing": None})

    if not product_listing_id:
        return json.dumps({"error": "Missing required parameter: product_listing_id", "product_listing": None})

    if not attributes:
        return json.dumps({"error": "Missing required parameter: attributes", "product_listing": None})

    try:
        # Parse attributes JSON
        attributes_list = json.loads(attributes)
        if not isinstance(attributes_list, list):
            return json.dumps({"error": "Attributes must be a JSON array", "product_listing": None})

        # Step 1: Get current product listing
        current_data = get_product_listing_by_id(product_listing_id)
        payload = {
            "id": product_listing_id,
            "products_center_product": current_data.get("products_center_product", {}),
            "settings": current_data.get("settings", {}),
            "product": current_data.get("product", {}),
            "relations": current_data.get("relations", []),
        }

        # Update attributes in the product
        current_attributes = payload["product"].get("attributes", [])

        # Create a mapping of existing attributes by sales_channel_id
        attr_map = {attr["sales_channel_id"]: attr for attr in current_attributes}

        # Update with new attribute values
        for new_attr in attributes_list:
            sales_channel_id = new_attr.get("sales_channel_id")
            if sales_channel_id:
                if sales_channel_id in attr_map:
                    # Update existing attribute
                    attr_map[sales_channel_id]["values"] = new_attr.get("values", [])
                    if "name" in new_attr:
                        attr_map[sales_channel_id]["name"] = new_attr["name"]
                else:
                    # Add new attribute
                    attr_map[sales_channel_id] = new_attr

        # Convert back to list
        payload["product"]["attributes"] = list(attr_map.values())

        # Step 3: Update
        updated_data = update_product_listing_by_id(product_listing_id, payload)

        return json.dumps(
            {
                "message": "Product listing attributes updated successfully",
                "product_listing": extract_essential_product_listing_info(updated_data),
            }
        )

    except json.JSONDecodeError as e:
        return json.dumps({"error": f"Invalid JSON format for attributes: {str(e)}", "product_listing": None})
    except ValueError as e:
        return json.dumps({"error": str(e), "product_listing": None})
    except Exception as e:
        return json.dumps({"error": str(e), "product_listing": None})


def update_product_listing_dimensions(
    product_listing_id: str,
    length_value: float,
    length_unit: str = "inch",
    width_value: Optional[float] = None,
    width_unit: str = "inch",
    height_value: Optional[float] = None,
    height_unit: str = "inch",
    weight_value: Optional[float] = None,
    weight_unit: str = "lb",
) -> str:
    """Update dimensions and weight for all variants in a listing.

    This function updates the physical dimensions (length, width, height) and weight
    for all variants in a product listing to the same values. This is useful for products
    where all variants share the same packaging dimensions.

    Args:
        product_listing_id (str): The unique identifier of the product listing (required).
        length_value (float): Length value (required).
        length_unit (str, optional): Length unit. Defaults to "inch". Options: "inch", "cm".
        width_value (float, optional): Width value. If not provided, uses length_value.
        width_unit (str, optional): Width unit. Defaults to "inch". Options: "inch", "cm".
        height_value (float, optional): Height value. If not provided, uses length_value.
        height_unit (str, optional): Height unit. Defaults to "inch". Options: "inch", "cm".
        weight_value (float, optional): Weight value. If not provided, uses length_value.
        weight_unit (str, optional): Weight unit. Defaults to "lb". Options: "lb", "kg", "g", "oz".

    Returns:
        str: A JSON string containing the updated product listing details.
             Returns error message if the request fails.

    Example:
        >>> update_product_listing_dimensions(
        ...     product_listing_id="34fb360e54764dd09b90893eeb87d51e",
        ...     length_value=10,
        ...     width_value=8,
        ...     height_value=6,
        ...     weight_value=2
        ... )
        Updates all variants to have dimensions 10x8x6 inches and weight 2 lbs.

        >>> update_product_listing_dimensions(
        ...     product_listing_id="34fb360e54764dd09b90893eeb87d51e",
        ...     length_value=5
        ... )
        Updates all variants to have dimensions 5x5x5 inches and weight 5 lbs (all using length_value).

    Note:
        - All variants in the product listing will be updated to the same dimensions
        - If width, height, or weight values are not provided, they will default to length_value
        - This is useful for standardizing package dimensions across all variants
        - The function preserves all other product listing and variant data
        - Dimensions are required for shipping calculations on most sales channels
    """

    if length_value is None:
        return json.dumps({"error": "Missing required parameter: length_value", "product_listing": None})

    try:
        # Default values: if not provided, use length_value
        if width_value is None:
            width_value = length_value
        if height_value is None:
            height_value = length_value
        if weight_value is None:
            weight_value = length_value

        # Step 1: Get current product listing
        current_data = get_product_listing_by_id(product_listing_id)

        # Step 2: Build update payload
        payload = {
            "id": product_listing_id,
            "products_center_product": current_data.get("products_center_product", {}),
            "settings": current_data.get("settings", {}),
            "product": current_data.get("product", {}),
            "relations": current_data.get("relations", []),
        }

        # Update dimensions for all variants
        variants = payload["product"].get("variants", [])
        updated_count = 0

        for variant in variants:
            variant["length"] = {"unit": length_unit, "value": length_value}
            variant["width"] = {"unit": width_unit, "value": width_value}
            variant["height"] = {"unit": height_unit, "value": height_value}
            variant["weight"] = {"unit": weight_unit, "value": weight_value}
            updated_count += 1

        if updated_count == 0:
            return json.dumps({"error": "No variants found in the product listing", "product_listing": None})

        # Step 3: Update
        updated_data = update_product_listing_by_id(product_listing_id, payload)

        return json.dumps(
            {
                "message": f"Successfully updated dimensions for {updated_count} variant(s)",
                "updated_count": updated_count,
                "product_listing": extract_essential_product_listing_info(updated_data),
            }
        )

    except ValueError as e:
        return json.dumps({"error": str(e), "product_listing": None})
    except Exception as e:
        return json.dumps({"error": str(e), "product_listing": None})


def update_product_listing_title_description(
    product_listing_id: str,
    title: Optional[str] = None,
    description: Optional[str] = None,
) -> str:
    """Update title and description for a product listing.

    This function updates the title and/or description of a product listing. When these fields
    are updated, the function automatically removes them from the product_sync auto-sync fields list
    to prevent the changes from being overwritten by automatic synchronization.

    Args:
        product_listing_id (str): The unique identifier of the product listing (required).
        title (str, optional): The new product title. If not provided, title remains unchanged.
        description (str, optional): The new product description. If not provided, description remains unchanged.

    Returns:
        str: A JSON string containing the updated product listing details.
             Returns error message if the request fails.

    Example:
        >>> update_product_listing_title_description(
        ...     product_listing_id="34fb360e54764dd09b90893eeb87d51e",
        ...     title="New Product Title",
        ...     description="This is the updated product description."
        ... )
        Updates the product title and description, and removes both from auto-sync fields list.

    Note:
        - At least one of title or description must be provided
        - This function removes updated fields from product_sync.customized.update_detail.fields list
        - If product_sync.preference is "store", it will be changed to "customized"
        - This prevents automatic synchronization from overwriting your manual changes
    """

    if title is None and description is None:
        return json.dumps({"error": "At least one of title or description must be provided", "product_listing": None})

    try:
        # Step 1: Get current product listing
        current_data = get_product_listing_by_id(product_listing_id)

        # Step 2: Build update payload
        payload = {
            "id": product_listing_id,
            "products_center_product": current_data.get("products_center_product", {}),
            "settings": current_data.get("settings", {}),
            "product": current_data.get("product", {}),
            "relations": current_data.get("relations", []),
        }

        # Update title and/or description
        if title is not None:
            payload["product"]["title"] = title
        if description is not None:
            payload["product"]["description"] = description

        # Update product_sync settings to prevent automatic overwrite
        if "product_sync" in payload["settings"]:
            # Change preference from "store" to "customized" if needed
            if payload["settings"]["product_sync"].get("preference") == "store":
                payload["settings"]["product_sync"]["preference"] = "customized"

            if "customized" in payload["settings"]["product_sync"]:
                if "update_detail" in payload["settings"]["product_sync"]["customized"]:
                    # Get current fields list
                    current_fields = payload["settings"]["product_sync"]["customized"]["update_detail"].get(
                        "fields", []
                    )
                    updated_fields = []

                    # Remove fields that were manually updated
                    for field in current_fields:
                        if title is not None and field == "title":
                            continue
                        if description is not None and field == "description":
                            continue
                        updated_fields.append(field)

                    payload["settings"]["product_sync"]["customized"]["update_detail"]["fields"] = updated_fields

        # Step 3: Update
        updated_data = update_product_listing_by_id(product_listing_id, payload)

        message_parts = []
        if title is not None:
            message_parts.append("title")
        if description is not None:
            message_parts.append("description")

        return json.dumps(
            {
                "message": (
                    f"Product listing {' and '.join(message_parts)} updated successfully. "
                    f"The {' and '.join(message_parts)} field(s) have been removed from auto-sync."
                ),
                "product_listing": extract_essential_product_listing_info(updated_data),
            }
        )

    except ValueError as e:
        return json.dumps({"error": str(e), "product_listing": None})
    except Exception as e:
        return json.dumps({"error": str(e), "product_listing": None})


def update_product_listing_link(
    product_listing_id: str,
    products_center_product_id: str,
) -> str:
    """Link a sales channel listing to a Products Center (E-commerce) product.

    This function updates the link (mapping) between a product listing and a Products Center product.
    It fetches the complete product details from Products Center and establishes the reference
    in the channel listing.

    Args:
        product_listing_id (str): The unique identifier of the product listing (required).
        products_center_product_id (str): The Products Center product ID to link to (required).

    Returns:
        str: A JSON string containing the updated product listing details.
             Returns error message if the request fails.

    Example:
        >>> update_product_listing_link(
        ...     product_listing_id="34fb360e54764dd09b90893eeb87d51e",
        ...     products_center_product_id="66a11354859a406ca58efa29"
        ... )
        Links the channel listing to the specified Products Center product.

    Note:
        - This function fetches Products Center product details to establish a complete link
        - Use this to link unmatched listings or change existing links
    """

    try:
        # Step 1: Get products center product details
        products_center_data = get_products_center_product_by_id(products_center_product_id)

        # Step 2: Get current product listing
        current_data = get_product_listing_by_id(product_listing_id)

        # Step 3: Build update payload
        payload = {
            "id": product_listing_id,
            "products_center_product": {
                "id": products_center_data.get("id", ""),
                "connectors_product_id": products_center_data.get("connectors_product_id", ""),
                "publish_state": products_center_data.get("status", ""),
                "source": {
                    "store_key": products_center_data.get("source", {}).get("app", {}).get("key", ""),
                    "platform": products_center_data.get("source", {}).get("app", {}).get("platform", ""),
                    "id": products_center_data.get("source", {}).get("id", ""),
                },
                "updated_at": products_center_data.get("updated_at", "0001-01-01T00:00:00Z"),
            },
            "settings": current_data.get("settings", {}),
            "product": current_data.get("product", {}),
            "relations": current_data.get("relations", []),
        }

        # Step 4: Update
        updated_data = update_product_listing_by_id(product_listing_id, payload)

        return json.dumps(
            {
                "message": (
                    f"Product listing linked successfully to Products Center product: {products_center_product_id}"
                ),
                "product_listing": extract_essential_product_listing_info(updated_data),
            }
        )

    except ValueError as e:
        return json.dumps({"error": str(e), "product_listing": None})
    except Exception as e:
        return json.dumps({"error": str(e), "product_listing": None})
