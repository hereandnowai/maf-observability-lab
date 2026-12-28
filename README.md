# MAF Observability Lab

One chatbot. Seven ways to watch it.

Teaching this? Read [GUIDE.md](GUIDE.md) first. It explains what the project is, what each file does and
teaches, and the order to go through them in. This README is the manual students use while running the lab.

## Why agents need tracing

A normal web bug announces itself. The server returns a 500, the log fills with a stack trace, and you
know where to look. An agent fails differently. It returns HTTP 200 with a confident, friendly, wrong
answer. Nothing crashed. The log says the request succeeded. What actually happened is invisible from
outside: the model may have picked the wrong tool, called the right tool with bad arguments, ignored the
tool result, or quietly looped three times before giving up. Tracing makes that hidden middle visible.
Each step becomes a span, spans nest into a tree, and the tree shows you the decision the agent made
rather than only the sentence it produced.

## The one design idea in this lab

The agent code is identical in all seven labs. The React app is identical in all seven labs. Only the
exporter changes. Open any two launcher files side by side and the difference is about five lines. That
difference is the entire lesson. Everything else is scenery.

```
backend/agent.py     the agent, built once
backend/api.py       the web API, no tracing code at all
backend/01..07_*.py  seven launchers, each pointing the same traces somewhere different
```

## The seven tools

| # | Tool | License | Start its UI | UI port |
|---|------|---------|--------------|---------|
| 01 | Arize Phoenix | Elastic License 2.0 (source-available, not OSI) | `phoenix serve` | 6006 |
| 02 | OpenLLMetry / Traceloop | Apache 2.0 | none, it is a library | uses 6006 |
| 03 | Langfuse | MIT core | `docker compose up` in the langfuse repo | 3000 |
| 04 | Opik by Comet | Apache 2.0 | `./opik.sh` in the opik repo | 5173 |
| 05 | AgentOps | MIT | none, hosted service | app.agentops.ai |
| 06 | MLflow | Apache 2.0 | `mlflow server --backend-store-uri sqlite:///mlflow.db --port 5000` | 5000 |
| 07 | Langtrace | App AGPL 3.0, SDKs Apache 2.0 | `docker compose up` or hosted | 3000 or hosted |

## Port reference

Port collisions are the single most common way this lab fails. Nothing is broken, two programs simply
want the same number.

| Port | Who wants it | Notes |
|------|--------------|-------|
| 8010 | This backend (uvicorn) | Every launcher uses 8010. Run only one launcher at a time. Port 8000 would have been the obvious choice, but it is a crowded port: on the lab machine two other projects already had it. |
| 5174 | Vite dev server | Deliberately moved. See below. |
| 6006 | Arize Phoenix UI and OTLP over HTTP | Phoenix also wants 4317 for OTLP over gRPC. |
| 3000 | Langfuse UI | Self-hosted Langtrace also uses 3000, so do not run both. |
| 5000 | MLflow UI | On macOS, AirPlay Receiver also uses 5000. Turn it off in System Settings or use another port. |
| 5173 | Opik UI | Vite's own default is 5173 too, which is why we moved Vite. |

**Why Vite is on 5174.** Vite's default port is 5173. Opik's local UI claims 5173 as well. Whichever
starts second either silently moves to another port, so your browser loads nothing, or refuses to start.
We pin Vite to 5174 in `frontend/vite.config.js` with `strictPort: true` so it fails loudly rather than
wandering. The backend allows exactly `http://localhost:5174` in `backend/api.py`. Change both or neither.

## Quickstart

You need Python 3.10 or newer, Node 22 or newer, and [uv](https://docs.astral.sh/uv/).

```bash
# 1. Backend. uv reads pyproject.toml and uv.lock and builds .venv for you.
cd maf-observability-lab
uv sync

# 2. Settings
cp .env.example .env                                 # then edit .env

# 3. A model. With no API key at all, use local Ollama:
ollama pull qwen3:4b

# 4. Frontend
cd frontend && npm install && cd ..

# 5. Start the observability tool for the lab you are doing, in its own terminal
phoenix serve

# 6. Start the backend, in its own terminal
uv run backend/01_phoenix.py

# 7. Start the chat UI, in its own terminal
cd frontend && npm run dev                           # open http://localhost:5174
```

Four terminals in total: the tool, the backend, the frontend, and one for yourself.

Prefer pip? `backend/requirements.txt` holds the same pinned list:
`python -m venv .venv && source .venv/bin/activate && pip install -r backend/requirements.txt`,
then `cd backend && python 01_phoenix.py`.

**VS Code says an import cannot be resolved.** Your editor is pointed at some other Python. Run
"Python: Select Interpreter" and choose `maf-observability-lab/.venv/bin/python`. The repository ships a
`.vscode/settings.json` that already points there, so reloading the window is usually enough.

## Choosing a model provider

Set `AI_PROVIDER` in `.env` to one of `ollama-local`, `ollama-cloud`, `openrouter` or `foundry`.
The default is `ollama-local`, so a student with no API key can still do the whole lab.

**Local models and tools.** Tool calling is what makes an agent trace interesting, and small local models
are bad at it. Some ignore tools; `gemma3:4b` refuses them outright with a 400 error. Use `qwen3:4b` or
larger. If the agent answers from memory and never calls a tool, the model is the problem, not the lab.

**If your Ollama is not on port 11434.** Set `OLLAMA_BASE_URL` in `.env`. This matters when something else
already holds 11434, which on this machine happens whenever the `pivc-ollama` Docker container is up. You
can run a second Ollama alongside it and point the lab there:

```bash
OLLAMA_HOST=127.0.0.1:11435 ollama serve     # in its own terminal
# then in .env:  OLLAMA_BASE_URL=http://127.0.0.1:11435/v1
```

**Why the Ollama URL says 127.0.0.1 and not localhost.** They are not always the same machine. `localhost`
can resolve to the IPv6 address `::1` first, and if anything else is listening there, for example an Ollama
running inside Docker, you reach that one instead of the Ollama you have been pulling models into. The
symptom is baffling: `ollama list` shows your model, and the agent insists the model does not exist.
Writing `127.0.0.1` picks the IPv4 server every time. This exact situation exists on the lab machine.

**A note for Azure users.** `AZURE_OPENAI_MODEL` holds your *deployment name*, not a model id. In Azure
you invent the deployment name yourself when you deploy a model, so it is often something like
`gpt-4o-prod` rather than `gpt-4o`. Getting this wrong produces a vague 404 that mentions nothing useful.

## Teaching order

Run **01 Phoenix** first. It installs with one pip command, needs no account and no keys, and shows the
cleanest span tree of the seven. Then run **06 MLflow**, because most data science students have already
met MLflow as an experiment tracker and seeing traces land in the same tool connects new to familiar.
Treat 02, 03, 04, 05 and 07 as reference material. Pick whichever matches what your students will meet
at work.

## Two shapes of integration

Notice while reading the launchers that the seven tools split into two groups.

**You build the exporter** (labs 01, 03, 04, 06). You create an `OTLPSpanExporter` and hand it to Agent
Framework's `configure_otel_providers(...)`. You control the endpoint, the headers and the protocol.

**The SDK builds everything** (labs 02, 05, 07). You call `Traceloop.init()`, `agentops.init()` or
`langtrace.init()`, and that library installs the OpenTelemetry tracer provider itself. Agent Framework
must not install a second one, so these files call `enable_instrumentation(...)` instead, which turns on
the framework's spans and lets them flow into whatever provider is already there.

Both groups set `enable_sensitive_data=True`. That switch is what captures prompts, model replies and
tool arguments. It is off by default for privacy, because those values often contain personal data. On is
right for a classroom where seeing the prompt is the whole point. In production it should be a deliberate
decision made with whoever owns your privacy policy, not a default someone copied from a tutorial.

Every launcher also calls `FastAPIInstrumentor.instrument_app(app)`. Without it you get a floating agent
span with no context. With it, the HTTP request becomes the root and the agent work nests underneath, so
you can answer "which user request caused this?" rather than only "what did the agent do?".

---

## 01 Arize Phoenix

**License** Elastic License 2.0. Source-available, not OSI approved open source. Free to self-host, with
restrictions on offering it as a managed service.

**Setup**

```bash
pip install arize-phoenix        # do this in a separate virtual environment, see the note below
phoenix serve                    # UI on http://localhost:6006
python backend/01_phoenix.py
```

Do not install `arize-phoenix` into the backend environment. Phoenix requires boto3 1.42 or newer while
`langtrace-python-sdk` pins boto3 1.38.0 exactly, so pip cannot satisfy both. Phoenix is a server. It has
no business being inside your application's environment anyway.

**What to look for.** Open the default project. One chat message produces a tree like this:

```
POST /chat                      <- the browser request, from FastAPI instrumentation
  invoke_agent PolicyHelper     <- the agent run
    chat qwen3:4b               <- first model call: the model decides which tool to use
    execute_tool search_policy_docs   <- the tool actually running
    chat qwen3:4b               <- second model call: the model writes the answer using the tool result
```

Click the `chat` span and read `gen_ai.input.messages`. That is your system prompt and user message,
visible because `enable_sensitive_data=True`. Click the `execute_tool` span and read
`gen_ai.tool.call.result`, which is exactly the string `tools.py` returned.

**Discussion question.** The agent calls the model twice for one user message. Why can it not decide the
tool and write the answer in a single call? What would you have to give up to make that possible?

---

## 02 OpenLLMetry / Traceloop

**License** Apache 2.0.

**This is not a backend.** It is the most confusing thing in this lab, so read it twice. OpenLLMetry is an
instrumentation library. It watches your code and produces traces. It has nowhere to put them. It always
needs a backend, and here we point it at the Phoenix instance from lab 01. Traceloop the company also
sells a hosted backend, which is why the name causes so much confusion.

**Setup**

```bash
phoenix serve                    # same Phoenix as lab 01
python backend/02_openllmetry.py
```

**What to look for.** In Phoenix you now see spans from two instrumentation layers in one trace:

```
POST /chat                      <- FastAPI instrumentation
  invoke_agent PolicyHelper     <- Agent Framework
    chat qwen3:4b               <- Agent Framework
    openai.chat                 <- OpenLLMetry, watching the OpenAI client underneath
    execute_tool search_policy_docs
```

`chat qwen3:4b` and `openai.chat` describe the same HTTP call, seen from two heights. Agent Framework
reports what the agent asked for. OpenLLMetry reports what the OpenAI library actually sent.

**Discussion question.** Two libraries traced one call and produced two spans. When is that duplication
useful, and when is it just noise you are paying to store?

---

## 03 Langfuse

**License** MIT for the core product. Some enterprise features are commercially licensed.

**Setup**

```bash
git clone https://github.com/langfuse/langfuse
cd langfuse && docker compose up          # UI on http://localhost:3000
```

Create an account in the UI, create a project, then copy the public and secret keys into `.env` as
`LANGFUSE_PUBLIC_KEY` and `LANGFUSE_SECRET_KEY`. Then `python backend/03_langfuse.py`.

**Things that catch people out.** Langfuse accepts OTLP over HTTP only. gRPC is not supported, so the
launcher imports from `opentelemetry-exporter-otlp-proto-http`. Authentication is HTTP Basic auth, which
sounds mysterious but is only your two keys joined with a colon and base64 encoded. The launcher does that
encoding in three visible lines rather than asking you to run `echo -n ... | base64`, so you can see where
the string comes from. The `x-langfuse-ingestion-version: 4` header asks for real-time ingestion; without
it, traces can take up to ten minutes to appear and the class concludes nothing is working.

**What to look for.** Langfuse groups spans into sessions and shows a cost estimate per trace. Compare its
timeline to Phoenix's tree view for the same conversation.

**Discussion question.** Langfuse is MIT licensed but sells a hosted version. Phoenix uses the Elastic
License, which forbids exactly that resale. If you were founding an observability company, which would you
pick, and what does the choice cost you?

---

## 04 Opik by Comet

**License** Apache 2.0.

**Setup**

```bash
git clone https://github.com/comet-ml/opik
cd opik && ./opik.sh                      # UI on http://localhost:5173
python backend/04_opik.py
```

For Comet's cloud instead, set in `.env`:

```
OPIK_URL=https://www.comet.com/opik
OPIK_API_KEY=your-key
OPIK_WORKSPACE=your-workspace
```

The launcher adds the `Authorization` and `Comet-Workspace` headers only when the URL points at
comet.com, because the local server wants neither. The optional `projectName` header groups traces.
Opik supports HTTP transport only, the same as Langfuse.

**What to look for.** Opik puts evaluation next to tracing. Look at how a trace can be sent to a dataset
for scoring later. Also note that Opik's UI is on 5173, the port Vite would have taken.

**Discussion question.** Opik wants you to turn interesting traces into an evaluation dataset. Which of
today's traces would you keep, and what makes a trace worth keeping?

---

## 05 AgentOps

**License** MIT.

**Setup.** There is no local server to start. Sign up at https://app.agentops.ai, copy your API key into
`AGENTOPS_API_KEY` in `.env`, then run `python backend/05_agentops.py`.

Self-hosting AgentOps is possible but is the heaviest of the seven to stand up, so the free cloud tier is
the practical classroom path. `agentops.init()` does its own OpenTelemetry wiring and exports to
`https://otlp.agentops.ai/v1/traces` unless you override `AGENTOPS_EXPORTER_ENDPOINT`.

**What to look for.** AgentOps is built around sessions and cost rather than raw spans. Compare its
session replay to a Phoenix span tree and notice what each one makes easy and what each one hides.

**Discussion question.** Your traces now leave your machine and land on someone else's server, carrying
prompts and tool arguments because you set `enable_sensitive_data=True`. Which of today's questions would
you be uncomfortable sending? What would you change before shipping this?

---

## 06 MLflow

**License** Apache 2.0. Requires MLflow 3.6 or later for OTLP ingestion.

**Setup**

```bash
pip install "mlflow>=3.6"                 # again, a separate environment from the backend
mlflow server --backend-store-uri sqlite:///mlflow.db --port 5000
python backend/06_mlflow.py
```

**A SQL backend store is mandatory.** This is the loud one. If you start MLflow with the default
file-based store, the OTLP endpoint accepts your traces and nothing ever appears. No error, no warning.
`--backend-store-uri sqlite:///mlflow.db` is the fix, and any real SQL database works too.

MLflow needs to know which experiment your traces belong to, passed in the `x-mlflow-experiment-id`
header. Hunting for that id in the UI wastes class time, so `backend/mlflow_experiment.py` creates the
experiment on first run and reuses it afterwards, printing the id it used. It calls MLflow's REST API with
the standard library, so you do not need the mlflow package in the backend environment.

**What to look for.** Traces appear under the Traces tab of your experiment, beside runs and metrics.
MLflow also accepts traces over HTTP only.

**Discussion question.** MLflow started as a tool for tracking model training runs. Traces are a very
different kind of data. What does an experiment tracker get right about traces, and where does the fit
show its seams?

---

## 07 Langtrace

**License** Split. The Langtrace application is AGPL 3.0. The SDKs are Apache 2.0.

**Setup.** For the hosted version, sign up at https://app.langtrace.ai and put the key in
`LANGTRACE_API_KEY`. To self-host, clone https://github.com/Scale3-Labs/langtrace, run `docker compose up`
and point `LANGTRACE_HOST` at your instance. Then `python backend/07_langtrace.py`.

`langtrace.init()` installs its own tracer provider, so this launcher uses `enable_instrumentation()`
rather than `configure_otel_providers()`, the same shape as labs 02 and 05.

**What to look for.** Langtrace leans on prompt versioning and evaluation. Note how much of what you see
is the same OpenTelemetry data you saw in Phoenix, presented differently.

**Discussion question.** Permissive Apache 2.0 for the SDK you embed in your app, copyleft AGPL 3.0 for
the server you run. Who is each licence protecting, and from what?

---

## Troubleshooting

**No traces appear anywhere.** Work through it in order. Is the tool's UI actually reachable in a browser?
Did the launcher print a startup line and stay running? Did you send a chat message, since nothing is
traced until you do? For a quick answer to "is the app producing spans at all", set
`ENABLE_CONSOLE_EXPORTERS=true` in `.env` and restart the launcher. Spans then print to your terminal. If
they print but never reach the UI, the problem is the endpoint or the credentials, not the agent.

**Traces appear but prompts are empty.** `enable_sensitive_data=True` was not applied. Check you started
the launcher file rather than running `uvicorn api:app` directly, which skips all tracing setup.

**Port already in use.** Read the port table above. `lsof -i :8010` on macOS and Linux, or
`netstat -ano | findstr :8010` on Windows, tells you who has it. The usual suspects are a launcher you
forgot to stop and, on macOS, the AirPlay Receiver on port 5000.

**CORS errors in the browser console.** The backend allows exactly `http://localhost:5174`. If Vite moved
to a different port, or you opened the app as `127.0.0.1` instead of `localhost`, the browser blocks the
call. Fix the port rather than allowing every origin.

**The backend is unreachable.** The chat window says so and names the likely cause: no launcher file is
running. Start one. Confirm with http://localhost:8010/health in a browser.

**"model ... not found" from Ollama, even though `ollama list` shows it.** You are talking to a different
Ollama than the one you pulled into. It is common to have two: the Ollama app, and one inside a Docker
container that publishes the same port 11434. Whichever started first owns the port, and the other one's
models are invisible. Ask the port directly rather than trusting the command line:

```bash
curl -s http://127.0.0.1:11434/api/tags | python3 -m json.tool | grep '"name"'
```

That lists the models the lab can actually reach. If your model is missing, either pull it into the server
that answers (`docker exec <container> ollama pull qwen3:4b` for a container) or stop that server so the
other one takes the port.

**The local model refuses to call tools.** You will see either a 400 mentioning tools, or an agent that
answers plausibly but never produces an `execute_tool` span. Small models are the usual cause. Use
`qwen3:4b` or larger, or switch `AI_PROVIDER` to `openrouter` or `foundry` for the lesson on tool choice.

**Azure returns a vague 404.** `AZURE_OPENAI_MODEL` must be your deployment name, not a model id.

**`ModuleNotFoundError: No module named 'pkg_resources'` when running lab 07.** Langtrace uses
`pkg_resources`, which lives in setuptools and was removed in setuptools 81. The pinned `setuptools==80.9.0`
fixes it. If you installed by hand, add that pin.

**`ModuleNotFoundError: No module named 'importlib_metadata'` when running lab 07.** Same story: Langtrace
imports it without declaring it. The pinned `importlib-metadata==8.7.0` fixes it.

**Installing everything into one environment fails.** It will. `arize-phoenix` and `langtrace-python-sdk`
disagree about boto3 and cannot coexist. Keep the servers in their own environments. `requirements.txt`
holds only what the application itself needs.

**Known conflicts on the lab machine.** Docker containers hold ports 8000, 6006, 3000 and 11434, a local
uvicorn also holds 8000, another Vite project holds 5173, and macOS ControlCenter holds 5000. The lab works
around all of these: the backend uses 8010 and Vite uses 5174. Phoenix on 6006 is a container the lab can
use as it is. If you later run Langfuse or Opik, they will collide with the Twenty CRM on 3000 and the
other Vite project on 5173, so stop those first. `docker ps` and `lsof -i :3000` show you what is running.
