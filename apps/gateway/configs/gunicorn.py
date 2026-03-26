"""Gunicorn configuration for One Agent Gateway."""
import os

from gateway.initialize import init_dependents, init_newrelic

# ===============================================
#           Server Socket
# ===============================================

bind = "0.0.0.0:{}".format(os.environ.get("SERVER_PORT", "9080"))  # server socket to bind
backlog = 2048  # maximum number of pending connections

# ===============================================
#           Worker Processes
# ===============================================

workers = 2  # number of worker processes
worker_class = "uvicorn.workers.UvicornWorker"  # async worker for ASGI apps
threads = 4  # threads per worker
worker_connections = 1000  # max simultaneous clients (Eventlet/Gevent only)
max_requests = 0  # requests before worker restart (0 = disabled)
max_requests_jitter = 1000  # randomize worker restart to avoid thundering herd
timeout = 600  # workers silent longer than this are killed and restarted
graceful_timeout = 300  # max time worker can handle request after restart signal
keep_alive = 2  # seconds to wait for requests on a Keep-Alive connection

# ===============================================
#           Debugging
# ===============================================

reload = False  # restart workers when code changes
reload_engine = "auto"  # reload implementation: auto, poll, or inotify

# ===============================================
#           Server Mechanics
# ===============================================

# (no overrides — using gunicorn defaults)

# ===============================================
#           Logging
# ===============================================

# (no overrides — using gunicorn defaults)

# ===============================================
#           Process Naming
# ===============================================

proc_name = "one-agent-gateway"  # process name shown in ps/top


def on_starting(server):
    init_newrelic()
    init_dependents()
