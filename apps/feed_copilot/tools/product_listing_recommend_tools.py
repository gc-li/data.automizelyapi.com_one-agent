"""
@Author: h.jin
@File: product_listing_recommend_tools.py
@Time: 2026/03/18
@Desc: Product listing attribute recommendation tools for bulk edit
"""
import contextvars
import json
from concurrent.futures import ThreadPoolExecutor, as_completed
from typing import Any, Dict, List

from core.clients.llm_gateway_client import LLMGatewayClient
from core.clients.http_client import HttpClient
from feed_copilot.configs.config import (
    MAX_CONCURRENT_WORKERS,
    PRODUCT_LISTINGS_CATEGORY_ATTRIBUTES_URL,
)
from agent_framework.configs.langfuse import langfuse
from agent_framework.configs.prompt_loader import load_prompt
from core.constants.constant import (
    KEY_CONTENT,
    KEY_DATA,
    KEY_JSON_OBJECT,
    KEY_RESPONSE_FORMAT,
    KEY_ROLE,
    KEY_TEMPERATURE,
    KEY_TYPE,
    MODEL_GPT_4_1_MINI,
    ROLE_SYSTEM,
    ROLE_USER,
)
from feed_copilot.tools.base_query import _build_headers, get_product_listing_by_id
from core.utils.context import get_channel_key, get_channel_platform, get_organization_id

# Load prompts at module init — local file or Langfuse depending on APP_ENV
_PROMPT_ATTRIBUTES_ONLY = load_prompt("recommend_attributes_only")
_PROMPT_ATTRIBUTES_AND_SHIPPING = load_prompt("recommend_attributes_and_shipping")


def _has_shipping_info(variants: List[Dict[str, Any]]) -> bool:
    """Check whether the first variant already has all four shipping dimensions set.

    Args:
        variants (List[Dict[str, Any]]): List of variant dicts from the product listing API response.

    Returns:
        bool: True if the first variant has non-null length, width, height, and weight values.
    """

    if not variants:
        return False
    first = variants[0]
    for field in ("length", "width", "height", "weight"):
        dim = first.get(field)
        if dim is None or dim.get("value") is None:
            return False
    return True


def _get_category_attributes_by_external_id(external_category_id: str) -> List[Dict[str, Any]]:
    """Fetch required category attributes from the API for a given external category ID.

    Args:
        external_category_id (str): The external category ID on the sales channel.

    Returns:
        List[Dict[str, Any]]: List of attribute objects, empty list on error or missing context.
    """

    organization_id = get_organization_id()
    sales_channel_store_key = get_channel_key()
    sales_channel_platform = get_channel_platform()

    if not organization_id or not sales_channel_store_key or not sales_channel_platform:
        return []

    params = {
        "organization_id": organization_id,
        "sales_channel_store_key": sales_channel_store_key,
        "sales_channel_platform": sales_channel_platform,
        "external_category_id": external_category_id,
        "is_required": "true",
    }

    try:
        resp_content = HttpClient.sync_get(PRODUCT_LISTINGS_CATEGORY_ATTRIBUTES_URL, _build_headers(), params)
        data = resp_content.get(KEY_DATA, {})
        return data.get("attributes", [])
    except Exception:
        return []


def _call_llm_and_parse(
    product_info: Dict[str, Any],
    attributes_for_prompt: List[Dict[str, Any]],
    need_shipping: bool,
) -> Dict[str, Any]:
    """Build the prompt, call the small LLM, and parse the JSON response.

    Args:
        product_info (Dict[str, Any]): Simplified product information dict.
        attributes_for_prompt (List[Dict[str, Any]]): Simplified list of required attributes.
        need_shipping (bool): Whether to ask the LLM to recommend shipping dimensions.

    Returns:
        Dict[str, Any]: Parsed recommendation dict from the LLM.

    Raises:
        Exception: If the LLM call fails or returns invalid JSON.
    """

    template = _PROMPT_ATTRIBUTES_AND_SHIPPING if need_shipping else _PROMPT_ATTRIBUTES_ONLY
    prompt = template.format(
        product_info_json=json.dumps(product_info, ensure_ascii=False),
        required_attributes_json=json.dumps(attributes_for_prompt, ensure_ascii=False),
    )
    messages = [
        {KEY_ROLE: ROLE_SYSTEM, KEY_CONTENT: prompt},
        {
            KEY_ROLE: ROLE_USER,
            KEY_CONTENT: "Please recommend attribute values based on the product information above.",
        },
    ]
    with langfuse.start_as_current_generation(
        name="recommend_bulk_edit_attributes",
        model=MODEL_GPT_4_1_MINI,
        model_parameters={KEY_TEMPERATURE: 0, KEY_RESPONSE_FORMAT: {KEY_TYPE: KEY_JSON_OBJECT}},
        input=messages,
    ) as generation:
        llm_response = LLMGatewayClient.get_chat_completions(
            messages=messages,
            chat_model_name=MODEL_GPT_4_1_MINI,
            temperature=0,
            response_format={KEY_TYPE: KEY_JSON_OBJECT},
        )

        content = llm_response[0][KEY_CONTENT].strip()
        generation.update(output=content)

    # Strip markdown code fences if present (e.g. ```json ... ```)
    if content.startswith("```"):
        content = content.strip("```").lstrip("json").strip()

    return json.loads(content)


def _recommend_attributes_for_single_listing(listing_id: str) -> Dict[str, Any]:
    """Recommend attributes (and optionally shipping info) for a single product listing.

    Processing steps:
    1. Fetch listing details via get_product_listing_by_id
    2. Extract external_category_id from the listing's first category
    3. Fetch required attributes for that category (API-filtered by is_required=true)
    4. Determine whether shipping info is already present on the first variant
    5. Build a prompt with product info + attributes (+ shipping ask if needed)
    6. Call the small LLM (gpt-4.1-mini) and parse the JSON response
    7. Return structured result

    Args:
        listing_id (str): The product listing ID.

    Returns:
        Dict[str, Any]: Dict with:
          - product_listing_id (str)
          - recommended_attributes (List[Dict[str, Any]]): list of attribute objects matching the update API format
          - recommended_shipping_info (Dict[str, Any] | None): shipping dimensions dict, or None if already set
          - missing_required_attributes (List[str]): attribute names the LLM could not determine
          - confidence_score (float): 0.0 - 1.0
          - error (str, optional): only present on failure
    """

    try:
        # Step 1: Get listing details
        listing_data = get_product_listing_by_id(listing_id)

        # Step 2: Extract external_category_id
        product = listing_data.get("product", {})
        categories = product.get("categories", [])
        if not categories:
            return {
                "product_listing_id": listing_id,
                "recommended_attributes": [],
                "recommended_shipping_info": None,
                "missing_required_attributes": [],
                "confidence_score": 0.0,
                "error": "No category found for this listing",
            }

        external_category_id = str(categories[0].get("sales_channel_id") or categories[0].get("id") or "")
        if not external_category_id:
            return {
                "product_listing_id": listing_id,
                "recommended_attributes": [],
                "recommended_shipping_info": None,
                "missing_required_attributes": [],
                "confidence_score": 0.0,
                "error": "Category ID not found",
            }

        # Step 3: Fetch required attributes (API filters is_required=true)
        attributes_for_prompt = _get_category_attributes_by_external_id(external_category_id)
        if not attributes_for_prompt:
            return {
                "product_listing_id": listing_id,
                "recommended_attributes": [],
                "recommended_shipping_info": None,
                "missing_required_attributes": [],
                "confidence_score": 0.0,
                "error": "No attributes found for this category",
            }

        # Step 4: Determine if shipping info already exists on first variant
        variants = product.get("variants", [])
        need_shipping = not _has_shipping_info(variants)

        # Step 5: Build product info payload for prompt
        # Limit to 5 variants and key fields to reduce token usage
        product_info = {
            "title": product.get("title"),
            "description": product.get("description"),
            "categories": [{"id": c.get("id"), "name": c.get("name")} for c in categories],
            "brand": product.get("brand"),
            "tags": product.get("tags"),
            "variants": [
                {"sku": v.get("sku"), "title": v.get("title"), "price": v.get("price")} for v in variants[:5]
            ],
        }

        # Simplify attribute schema for prompt; cap possible_values at 20 to save tokens
        simplified_attrs = []
        for attr in attributes_for_prompt:
            simplified_attr = {
                "id": attr.get("id"),
                "name": attr.get("name"),
                "is_required": attr.get("is_required"),
                "is_multiple_selected": attr.get("is_multiple_selected"),
                "is_customizable": attr.get("is_customizable"),
                "value_data_type": attr.get("value_data_type"),
            }
            values = attr.get("values", [])
            if values:
                simplified_attr["possible_values"] = [{"id": v.get("id"), "name": v.get("name")} for v in values[:20]]
            simplified_attrs.append(simplified_attr)

        # Step 6: Call LLM and parse response
        recommendation = _call_llm_and_parse(product_info, simplified_attrs, need_shipping)

        return {
            "product_listing_id": listing_id,
            "recommended_attributes": recommendation.get("recommended_attributes", []),
            "recommended_shipping_info": recommendation.get("recommended_shipping_info") if need_shipping else None,
            "missing_required_attributes": recommendation.get("missing_required_attributes", []),
            "confidence_score": recommendation.get("confidence_score", 0.0),
        }
    except Exception as e:
        return {
            "product_listing_id": listing_id,
            "recommended_attributes": [],
            "recommended_shipping_info": None,
            "missing_required_attributes": [],
            "confidence_score": 0.0,
            "error": str(e),
        }


def recommend_bulk_edit_attributes(product_listing_ids: str) -> str:
    """Recommend attribute values (and missing shipping info) for multiple product listings.

    This tool concurrently fetches each listing's product info and required category attributes,
    then uses a small LLM to recommend appropriate attribute values. If a listing is missing
    shipping dimensions, the LLM also estimates package size and weight.
    Use this before performing bulk edit to pre-fill values for the user's review.

    Args:
        product_listing_ids (str): Comma-separated list of product listing IDs (required).
            Example: "id1,id2,id3"

    Returns:
        str: A JSON string with recommendations for all listings. Format:
            {
                "recommendations": [
                    {
                        "product_listing_id": "xxx",
                        "recommended_attributes": [
                            {
                                "sales_channel_id": "101619",
                                "name": "Dangerous Goods Or Hazardous Materials",
                                "values": [
                                    {
                                        "sales_channel_id": "1000059",
                                        "name": "No",
                                        "value": ""
                                    }
                                ]
                            }
                        ],
                        "recommended_shipping_info": {
                            "length": {"unit": "inch", "value": 10.0},
                            "width":  {"unit": "inch", "value": 8.0},
                            "height": {"unit": "inch", "value": 6.0},
                            "weight": {"unit": "lb",   "value": 2.0}
                        },
                        "missing_required_attributes": ["attr1"],
                        "confidence_score": 0.85
                    }
                ],
                "total_count": 3,
                "success_count": 3,
                "failed_count": 0
            }
            recommended_shipping_info is null when the listing already has shipping dimensions.
            Returns an error JSON if required parameters are missing.

    Example:
        >>> recommend_bulk_edit_attributes("listing-id-1,listing-id-2,listing-id-3")
        Returns attribute and shipping recommendations for all 3 listings.
    """

    if not product_listing_ids or not product_listing_ids.strip():
        return json.dumps({"error": "Missing required parameter: product_listing_ids", "recommendations": None})

    listing_ids = [lid.strip() for lid in product_listing_ids.split(",") if lid.strip()]
    if not listing_ids:
        return json.dumps({"error": "No valid product listing IDs provided", "recommendations": None})

    results: List[Dict[str, Any]] = []

    # Concurrently process each listing, bounded by MAX_CONCURRENT_WORKERS.
    # Python 3.10 does not propagate contextvars to ThreadPoolExecutor workers;
    # copy_context().run() explicitly passes the current context (including
    # the RequestContext set by RecommendService) into each worker thread.
    with ThreadPoolExecutor(max_workers=MAX_CONCURRENT_WORKERS) as executor:
        future_to_id = {
            executor.submit(
                contextvars.copy_context().run, _recommend_attributes_for_single_listing, listing_id
            ): listing_id
            for listing_id in listing_ids
        }
        for future in as_completed(future_to_id):
            results.append(future.result())

    # Restore original input order
    id_order = {lid: i for i, lid in enumerate(listing_ids)}
    results.sort(key=lambda r: id_order.get(r["product_listing_id"], 0))

    success_count = sum(1 for r in results if not r.get("error"))
    failed_count = len(results) - success_count

    return json.dumps(
        {
            "recommendations": results,
            "total_count": len(listing_ids),
            "success_count": success_count,
            "failed_count": failed_count,
        }
    )
