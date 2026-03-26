"""
@Author: h.jin
@File: product_listing_task_tools.py
@Time: 2025/11/11
@Desc: Product listing task related tools - for creating and managing async tasks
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
from core.utils.log import LogUtil
from feed_copilot.configs.config import PRODUCT_LISTINGS_TASKS_URL
from feed_copilot.tools.base_query import _build_headers
from feed_copilot.tools.product_listing_tools import (
    get_product_listing_ids,
    get_searchable_product_ids,
)
from google.adk.tools.tool_context import ToolContext


def create_map_task(
    source_ids: Optional[str] = None,
    source_types: Optional[str] = None,
    status: Optional[str] = None,
    ids: Optional[str] = None,
    categories: Optional[str] = None,
    tags: Optional[str] = None,
    skus: Optional[str] = None,
    query: Optional[str] = None,
    product_types: Optional[str] = None,
    amazon_product_versions: Optional[str] = None,
    limit: int = 1000,
) -> str:
    """Create an async task to map products from the e-commerce store to sales channels.

    This function first queries searchable products based on the provided filters (using the same parameters
    as get_searchable_product_ids), then creates an async task to map those products to the target sales channel.
    This two-step approach prevents AI hallucination by ensuring only real product IDs are used.

    Args:
        source_ids (str, optional): Comma-separated source IDs, the id of the product in the e-commerce store.
        source_types (str, optional): Comma-separated source types integration/admin, integration is imported
            from e-commerce store, admin is created at feed admin. Products of both types can be used for mapping.
        status (str, optional): Product status active/inactive/draft, draft is not ready to publish.
        ids (str, optional): Comma-separated product IDs, the id of the product in the products center.
        categories (str, optional): Comma-separated categories, the name of the category in the e-commerce store.
        tags (str, optional): Comma-separated tags, the name of the tag in the e-commerce store.
        skus (str, optional): Comma-separated SKUs, the SKU of the product in the e-commerce store.
        query (str, optional): Search query string.
        product_types (str, optional): Comma-separated product types.
        amazon_product_versions (str, optional): Amazon product versions, the version of the product in Amazon, v1/v2.
        limit (int, optional): Number of results per page. Defaults to 10. Maximum 1000.

    Returns:
        str: A JSON string containing:
                - step1_query_result: The searchable product IDs found
                - step2_task_result: The task creation result
                - total_products_found: Number of products found
                - total_products_to_push: Number of products to be pushed
                Returns error message if the request fails.

    Example:
        >>> create_map_task(
        ...     tags="summer",
        ...     status="active"
        ... )
        First queries all active products with tag 'summer', then creates a task to push them to TikTok Shop.

    Note:
        - This function automatically queries products first to avoid AI hallucination
        - The task is processed asynchronously, so the function returns immediately
        - Use task tracking endpoints to monitor the task progress
        - Maximum 1000 products can be pushed in a single task
    """

    organization_id = get_organization_id()
    source_store_key = get_source_store_key()
    source_platform = get_source_platform()
    sales_channel_store_key = get_channel_key()
    sales_channel_platform = get_channel_platform()

    # validate required parameters
    if (
        not organization_id
        or not source_store_key
        or not source_platform
        or not sales_channel_store_key
        or not sales_channel_platform
    ):
        return json.dumps(
            {
                "error": (
                    "Missing required parameters: organization_id, source_store_key, source_platform,"
                    " sales_channel_store_key, sales_channel_platform"
                ),
                "step1_query_result": None,
                "step2_task_result": None,
            }
        )

    # Step 1: Get searchable product IDs using the same parameters
    try:
        searchable_result = get_searchable_product_ids(
            source_ids=source_ids,
            source_types=source_types,
            status=status,
            ids=ids,
            categories=categories,
            tags=tags,
            skus=skus,
            query=query,
            product_types=product_types,
            amazon_product_versions=amazon_product_versions,
            page=1,
            limit=limit,
        )

        searchable_data = json.loads(searchable_result)

        # Check if there was an error in step 1
        if "error" in searchable_data:
            return json.dumps(
                {
                    "error": f"Failed to query searchable products: {searchable_data['error']}",
                    "step1_query_result": searchable_data,
                    "step2_task_result": None,
                }
            )

        # Get the product IDs
        product_ids_list = searchable_data.get("searchable_product_ids", [])

        if not product_ids_list:
            return json.dumps(
                {
                    "message": "No products found matching the criteria. No task created.",
                    "step1_query_result": searchable_data,
                    "step2_task_result": None,
                    "total_products_found": 0,
                    "total_products_to_push": 0,
                }
            )

        # Step 2: Create push task with the retrieved product IDs
        # Build the request payload according to the API specification
        payload = {
            "group_name": "create_product_listings_by_products_center_products",
            "organization_id": organization_id,
            "store_key": source_store_key,
            "platform": source_platform,
            "inputs": {
                "push_to_channel_task": {
                    "ids": product_ids_list,
                    "sales_channels": [
                        {
                            "store_key": sales_channel_store_key,
                            "platform": sales_channel_platform,
                            "recommend_category": True,
                        }
                    ],
                }
            },
        }

        resp_content = HttpClient.sync_post(PRODUCT_LISTINGS_TASKS_URL, _build_headers(), payload)
        task_data = resp_content.get(KEY_DATA, {})

        # Return comprehensive result
        return json.dumps(
            {
                "message": f"Successfully created push task for {len(product_ids_list)} products",
                "step1_query_result": searchable_data,
                "step2_task_result": task_data,
                "total_products_found": len(product_ids_list),
                "total_products_to_push": len(product_ids_list),
            }
        )

    except Exception as e:
        return json.dumps(
            {
                "error": str(e),
                "step1_query_result": None,
                "step2_task_result": None,
            }
        )


def create_publish_listing_task(
    category_ids: Optional[str] = None,
    products_center_product_ids: Optional[str] = None,
    skus: Optional[str] = None,
    query: Optional[str] = None,
    ids: Optional[str] = None,
    limit: int = 1000,
    tool_context: ToolContext = None,
) -> str:
    """Create an async task to publish existing product listings to sales channels.

    This function first queries product listing IDs based on the provided filters (using the same parameters
    as get_product_listing_ids), then creates an async task to publish those listings to the target sales channel.
    This two-step approach prevents AI hallucination by ensuring only real product listing IDs are used.

    Args:
        category_ids (str, optional): Comma-separated category IDs in the sales channel.
        products_center_product_ids (str, optional): Comma-separated the product IDs in the products center.
        skus (str, optional): Comma-separated SKUs, the SKU of the product listing.
        query (str, optional): Search query string.
        ids (str, optional): Comma-separated listing IDs, the id of the product listing.
        limit (int, optional): Number of results per page. Defaults to 10. Maximum 1000.

    Returns:
        str: A JSON string containing:
                - step1_query_result: The product listing IDs found
                - step2_task_result: The task creation result
                - total_listings_found: Number of listings found
                - total_listings_to_publish: Number of listings to be published
                Returns error message if the request fails.

    Example:
        >>> create_publish_listing_task(
        ...     states="active",
        ... )
        First queries all active synced listings, then creates a task to publish them to TikTok Shop.

    Note:
        - This function automatically queries product listings first to avoid AI hallucination
        - The task is processed asynchronously, so the function returns immediately
        - Use task tracking endpoints to monitor the task progress
        - Maximum 1000 listings can be published in a single task
    """

    tool_confirmation = tool_context.tool_confirmation
    if not tool_confirmation:
        tool_context.request_confirmation(
            hint="Please approve or reject creating a product listing publish task. The action cannot be undone."
        )

        return json.dumps(
            {
                "message": "User confirmation is required to proceed with creating the product listing publish task.",
            }
        )
    if not tool_confirmation.confirmed:
        return json.dumps(
            {
                "message": "Product listing publish task creation was rejected by the user.",
            }
        )

    organization_id = get_organization_id()
    source_store_key = get_source_store_key()
    source_platform = get_source_platform()
    sales_channel_store_key = get_channel_key()
    sales_channel_platform = get_channel_platform()

    # validate required parameters
    if (
        not organization_id
        or not source_store_key
        or not source_platform
        or not sales_channel_store_key
        or not sales_channel_platform
    ):
        return json.dumps(
            {
                "error": (
                    "Missing required parameters: organization_id, source_store_key, source_platform,"
                    " sales_channel_store_key, sales_channel_platform"
                ),
                "step1_query_result": None,
                "step2_task_result": None,
            }
        )

    # Step 1: Get product listing IDs using the same parameters
    try:
        listing_result = get_product_listing_ids(
            states=["pending"],
            category_ids=category_ids,
            products_center_product_ids=products_center_product_ids,
            skus=skus,
            query=query,
            predefined_filters=["ready_to_publish"],
            page=1,
            limit=limit,
            ids=ids,
        )

        listing_data = json.loads(listing_result)

        # Check if there was an error in step 1
        if "error" in listing_data:
            return json.dumps(
                {
                    "error": f"Failed to query product listings: {listing_data['error']}",
                    "step1_query_result": listing_data,
                    "step2_task_result": None,
                }
            )

        # Get the product listing IDs
        listing_ids_list = listing_data.get("product_listing_ids", [])

        if not listing_ids_list:
            return json.dumps(
                {
                    "message": "No product listings found matching the criteria. No task created.",
                    "step1_query_result": listing_data,
                    "step2_task_result": None,
                    "total_listings_found": 0,
                    "total_listings_to_publish": 0,
                }
            )

        # Step 2: Create publish task with the retrieved listing IDs
        # Build the request payload according to the API specification
        payload = {
            "group_name": "publish_product_listings",
            "organization_id": organization_id,
            "store_key": source_store_key,
            "platform": source_platform,
            "inputs": {
                "publish_task": {
                    "product_listing_ids": listing_ids_list,
                    "sales_channel": {
                        "store_key": sales_channel_store_key,
                        "platform": sales_channel_platform,
                    },
                }
            },
        }

        resp_content = HttpClient.sync_post(PRODUCT_LISTINGS_TASKS_URL, _build_headers(), payload)
        task_data = resp_content.get(KEY_DATA, {})

        # Return comprehensive result
        return json.dumps(
            {
                "message": f"Successfully created publish task for {len(listing_ids_list)} product listings",
                "step1_query_result": listing_data,
                "step2_task_result": task_data,
                "total_listings_found": len(listing_ids_list),
                "total_listings_to_publish": len(listing_ids_list),
            }
        )

    except Exception as e:
        return json.dumps(
            {
                "error": str(e),
                "step1_query_result": None,
                "step2_task_result": None,
            }
        )


def create_batch_edit_attributes_task(
    product_listing_ids: str,
    category_source_id: Optional[str] = None,
    brand_sales_channel_id: Optional[str] = None,
    brand_name: Optional[str] = None,
    attributes: Optional[str] = None,
    length_value: Optional[float] = None,
    length_unit: Optional[str] = "inch",
    width_value: Optional[float] = None,
    width_unit: Optional[str] = "inch",
    height_value: Optional[float] = None,
    height_unit: Optional[str] = "inch",
    weight_value: Optional[float] = None,
    weight_unit: Optional[str] = "lb",
    tool_context: ToolContext = None,
) -> str:
    """Create an async task to batch edit attributes for multiple listings.

    This function creates an async task to batch update product listing attributes including
    category, brand, size chart, certifications, custom attributes, and dimensions.
    The task processes multiple product listings in the background.

    Args:
        product_listing_ids (str): Comma-separated product listing IDs, the id of the product listing.
        category_source_id (str, optional): The id of the category in the products center.
        brand_sales_channel_id (str, optional): The id of the brand in the sales channel.
        brand_name (str, optional): The name of the brand in the sales channel.
        attributes (str, optional): JSON string of attributes array.
            Format: [{"sales_channel_id": "xxx", "name": "xxx", "values": [{"sales_channel_id": "xxx", "name": "xxx"}]}]
        length_value (float, optional): Length value for all variants.
        length_unit (str, optional): Length unit. Defaults to "inch".
        width_value (float, optional): Width value for all variants.
        width_unit (str, optional): Width unit. Defaults to "inch".
        height_value (float, optional): Height value for all variants.
        height_unit (str, optional): Height unit. Defaults to "inch".
        weight_value (float, optional): Weight value for all variants.
        weight_unit (str, optional): Weight unit. Defaults to "lb".

    Returns:
        str: A JSON string containing the task creation result.
             Returns task ID, status, and counts of total/succeeded/failed listings.
             Returns error message if the request fails.

    Example:
        >>> # Basic usage with just listing IDs and category
        >>> create_batch_edit_attributes_task(
        ...     product_listing_ids="id1,id2,id3",
        ...     category_source_id="903176"
        ... )

        >>> # Update dimensions
        >>> create_batch_edit_attributes_task(
        ...     product_listing_ids="id1,id2",
        ...     length_value=10,
        ...     width_value=8,
        ...     height_value=6,
        ...     weight_value=2
        ... )

        >>> # Update brand and attributes
        >>> attributes_json = json.dumps([
        ...     {"sales_channel_id": "101619", "name": "Dangerous Goods", "values": [{"id": "1000059", "name": "No"}]}
        ... ])
        >>> create_batch_edit_attributes_task(
        ...     product_listing_ids="id1,id2",
        ...     brand_name="Nike",
        ...     attributes=attributes_json
        ... )

    Note:
        - This is an async task that runs in the background
        - Use task tracking endpoints to monitor progress
        - Only provided parameters will be updated
        - The task will process all listings in batch
        - Supports updating category, brand, size chart, certifications, attributes, and dimensions
        - All listings will get the same attribute updates
    """

    tool_confirmation = tool_context.tool_confirmation
    if not tool_confirmation:
        tool_context.request_confirmation(
            hint="Please approve or reject creating a batch edit attributes task. The action cannot be undone."
        )

        return json.dumps(
            {
                "message": "User confirmation is required to proceed with creating the batch edit attributes task.",
            }
        )
    if not tool_confirmation.confirmed:
        return json.dumps(
            {
                "message": "Batch edit attributes task creation was rejected by the user.",
            }
        )

    organization_id = get_organization_id()
    source_store_key = get_source_store_key()
    source_platform = get_source_platform()

    LogUtil.info(
        f"create_batch_edit_attributes_task called with: product_listing_ids={product_listing_ids},"
        f" category_source_id={category_source_id}"
    )
    LogUtil.info(f"Context parameters: organization_id={organization_id}, source_store_key={source_store_key}")

    # Validate required parameters
    if not organization_id or not source_store_key or not source_platform:
        return json.dumps(
            {"error": "Missing required parameters: organization_id, source_store_key, source_platform", "task": None}
        )

    if not product_listing_ids:
        return json.dumps({"error": "Missing required parameter: product_listing_ids", "task": None})

    try:
        # Convert comma-separated IDs to list
        listing_ids_list = [id.strip() for id in product_listing_ids.split(",")]

        # Build the edit_attributes_task inputs
        edit_task_inputs = {
            "product_listing_ids": listing_ids_list,
        }

        # Add optional category
        if category_source_id:
            edit_task_inputs["category_source_id"] = category_source_id

        # Add optional brand
        if brand_sales_channel_id or brand_name:
            brand_data = {}
            if brand_sales_channel_id:
                brand_data["sales_channel_id"] = brand_sales_channel_id
            if brand_name:
                brand_data["name"] = brand_name
            edit_task_inputs["brand"] = brand_data

        # Add optional attributes
        if attributes:
            try:
                attributes_list = json.loads(attributes)
                edit_task_inputs["attributes"] = attributes_list
            except json.JSONDecodeError:
                return json.dumps({"error": "Invalid JSON format for attributes", "task": None})

        # Add optional dimensions
        if length_value is not None:
            edit_task_inputs["length"] = {"unit": length_unit, "value": length_value}
        if width_value is not None:
            edit_task_inputs["width"] = {"unit": width_unit, "value": width_value}
        if height_value is not None:
            edit_task_inputs["height"] = {"unit": height_unit, "value": height_value}
        if weight_value is not None:
            edit_task_inputs["weight"] = {"unit": weight_unit, "value": weight_value}

        # Build the request payload
        payload = {
            "group_name": "batch_edit_product_listings_product_attributes",
            "organization_id": organization_id,
            "store_key": source_store_key,
            "platform": source_platform,
            "inputs": {"edit_attributes_task": edit_task_inputs},
        }

        # Create the task
        resp_content = HttpClient.sync_post(PRODUCT_LISTINGS_TASKS_URL, _build_headers(), payload)
        task_data = resp_content.get(KEY_DATA, {})

        # Return task result
        return json.dumps(
            {
                "message": (
                    f"Successfully created batch edit attributes task for {len(listing_ids_list)} product listing(s)"
                ),
                "task": task_data,
                "total_listings": len(listing_ids_list),
            }
        )

    except json.JSONDecodeError as e:
        return json.dumps({"error": f"Invalid JSON format: {str(e)}", "task": None})
    except Exception as e:
        return json.dumps({"error": str(e), "task": None})


def get_task_status(task_id: str) -> str:
    """Get the status and results of an async task by its ID.

    This function retrieves comprehensive information about a task, including its current state,
    progress, results, and timestamps. Use this to monitor task progress after creating batch operations.

    Args:
        task_id (str): The unique task ID returned when creating a task, the id of the task (required).
            Example: "e687f98bb7de47acaefcb2a21f70262d"

    Returns:
        str: A JSON string containing the complete task information.
                Returns task details including:
                - id: Task unique identifier
                - organization: Organization information, the id of the organization.
                - store_key: Store key
                - platform: Platform name
                - group_name: Task group name (e.g., "create_product_listings_by_products_center_products")
                - type: Task type (e.g., "batch")
                - status: Task status object with state and timestamps
                - state: Current state ("pending", "running", "succeeded", "failed", "cancelled", "terminated")
                - pending_at, running_at, succeeded_at, cancelled_at, last_failed_at, terminated_at
                - outputs: Task execution results (varies by task type)
                - map_task: Results for map operations
                - publish_task: Results for publish operations
                - edit_attributes_task: Results for batch edit operations
                - created_at: Task creation timestamp
                - updated_at: Last update timestamp
                Returns error message if the request fails.

    Example:
        >>> # Check status of a push task
        >>> get_task_status("e687f98bb7de47acaefcb2a21f70262d")

        >>> # Monitor a batch edit task
        >>> task_result = create_batch_edit_attributes_task(...)
        >>> task_info = json.loads(task_result)
        >>> task_id = task_info["task"]["id"]
        >>> get_task_status(task_id)

    Note:
        - Task states: pending → running → succeeded/failed/cancelled/terminated
        - Use this function to monitor long-running batch operations
        - Check the outputs field for detailed results once task is completed
        - Different task types have different output structures
    """

    # Validate required parameter
    if not task_id:
        return json.dumps({"error": "Missing required parameter: task_id", "task": None})

    try:
        # Build the task detail URL
        task_detail_url = f"{PRODUCT_LISTINGS_TASKS_URL}/{task_id}"

        # Get task details
        resp_content = HttpClient.sync_get(task_detail_url, _build_headers(), {})
        task_data = resp_content.get(KEY_DATA, {})

        # Extract key information for easier access
        status = task_data.get("status", {})
        outputs = task_data.get("outputs", {})

        # Build a summary
        summary = {
            "task_id": task_data.get("id", ""),
            "state": status.get("state", "unknown"),
            "group_name": task_data.get("group_name", ""),
            "created_at": task_data.get("created_at", ""),
            "updated_at": task_data.get("updated_at", ""),
        }

        # Add completion timestamp if available
        if status.get("succeeded_at") and status.get("succeeded_at") != "0001-01-01T00:00:00Z":
            summary["completed_at"] = status.get("succeeded_at")
        elif status.get("last_failed_at") and status.get("last_failed_at") != "0001-01-01T00:00:00Z":
            summary["completed_at"] = status.get("last_failed_at")

        # Extract result counts based on task type
        if outputs.get("map_task"):
            map_results = outputs["map_task"]
            summary["results"] = {
                "product_total_count": map_results.get("product_total_count", 0),
                "task_finished_count": map_results.get("task_finished_count", 0),
                "task_total_count": map_results.get("task_total_count", 0),
                "details": map_results.get("results", []),
            }
        elif outputs.get("publish_task"):
            publish_results = outputs["publish_task"]
            summary["results"] = {
                "total_count": publish_results.get("total_count", 0),
                "succeeded_count": publish_results.get("succeeded_count", 0),
                "failed_count": publish_results.get("failed_count", 0),
            }
        elif outputs.get("edit_attributes_task"):
            edit_results = outputs["edit_attributes_task"]
            summary["results"] = {
                "total_count": edit_results.get("total_count", 0),
                "succeeded_count": edit_results.get("succeeded_count", 0),
                "failed_count": edit_results.get("failed_count", 0),
            }

        # Return full task data with summary
        return json.dumps(
            {
                "summary": summary,
                "task": task_data,
            }
        )

    except Exception as e:
        return json.dumps({"error": str(e), "task": None})
