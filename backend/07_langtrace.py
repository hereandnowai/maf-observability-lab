"""Lab 07: Langtrace. The server is AGPL 3.0 while the SDKs are Apache 2.0. That split is
deliberate: keep instrumentation easy to adopt, keep the server protected.
Cloud: sign up at https://app.langtrace.ai and put the key in LANGTRACE_API_KEY in .env.
Self-hosted: clone https://github.com/Scale3-Labs/langtrace, run docker compose up,
then point LANGTRACE_HOST at your own instance.
UI: https://app.langtrace.ai     Full walkthrough: see README.md
"""

import os

import uvicorn
from langtrace_python_sdk import langtrace
from opentelemetry.instrumentation.fastapi import FastAPIInstrumentor

from agent_framework.observability import enable_instrumentation  # no exporter setup, see step 2
from env import get, need

# 1. Build the exporter for THIS tool (langtrace.init builds and owns the exporter itself)
langtrace.init(
    api_key=need("LANGTRACE_API_KEY"),
    api_host=get("LANGTRACE_HOST", "https://app.langtrace.ai"),  # swap for your self-hosted address
    batch=False,  # send each span immediately, which is easier to follow in class
)

# 2. Call the Agent Framework observability setup
os.environ["ENABLE_INSTRUMENTATION"] = "true"  # switches the framework's tracing on
enable_instrumentation(enable_sensitive_data=True)  # sensitive data means prompts, replies, tool arguments
# Langtrace already installed the tracer provider above, so we only turn the framework's spans on.

# 3. Launch the FastAPI app with uvicorn on port 8010
from api import app  # imported last, so tracing is already switched on when the agent is built

FastAPIInstrumentor.instrument_app(app)  # makes the HTTP request span the parent of the agent span
uvicorn.run(app, host="127.0.0.1", port=8010)
