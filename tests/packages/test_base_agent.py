"""Unit tests for agent_framework BaseAgent class."""
from unittest.mock import MagicMock, patch

import pytest
from google.adk.agents.llm_agent import LlmAgent

from core.constants.constant import MODEL_GEMINI_2_5_FLASH, VENDOR_VERTEX_AI


class TestBaseAgentSubclass:
    """Concrete subclass of BaseAgent for testing."""

    def _make_subclass(self, name="test_agent", model_name=None, vendor=None, tools=None,
                       before_model_callback=None, plugins=None, get_instruction=None):
        """Create a minimal BaseAgent subclass for testing."""
        from agent_framework.base_agent import BaseAgent

        class _TestAgent(BaseAgent):
            pass

        _TestAgent.name = name
        if model_name is not None:
            _TestAgent.model_name = model_name
        if vendor is not None:
            _TestAgent.vendor = vendor
        if tools is not None:
            _TestAgent.tools = tools
        else:
            _TestAgent.tools = []
        if before_model_callback is not None:
            _TestAgent.before_model_callback = before_model_callback
        if plugins is not None:
            _TestAgent.plugins = plugins

        if get_instruction is not None:
            _TestAgent.get_instruction = get_instruction
        else:
            _TestAgent.get_instruction = lambda self: "Test instruction"

        return _TestAgent


@patch("agent_framework.base_agent.create_adk_agent")
@patch("agent_framework.base_agent.create_agent")
@patch("agent_framework.base_agent.CustomGemini")
@patch("agent_framework.base_agent.LLM_GATEWAY_API_KEY", "test-api-key")
@patch("agent_framework.base_agent.DIFF_ENV_CONFIG", {"aigc": {"domain": "https://aigc.example.com"}})
def test_base_agent_build_returns_llm_agent(mock_custom_gemini, mock_create_agent, mock_create_adk_agent):
    """Test 1: BaseAgent subclass with required overrides produces a valid root_agent (LlmAgent)."""
    mock_root_agent = MagicMock(spec=LlmAgent)
    mock_adk_agent = MagicMock()
    mock_create_agent.return_value = mock_root_agent
    mock_create_adk_agent.return_value = mock_adk_agent

    from agent_framework.base_agent import BaseAgent

    class _Agent(BaseAgent):
        name = "test_agent"
        tools = []

        def get_instruction(self):
            return "You are a test agent."

    agent = _Agent()
    root_agent, adk_agent = agent.build()

    assert root_agent is mock_root_agent
    mock_create_agent.assert_called_once()


@patch("agent_framework.base_agent.create_adk_agent")
@patch("agent_framework.base_agent.create_agent")
@patch("agent_framework.base_agent.CustomGemini")
@patch("agent_framework.base_agent.LLM_GATEWAY_API_KEY", "test-api-key")
@patch("agent_framework.base_agent.DIFF_ENV_CONFIG", {"aigc": {"domain": "https://aigc.example.com"}})
def test_base_agent_build_returns_adk_agent(mock_custom_gemini, mock_create_agent, mock_create_adk_agent):
    """Test 2: BaseAgent subclass produces a valid adk_agent via build()."""
    mock_root_agent = MagicMock(spec=LlmAgent)
    mock_adk_agent = MagicMock()
    mock_create_agent.return_value = mock_root_agent
    mock_create_adk_agent.return_value = mock_adk_agent

    from agent_framework.base_agent import BaseAgent

    class _Agent(BaseAgent):
        name = "test_agent"
        tools = []

        def get_instruction(self):
            return "You are a test agent."

    agent = _Agent()
    root_agent, adk_agent = agent.build()

    assert adk_agent is mock_adk_agent
    mock_create_adk_agent.assert_called_once_with(mock_root_agent, "test_agent")


@patch("agent_framework.base_agent.create_adk_agent")
@patch("agent_framework.base_agent.create_agent")
@patch("agent_framework.base_agent.CustomGemini")
@patch("agent_framework.base_agent.LLM_GATEWAY_API_KEY", "test-api-key")
@patch("agent_framework.base_agent.DIFF_ENV_CONFIG", {"aigc": {"domain": "https://aigc.example.com"}})
def test_base_agent_aigc_stub_url(mock_custom_gemini, mock_create_agent, mock_create_adk_agent):
    """Test 3: AIGC stub URL is correctly assembled from DIFF_ENV_CONFIG['aigc']['domain'] + vendor."""
    mock_create_agent.return_value = MagicMock(spec=LlmAgent)
    mock_create_adk_agent.return_value = MagicMock()

    from agent_framework.base_agent import BaseAgent

    class _Agent(BaseAgent):
        name = "test_agent"
        tools = []
        vendor = "VertexAI"

        def get_instruction(self):
            return "Test"

    agent = _Agent()

    expected_url = "https://aigc.example.com/v1/stub/vendors/VertexAI"
    assert agent._aigc_stub_url == expected_url


@patch("agent_framework.base_agent.create_adk_agent")
@patch("agent_framework.base_agent.create_agent")
@patch("agent_framework.base_agent.CustomGemini")
@patch("agent_framework.base_agent.LLM_GATEWAY_API_KEY", "test-api-key")
@patch("agent_framework.base_agent.DIFF_ENV_CONFIG", {"aigc": {"domain": "https://aigc.example.com"}})
def test_base_agent_default_vendor_and_model(mock_custom_gemini, mock_create_agent, mock_create_adk_agent):
    """Test 4: Default vendor is VENDOR_VERTEX_AI, default model is MODEL_GEMINI_2_5_FLASH."""
    mock_create_agent.return_value = MagicMock(spec=LlmAgent)
    mock_create_adk_agent.return_value = MagicMock()

    from agent_framework.base_agent import BaseAgent

    class _Agent(BaseAgent):
        name = "test_agent"
        tools = []

        def get_instruction(self):
            return "Test"

    agent = _Agent()

    assert agent.vendor == VENDOR_VERTEX_AI
    assert agent.model_name == MODEL_GEMINI_2_5_FLASH


@patch("agent_framework.base_agent.create_adk_agent")
@patch("agent_framework.base_agent.create_agent")
@patch("agent_framework.base_agent.CustomGemini")
@patch("agent_framework.base_agent.LLM_GATEWAY_API_KEY", "test-api-key")
@patch("agent_framework.base_agent.DIFF_ENV_CONFIG", {"aigc": {"domain": "https://aigc.example.com"}})
def test_base_agent_before_model_callback_and_plugins_passthrough(mock_custom_gemini, mock_create_agent, mock_create_adk_agent):
    """Test 5: before_model_callback and plugins are passed through to create_agent()."""
    mock_callback = MagicMock()
    mock_plugin = MagicMock()
    mock_root_agent = MagicMock(spec=LlmAgent)
    mock_create_agent.return_value = mock_root_agent
    mock_create_adk_agent.return_value = MagicMock()

    from agent_framework.base_agent import BaseAgent

    class _Agent(BaseAgent):
        name = "test_agent"
        tools = []
        before_model_callback = [mock_callback]
        plugins = [mock_plugin]

        def get_instruction(self):
            return "Test"

    agent = _Agent()
    agent.build()

    call_kwargs = mock_create_agent.call_args
    assert call_kwargs.kwargs.get("before_model_callback") == [mock_callback] or \
           call_kwargs[1].get("before_model_callback") == [mock_callback] or \
           [mock_callback] in call_kwargs[0]
    assert call_kwargs.kwargs.get("plugins") == [mock_plugin] or \
           call_kwargs[1].get("plugins") == [mock_plugin] or \
           [mock_plugin] in call_kwargs[0]


@patch("agent_framework.base_agent.create_adk_agent")
@patch("agent_framework.base_agent.create_agent")
@patch("agent_framework.base_agent.CustomGemini")
@patch("agent_framework.base_agent.LLM_GATEWAY_API_KEY", "test-api-key")
@patch("agent_framework.base_agent.DIFF_ENV_CONFIG", {"aigc": {"domain": "https://aigc.example.com"}})
def test_base_agent_dynamic_instructions_default(mock_custom_gemini, mock_create_agent, mock_create_adk_agent):
    """Test 6a: Default dynamic_instructions() calls get_instruction()."""
    mock_create_agent.return_value = MagicMock(spec=LlmAgent)
    mock_create_adk_agent.return_value = MagicMock()

    from agent_framework.base_agent import BaseAgent

    class _Agent(BaseAgent):
        name = "test_agent"
        tools = []

        def get_instruction(self):
            return "Base instruction text"

    agent = _Agent()
    mock_ctx = MagicMock()

    result = agent.dynamic_instructions(mock_ctx)

    assert result == "Base instruction text"


@patch("agent_framework.base_agent.create_adk_agent")
@patch("agent_framework.base_agent.create_agent")
@patch("agent_framework.base_agent.CustomGemini")
@patch("agent_framework.base_agent.LLM_GATEWAY_API_KEY", "test-api-key")
@patch("agent_framework.base_agent.DIFF_ENV_CONFIG", {"aigc": {"domain": "https://aigc.example.com"}})
def test_base_agent_dynamic_instructions_override(mock_custom_gemini, mock_create_agent, mock_create_adk_agent):
    """Test 6b: Subclass can override dynamic_instructions() to inject context."""
    mock_create_agent.return_value = MagicMock(spec=LlmAgent)
    mock_create_adk_agent.return_value = MagicMock()

    from agent_framework.base_agent import BaseAgent

    class _Agent(BaseAgent):
        name = "test_agent"
        tools = []

        def get_instruction(self):
            return "Base instruction"

        def dynamic_instructions(self, ctx):
            return self.get_instruction() + " [injected context]"

    agent = _Agent()
    mock_ctx = MagicMock()

    result = agent.dynamic_instructions(mock_ctx)

    assert result == "Base instruction [injected context]"


def test_base_agent_get_instruction_not_implemented():
    """Test that BaseAgent.get_instruction() raises NotImplementedError."""
    with patch("agent_framework.base_agent.DIFF_ENV_CONFIG", {"aigc": {"domain": "https://aigc.example.com"}}), \
         patch("agent_framework.base_agent.LLM_GATEWAY_API_KEY", "test-api-key"):
        from agent_framework.base_agent import BaseAgent

        class _IncompleteAgent(BaseAgent):
            name = "incomplete"
            tools = []

        with pytest.raises(NotImplementedError):
            agent = _IncompleteAgent()
            agent.get_instruction()
