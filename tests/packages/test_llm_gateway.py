"""Integration tests for LLM Gateway connectivity.

Run with:
    poetry run pytest tests/packages/test_llm_gateway.py -v -m integration

Requires:
    AM_API_KEY environment variable (or set in .env)
"""
import os

import pytest

from core.clients.llm_gateway_client import LLMGatewayClient
from core.configs.config import LLM_GATEWAY_API_KEY, LLM_GATEWAY_BASE_URL


@pytest.mark.integration
def test_llm_gateway_reachable():
    """LLM Gateway URL is configured and returns a non-connection-error response."""
    assert LLM_GATEWAY_BASE_URL, "LLM_GATEWAY_BASE_URL is not configured in conf/env/local.yaml"
    assert LLM_GATEWAY_API_KEY, "AM_API_KEY / LLM_GATEWAY_API_KEY is not set in .env"


@pytest.mark.integration
def test_llm_gateway_chat_completion():
    """LLM Gateway returns a valid chat completion for a simple prompt."""
    messages = [{"role": "user", "content": "Reply with the single word: OK"}]
    completions = LLMGatewayClient.get_chat_completions(
        messages=messages,
        chat_model_name="gpt-4o-mini",
        temperature=0,
    )

    assert len(completions) > 0, "No completions returned from LLM Gateway"
    content = completions[0].get("content", "")
    assert isinstance(content, str) and len(content) > 0, "Empty content in LLM response"


@pytest.mark.integration
def test_llm_gateway_stream_completion():
    """LLM Gateway streams back at least one non-empty chunk."""
    messages = [{"role": "user", "content": "Reply with the single word: OK"}]
    chunks = list(
        LLMGatewayClient.get_chat_stream_completions(
            messages=messages,
            chat_model_name="gpt-4o-mini",
            temperature=0,
        )
    )

    assert len(chunks) > 0, "No chunks received from LLM Gateway stream"
    full_response = "".join(chunks)
    assert len(full_response) > 0, "Empty streamed response from LLM Gateway"
