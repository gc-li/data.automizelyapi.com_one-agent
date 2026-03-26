"""Agent assembly factory — generic LlmAgent creation for any Sub Agent."""
import logging
from typing import Callable, List, Optional

from google.adk.agents.llm_agent import LlmAgent
from google.adk.agents.readonly_context import ReadonlyContext

from agent_framework.models.custom_gemini import CustomGemini

# Suppress verbose ag_ui_adk logging (same as old code)
logging.getLogger("ag_ui_adk").setLevel(logging.ERROR)


def create_agent(
    name: str,
    model: CustomGemini,
    tools: list,
    instruction_fn: Callable[[ReadonlyContext], str],
    before_model_callback: Optional[List[Callable]] = None,
    plugins: Optional[list] = None,
) -> LlmAgent:
    """Create an LlmAgent configured for a Sub Agent.

    Per D-01: Returns LlmAgent only. App/ADKAgent wrapping is done by ChatService.
    Per D-02: Accepts name, model, tools, instruction_fn, optional callbacks and plugins.

    Args:
        name: Agent name identifier (e.g., "feed_copilot_agent").
        model: CustomGemini instance configured with LLM Gateway proxy.
        tools: List of ADK tool functions for this agent.
        instruction_fn: Callable(ReadonlyContext) -> str that returns dynamic instructions.
        before_model_callback: Optional list of before_model callbacks (e.g., [detect_jailbreak]).
        plugins: Optional list of ADK plugins — NOT used at LlmAgent level.
            Stored as attribute for ChatService to pass to App().

    Returns:
        LlmAgent: Configured agent ready for App wrapping.
    """
    agent = LlmAgent(
        name=name,
        model=model,
        tools=tools,
        instruction=instruction_fn,
        before_model_callback=before_model_callback or [],
    )
    # Store plugins as custom attribute for ChatService to retrieve
    # (LlmAgent doesn't accept plugins — they go on App)
    agent._framework_plugins = plugins or []
    return agent
