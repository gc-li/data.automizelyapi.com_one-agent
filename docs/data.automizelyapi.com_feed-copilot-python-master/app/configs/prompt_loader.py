# !/usr/bin/env python
# encoding: utf-8
"""
@Author: h.jin
@File: prompt_loader.py
@Time: 2026/03/19
@Desc: Prompt 加载器 — local 环境从 app/configs/prompts/*.md 读取，其他环境从 Langfuse 拉取。

本地文件命名使用下划线 (如 recommend_attributes_only.md)
对应的 Langfuse prompt key 使用连字符 (如 recommend-attributes-only).
"""
import os

from configs.config import APP_ENV
from configs.langfuse import langfuse
from constants.constant import DIR_PROMPTS, KEY_LOCAL
from utils.log import LogUtil


def load_prompt(name: str) -> str:
    """Load a prompt by name from local file or Langfuse.

    Args:
        name (str): Prompt identifier. Accepts either underscores or hyphens —
              they are interchangeable. Examples: "main_agent", "recommend-attributes-only".

    Returns:
        str: The prompt text string.

    Raises:
        FileNotFoundError: If the local prompt file does not exist.
        Exception: If the Langfuse prompt cannot be fetched.
    """

    if APP_ENV == KEY_LOCAL:
        filename = name.replace("-", "_") + ".md"
        path = os.path.join(DIR_PROMPTS, filename)
        with open(path, encoding="utf-8") as f:
            return f.read()
    else:
        langfuse_key = name.replace("_", "-")
        prompt_client = langfuse.get_prompt(langfuse_key)
        LogUtil.info("Loaded Langfuse prompt: name={}, version={}".format(langfuse_key, prompt_client.version))

        return prompt_client.prompt
