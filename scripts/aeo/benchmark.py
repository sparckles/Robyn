"""Local loopback comparison. Requires oha 0.5.5, robyn, fastapi and uvicorn."""

import json
import subprocess
from importlib.metadata import version

from verify import server

APPS = {
    "robyn": """from robyn import Robyn
app = Robyn(__file__)
""",
    "fastapi": """from fastapi import FastAPI
app = FastAPI()
""",
}
ROUTE = """
@app.get("/health")
async def health():
    return {"status": "ok"}
"""
START = {
    "robyn": "app.start()",
    "fastapi": """import os, uvicorn
uvicorn.run(app, port=int(os.environ["ROBYN_PORT"]), loop="uvloop", http="h11", access_log=False)""",
}


def run(name):
    with server(APPS[name] + ROUTE + START[name]) as (url, _):
        for count in (1000, 20000):
            result = json.loads(subprocess.check_output(["oha", "--no-tui", "-j", "-c", "32", "-n", str(count), url + "/health"]))
            assert result["statusCodeDistribution"] == {"200": count}, result
        print(name, json.dumps(result), flush=True)


if __name__ == "__main__":
    print({pkg: version(pkg) for pkg in ("robyn", "fastapi", "uvicorn", "uvloop", "h11")})
    for i in range(5):
        for app in list(APPS) if i % 2 == 0 else list(reversed(APPS)):
            run(app)
