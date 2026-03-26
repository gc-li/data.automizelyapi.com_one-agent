"""Unit tests for packages/core — context, schemas, and exceptions."""
from core.exceptions.business_error_exception import MissingHeaderException, MissingParameterException
from core.schemas.response import Meta, StandardResponse
from core.utils.context import (
    RequestContext,
    build_request_headers,
    clear_request_context,
    get_request_context,
    set_request_context,
)


def test_request_context_is_valid():
    """RequestContext.is_valid() returns True only when organization_id is non-empty."""
    assert RequestContext(organization_id="org123").is_valid() is True
    assert RequestContext().is_valid() is False
    assert RequestContext(organization_id="").is_valid() is False


def test_set_get_clear_request_context():
    """set/get/clear_request_context correctly manages the context variable."""
    ctx = RequestContext(organization_id="org_abc")
    set_request_context(ctx)

    retrieved = get_request_context()
    assert retrieved is not None
    assert retrieved.organization_id == "org_abc"

    clear_request_context()
    assert get_request_context() is None


def test_build_request_headers(mock_request_context):
    """build_request_headers() produces the expected headers from the current context."""
    result = build_request_headers()

    assert result.get("authorization") == "Bearer test-token-abc"
    assert result.get("am-llm-user-id") == "user_789"
    assert result.get("am-llm-session-id") == "sess_xyz"
    assert result.get("Content-Type") == "application/json"
    assert len(result) == 4


def test_standard_response_serialization():
    """StandardResponse.model_dump() serializes meta and data correctly."""
    response = StandardResponse(
        meta=Meta(code=200, type="success", message="OK"),
        data={"key": "value"},
    )
    result = response.model_dump()

    assert result["meta"]["code"] == 200
    assert result["meta"]["type"] == "success"
    assert result["data"] == {"key": "value"}


def test_business_error_exception_construction():
    """MissingParameterException and MissingHeaderException set correct status codes and meta codes."""
    param_exc = MissingParameterException(field="organization_id")
    assert param_exc.status_code == 422
    assert param_exc.meta_code == 42210
    assert param_exc.field == "organization_id"
    assert "organization_id" in param_exc.detail

    header_exc = MissingHeaderException(field="authorization")
    assert header_exc.status_code == 422
    assert header_exc.meta_code == 42230
