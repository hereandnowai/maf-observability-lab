"""Lab 03: Langfuse, a self-hosted tracing and evaluation UI.
License: MIT for the core product, some enterprise features are commercial.
Start it in a second terminal, then run this file:
    git clone https://github.com/langfuse/langfuse && cd langfuse && docker compose up
Create a project in the UI and copy its public and secret keys into .env.
UI: http://localhost:3000     Full walkthrough: see README.md
"""

import base64
import os

import uvicorn
from opentelemetry.exporter.otlp.proto.http.trace_exporter import OTLPSpanExporter
from opentelemetry.instrumentation.fastapi import FastAPIInstrumentor

from env import get, need

try:
    from agent_framework.observability import configure_otel_providers as setup_obs
except ImportError:  # older releases of Agent Framework used the older name
    from agent_framework.observability import setup_observability as setup_obs  # type: ignore[attr-defined]

# 1. Build the exporter for THIS tool
pair = f"{need('LANGFUSE_PUBLIC_KEY')}:{need('LANGFUSE_SECRET_KEY')}"  # the two keys joined by a colon
token = base64.b64encode(pair.encode()).decode()  # this is what "Basic auth" means, nothing more
exporter = OTLPSpanExporter(  # Langfuse speaks OTLP over HTTP only, gRPC is not supported
    endpoint=get("LANGFUSE_HOST", "http://localhost:3000") + "/api/public/otel/v1/traces",
    headers={"Authorization": f"Basic {token}", "x-langfuse-ingestion-version": "4"},  # v4 header = live data
)

# 2. Call the Agent Framework observability setup
os.environ["ENABLE_INSTRUMENTATION"] = "true"  # switches the framework's tracing on
setup_obs(enable_sensitive_data=True, exporters=[exporter])  # sensitive data means prompts, replies, tool arguments
# Sensitive data is off by default for privacy. On is right for a classroom, a real decision in production.

# 3. Launch the FastAPI app with uvicorn on port 8010
from api import app  # imported last, so tracing is already switched on when the agent is built

FastAPIInstrumentor.instrument_app(app)  # makes the HTTP request span the parent of the agent span
uvicorn.run(app, host="127.0.0.1", port=8010)
