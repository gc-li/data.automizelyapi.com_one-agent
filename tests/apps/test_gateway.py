"""Integration tests for the Gateway app — route registration and health check."""
import sys
from unittest.mock import MagicMock

import pytest


@pytest.fixture(scope="module")
def gateway_app():
    """Import gateway.main with all heavy feed_copilot dependencies mocked."""
    # Patch feed_copilot.agent before it is imported to prevent ADK/Langfuse init
    mock_adk_agent = MagicMock()

    # Pre-populate sys.modules to block module-level initialization
    sys.modules.setdefault("feed_copilot.agent", MagicMock(adk_agent=mock_adk_agent))

    # Also mock recommend_router to avoid module-level load_prompt() calls in tools
    mock_recommend_router = MagicMock()
    mock_recommend_router.router = MagicMock()
    sys.modules.setdefault("feed_copilot.routers.recommend_router", mock_recommend_router)
    sys.modules.setdefault("feed_copilot.routers", MagicMock(recommend_router=mock_recommend_router))

    # Now import gateway.main — feed_copilot.router will use the mocked agent
    # Remove any cached version of gateway.main so we get a fresh import
    for mod in list(sys.modules.keys()):
        if mod in ("gateway.main", "feed_copilot.router"):
            del sys.modules[mod]

    import gateway.main as gw

    return gw.app


@pytest.mark.asyncio
async def test_gateway_has_health_route(gateway_app):
    """GET /v1/whoami returns 200 OK."""
    from httpx import ASGITransport, AsyncClient

    async with AsyncClient(transport=ASGITransport(app=gateway_app), base_url="http://test") as client:
        response = await client.get("/v1/whoami")

    assert response.status_code == 200


def test_gateway_has_feed_copilot_routes(gateway_app):
    """Gateway registers all required feed-copilot route paths."""
    route_paths = [route.path for route in gateway_app.routes if hasattr(route, "path")]

    assert "/feed-copilot/admin/v1/chat" in route_paths
    assert "/feed-copilot/admin/v1/sessions" in route_paths
    assert "/feed-copilot/admin/v1/feedback" in route_paths
