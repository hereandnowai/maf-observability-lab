"""Lab 02: OpenLLMetry by Traceloop. THIS IS NOT A BACKEND. It is an instrumentation
library that produces traces and needs somewhere to send them. Here it sends them to
the Phoenix instance from lab 01, so you see two instrumentation layers in one UI.
License: Apache 2.0.
Start Phoenix in a second terminal, then run this file:
    phoenix serve
UI: http://localhost:6006     Full walkthrough: see README.md
"""

import os

import uvicorn
from opentelemetry.instrumentation.fastapi import FastAPIInstrumentor
from traceloop.sdk import Traceloop

from agent_framework.observability import enable_instrumentation  # no exporter setup, see step 2

# 1. Build the exporter for THIS tool (Traceloop builds and owns the exporter itself)
os.environ["TRACELOOP_METRICS_ENABLED"] = "false"  # Phoenix takes traces only, this stops a 405 error log
Traceloop.init(app_name="maf-observability-lab", api_endpoint="http://localhost:6006", disable_batch=True)

# 2. Call the Agent Framework observability setup
os.environ["ENABLE_INSTRUMENTATION"] = "true"  # switches the framework's tracing on
enable_instrumentation(enable_sensitive_data=True)  # sensitive data means prompts, replies, tool arguments
# Traceloop already installed the tracer provider above, so we only turn the framework's spans on.

# 3. Launch the FastAPI app with uvicorn on port 8010
from api import app  # imported last, so tracing is already switched on when the agent is built

FastAPIInstrumentor.instrument_app(app)  # makes the HTTP request span the parent of the agent span
uvicorn.run(app, host="127.0.0.1", port=8010)
