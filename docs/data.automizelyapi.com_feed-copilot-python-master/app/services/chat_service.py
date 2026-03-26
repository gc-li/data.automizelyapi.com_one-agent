# !/usr/bin/env python
# encoding: utf-8
"""
@Author: k.liang
@File: chat_service.py
@Time: 2025/11/12
@Desc: 对话服务
"""
import json
from typing import AsyncGenerator

import newrelic.agent
from adk_session_client import AgentIdentity
from ag_ui.core import EventType, RunAgentInput, RunErrorEvent
from ag_ui.encoder import EventEncoder
from clients.http_client import HttpClient
from configs.config import (
    AM_API_KEY,
    FEED_SERVICE_SUPPORT_FEATURES_URL,
    JSON_CONTENT_TYPE,
)
from configs.langfuse import langfuse
from constants.constant import (
    AM_ACCOUNT_ID,
    AM_APP_KEY,
    AM_APP_PLATFORM,
    AM_CHANNEL_KEY,
    AM_CHANNEL_PLATFORM,
    AM_LLM_USER_ID,
    AM_ORGANIZATION_ID,
    FEATURE_CODE_COPILOT,
    KEY_AM_API_KEY,
    KEY_AUTHORIZATION,
    KEY_CONTENT_TYPE,
    KEY_DATA,
)
from exceptions.business_error_exception import (
    FeatureNotEnabledException,
    MissingHeaderException,
)
from fastapi import Request
from fastapi.responses import StreamingResponse
from handlers.chat_handler import adk_agent as agent
from langfuse.types import TraceContext
from utils.context import RequestContext, clear_request_context, set_request_context
from utils.log import LogUtil


class ChatService:
    @classmethod
    def _check_parameters(cls, req: Request) -> None:
        if not req.headers.get(AM_ORGANIZATION_ID):
            raise MissingHeaderException(AM_ORGANIZATION_ID)
        if not req.headers.get(AM_APP_PLATFORM):
            raise MissingHeaderException(AM_APP_PLATFORM)
        if not req.headers.get(AM_APP_KEY):
            raise MissingHeaderException(AM_APP_KEY)

    @classmethod
    async def _verify_feature(cls, organization_id: str, feature_code: str) -> bool:
        """Verify if a feature is enabled for an organization.

        Args:
            organization_id (str): The organization ID.
            feature_code (str): The feature code to verify.

        Returns:
            bool: True if feature is enabled, False otherwise.
        """

        url = FEED_SERVICE_SUPPORT_FEATURES_URL
        headers = {
            KEY_CONTENT_TYPE: JSON_CONTENT_TYPE,
            KEY_AM_API_KEY: AM_API_KEY,
            AM_ORGANIZATION_ID: organization_id,
        }
        params = {"organization_id": organization_id, "feature_codes": feature_code}

        try:
            response = await HttpClient.async_get(url, headers, params)
            # Check if the feature is enabled in the response
            # Expected response format:
            # {
            #     "meta": {"code": 20000, "type": "OK", "message": "..."},
            #     "data": {
            #         "support_features": [{"name": "copilot", "status": "enabled"}],
            #         "parameter_string": "..."
            #     }
            # }
            if response and KEY_DATA in response and "support_features" in response[KEY_DATA]:
                for feature in response[KEY_DATA]["support_features"]:
                    if feature.get("name") == feature_code:
                        return feature.get("status") == "enabled"
            return False
        except Exception:
            return False

    @classmethod
    async def _verify_copilot_feature(cls, req: Request) -> None:
        """Verify that the copilot feature is enabled for the organization.

        Args:
            req (Request): The request object.

        Raises:
            FeatureNotEnabledException: If the copilot feature is not enabled.
        """

        organization_id = req.headers.get(AM_ORGANIZATION_ID)
        is_enabled = await cls._verify_feature(organization_id, FEATURE_CODE_COPILOT)

        if not is_enabled:
            raise FeatureNotEnabledException(FEATURE_CODE_COPILOT)

    @classmethod
    def _build_user_id(cls, req: Request) -> str:
        """Build a formatted user ID from request headers.

        Args:
            req (Request): The request object.

        Returns:
            str: The formatted user ID.
        """

        organization_id = req.headers.get(AM_ORGANIZATION_ID)
        account_id = req.headers.get(AM_ACCOUNT_ID)
        identity = AgentIdentity(org_id=organization_id, account_id=account_id)

        return identity.to_adk_string()

    @classmethod
    def _build_trace_id(cls, thread_id: str, run_id: str) -> str:
        """Build a formatted trace ID.

        Args:
            thread_id (str): The thread ID, aka. session ID.
            run_id (str): The run ID.

        Returns:
            str: The formatted trace ID.
        """

        trace_id = langfuse.create_trace_id(seed="{}_{}".format(thread_id, run_id))

        return trace_id

    @classmethod
    async def _process_response(cls, input_data: RunAgentInput, req: Request) -> AsyncGenerator[str, None]:
        accept_header = req.headers.get("accept")
        encoder = EventEncoder(accept=accept_header)
        collected_events = []
        session_id = input_data.thread_id
        run_id = input_data.run_id
        trace_id = cls._build_trace_id(session_id, run_id)
        organization_id = req.headers.get(AM_ORGANIZATION_ID)
        channel_key = req.headers.get(AM_CHANNEL_KEY)
        channel_platform = req.headers.get(AM_CHANNEL_PLATFORM)
        app_platform = req.headers.get(AM_APP_PLATFORM)
        app_key = req.headers.get(AM_APP_KEY)
        account_id = req.headers.get(AM_ACCOUNT_ID)
        authorization = req.headers.get(KEY_AUTHORIZATION)
        user_id = cls._build_user_id(req)
        if input_data.forwarded_props is None:
            input_data.forwarded_props = {}
        input_data.forwarded_props.update(
            {
                AM_LLM_USER_ID: user_id,
            }
        )
        context = RequestContext(
            organization_id=organization_id,
            channel_key=channel_key,
            channel_platform=channel_platform,
            app_platform=app_platform,
            source_store_key=app_key,
            source_platform=app_platform,
            account_id=account_id,
            user_id=user_id,
            session_id=session_id,
            authorization=authorization,
        )
        set_request_context(context)

        with langfuse.start_as_current_span(
            name="chat_request", trace_context=TraceContext(trace_id=trace_id)
        ) as span:
            try:
                async for event in agent.run(input_data):
                    try:
                        encoded = encoder.encode(event)
                        collected_events.append(encoded)
                        yield encoded
                    except Exception as encoding_error:
                        LogUtil.error(f"Event encoding error: {encoding_error}", exc_info=True)
                        error_event = RunErrorEvent(
                            type=EventType.RUN_ERROR,
                            message=f"Event encoding failed: {str(encoding_error)}",
                            code="ENCODING_ERROR",
                        )
                        try:
                            error_encoded = encoder.encode(error_event)
                            collected_events.append(error_encoded)
                            yield error_encoded
                        except Exception:
                            LogUtil.error("Failed to encode error event, yielding basic SSE error")
                            yield 'event: error\ndata: {"error": "Event encoding failed"}\n\n'
                        break
            except Exception as agent_error:
                LogUtil.error(f"ADKAgent error: {agent_error}", exc_info=True)
                try:
                    error_event = RunErrorEvent(
                        type=EventType.RUN_ERROR,
                        message=f"Agent execution failed: {str(agent_error)}",
                        code="AGENT_ERROR",
                    )
                    error_encoded = encoder.encode(error_event)
                    collected_events.append(error_encoded)
                    yield error_encoded
                except Exception:
                    LogUtil.error("Failed to encode agent error event, yielding basic SSE error")
                    yield 'event: error\ndata: {"error": "Agent execution failed"}\n\n'
            finally:
                clear_request_context()
                span.update_trace(
                    user_id=user_id,
                    session_id=session_id,
                    input=input_data.model_dump(),
                    output=json.dumps(collected_events),
                )

    @classmethod
    @newrelic.agent.function_trace()
    async def do_service(cls, input_data: RunAgentInput, req: Request) -> StreamingResponse:
        cls._check_parameters(req)
        await cls._verify_copilot_feature(req)

        return StreamingResponse(cls._process_response(input_data, req), media_type="text/event-stream")
