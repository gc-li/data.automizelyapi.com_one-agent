# !/usr/bin/env python
# encoding: utf-8
"""
@File: config.py
@Desc: Framework-level infrastructure configuration (Langfuse, session service, feature flags)
"""
import os

from core.configs.config import APP_ENV, DIFF_ENV_CONFIG
from core.configs.config_center import config_center_conf

# Langfuse config center keys (migrated from old constants — not in core)
_CC_LANGFUSE_SECRET_KEY = "langfuse.secret-key"
_CC_LANGFUSE_PUBLIC_KEY = "langfuse.public-key"
_ENV_LANGFUSE_SECRET_KEY = "LANGFUSE_SECRET_KEY"
_ENV_LANGFUSE_PUBLIC_KEY = "LANGFUSE_PUBLIC_KEY"

# Langfuse configs (per D-16, D-17)
LANGFUSE_BASE_URL = DIFF_ENV_CONFIG.get("langfuse", {}).get("domain", "")
LANGFUSE_SECRET_KEY = os.environ.get(_ENV_LANGFUSE_SECRET_KEY) or config_center_conf.get(_CC_LANGFUSE_SECRET_KEY, "")
LANGFUSE_PUBLIC_KEY = os.environ.get(_ENV_LANGFUSE_PUBLIC_KEY) or config_center_conf.get(_CC_LANGFUSE_PUBLIC_KEY, "")

# Session service config
SESSION_SERVICE_URL = os.environ.get("SESSION_SERVICE_URL", "")

# Feature flag config
FEATURE_FLAG_KEY = os.environ.get("FEATURE_FLAG_KEY", "")
