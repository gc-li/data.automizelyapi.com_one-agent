# !/usr/bin/env python
# encoding: utf-8
"""
@File: config.py
@Desc: Feed Copilot business configuration — agent identity and Dify RAG config.
       Infrastructure config (GCS, LLM Gateway, Langfuse) lives in packages/core.
       Product business URL constants removed — to be re-planned as separate feature.
"""
import os

from core.configs.config import DIFF_ENV_CONFIG
from core.configs.config_center import config_center_conf
from core.constants.constant import CC_DIFY_RAG_WORKFLOW_KEY, ENV_DIFY_RAG_WORKFLOW_KEY

# agent identity (per D-04)
AGENT_NAME = "feed_copilot_agent"

# dify configs (per D-11)
DIFY_BASE_URL = DIFF_ENV_CONFIG.get("dify", {}).get("domain", "")
DIFY_WORKFLOW_URL = "{}/v1/workflows/run".format(DIFY_BASE_URL)
DIFY_RAG_WORKFLOW_KEY = os.environ.get(ENV_DIFY_RAG_WORKFLOW_KEY) or config_center_conf.get(CC_DIFY_RAG_WORKFLOW_KEY, "")
