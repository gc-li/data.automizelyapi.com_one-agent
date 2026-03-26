# !/usr/bin/env python
# encoding: utf-8
"""
ADK debug entry point.
Exposes root_agent for `adk web` to discover.
"""
from handlers.chat_handler import root_agent

__all__ = ["root_agent"]
