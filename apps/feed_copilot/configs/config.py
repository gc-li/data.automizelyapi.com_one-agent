# !/usr/bin/env python
# encoding: utf-8
"""
@File: config.py
@Desc: Feed Copilot business configuration — URLs and agent identity.
       Infrastructure config (GCS, LLM Gateway, Langfuse) lives in packages/core.
"""
import os

from core.configs.config import DIFF_ENV_CONFIG
from core.configs.config_center import config_center_conf
from core.constants.constant import CC_DIFY_RAG_WORKFLOW_KEY, ENV_DIFY_RAG_WORKFLOW_KEY

# agent identity (per D-04)
AGENT_NAME = "feed_copilot_agent"

# concurrency (per D-11)
MAX_CONCURRENT_WORKERS = 5

# dify configs (per D-11)
DIFY_BASE_URL = DIFF_ENV_CONFIG.get("dify", {}).get("domain", "")
DIFY_WORKFLOW_URL = "{}/v1/workflows/run".format(DIFY_BASE_URL)
DIFY_RAG_WORKFLOW_KEY = os.environ.get(ENV_DIFY_RAG_WORKFLOW_KEY) or config_center_conf.get(CC_DIFY_RAG_WORKFLOW_KEY, "")

# product listings configs (per D-11)
PRODUCT_LISTINGS_BASE_URL = "{}/agent-api/v1".format(DIFF_ENV_CONFIG.get("product_listings", {}).get("domain", ""))
PRODUCT_LISTINGS_SEARCHABLE_IDS_URL = "{}/searchable-product-ids".format(PRODUCT_LISTINGS_BASE_URL)
PRODUCT_LISTINGS_IDS_URL = "{}/product-listing-ids".format(PRODUCT_LISTINGS_BASE_URL)
PRODUCT_LISTINGS_DETAIL_URL = "{}/product-listings".format(PRODUCT_LISTINGS_BASE_URL)
PRODUCT_LISTINGS_AUDIT_VERSIONS_URL = "{}/product-listings".format(PRODUCT_LISTINGS_BASE_URL)
PRODUCT_LISTINGS_PERFORMANCE_URL = "{}/internal/product-listings".format(PRODUCT_LISTINGS_BASE_URL)
PRODUCT_LISTINGS_SETTINGS_URL = "{}/settings".format(PRODUCT_LISTINGS_BASE_URL)
PRODUCT_LISTINGS_TASKS_URL = "{}/tasks".format(PRODUCT_LISTINGS_BASE_URL)
PRODUCT_LISTINGS_CATEGORIES_URL = "{}/categories".format(PRODUCT_LISTINGS_BASE_URL)
PRODUCT_LISTINGS_CATEGORY_RULES_URL = "{}/categories/rules".format(PRODUCT_LISTINGS_BASE_URL)
PRODUCT_LISTINGS_CATEGORY_ATTRIBUTES_URL = "{}/categories/attributes".format(PRODUCT_LISTINGS_BASE_URL)

# products center configs (per D-11)
PRODUCTS_CENTER_BASE_URL = "{}/agent-api/v1".format(DIFF_ENV_CONFIG.get("products_center", {}).get("domain", ""))
PRODUCTS_CENTER_COLLECTIONS_URL = "{}/collections".format(PRODUCTS_CENTER_BASE_URL)
PRODUCTS_CENTER_COMBINED_LISTINGS_URL = "{}/combined-listings".format(PRODUCTS_CENTER_BASE_URL)
PRODUCTS_CENTER_PRODUCTS_URL = "{}/products".format(PRODUCTS_CENTER_BASE_URL)
PRODUCTS_CENTER_BUNDLED_LISTINGS_URL = "{}/bundled-listings".format(PRODUCTS_CENTER_BASE_URL)

# feed service configs (per D-11)
FEED_SERVICE_BASE_URL = "{}/feed/v2/admin".format(DIFF_ENV_CONFIG.get("feed_service", {}).get("domain", ""))
FEED_SERVICE_SUPPORT_FEATURES_URL = "{}/support-features".format(FEED_SERVICE_BASE_URL)
FEED_SERVICE_INTERNAL_BASE_URL = "{}/agent-api/v1/internal".format(DIFF_ENV_CONFIG.get("feed_service", {}).get("domain", ""))
FEED_SERVICE_EVENTS_URL = "{}/events".format(FEED_SERVICE_INTERNAL_BASE_URL)
