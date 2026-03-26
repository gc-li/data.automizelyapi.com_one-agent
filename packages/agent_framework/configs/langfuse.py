# !/usr/bin/env python
# encoding: utf-8
"""
@File: langfuse.py
@Desc: Langfuse client initialization with graceful degradation when credentials unavailable.
       Returns None instead of crashing when Langfuse is not configured.
       All consumers must check `if langfuse is not None` before use.
"""
from core.utils.log import LogUtil


def init_langfuse():
    """Initialize Langfuse client.

    Returns:
        Langfuse: Authenticated Langfuse client, or None if unavailable.
    """
    try:
        from langfuse import Langfuse

        from agent_framework.configs.config import (
            LANGFUSE_BASE_URL,
            LANGFUSE_PUBLIC_KEY,
            LANGFUSE_SECRET_KEY,
        )

        if not LANGFUSE_SECRET_KEY or not LANGFUSE_PUBLIC_KEY:
            LogUtil.warning("Langfuse credentials not configured, client disabled")
            return None

        client = Langfuse(
            secret_key=LANGFUSE_SECRET_KEY,
            public_key=LANGFUSE_PUBLIC_KEY,
            base_url=LANGFUSE_BASE_URL,
        )
        if client.auth_check():
            LogUtil.info("Langfuse client is authenticated and ready!")
        else:
            LogUtil.warning("Langfuse auth check failed. Check credentials and host.")
        return client
    except Exception as e:
        LogUtil.warning(f"Langfuse initialization failed: {e}")
        return None


langfuse = init_langfuse()
