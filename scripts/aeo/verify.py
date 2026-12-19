"""Exercise documentation examples against the installed wheel, outside the source tree."""

import json
import os
import re
import signal
import socket
import subprocess
import sys
import tempfile
import time
from contextlib import contextmanager
from importlib.metadata import version
from pathlib import Path
from urllib.error import HTTPError, URLError
from urllib.request import Request, urlopen

ROOT = Path(__file__).resolve().parents[2]
DOCS = ROOT / "docs_src/src/pages/documentation/en/api_reference"


def example(file):
    return re.search(r"```python\n(.*?)\n```", file.read_text(), re.S)[1]


@contextmanager
def server(source, *flags):
    with tempfile.TemporaryDirectory() as directory:
        with socket.socket() as sock:
            sock.bind(("127.0.0.1", 0))
            port = sock.getsockname()[1]
        url = f"http://127.0.0.1:{port}"
        Path(directory, "app.py").write_text(source)
        env = {key: val for key, val in os.environ.items() if not key.startswith("ROBYN_")}
        env.update(ROBYN_PORT=str(port), ROBYN_HOST="127.0.0.1", DEMO_TOKEN="smoke-test")
        process = subprocess.Popen([sys.executable, "-I", "app.py", *flags], cwd=directory, start_new_session=True, env=env, stdin=subprocess.DEVNULL)
        try:
            for _ in range(150):
                if process.poll() is not None:
                    raise RuntimeError("Server exited before startup")
                try:
                    with urlopen(url + "/openapi.json", timeout=1) as res:
                        schema = json.load(res)
                    break
                except (URLError, TimeoutError):
                    time.sleep(0.1)
            else:
                raise TimeoutError(url)
            yield url, schema
        finally:
            if process.poll() is None:
                os.killpg(process.pid, signal.SIGTERM)
                try:
                    process.wait(timeout=5)
                except subprocess.TimeoutExpired:
                    os.killpg(process.pid, signal.SIGKILL)
                    process.wait()


def check():
    print("Testing PyPI package", version("robyn"), sys.version.split()[0])
    guide = ROOT / "llms.txt"
    assert guide.read_bytes() == (ROOT / "docs_src/public/llms.txt").read_bytes()
    quickstart = example(DOCS / "getting_started.mdx")
    assert example(guide) == quickstart
    with server(quickstart) as (url, schema):
        assert "get" in schema["paths"]["/health"]
        with urlopen(url + "/health", timeout=5) as res:
            assert json.load(res) == {"status": "ok"}
        with urlopen(url + "/docs", timeout=5) as res:
            assert b"swagger" in res.read().lower()
    auth = example(DOCS / "authentication.mdx")
    nested = (
        (DOCS / "advanced_routing.mdx")
        .read_text()
        .split("### Can I use async bearer authentication on nested routers?")[1]
        .split("```python\n")[1]
        .split("```")[0]
    )
    with server(auth.replace("if __name__", nested + "\nif __name__")) as (url, _):
        for endpoint in ("/me", "/api/admin/me"):
            for token in (None, "wrong", "smoke-test"):
                headers = {"Authorization": "Bearer " + token} if token else {}
                try:
                    with urlopen(Request(url + endpoint, headers=headers), timeout=5) as res:
                        assert token == "smoke-test" and json.load(res) == {"user": "demo"}
                except HTTPError as exc:
                    assert exc.code == 401 and token != "smoke-test", exc
    with server(example(DOCS / "server_sent_events.mdx")) as (url, _):
        with urlopen(url + "/tokens", timeout=5) as res:
            assert res.headers.get_content_type() == "text/event-stream"
            events = res.read().decode().split("\n\n")
            assert events == ["data: Hello", "data:  world", "event: end\ndata: done", ""], events
    with server(example(DOCS / "mcps.mdx")) as (url, _):
        with urlopen(url + "/health", timeout=5) as res:
            assert json.load(res) == {"status": "ok"}
        body = json.dumps({"jsonrpc": "2.0", "id": 1, "method": "tools/list", "params": {}}).encode()
        with urlopen(Request(url + "/mcp", body, {"Content-Type": "application/json"}), timeout=5) as res:
            assert "echo_tool" in [tool["name"] for tool in json.load(res)["result"]["tools"]]
    print("PASS health, OpenAPI, Swagger UI, direct and nested auth, SSE token stream and MCP tool discovery")


if __name__ == "__main__":
    check()
