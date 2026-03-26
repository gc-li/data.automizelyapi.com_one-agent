# !/usr/bin/env python
# encoding: utf-8
"""
@Author: k.liang
@File: prompt.py
@Time: 2025/11/05
@Desc: Agent instruction — 通过 prompt_loader 统一加载，local 读本地文件，其他环境走 Langfuse。
"""
from configs.prompt_loader import load_prompt

AGENT_INSTRUCTION = load_prompt("main_agent")
