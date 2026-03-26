# !/usr/bin/env python
# encoding: utf-8
"""
@File: prompt_loader.py
@Desc: Prompt loader — local env reads local file, other envs fetch from Langfuse.

Local file naming uses underscores (e.g., agent_instruction.md).
Langfuse prompt keys use hyphens (e.g., feed-copilot-agent-instruction).
"""
import os

from core.configs.config import APP_ENV
from core.constants.constant import KEY_LOCAL
from core.utils.log import LogUtil

from agent_framework.configs.langfuse import langfuse


def load_prompt(name: str) -> str:
    """Load a prompt by name from Langfuse (non-local environments only).

    Args:
        name (str): Prompt identifier. Underscores are converted to hyphens for Langfuse key.

    Returns:
        str: The prompt text string.

    Raises:
        NotImplementedError: If called in local environment (use load_agent_prompt instead).
        RuntimeError: If Langfuse client is not initialized.
        Exception: If the Langfuse prompt cannot be fetched.
    """
    if APP_ENV == KEY_LOCAL:
        # In local mode, caller should use load_agent_prompt with explicit path
        raise NotImplementedError("Use load_agent_prompt() with local_fallback_path for local environment")
    else:
        if langfuse is None:
            raise RuntimeError("Langfuse client not initialized; cannot load prompt in non-local environment")
        langfuse_key = name.replace("_", "-")
        prompt_client = langfuse.get_prompt(langfuse_key)
        LogUtil.info("Loaded Langfuse prompt: name={}, version={}".format(langfuse_key, prompt_client.version))
        return prompt_client.prompt


def load_agent_prompt(agent_name: str, local_fallback_path: str = None) -> str:
    """Load agent instruction prompt. (per D-14)

    Langfuse env: key is '{agent_name}-agent-instruction' (hyphenated).
    Local env: reads local_fallback_path (caller passes apps/{agent}/prompts/agent_instruction.md).

    Args:
        agent_name (str): The agent identifier (e.g., 'feed-copilot').
        local_fallback_path (str, optional): Absolute or relative path to local prompt file.
            Required when APP_ENV == KEY_LOCAL.

    Returns:
        str: The prompt text string.

    Raises:
        FileNotFoundError: If local_fallback_path is None in local environment.
        RuntimeError: If Langfuse client is not initialized in non-local environment.
        Exception: If the Langfuse prompt cannot be fetched.
    """
    if APP_ENV == KEY_LOCAL:
        if local_fallback_path is None:
            raise FileNotFoundError(
                f"local_fallback_path required for agent '{agent_name}' in local environment"
            )
        with open(local_fallback_path, encoding="utf-8") as f:
            return f.read()
    else:
        langfuse_key = f"{agent_name}-agent-instruction"
        if langfuse is None:
            raise RuntimeError("Langfuse client not initialized; cannot load prompt in non-local environment")
        prompt_client = langfuse.get_prompt(langfuse_key)
        LogUtil.info("Loaded agent prompt: name={}, version={}".format(langfuse_key, prompt_client.version))
        return prompt_client.prompt
