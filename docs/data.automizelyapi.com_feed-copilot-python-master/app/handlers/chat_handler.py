"""
@Author: k.liang
@File: chat_handler.py
@Time: 2025/09/08
@Desc: 对话处理
"""
import logging
import sys

from adk_session_client import HttpSessionService
from ag_ui_adk import CONTEXT_STATE_KEY, ADKAgent
from configs.config import AGENT_NAME, AIGC_STUB_URL, AM_API_KEY
from configs.prompt import AGENT_INSTRUCTION
from constants.constant import AM_LLM_USER_ID, MODEL_GEMINI_2_5_FLASH, VENDOR_VERTEX_AI
from google.adk.agents.llm_agent import LlmAgent
from google.adk.agents.readonly_context import ReadonlyContext
from google.adk.apps import App
from models.custom_gemini import CustomGemini
from plugins.llm_cost_headers_plugin import LlmCostHeadersPlugin
from tools import (
    build_listing_operation_query,
    create_map_task,
    create_products_center_bundled_listing_rule,
    create_products_center_collection,
    create_products_center_consolidate_listing_rule,
    create_publish_listing_task,
    display_followup_questions,
    get_category_attributes,
    get_category_rules,
    get_feed_events_by_resource_id,
    get_product_listing_audit_versions,
    get_product_listing_detail,
    get_product_listing_ids,
    get_product_listing_performance,
    get_product_sync_settings,
    get_products_center_bundled_listing_rules,
    get_products_center_collections,
    get_products_center_consolidate_listing_rules,
    get_products_center_product_detail,
    get_sales_channel_category_ids_by_name,
    get_searchable_product_ids,
    get_task_status,
    recommend_bulk_edit_attributes,
    search_help_articles,
    update_plan,
    update_product_listing_attributes,
    update_product_listing_dimensions,
    update_product_listing_link,
    update_product_listing_settings,
    update_product_listing_title_description,
    update_products_center_collection,
)
from tools.general_tools import detect_jailbreak
from utils.context import (
    build_user_resource_prompt,
    parse_user_resource_from_context_items,
)

logging.getLogger("ag_ui_adk").setLevel(logging.ERROR)


def dynamic_instructions(ctx: ReadonlyContext) -> str:
    """Dynamically generate Agent instructions with user resource context.

    Args:
        ctx (ReadonlyContext): Readonly context from AG-UI context.

    Returns:
        str: Final instructions including user resource context if available.
    """

    instructions = AGENT_INSTRUCTION

    # Get context items from AG-UI state
    context_items = ctx.state.get(CONTEXT_STATE_KEY, [])

    if context_items:
        user_resource = parse_user_resource_from_context_items(context_items)
        user_resource_prompt = build_user_resource_prompt(user_resource)
        if user_resource_prompt:
            instructions += f"\n\n## User Context\n{user_resource_prompt}"

    return instructions


root_agent = LlmAgent(
    name=AGENT_NAME,
    model=CustomGemini(
        model=MODEL_GEMINI_2_5_FLASH,
        base_url=AIGC_STUB_URL.format(vendor=VENDOR_VERTEX_AI),
        api_key=AM_API_KEY,
    ),
    tools=[
        # General tools
        display_followup_questions,
        # Knowledge tools
        search_help_articles,
        # Query builder - frontend operations
        build_listing_operation_query,
        # Query tools - e-commerce products
        get_searchable_product_ids,
        # Query tools - sales channel listings
        get_product_listing_ids,
        get_product_listing_detail,
        get_product_listing_audit_versions,
        get_product_listing_performance,
        # Query tools - feed events
        get_feed_events_by_resource_id,
        # Query tools - category information
        get_category_rules,
        get_category_attributes,
        get_sales_channel_category_ids_by_name,
        # Query tools - organization settings
        get_product_sync_settings,
        # Query tools - task status
        get_task_status,
        # Query tools - products center listing rules
        get_products_center_consolidate_listing_rules,
        get_products_center_bundled_listing_rules,
        # Update tools - product listing settings
        update_product_listing_settings,
        update_product_listing_attributes,
        update_product_listing_dimensions,
        update_product_listing_title_description,
        update_product_listing_link,
        # Task tools - batch operations
        create_map_task,
        create_publish_listing_task,
        # Products center tools - collections
        get_products_center_collections,
        create_products_center_collection,
        update_products_center_collection,
        # Products center tools - listing rules
        create_products_center_consolidate_listing_rule,
        create_products_center_bundled_listing_rule,
        # Products center tools - product detail
        get_products_center_product_detail,
        # Recommend tools - bulk edit attribute recommendation
        recommend_bulk_edit_attributes,
        # Plan tools
        update_plan,
    ],
    instruction=dynamic_instructions,
    before_model_callback=[detect_jailbreak],
)

session_service = HttpSessionService()

# Create App with plugin for LLM cost headers tracking
app = App(
    name=AGENT_NAME,
    root_agent=root_agent,
    plugins=[LlmCostHeadersPlugin()],
)

adk_agent = ADKAgent.from_app(
    app=app,
    user_id_extractor=lambda input_data: input_data.forwarded_props.get(AM_LLM_USER_ID),
    session_timeout_seconds=sys.maxsize,
    session_service=session_service,
)
