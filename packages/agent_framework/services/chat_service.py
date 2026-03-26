# !/usr/bin/env python
# encoding: utf-8
"""
@File: chat_service.py
@Desc: Generic chat service — ADK runtime loop orchestration for any Sub Agent.
       Feature verification is injectable via feature_verify_fn callback (D-05, D-06, D-07).
"""
import json
import sys
from typing import AsyncGenerator, Awaitable, Callable, Optional

try:
    import newrelic.agent

    _nr_trace = newrelic.agent.function_trace()
except ImportError:
    _nr_trace = lambda f: f  # no-op decorator

from adk_session_client import AgentIdentity, HttpSessionService
from ag_ui.core import EventType, RunAgentInput, RunErrorEvent
from ag_ui.encoder import EventEncoder
from ag_ui_adk import CONTEXT_STATE_KEY, ADKAgent
from fastapi import Request
from fastapi.responses import StreamingResponse
from google.adk.agents.llm_agent import LlmAgent
from google.adk.apps import App

from agent_framework.configs.langfuse import langfuse
from agent_framework.plugins.llm_cost_headers_plugin import LlmCostHeadersPlugin
from core.constants.constant import (
    AM_ACCOUNT_ID,
    AM_APP_KEY,
    AM_APP_PLATFORM,
    AM_CHANNEL_KEY,
    AM_CHANNEL_PLATFORM,
    AM_LLM_USER_ID,
    AM_ORGANIZATION_ID,
    KEY_AUTHORIZATION,
)
from core.exceptions.business_error_exception import MissingHeaderException
from core.utils.context import RequestContext, clear_request_context, set_request_context
from core.utils.log import LogUtil

# Module-level lazy singleton for HttpSessionService (per D-04)
_session_service: Optional[HttpSessionService] = None


def _get_session_service() -> HttpSessionService:
    """Get or create the HttpSessionService singleton (lazy initialization)."""
    global _session_service
    if _session_service is None:
        _session_service = HttpSessionService()
    return _session_service


def create_adk_agent(root_agent: LlmAgent, app_name: str) -> ADKAgent:
    """Wrap LlmAgent into ADKAgent with App, session service, and plugins.

    Per D-03: App and ADKAgent assembly happens here, not in factory.
    Per D-04: HttpSessionService as module-level lazy singleton.

    Args:
        root_agent: The LlmAgent returned by create_agent() factory.
        app_name: Application name used for session scoping (e.g., "my_agent").

    Returns:
        ADKAgent: Fully assembled ADKAgent ready to serve requests.
    """
    plugins = getattr(root_agent, "_framework_plugins", None) or [LlmCostHeadersPlugin()]
    app = App(name=app_name, root_agent=root_agent, plugins=plugins)
    adk_agent = ADKAgent.from_app(
        app=app,
        user_id_extractor=lambda input_data: input_data.forwarded_props.get(AM_LLM_USER_ID),
        session_timeout_seconds=sys.maxsize,
        session_service=_get_session_service(),
    )
    return adk_agent


class ChatService:
    @classmethod
    def _check_parameters(cls, req: Request) -> None:
        """Validate required request headers.

        Args:
            req: The incoming FastAPI request.

        Raises:
            MissingHeaderException: If a required header is absent.
        """
        if not req.headers.get(AM_ORGANIZATION_ID):
            raise MissingHeaderException(AM_ORGANIZATION_ID)
        if not req.headers.get(AM_APP_PLATFORM):
            raise MissingHeaderException(AM_APP_PLATFORM)
        if not req.headers.get(AM_APP_KEY):
            raise MissingHeaderException(AM_APP_KEY)

    @classmethod
    def _build_user_id(cls, req: Request) -> str:
        """Build a formatted user ID from request headers using AgentIdentity.

        Args:
            req: The incoming FastAPI request.

        Returns:
            str: The formatted user ID (org + account composite key).
        """
        organization_id = req.headers.get(AM_ORGANIZATION_ID)
        account_id = req.headers.get(AM_ACCOUNT_ID)
        identity = AgentIdentity(org_id=organization_id, account_id=account_id)
        return identity.to_adk_string()

    @classmethod
    def _build_trace_id(cls, thread_id: str, run_id: str) -> str:
        """Build a deterministic trace ID from thread and run IDs.

        Gracefully degrades when Langfuse is not configured.

        Args:
            thread_id: The session / thread ID.
            run_id: The run ID.

        Returns:
            str: Deterministic trace ID, or a fallback composite if Langfuse is None.
        """
        if langfuse is not None:
            return langfuse.create_trace_id(seed=f"{thread_id}_{run_id}")
        return f"{thread_id}_{run_id}"

    @classmethod
    async def _process_response(
        cls, input_data: RunAgentInput, req: Request, agent: ADKAgent
    ) -> AsyncGenerator[str, None]:
        """Stream SSE events from the ADKAgent, with optional Langfuse tracing.

        Args:
            input_data: The AG-UI RunAgentInput payload.
            req: The incoming FastAPI request.
            agent: The ADKAgent instance to run.

        Yields:
            str: SSE-encoded event strings.
        """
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

        async def _run_and_collect():
            nonlocal collected_events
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

        if langfuse is not None:
            from langfuse.types import TraceContext

            with langfuse.start_as_current_span(
                name="chat_request", trace_context=TraceContext(trace_id=trace_id)
            ) as span:
                try:
                    async for chunk in _run_and_collect():
                        yield chunk
                finally:
                    clear_request_context()
                    span.update_trace(
                        user_id=user_id,
                        session_id=session_id,
                        input=input_data.model_dump(),
                        output=json.dumps(collected_events),
                    )
        else:
            # No tracing — stream events directly
            try:
                async for chunk in _run_and_collect():
                    yield chunk
            finally:
                clear_request_context()

    @classmethod
    @_nr_trace
    async def do_service(
        cls,
        input_data: RunAgentInput,
        req: Request,
        agent: ADKAgent,
        feature_verify_fn: Optional[Callable[[Request], Awaitable[None]]] = None,
    ) -> StreamingResponse:
        """Handle a chat request and return an SSE streaming response.

        Per D-05, D-06, D-07: Feature verification is injectable via callback.
        The agent is passed as a parameter — not imported from a global handler.

        Args:
            input_data: The AG-UI RunAgentInput payload.
            req: The incoming FastAPI request.
            agent: The ADKAgent instance for this Sub Agent.
            feature_verify_fn: Optional async callable(Request) -> None.
                Called before streaming if provided. Sub Agents inject their
                own feature gate logic here.

        Returns:
            StreamingResponse: SSE stream of AG-UI events.
        """
        cls._check_parameters(req)
        if feature_verify_fn is not None:
            await feature_verify_fn(req)
        return StreamingResponse(cls._process_response(input_data, req, agent), media_type="text/event-stream")
