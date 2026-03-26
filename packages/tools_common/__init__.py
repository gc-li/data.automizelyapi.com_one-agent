"""One Agent Tools Common - cross-agent reusable tools.

Public API:
    detect_jailbreak: ADK before_model_callback for jailbreak detection (default agent name).
    create_jailbreak_detector: Factory to create jailbreak detector with custom agent name.
    display_followup_questions: ADK tool for rendering follow-up question buttons.
    search_knowledge_base: Factory to create RAG knowledge base search tool.
"""
from tools_common.general_tools import create_jailbreak_detector, detect_jailbreak
from tools_common.ui_tools import display_followup_questions
from tools_common.knowledge_tools import search_knowledge_base

__all__ = [
    "detect_jailbreak",
    "create_jailbreak_detector",
    "display_followup_questions",
    "search_knowledge_base",
]
