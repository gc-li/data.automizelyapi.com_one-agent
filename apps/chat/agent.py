"""Chat Sub Agent -- ADK agent assembly using BaseAgent."""
from agent_framework.base_agent import BaseAgent
from chat.configs.config import AGENT_NAME
from tools_common.general_tools import detect_jailbreak
from tools_common.ui_tools import display_followup_questions


class ChatAgent(BaseAgent):
    """Chat Sub Agent -- generic helpful assistant.

    Subclasses BaseAgent, providing only chat-specific config:
    - name, tools, before_model_callback, instruction.
    model_name and vendor use BaseAgent defaults (MODEL_GEMINI_2_5_FLASH, VENDOR_VERTEX_AI).
    Static instruction only -- no per-request context injection needed.
    No RAG/Dify integration in this phase.
    """

    name = AGENT_NAME
    before_model_callback = [detect_jailbreak]
    tools = [display_followup_questions]

    def get_instruction(self) -> str:
        return "You are a helpful assistant. Answer user questions clearly."


# Module-level instantiation -- preserves import compatibility:
# `from chat.agent import root_agent, adk_agent` works for Gateway registration.
_agent = ChatAgent()
root_agent, adk_agent = _agent.build()
