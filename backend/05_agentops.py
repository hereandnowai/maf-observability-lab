"""Lab 05: AgentOps, a hosted agent monitoring service. It wires up OpenTelemetry itself.
License: MIT. Self-hosting exists but is the heaviest of the seven, so the free cloud
tier is the practical classroom path.
Sign up at https://app.agentops.ai, copy your key into AGENTOPS_API_KEY in .env,
then run this file. There is no local server to start.
UI: https://app.agentops.ai     Full walkthrough: see README.md
"""

import os

import agentops
import uvicorn
from opentelemetry.instrumentation.fastapi import FastAPIInstrumentor

from agent_framework.observability import enable_instrumentation  # no exporter setup, see step 2
from env import get, need

# 1. Build the exporter for THIS tool (agentops.init builds and owns the exporter itself)
agentops.init(
    api_key=need("AGENTOPS_API_KEY"),
    exporter_endpoint=get("AGENTOPS_EXPORTER_ENDPOINT", "https://otlp.agentops.ai/v1/traces"),  # the default
)

# 2. Call the Agent Framework observability setup
os.environ["ENABLE_INSTRUMENTATION"] = "true"  # switches the framework's tracing on
enable_instrumentation(enable_sensitive_data=True)  # sensitive data means prompts, replies, tool arguments
# AgentOps already installed the tracer provider above, so we only turn the framework's spans on.

# 3. Launch the FastAPI app with uvicorn on port 8010
from api import app  # imported last, so tracing is already switched on when the agent is built

FastAPIInstrumentor.instrument_app(app)  # makes the HTTP request span the parent of the agent span
uvicorn.run(app, host="127.0.0.1", port=8010)
