"""Feed Copilot Sub Agent — ADK agent assembly using BaseAgent."""
from ag_ui_adk import CONTEXT_STATE_KEY
from google.adk.agents.readonly_context import ReadonlyContext

from agent_framework.base_agent import BaseAgent
from core.configs.config import LLM_GATEWAY_API_KEY
from core.utils.context import (
    build_user_resource_prompt,
    parse_user_resource_from_context_items,
)
from feed_copilot.configs.config import AGENT_NAME, DIFY_RAG_WORKFLOW_KEY, DIFY_WORKFLOW_URL
from feed_copilot.configs.prompt import AGENT_INSTRUCTION
from tools_common.general_tools import detect_jailbreak
from tools_common.knowledge_tools import search_knowledge_base
from tools_common.ui_tools import display_followup_questions


class FeedCopilotAgent(BaseAgent):
    """Feed Copilot Sub Agent — chat-only agent for help article search.

    Subclasses BaseAgent, providing only feed-copilot-specific config:
    - name, tools, before_model_callback, instruction, dynamic context injection.
    model_name and vendor use BaseAgent defaults (MODEL_GEMINI_2_5_FLASH, VENDOR_VERTEX_AI).
    """

    name = AGENT_NAME
    before_model_callback = [detect_jailbreak]

    def __init__(self):
        # Create search tool with Feed Copilot-specific Dify credentials (per D-11)
        self._search_help_articles = search_knowledge_base(
            workflow_url=DIFY_WORKFLOW_URL,
            workflow_key=DIFY_RAG_WORKFLOW_KEY,
            am_api_key=LLM_GATEWAY_API_KEY,
        )
        super().__init__()

    @property
    def tools(self):
        return [display_followup_questions, self._search_help_articles]

    def get_instruction(self) -> str:
        return AGENT_INSTRUCTION

    def dynamic_instructions(self, ctx: ReadonlyContext) -> str:
        """Dynamically generate Agent instructions with user resource context.

        Per D-02: MIGRATE_AS_IS from old chat_handler.py — only import paths updated.

        Args:
            ctx: Readonly context from AG-UI context.

        Returns:
            str: Final instructions including user resource context if available.
        """
        instructions = self.get_instruction()
        context_items = ctx.state.get(CONTEXT_STATE_KEY, [])
        if context_items:
            user_resource = parse_user_resource_from_context_items(context_items)
            user_resource_prompt = build_user_resource_prompt(user_resource)
            if user_resource_prompt:
                instructions += f"\n\n## User Context\n{user_resource_prompt}"
        return instructions


# Module-level instantiation — preserves backward compatibility:
# `from feed_copilot.agent import root_agent, adk_agent` still works.
_agent = FeedCopilotAgent()
root_agent, adk_agent = _agent.build()
