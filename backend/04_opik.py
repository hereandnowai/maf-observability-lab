"""Lab 04: Opik by Comet, a self-hosted or cloud tracing UI.
License: Apache 2.0.
Start it in a second terminal, then run this file:
    git clone https://github.com/comet-ml/opik && cd opik && ./opik.sh
For Comet cloud instead, set OPIK_URL, OPIK_API_KEY and OPIK_WORKSPACE in .env.
UI: http://localhost:5173     Full walkthrough: see README.md
"""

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
host = get("OPIK_URL", "http://localhost:5173")  # cloud value is https://www.comet.com/opik
headers = {"projectName": get("OPIK_PROJECT", "maf-observability-lab")}  # optional, groups your traces
if "comet.com" in host:  # the cloud needs a key and a workspace, the local server needs neither
    headers |= {"Authorization": need("OPIK_API_KEY"), "Comet-Workspace": need("OPIK_WORKSPACE")}
exporter = OTLPSpanExporter(endpoint=f"{host}/api/v1/private/otel/v1/traces", headers=headers)  # HTTP only

# 2. Call the Agent Framework observability setup
os.environ["ENABLE_INSTRUMENTATION"] = "true"  # switches the framework's tracing on
setup_obs(enable_sensitive_data=True, exporters=[exporter])  # sensitive data means prompts, replies, tool arguments
# Sensitive data is off by default for privacy. On is right for a classroom, a real decision in production.

# 3. Launch the FastAPI app with uvicorn on port 8010
from api import app  # imported last, so tracing is already switched on when the agent is built

FastAPIInstrumentor.instrument_app(app)  # makes the HTTP request span the parent of the agent span
uvicorn.run(app, host="127.0.0.1", port=8010)
