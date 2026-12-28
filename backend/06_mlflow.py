"""Lab 06: MLflow, the experiment tracker that now also stores traces. Needs MLflow 3.6 or later.
License: Apache 2.0.
Start it in a second terminal, then run this file:
    pip install "mlflow>=3.6"
    mlflow server --backend-store-uri sqlite:///mlflow.db --port 5000
A SQL backend store is MANDATORY. The default file store silently ignores OTLP traces.
UI: http://localhost:5000     Full walkthrough: see README.md
"""

import os

import uvicorn
from opentelemetry.exporter.otlp.proto.http.trace_exporter import OTLPSpanExporter
from opentelemetry.instrumentation.fastapi import FastAPIInstrumentor

from env import get
from mlflow_experiment import experiment_id

try:
    from agent_framework.observability import configure_otel_providers as setup_obs
except ImportError:  # older releases of Agent Framework used the older name
    from agent_framework.observability import setup_observability as setup_obs  # type: ignore[attr-defined]

# 1. Build the exporter for THIS tool
server = get("MLFLOW_URL", "http://localhost:5000")
number = experiment_id(server, get("MLFLOW_EXPERIMENT", "maf-observability-lab"))  # created on first run
exporter = OTLPSpanExporter(  # MLflow accepts OTLP over HTTP only, gRPC is not supported yet
    endpoint=f"{server}/v1/traces",
    headers={"x-mlflow-experiment-id": number},  # tells MLflow which experiment the traces belong to
)

# 2. Call the Agent Framework observability setup
os.environ["ENABLE_INSTRUMENTATION"] = "true"  # switches the framework's tracing on
setup_obs(enable_sensitive_data=True, exporters=[exporter])  # sensitive data means prompts, replies, tool arguments
# Sensitive data is off by default for privacy. On is right for a classroom, a real decision in production.

# 3. Launch the FastAPI app with uvicorn on port 8010
from api import app  # imported last, so tracing is already switched on when the agent is built

FastAPIInstrumentor.instrument_app(app)  # makes the HTTP request span the parent of the agent span
uvicorn.run(app, host="127.0.0.1", port=8010)
