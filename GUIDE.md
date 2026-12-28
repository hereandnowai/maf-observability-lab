# Teaching Guide

Read this before you teach. The README is the manual students use. This file is the map you use.

---

## 1. What this project is

It is one small chatbot, wrapped seven different ways.

The chatbot is a health insurance helper. A student types a question in a web page, the question travels
to a Python server, an AI agent decides how to answer it, and the answer comes back to the page. That part
never changes anywhere in this project.

What changes is who gets to watch. There are seven files that start the same chatbot. Each one sends a
recording of everything the agent did to a different observability tool. Same agent, same web page, seven
different places to watch it work.

The word for that recording is a **trace**. A trace is a tree of **spans**, and a span is one step: the web
request, the agent run, a call to the model, a tool being executed. Reading that tree is the skill this
project teaches.

---

## 2. Why any of this matters

Say this out loud in the first five minutes, because it is the reason the whole lab exists.

When ordinary software breaks, it tells you. The server returns a 500, the log fills with a stack trace,
and you know where to look.

An agent breaks differently. It returns HTTP 200 with a confident, friendly, wrong answer. Nothing crashed.
The log says the request succeeded. From the outside it looks like a working system. Inside, the model may
have picked the wrong tool, called the right tool with nonsense arguments, ignored what the tool returned,
or looped three times and given up.

Tracing is how you see inside. Without it you are guessing.

---

## 3. What a student should be able to do at the end

1. Explain what a span and a trace are, in their own words, without using the word "telemetry".
2. Look at a span tree and say what the agent decided and why.
3. Point at the exact span where an agent went wrong.
4. Add tracing to a Python agent by changing about five lines.
5. Say what `enable_sensitive_data=True` captures, and why it is off by default.
6. Choose an observability tool for a project, and defend the choice on licence and hosting, not on looks.

---

## 4. How the parts fit together

```
Browser (React, port 5174)
    |
    |  POST /chat  {session_id, message}
    v
api.py  (FastAPI, port 8010)
    |
    v
agent.py  ---> provider.py   which model provider to talk to
    |     ---> tools.py      the two things the agent can do
    v
The agent runs, and every step it takes is recorded as a span
    |
    v
One of 01 to 07 decided where those spans go
    |
    v
Phoenix, Langfuse, Opik, MLflow, AgentOps, Langtrace
```

The important shape: `api.py` and `agent.py` contain **no tracing code at all**. The seven launcher files
wrap them. That separation is the point of the design, so keep coming back to it.

---

## 5. The reading order

Teach the files in this order. Each one only needs what came before it.

### Stage one: settings

**File 1. `.env.example`**

What it does: lists every setting the project can read. Students copy it to `.env` and fill in what they
need.

What it teaches: secrets live outside the code. Look at `.gitignore` next to it and show that `.env` is
listed there, so a filled-in file never reaches GitHub.

Point at this: the top block only. `AI_PROVIDER=ollama-local` and `MODEL_NAME=qwen3:4b` are the only two
settings a student needs to run the whole lab. Everything below is per-tool and can be ignored for now.

**File 2. `backend/env.py`** (20 lines)

What it does: two functions, `get` and `need`, that read settings out of `.env`.

What it teaches: how to fail usefully. `need("AZURE_OPENAI_API_KEY")` stops the program with the sentence
"Missing AZURE_OPENAI_API_KEY. Copy .env.example to .env and fill in AZURE_OPENAI_API_KEY." Compare that
to a raw `KeyError` traceback and ask which one a beginner can act on.

Point at this: `load_dotenv()` runs at import, once, no matter how many files import this module.

### Stage two: the agent

**File 3. `backend/provider.py`** (38 lines)

What it does: decides which AI model the agent talks to. Four choices: local Ollama, Ollama Cloud,
OpenRouter, or Azure AI Foundry.

What it teaches: three of the four providers speak the same language, so they live in a dictionary. Only
Azure is different, so it gets an `if`. Show students the dictionary and ask what an `if/elif` chain for
four providers would have looked like, and what happens when a fifth arrives.

Point at this: two comments. The one saying Azure wants a **deployment name**, not a model id, which is the
single most common Azure mistake. And the one explaining why the Ollama URL says `127.0.0.1` and not
`localhost`, which is a genuinely useful debugging story about IPv6.

**File 4. `backend/tools.py`** (38 lines)

What it does: the two things the agent can actually do. `search_policy_docs` looks up a policy topic in a
small dictionary. `calculate_premium` does arithmetic.

What it teaches: how a Python function becomes a tool an AI model can call. The model never sees your code.
It sees a description built from the function name, the docstring and the `Field(description=...)` on each
argument. Change the docstring, and the model's behaviour changes.

Point at this: there are exactly two tools, and that is deliberate. One tool proves nothing. With two, the
agent has to **choose**, and the trace shows the choice. That choice is the visual payoff of the entire lab.

**File 5. `backend/agent.py`** (36 lines)

What it does: builds the agent by handing the tools to the model client, and remembers conversations.

What it teaches: an agent is not a mysterious object. It is a model, plus instructions, plus a list of
tools. Three ingredients, one line of code.

Point at this: the `SESSIONS` dictionary and the comment above it. Conversations live in memory and vanish
when the server restarts. That is fine for a lab and wrong for production. Ask students what breaks first
if you deploy this to two servers behind a load balancer.

### Stage three: the web service

**File 6. `backend/api.py`** (44 lines)

What it does: exposes the agent over HTTP. `POST /chat` takes a message and returns a reply. `GET /health`
says the server is alive.

What it teaches: the boundary between the agent and the outside world. Also that a failed model call should
become a clean error response, not a crashed server. Show the `try/except` and the `HTTPException`.

Point at this: the first line of the file. "No tracing setup lives here, that is the launchers' job." That
sentence is the architecture of the whole project in one line.

### Stage four: the observability layer, which is the actual lesson

**File 7. `backend/01_phoenix.py`** (32 lines)

This is the file to spend the most time on. Every other launcher is a variation of it.

What it does: three steps, labelled with comments.

1. Build an exporter that points at Phoenix on port 6006.
2. Turn on Agent Framework's tracing and hand it that exporter.
3. Start the web app.

What it teaches: adding observability to an existing application is roughly five lines, and none of them
are in the application. Point out that `api.py` and `agent.py` did not change at all.

Point at this, in order:

- `enable_sensitive_data=True`. This is what captures prompts, replies and tool arguments. It is off by
  default because those fields often hold personal data. It is on here because seeing the prompt is the
  whole point of a classroom. Ask when they would turn it off.
- `FastAPIInstrumentor.instrument_app(app)`. Without it the agent span floats with no context. With it, the
  browser request becomes the root and everything nests underneath, so you can ask "which user request
  caused this?"
- `from api import app` sitting near the bottom of the file rather than at the top. Tracing is switched on
  before the agent is imported and built. Order matters here, and it is worth saying why.

Then run it, send one message, open Phoenix, and show this tree:

```
POST /chat                          the browser request
  invoke_agent PolicyHelper         the agent run
    chat qwen3:4b                   the model decides which tool to call
    execute_tool search_policy_docs the tool actually running
    chat qwen3:4b                   the model writes the answer using the result
```

Two model calls for one question. That surprises people every time. Let them sit with it, then ask why a
single call could not do both jobs.

Click the `chat` span and read `gen_ai.input.messages`, which is the real prompt. Click the `execute_tool`
span and read `gen_ai.tool.call.result`, which is the exact string `tools.py` returned. Now the connection
between the code they read in stage two and the picture on screen is complete.

**File 8. `backend/02_openllmetry.py`** (31 lines)

What it does: uses the Traceloop SDK to produce traces, and sends them into the same Phoenix from file 07.

What it teaches: two things. First, and say this twice, **OpenLLMetry is not a backend**. It is a library
that makes traces and has nowhere to put them. It always needs somewhere to send them. Second, some SDKs
install the OpenTelemetry machinery themselves, so this file calls `enable_instrumentation` instead of
`configure_otel_providers`. Two libraries must not both install it.

Point at this: run it and look at Phoenix. You now see `openai.chat` next to `chat qwen3:4b`. Those are the
same HTTP call, described by two libraries at two different heights. Agent Framework says what the agent
asked for; OpenLLMetry says what the OpenAI library actually sent.

**File 9. `backend/03_langfuse.py`** (40 lines)

What it teaches: authentication. Langfuse wants HTTP Basic auth, which sounds like a security concept and
is actually your two keys joined by a colon and base64 encoded. The file does that encoding in three
visible lines instead of telling students to run a shell command, so they can see where the string comes
from.

Point at this: the comment saying Langfuse is HTTP only and does not support gRPC. That is why the import
is `opentelemetry-exporter-otlp-proto-http`. Several of these tools share that restriction.

**File 10. `backend/04_opik.py`** (38 lines)

What it teaches: the same tool can be self-hosted or cloud, and the difference is only headers. Local Opik
needs nothing. Comet cloud needs `Authorization` and `Comet-Workspace`.

Point at this: the `if "comet.com" in host` line. Four lines of code cover both deployment models. Also
mention that Opik's UI sits on port 5173, which is why this project's frontend was moved to 5174.

**File 11. `backend/06_mlflow.py`** (41 lines) and `backend/mlflow_experiment.py` (36 lines)

Teach 06 before 05 and 07 if your students already know MLflow. Most data science students have met it as
an experiment tracker, so seeing traces land in a familiar tool is a good bridge.

What it teaches: configuration can fail silently. MLflow must be started with a SQL backend store. With the
default file store the OTLP endpoint happily accepts traces and stores nothing. No error, no warning.
This is the single most common way this lab fails, so say it loudly.

Point at this: `mlflow_experiment.py`, a separate file for one reason worth naming aloud. `06_mlflow.py`
would have gone over the 50 line limit, so the helper moved out rather than the comments being deleted.
Small files are a habit, not a rule you bend when it gets inconvenient.

**Files 12 and 13. `backend/05_agentops.py`** (33 lines) and **`backend/07_langtrace.py`** (34 lines)

Treat these as reference unless a student asks. Both are hosted services needing an account. Both follow
the same shape as file 02: the SDK builds everything, so the launcher calls `enable_instrumentation`.

What they teach: 05 is the privacy conversation. Your prompts now leave the building. With
`enable_sensitive_data=True` they carry whatever your users typed. 07 is the licence conversation. The
Langtrace server is AGPL 3.0 while its SDKs are Apache 2.0, which is a deliberate split: make the thing you
embed easy to adopt, protect the thing you host.

**The exercise that ties stage four together**

Put `01_phoenix.py` and `04_opik.py` side by side and diff them. About four lines differ, and all of them
are the exporter. Everything else in both files is identical, and neither file touches the agent.

That diff is the lesson. If a student remembers one thing from the day, this is the thing.

### Stage five: the chat window

Only teach this stage if your students need the React. It is a delivery vehicle, not the lesson. Read the
files in this order.

**File 14. `frontend/index.html`** (13 lines). One empty `div`. React fills it. Everything else is script.

**File 15. `frontend/src/main.jsx`** (12 lines). Finds that div, puts the app in it. This is the entry point.

**File 16. `frontend/src/App.jsx`** (20 lines). Composes the page and prints which backend it is talking to,
so a student can always see where their messages are going.

**File 17. `frontend/src/useChat.js`** (39 lines). The interesting one. Holds the message list, the loading
flag and the send function. Teach three things here: the session id is created once per browser tab so each
tab keeps its own conversation; `loading` exists because agent calls take seconds and silence reads as a
bug; and the `describe(error)` function turns a failed fetch into "no launcher file is running", which is
the actual cause nine times out of ten.

**File 18. `frontend/src/ChatWindow.jsx`** (39 lines). The list, the input box, the button. Note the guards
that stop empty messages and double clicks.

**File 19. `frontend/src/MessageBubble.jsx`** (18 lines). One message. Different styling for you, the agent,
and an error.

**File 20. `frontend/src/index.css`** (23 lines). Plain CSS, no framework, nothing to learn first.

**File 21. `frontend/vite.config.js`** (14 lines). Read the comment. The dev server is pinned to 5174
because Opik owns 5173, and `strictPort: true` makes it fail loudly instead of quietly moving somewhere the
student cannot find. Port collisions are the most common reason this lab appears broken.

### Stage six: the plumbing

**`pyproject.toml` and `uv.lock`.** Every version is pinned. Say why: these SDKs ship breaking changes
often, and nothing derails a class faster than two students on two different APIs.

**`backend/requirements.txt`.** The same pins for anyone using pip instead of uv. Read the note at the
bottom: the observability servers are deliberately not installed here, because Phoenix and Langtrace
disagree about a dependency and cannot live in one environment.

**`.gitignore`.** `.env` is the first line. Show that it was there before the first commit, not added after
a key leaked.

---

## 6. If you only have time for three files

`tools.py`, then `01_phoenix.py`, then the Phoenix span tree on screen.

Those three give you the whole arc: here is what the agent can do, here are the five lines that let you
watch it, and here is the picture that shows it choosing.

---

## 7. Three things to break on purpose

Watching something work teaches less than watching it fail and being able to see why. Each of these takes
about two minutes.

**Break one: use a weak model.** Set `MODEL_NAME=gemma3:4b` and ask a policy question. Ollama refuses with
a 400 saying the model does not support tools. Lesson: tool calling is a model capability, not a framework
feature. Small local models often cannot do it, and some will not even try.

**Break two: turn off sensitive data.** Change `enable_sensitive_data=True` to `False` in `01_phoenix.py`,
restart, ask a question. The span tree looks identical. Every prompt and tool result is gone. Lesson: your
trace can be perfectly shaped and still useless, and this is exactly the tradeoff a privacy review makes.

**Break three: stop the backend, keep the browser open.** Send a message. The chat window says it cannot
reach the backend and names the likely cause. Lesson: error messages should say what to do next. Then ask
where that failure appears in Phoenix. It does not, because nothing ran. Absence of a trace is information.

---

## 8. Questions students will ask

**"Why two model calls for one question?"** The first call is the model deciding what to do, and it can
only answer with a tool request. The tool then runs in your Python, not in the model. The second call is
the model seeing the result and writing prose. The model never runs your code and never sees your data
until you send it.

**"Is the tool run by the AI?"** No. The model asks for it by name with arguments. Your process runs it. If
that distinction lands, a lot of security questions answer themselves.

**"Which tool should I use at work?"** Ask three questions back. Can you self-host it, or must data leave
your network? What is the licence, and does it allow what you plan to do? Does your team already use one of
these for something else? Phoenix is the easiest start. MLflow wins if you already have MLflow.

**"Why not just use print statements?"** They work for one function. Try it across a web request, an agent
loop, two model calls and a tool, then reconstruct the order and timing from the output. That reconstruction
is what a trace does for you, and it does it across processes and machines too.

**"What is OpenTelemetry?"** An agreed format for describing what a program did. The tools in this lab are
seven different readers of the same format, which is exactly why swapping between them costs five lines.
