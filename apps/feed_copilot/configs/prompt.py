# !/usr/bin/env python
# encoding: utf-8
"""
@File: prompt.py
@Desc: Agent instruction loader — local env reads local file, other envs fetch from Langfuse.
"""
import os

from agent_framework.configs.prompt_loader import load_agent_prompt

_LOCAL_PROMPT_PATH = os.path.join(os.path.dirname(os.path.dirname(__file__)), "prompts", "agent_instruction.md")
AGENT_INSTRUCTION = load_agent_prompt("feed_copilot_agent", local_fallback_path=_LOCAL_PROMPT_PATH)
