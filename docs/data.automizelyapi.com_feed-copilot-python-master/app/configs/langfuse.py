# !/usr/bin/env python
# encoding: utf-8
"""
@Author: k.liang
@File: langfuse.py
@Time: 2025/11/05
@Desc: Langfuse 配置
"""
from configs.config import LANGFUSE_BASE_URL, LANGFUSE_PUBLIC_KEY, LANGFUSE_SECRET_KEY
from langfuse import Langfuse
from utils.log import LogUtil


def init_langfuse():
    """
    Initialize langfuse.
    """

    langfuse = Langfuse(
        secret_key=LANGFUSE_SECRET_KEY,
        public_key=LANGFUSE_PUBLIC_KEY,
        base_url=LANGFUSE_BASE_URL,
    )
    if langfuse.auth_check():
        LogUtil.info("Langfuse client is authenticated and ready!")
    else:
        LogUtil.warning("Authentication failed. Please check your credentials and host.")

    return langfuse


langfuse = init_langfuse()
