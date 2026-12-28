"""Lab 01: Arize Phoenix, a tracing UI that runs on your own machine.
License: Elastic License 2.0, source-available, not OSI approved open source.
Start the UI in a second terminal, then run this file:
    pip install arize-phoenix
    phoenix serve
UI: http://localhost:6006     Full walkthrough: see README.md
"""

import os

import uvicorn
from opentelemetry.exporter.otlp.proto.http.trace_exporter import OTLPSpanExporter
from opentelemetry.instrumentation.fastapi import FastAPIInstrumentor

try:
    from agent_framework.observability import configure_otel_providers as setup_obs
except ImportError:  # older releases of Agent Framework used the older name
    from agent_framework.observability import setup_observability as setup_obs  # type: ignore[attr-defined]

# 1. Build the exporter for THIS tool
exporter = OTLPSpanExporter(endpoint="http://localhost:6006/v1/traces")  # local Phoenix needs no auth

# 2. Call the Agent Framework observability setup
os.environ["ENABLE_INSTRUMENTATION"] = "true"  # switches the framework's tracing on
setup_obs(enable_sensitive_data=True, exporters=[exporter])  # sensitive data means prompts, replies, tool arguments
# Sensitive data is off by default for privacy. On is right for a classroom, a real decision in production.

# 3. Launch the FastAPI app with uvicorn on port 8010
from api import app  # imported last, so tracing is already switched on when the agent is built

FastAPIInstrumentor.instrument_app(app)  # makes the HTTP request span the parent of the agent span
uvicorn.run(app, host="127.0.0.1", port=8010)
