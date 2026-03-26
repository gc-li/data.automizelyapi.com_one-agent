"""Unit tests for agent_framework package — agent factory behavior."""
from unittest.mock import MagicMock

from google.adk.agents.llm_agent import LlmAgent

from agent_framework.handlers.agent_factory import create_agent
from agent_framework.models.custom_gemini import CustomGemini


def test_create_agent_returns_llm_agent():
    """create_agent() returns an LlmAgent with correct name and no plugins."""
    mock_model = MagicMock(spec=CustomGemini)
    instruction_fn = lambda ctx: "You are a test agent."
    tools = []

    result = create_agent(
        name="test_agent",
        model=mock_model,
        tools=tools,
        instruction_fn=instruction_fn,
    )

    assert isinstance(result, LlmAgent)
    assert result.name == "test_agent"
    assert result._framework_plugins == []


def test_create_agent_stores_plugins():
    """create_agent() stores plugins as _framework_plugins attribute on LlmAgent."""
    mock_model = MagicMock(spec=CustomGemini)
    mock_plugin = MagicMock()

    result = create_agent(
        name="plugin_agent",
        model=mock_model,
        tools=[],
        instruction_fn=lambda ctx: "test",
        plugins=[mock_plugin],
    )

    assert result._framework_plugins == [mock_plugin]


def test_create_agent_with_before_model_callback():
    """create_agent() stores before_model_callback correctly on LlmAgent."""
    mock_model = MagicMock(spec=CustomGemini)
    mock_callback = MagicMock()

    result = create_agent(
        name="cb_agent",
        model=mock_model,
        tools=[],
        instruction_fn=lambda ctx: "test",
        before_model_callback=[mock_callback],
    )

    assert result.before_model_callback == [mock_callback]
