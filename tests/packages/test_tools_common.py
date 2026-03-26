"""Unit tests for packages/tools_common — ui_tools, general_tools, knowledge_tools."""
import json
from unittest.mock import MagicMock, patch

from google.adk.tools.tool_context import ToolContext

from tools_common.general_tools import detect_jailbreak
from tools_common.knowledge_tools import search_knowledge_base
from tools_common.ui_tools import display_followup_questions


def test_display_followup_questions_basic():
    """display_followup_questions returns JSON with message and questions; sets skip_summarization."""
    mock_tool_context = MagicMock(spec=ToolContext)

    result = display_followup_questions(
        suggestions=[
            {"display": "Check Status", "query": "Show listing status", "direct_send": True},
            {"display": "Fix Items", "query": "Fix validation errors", "direct_send": False},
        ],
        tool_context=mock_tool_context,
    )

    parsed = json.loads(result)
    assert parsed["message"] == "The follow-up questions have been displayed to the user."
    assert len(parsed["followup_questions"]) == 2
    assert parsed["followup_questions"][0]["display"] == "Check Status"
    assert mock_tool_context.actions.skip_summarization is True


def test_display_followup_questions_truncates_to_3():
    """display_followup_questions truncates more than 3 suggestions to exactly 3."""
    mock_tool_context = MagicMock(spec=ToolContext)

    result = display_followup_questions(
        suggestions=[
            {"display": f"Q{i}", "query": f"Question {i}"}
            for i in range(5)
        ],
        tool_context=mock_tool_context,
    )

    parsed = json.loads(result)
    assert len(parsed["followup_questions"]) == 3


def test_detect_jailbreak_no_user_message():
    """detect_jailbreak returns None when there is no user message in contents."""
    callback_context = MagicMock()
    llm_request = MagicMock()
    llm_request.contents = []

    result = detect_jailbreak(callback_context, llm_request)

    assert result is None


def test_search_knowledge_base_factory_returns_callable():
    """search_knowledge_base factory returns a callable with correct docstring and response parsing."""
    fn = search_knowledge_base(
        workflow_url="https://test.dify.ai/v1/workflows/run",
        workflow_key="test-key",
        am_api_key="test-api-key",
    )

    assert callable(fn)
    assert "Search help articles" in fn.__doc__

    mock_response = {
        "data": {
            "outputs": {
                "results": [
                    {
                        "metadata": {
                            "document_name": "doc1",
                            "score": 0.9,
                            "url": "https://example.com",
                        },
                        "title": "Test",
                        "content": "Test content",
                    }
                ]
            }
        }
    }

    with (
        patch("core.clients.http_client.HttpClient.sync_post", return_value=mock_response),
        patch("core.utils.context.get_user_id", return_value="user_test"),
    ):
        result_str = fn("test query")
        result = json.loads(result_str)

    assert isinstance(result, list)
    assert len(result) == 1
    assert result[0]["document_name"] == "doc1"
    assert result[0]["score"] == 0.9
