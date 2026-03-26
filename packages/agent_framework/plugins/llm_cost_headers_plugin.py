"""
@Author: jw.xiao
@File: llm_cost_headers_plugin.py
@Time: 2025/01/13
@Desc: Plugin for injecting LLM cost tracking headers
"""
from google.adk.agents.callback_context import CallbackContext
from google.adk.models.llm_request import LlmRequest
from google.adk.plugins.base_plugin import BasePlugin
from google.genai import types

from core.utils.context import get_request_context


class LlmCostHeadersPlugin(BasePlugin):
    """Plugin to inject cost tracking headers into LLM requests.

    This plugin adds organization and session identifiers to HTTP headers
    for LLM cost tracking and attribution.
    """

    def __init__(self, name: str = "llm_cost_headers") -> None:
        """Initialize the LLM cost headers plugin.

        Args:
            name: The name of the plugin. Defaults to "llm_cost_headers".
        """

        super().__init__(name=name)

    async def before_model_callback(self, *, callback_context: CallbackContext, llm_request: LlmRequest) -> None:
        """Inject cost tracking headers into LLM requests.

        Args:
            callback_context (CallbackContext): The current callback context of the agent.
            llm_request (LlmRequest): The LLM request to inject headers into.
        """

        context = get_request_context()

        headers = {
            "am-organization-id": context.organization_id or "",
            "am-account-id": context.account_id or "",
            "am-llm-session-id": callback_context.session.id or "",
            "am-llm-user-id": callback_context.session.user_id or "",
        }

        # Ensure http_options exists
        if not llm_request.config.http_options:
            llm_request.config.http_options = types.HttpOptions(headers=headers)
        else:
            llm_request.config.http_options.headers.update(headers)
