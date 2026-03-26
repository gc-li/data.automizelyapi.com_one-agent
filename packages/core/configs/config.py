# !/usr/bin/env python
# encoding: utf-8
"""
@File: config.py
@Desc: Core infrastructure configuration
"""
import os

from core.configs.config_center import config_center_conf
from core.constants.constant import (
    DIR_DIFF_ENV_CONFIG,
    ENV_API_KEY,
    ENV_APP,
    KEY_LOCAL,
)
from core.utils.io import read_yaml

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
JSON_CONTENT_TYPE = "application/json"

# LLM Gateway configs (renamed from AIGC per D-06)
LLM_GATEWAY_BASE_URL = "{}/v1/chat/completions".format(DIFF_ENV_CONFIG["aigc"]["domain"])
LLM_GATEWAY_API_KEY = os.environ.get("LLM_GATEWAY_API_KEY") or os.environ.get(ENV_API_KEY)
