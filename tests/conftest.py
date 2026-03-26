"""Shared pytest fixtures for One Agent test suite."""
import pytest

from core.utils.context import RequestContext, clear_request_context, set_request_context


@pytest.fixture
def mock_request_context():
    """Create and set a standard RequestContext for tests.

    Sets context before test, clears it after (yield fixture).
    """
    ctx = RequestContext(
        organization_id="org_test_123",
        channel_key="google_shopping",
        channel_platform="google",
        app_platform="web",
        source_store_key="store_abc",
        source_platform="shopify",
        account_id="acc_456",
        user_id="user_789",
        session_id="sess_xyz",
        authorization="Bearer test-token-abc",
    )
    set_request_context(ctx)
    yield ctx
    clear_request_context()


@pytest.fixture
def mock_headers():
    """Return standard HTTP headers matching the mock_request_context values."""
    return {
        "am-organization-id": "org_test_123",
        "am-channel-key": "google_shopping",
        "am-channel-platform": "google",
        "am-app-platform": "web",
        "am-llm-user-id": "user_789",
        "am-llm-session-id": "sess_xyz",
        "authorization": "Bearer test-token-abc",
    }
