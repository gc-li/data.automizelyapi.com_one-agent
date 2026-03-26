"""Feed Copilot Sub Agent — ADK agent assembly using framework factories."""
from ag_ui_adk import CONTEXT_STATE_KEY
from google.adk.agents.readonly_context import ReadonlyContext

from agent_framework.handlers.agent_factory import create_agent
from agent_framework.models.custom_gemini import CustomGemini
from agent_framework.services.chat_service import create_adk_agent
from core.configs.config import DIFF_ENV_CONFIG, LLM_GATEWAY_API_KEY
from core.constants.constant import MODEL_GEMINI_2_5_FLASH, VENDOR_VERTEX_AI
from core.utils.context import (
    build_user_resource_prompt,
    parse_user_resource_from_context_items,
)
from feed_copilot.configs.config import AGENT_NAME, DIFY_RAG_WORKFLOW_KEY, DIFY_WORKFLOW_URL
from feed_copilot.configs.prompt import AGENT_INSTRUCTION
from feed_copilot.tools import (
    build_listing_operation_query,
    create_map_task,
    create_products_center_bundled_listing_rule,
    create_products_center_collection,
    create_products_center_consolidate_listing_rule,
    create_publish_listing_task,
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
    update_plan,
    update_product_listing_attributes,
    update_product_listing_dimensions,
    update_product_listing_link,
    update_product_listing_settings,
    update_product_listing_title_description,
    update_products_center_collection,
)
from tools_common.general_tools import detect_jailbreak
from tools_common.knowledge_tools import search_knowledge_base
from tools_common.ui_tools import display_followup_questions


def dynamic_instructions(ctx: ReadonlyContext) -> str:
    """Dynamically generate Agent instructions with user resource context.

    Per D-02: MIGRATE_AS_IS from old chat_handler.py — only import paths updated.

    Args:
        ctx: Readonly context from AG-UI context.

    Returns:
        str: Final instructions including user resource context if available.
    """
    instructions = AGENT_INSTRUCTION
    context_items = ctx.state.get(CONTEXT_STATE_KEY, [])
    if context_items:
        user_resource = parse_user_resource_from_context_items(context_items)
        user_resource_prompt = build_user_resource_prompt(user_resource)
        if user_resource_prompt:
            instructions += f"\n\n## User Context\n{user_resource_prompt}"
    return instructions


# Build the AIGC stub URL for CustomGemini (same pattern as old code)
_AIGC_STUB_URL_PREFIX = "{}/v1/stub/vendors".format(DIFF_ENV_CONFIG["aigc"]["domain"])
_AIGC_STUB_URL = _AIGC_STUB_URL_PREFIX + "/{}".format(VENDOR_VERTEX_AI)

# Instantiate search_help_articles with Feed Copilot Dify credentials (per D-18 specifics)
search_help_articles = search_knowledge_base(
    workflow_url=DIFY_WORKFLOW_URL,
    workflow_key=DIFY_RAG_WORKFLOW_KEY,
    am_api_key=LLM_GATEWAY_API_KEY,
)

# Create LlmAgent via framework factory (per D-01)
root_agent = create_agent(
    name=AGENT_NAME,
    model=CustomGemini(
        model=MODEL_GEMINI_2_5_FLASH,
        base_url=_AIGC_STUB_URL,
        api_key=LLM_GATEWAY_API_KEY,
    ),
    tools=[
        # General tools (from tools_common, per D-18)
        display_followup_questions,
        # Knowledge tools (from tools_common, per D-18)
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
    instruction_fn=dynamic_instructions,
    before_model_callback=[detect_jailbreak],  # per D-03
)

# Create ADKAgent via ChatService factory (per D-01)
adk_agent = create_adk_agent(root_agent, AGENT_NAME)
