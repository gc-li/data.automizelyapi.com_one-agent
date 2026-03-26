# !/usr/bin/env python
# encoding: utf-8
"""
@Author: xs.wu
@File: constant.py
@Time: 2023/04/03
@Desc: 常数
"""
import os

# paths
DIR_BASE = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
DIR_APP = os.path.join(DIR_BASE, "app")
DIR_DATA = os.path.join(DIR_BASE, "data")
DIR_CONFIGS = os.path.join(DIR_APP, "configs")
DIR_PROMPTS = os.path.join(DIR_CONFIGS, "prompts")
DIR_CONFIG = os.path.join(DIR_BASE, "conf")
DIR_CREDENTIALS = os.path.join(DIR_DATA, "credentials")
DIR_DIFF_ENV_CONFIG = os.path.join(DIR_CONFIG, "env")
PATH_LOG_CONFIG = os.path.join(DIR_CONFIG, "logging.conf")
PATH_NEWRELIC_CONFIG = os.path.join(DIR_CONFIG, "newrelic.ini")
PATH_GCP_SA_CREDENTIALS = os.path.join(DIR_CREDENTIALS, "gcp_sa_credentials.json")
PATH_CPU_CFS_QUOTA_US = "/sys/fs/cgroup/cpu/cpu.cfs_quota_us"
PATH_CPU_CFS_PERIOD_US = "/sys/fs/cgroup/cpu/cpu.cfs_period_us"

# automizely
AM_TRACE_CONTEXT = "x-cloud-trace-context"
AM_CONSUMER_USERNAME = "x-consumer-username"

# request headers
KEY_AUTHORIZATION = "authorization"
KEY_AM_API_KEY = "am-api-key"
KEY_CONTENT_TYPE = "Content-Type"
AM_ORGANIZATION_ID = "am-organization-id"
AM_CHANNEL_KEY = "am-channel-key"
AM_CHANNEL_PLATFORM = "am-channel-platform"
AM_APP_PLATFORM = "am-app-platform"
AM_APP_KEY = "am-app-key"
AM_ACCOUNT_ID = "am-account-id"
AM_LLM_SESSION_ID = "am-llm-session-id"
AM_LLM_USER_ID = "am-llm-user-id"

# environment variables
ENV_NEW_RELIC_LICENSE_KEY = "NEW_RELIC_LICENSE_KEY"
ENV_SERVICE_CONFIG_PATH = "SERVICE_CONFIG_PATH"
ENV_NEWRELIC_CONFIG_PATH = "NEWRELIC_CONFIG_PATH"
ENV_API_KEY = "AM_API_KEY"
ENV_APP = "APP_ENV"
ENV_LANGFUSE_SECRET_KEY = "LANGFUSE_SECRET_KEY"
ENV_LANGFUSE_PUBLIC_KEY = "LANGFUSE_PUBLIC_KEY"
ENV_DIFY_RAG_WORKFLOW_KEY = "DIFY_RAG_WORKFLOW_KEY"

# config center variables
CC_APP_NAME = "app.name"
CC_GCP_SA = "gcp-auth.service-account"
CC_LANGFUSE_SECRET_KEY = "langfuse.secret-key"
CC_LANGFUSE_PUBLIC_KEY = "langfuse.public-key"
CC_DIFY_RAG_WORKFLOW_KEY = "dify.rag-workflow-key"

# loggers
LOGGER_ACCESS = "feed-copilot-python.access"
LOGGER_ERROR = "feed-copilot-python.error"

# commands
COMMAND_GCLOUD_SDK_LOGIN_SA = [
    "gcloud",
    "auth",
    "activate-service-account",
    "--key-file={}".format(PATH_GCP_SA_CREDENTIALS),
]

# env keys
KEY_LOCAL = "local"

# vendor types
VENDOR_OPENAI = "OpenAI"
VENDOR_AZURE_OPENAI = "AzureOpenAI"
VENDOR_AWS = "AWS"
VENDOR_VERTEX_AI = "VertexAI"
VENDOR_AZURE_AI = "AzureAI"

# role types
ROLE_USER = "user"
ROLE_SYSTEM = "system"
ROLE_ASSISTANT = "assistant"
ROLE_TOOL = "tool"

# model names
MODEL_GPT_4O = "gpt-4o"
MODEL_GPT_4O_MINI = "gpt-4o-mini"
MODEL_GPT_4_1 = "gpt-4.1"
MODEL_GPT_4_1_MINI = "gpt-4.1-mini"
MODEL_GEMINI_2_5_FLASH = "gemini-2.5-flash"

# request params
KEY_TYPE = "type"
KEY_TEMPERATURE = "temperature"
KEY_STREAM_DATA_PREFIX = "data:"
KEY_STREAM = "stream"
KEY_RESULTS = "results"
KEY_CONTENT = "content"
KEY_MODEL = "model"
KEY_MESSAGE = "message"
KEY_MESSAGES = "messages"
KEY_DATA = "data"
KEY_DELTA = "delta"
KEY_CHOICES = "choices"
KEY_ROLE = "role"
KEY_INPUTS = "inputs"
KEY_OUTPUTS = "outputs"
KEY_QUERY = "query"
KEY_RESPONSE_MODE = "response_mode"
KEY_RESPONSE_FORMAT = "response_format"
KEY_JSON_OBJECT = "json_object"
KEY_BLOCKING = "blocking"
KEY_METADATA = "metadata"

# feature codes
FEATURE_CODE_COPILOT = "copilot"

# user feedbacks
KEY_THREAD_ID = "thread_id"
KEY_RUN_ID = "run_id"
KEY_SCORE = "score"
KEY_COMMENT = "comment"
KEY_IS_SUCCESS = "is_success"

# edit attributes
KEY_PRODUCT_LISTING_IDS = "product_listing_ids"
