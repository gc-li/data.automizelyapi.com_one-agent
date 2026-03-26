# !/usr/bin/env python
# encoding: utf-8
"""
@Author: xs.wu
@File: config.py
@Time: 2023/04/03
@Desc: 项目配置
"""
import os

from configs.config_center import config_center_conf
from constants.constant import (
    CC_DIFY_RAG_WORKFLOW_KEY,
    CC_LANGFUSE_PUBLIC_KEY,
    CC_LANGFUSE_SECRET_KEY,
    DIR_DIFF_ENV_CONFIG,
    ENV_API_KEY,
    ENV_APP,
    ENV_DIFY_RAG_WORKFLOW_KEY,
    ENV_LANGFUSE_PUBLIC_KEY,
    ENV_LANGFUSE_SECRET_KEY,
    KEY_LOCAL,
)
from utils.io import read_yaml

# default configs
DEFAULT_REQUEST_TIMEOUT = 60
DEFAULT_RETRY = 1
DEFAULT_RETRY_TIME = 0.1

# env configs
APP_ENV = os.environ.get(ENV_APP, KEY_LOCAL)
DIFF_ENV_CONFIG = read_yaml(os.path.join(DIR_DIFF_ENV_CONFIG, "{}.yaml".format(APP_ENV)))

# gcs configs
GCS_PROJECT = DIFF_ENV_CONFIG["gcs"]["project"]
GCS_BUCKET = DIFF_ENV_CONFIG["gcs"]["bucket"]

# client configs
AM_API_KEY = os.environ.get(ENV_API_KEY)
JSON_CONTENT_TYPE = "application/json"

# aigc configs
AIGC_URL = "{}/v1/chat/completions".format(DIFF_ENV_CONFIG["aigc"]["domain"])
AIGC_STUB_URL_PREFIX = "{}/v1/stub/vendors".format(DIFF_ENV_CONFIG["aigc"]["domain"])
AIGC_STUB_URL = AIGC_STUB_URL_PREFIX + "/{vendor}"

# dify configs
DIFY_BASE_URL = DIFF_ENV_CONFIG["dify"]["domain"]
DIFY_WORKFLOW_URL = "{}/v1/workflows/run".format(DIFY_BASE_URL)
DIFY_RAG_WORKFLOW_KEY = os.environ.get(ENV_DIFY_RAG_WORKFLOW_KEY) or config_center_conf.get(
    CC_DIFY_RAG_WORKFLOW_KEY, ""
)

# product listings configs
PRODUCT_LISTINGS_BASE_URL = "{}/agent-api/v1".format(DIFF_ENV_CONFIG["product_listings"]["domain"])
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

# products center configs
PRODUCTS_CENTER_BASE_URL = "{}/agent-api/v1".format(DIFF_ENV_CONFIG["products_center"]["domain"])
PRODUCTS_CENTER_COLLECTIONS_URL = "{}/collections".format(PRODUCTS_CENTER_BASE_URL)
PRODUCTS_CENTER_COMBINED_LISTINGS_URL = "{}/combined-listings".format(PRODUCTS_CENTER_BASE_URL)
PRODUCTS_CENTER_PRODUCTS_URL = "{}/products".format(PRODUCTS_CENTER_BASE_URL)
PRODUCTS_CENTER_BUNDLED_LISTINGS_URL = "{}/bundled-listings".format(PRODUCTS_CENTER_BASE_URL)

# feed service configs
FEED_SERVICE_BASE_URL = "{}/feed/v2/admin".format(DIFF_ENV_CONFIG["feed_service"]["domain"])
FEED_SERVICE_SUPPORT_FEATURES_URL = "{}/support-features".format(FEED_SERVICE_BASE_URL)
FEED_SERVICE_INTERNAL_BASE_URL = "{}/agent-api/v1/internal".format(DIFF_ENV_CONFIG["feed_service"]["domain"])
FEED_SERVICE_EVENTS_URL = "{}/events".format(FEED_SERVICE_INTERNAL_BASE_URL)

# langfuse configs
LANGFUSE_BASE_URL = DIFF_ENV_CONFIG["langfuse"]["domain"]
LANGFUSE_SECRET_KEY = os.environ.get(ENV_LANGFUSE_SECRET_KEY) or config_center_conf.get(CC_LANGFUSE_SECRET_KEY, "")
LANGFUSE_PUBLIC_KEY = os.environ.get(ENV_LANGFUSE_PUBLIC_KEY) or config_center_conf.get(CC_LANGFUSE_PUBLIC_KEY, "")


# agent configs
AGENT_NAME = "feed_copilot_agent"

# AG-UI context configs
USER_RESOURCE_CONTEXT_KEY = "user_resource_context"

# edit attributes configs
MAX_CONCURRENT_WORKERS = 5
