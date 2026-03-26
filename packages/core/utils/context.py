# !/usr/bin/env python
# encoding: utf-8
"""
@Author: h.jin
@File: context.py
@Time: 2025/11/07
@Desc: Request context management using contextvars for thread-safe context propagation
"""
import json
import os
from contextvars import ContextVar
from dataclasses import dataclass
from typing import Any, Dict, List, Optional

from core.constants.constant import (
    AM_LLM_SESSION_ID,
    AM_LLM_USER_ID,
    KEY_AUTHORIZATION,
    KEY_CONTENT_TYPE,
    USER_RESOURCE_CONTEXT_KEY,
)
from core.utils.log import LogUtil


def _env(key: str) -> Optional[str]:
    """Read a dev-default context value from environment variables.

    Used as fallback when no request context is set (e.g. ADK debug mode).
    All keys are prefixed with ``DEV_`` to avoid collisions, e.g.
    ``DEV_ORGANIZATION_ID``, ``DEV_CHANNEL_KEY``.
    """

    return os.environ.get("DEV_{}".format(key)) or None


@dataclass
class UserResourceContext:
    """User resource context - for perceiving user's operation context in Web interface"""

    # Current page identifier e.g., "product_listings", "products_center", "category_template"
    page: Optional[str] = None

    # Resource type e.g., "product_listing", "consolidate_listing", "bundle"
    resource: Optional[str] = None

    # Resource ID list (supports multi-select) e.g., ["listing_123", "listing_456"]
    resource_ids: Optional[List[str]] = None

    # Operation type e.g., "view", "edit", "batch_update", "filter"
    operation: Optional[str] = None

    # Filter conditions e.g., {"status": "active", "channel": "google"}
    filters: Optional[Dict[str, Any]] = None


@dataclass
class RequestContext:
    """Request context data structure containing required information."""

    organization_id: Optional[str] = None
    channel_key: Optional[str] = None
    channel_platform: Optional[str] = None
    app_platform: Optional[str] = None
    source_store_key: Optional[str] = None
    source_platform: Optional[str] = None
    account_id: Optional[str] = None
    user_id: Optional[str] = None
    session_id: Optional[str] = None
    authorization: Optional[str] = None

    def is_valid(self) -> bool:
        """Check if the context has at least organization_id set.

        Returns:
            bool: True if organization_id is present, False otherwise.
        """

        return self.organization_id is not None and self.organization_id != ""


# Context variable to store request context
# This is thread-safe and automatically propagates through async call chains
_request_context: ContextVar[Optional[RequestContext]] = ContextVar("request_context", default=None)


def set_request_context(context: RequestContext) -> None:
    """Set the request context for the current request.

    Args:
        context (RequestContext): The request context to set.
    """

    _request_context.set(context)


def get_request_context() -> Optional[RequestContext]:
    """Get the current request context.

    Returns:
        Optional[RequestContext]: The current request context, or None if not set.
    """

    return _request_context.get()


def clear_request_context() -> None:
    """Clear the request context."""

    _request_context.set(None)


def get_organization_id() -> Optional[str]:
    """Get the organization_id from the current request context.

    Returns:
        Optional[str]: The organization_id, or None if not set.
    """

    context = get_request_context()

    return (context.organization_id if context else None) or _env("ORGANIZATION_ID")


def get_channel_key() -> Optional[str]:
    """Get the channel_key from the current request context.

    Returns:
        Optional[str]: The channel_key, or None if not set.
    """

    context = get_request_context()

    return (context.channel_key if context else None) or _env("CHANNEL_KEY")


def get_channel_platform() -> Optional[str]:
    """Get the channel_platform from the current request context.

    Returns:
        Optional[str]: The channel_platform, or None if not set.
    """

    context = get_request_context()

    return (context.channel_platform if context else None) or _env("CHANNEL_PLATFORM")


def get_app_platform() -> Optional[str]:
    """Get the app_platform from the current request context.

    Returns:
        Optional[str]: The app_platform, or None if not set.
    """

    context = get_request_context()

    return (context.app_platform if context else None) or _env("APP_PLATFORM")


def get_source_store_key() -> Optional[str]:
    """Get the source_store_key from the current request context.

    Returns:
        Optional[str]: The source_store_key, or None if not set.
    """

    context = get_request_context()

    return (context.source_store_key if context else None) or _env("SOURCE_STORE_KEY")


def get_source_platform() -> Optional[str]:
    """Get the source_platform from the current request context.

    Returns:
        Optional[str]: The source_platform, or None if not set.
    """

    context = get_request_context()

    return (context.source_platform if context else None) or _env("SOURCE_PLATFORM")


def get_user_id() -> Optional[str]:
    """Get the user_id from the current request context.

    Returns:
        Optional[str]: The user_id, or None if not set.
    """

    context = get_request_context()

    return (context.user_id if context else None) or _env("USER_ID")


def get_session_id() -> Optional[str]:
    """Get the session_id from the current request context.

    Returns:
        Optional[str]: The session_id, or None if not set.
    """

    context = get_request_context()

    return (context.session_id if context else None) or _env("SESSION_ID")


def get_authorization() -> Optional[str]:
    """Get the authorization from the current request context.

    Returns:
        Optional[str]: The authorization, or None if not set.
    """

    context = get_request_context()

    return (context.authorization if context else None) or _env("AUTHORIZATION")


def build_request_headers() -> Dict[str, str]:
    """Build standard HTTP headers for internal API calls using the current RequestContext.

    Intended for Sub Agent tool functions that call internal downstream services.
    Propagates authorization, user identity, and session tracing headers automatically.

    Returns:
        Dict[str, str]: Headers dict with non-None values only.
    """

    headers = {
        KEY_AUTHORIZATION: get_authorization(),
        AM_LLM_USER_ID: get_user_id(),
        AM_LLM_SESSION_ID: get_session_id(),
        KEY_CONTENT_TYPE: "application/json",
    }

    return {k: v for k, v in headers.items() if v is not None}


def parse_user_resource_from_context_items(context_items: list) -> UserResourceContext | None:
    """Parse user resource context from AG-UI context items.

    Args:
        context_items (list): AG-UI context items list, each item is a dict with 'description' and 'value'.

    Returns:
        UserResourceContext | None: Parsed user resource context, None if parsing fails.
    """

    for item in context_items:
        if item.get("description") == USER_RESOURCE_CONTEXT_KEY:
            try:
                data = json.loads(item.get("value", "{}"))
                return UserResourceContext(
                    page=data.get("page"),
                    resource=data.get("resource"),
                    resource_ids=data.get("resource_ids"),
                    operation=data.get("operation"),
                    filters=data.get("filters"),
                )
            except Exception as e:
                LogUtil.warning(f"Failed to parse user_resource_context in dynamic_instructions: {e}")

    return None


def build_user_resource_prompt(user_resource: Optional[UserResourceContext]) -> str:
    """Build user resource context prompt fragment.

    Args:
        user_resource (Optional[UserResourceContext]): User resource context.

    Returns:
        str: User resource context prompt fragment.
    """

    if not user_resource:
        return ""

    parts = []

    if user_resource.page:
        parts.append(f"Current page: {user_resource.page}")

    if user_resource.resource:
        parts.append(f"Resource type: {user_resource.resource}")

    if user_resource.resource_ids:
        ids_str = ", ".join(user_resource.resource_ids[:5])  # Limit display count
        count = len(user_resource.resource_ids)
        if count > 5:
            parts.append(f"Selected resource IDs ({count}): {ids_str}, ...")
        else:
            parts.append(f"Selected resource IDs ({count}): {ids_str}")

    if user_resource.operation:
        parts.append(f"User operation: {user_resource.operation}")

    if user_resource.filters:
        filters_str = ", ".join(f"{k}={v}" for k, v in user_resource.filters.items())
        parts.append(f"Current filters: {filters_str}")

    return "\n".join(parts)
