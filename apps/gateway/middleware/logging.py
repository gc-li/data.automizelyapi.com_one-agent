"""Request logging middleware — logs method, path, status_code, elapsed_ms."""
import time

from starlette.middleware.base import BaseHTTPMiddleware
from starlette.requests import Request
from starlette.responses import Response

from core.utils.log import LogUtil


class RequestLoggingMiddleware(BaseHTTPMiddleware):
    """Logs every HTTP request with method, path, status code, and elapsed time."""

    async def dispatch(self, request: Request, call_next) -> Response:
        start = time.perf_counter()
        response = await call_next(request)
        elapsed_ms = round((time.perf_counter() - start) * 1000, 2)
        LogUtil.info(
            "method={} path={} status_code={} elapsed_ms={}".format(
                request.method,
                request.url.path,
                response.status_code,
                elapsed_ms,
            )
        )
        return response
