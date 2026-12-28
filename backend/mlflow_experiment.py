"""Finds or creates the MLflow experiment for lab 06, so you are not hunting for an id in the UI.

Talks to MLflow's REST API with the standard library, so the heavy mlflow package does
not need to be installed here. The MLflow server itself runs in its own terminal.
"""

import json
import urllib.error
import urllib.parse
import urllib.request


def _read(url: str, body: dict[str, str] | None = None) -> dict:
    """Send one request to the MLflow server and return the decoded JSON reply."""
    data = json.dumps(body).encode() if body else None  # sending a body makes this a POST
    request = urllib.request.Request(url, data=data, headers={"Content-Type": "application/json"})
    with urllib.request.urlopen(request, timeout=10) as reply:
        return json.loads(reply.read())


def experiment_id(server: str, name: str) -> str:
    """Return this experiment's id, creating the experiment the first time you run the lab."""
    try:
        created = _read(f"{server}/api/2.0/mlflow/experiments/create", {"name": name})
        print(f"[mlflow] created experiment '{name}', id {created['experiment_id']}")
        return str(created["experiment_id"])
    except urllib.error.HTTPError as error:
        if error.code != 400:  # 400 means it already exists, anything else is a real problem
            hint = "On macOS, port 5000 is often the AirPlay Receiver rather than MLflow."
            raise SystemExit(f"MLflow at {server} refused the request ({error}). {hint}") from error
    except urllib.error.URLError as error:
        raise SystemExit(f"Cannot reach MLflow at {server}. Start the server first, see README.md.") from error
    query = urllib.parse.urlencode({"experiment_name": name})
    found = _read(f"{server}/api/2.0/mlflow/experiments/get-by-name?{query}")["experiment"]
    print(f"[mlflow] using existing experiment '{name}', id {found['experiment_id']}")
    return str(found["experiment_id"])
