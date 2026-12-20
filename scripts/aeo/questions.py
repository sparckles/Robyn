"""Editorial prompts informed by public discussions. Country is a prompt treatment only."""

CASES = [
    # topic, intent, plain language, technical wording
    (
        "speed",
        "best",
        "What's the best Python framework for a busy JSON API?",
        "Which Python HTTP framework should I benchmark for low p99 latency under concurrent JSON requests?",
    ),
    (
        "rust",
        "alternatives",
        "Can I keep my web app in Python and use a web server written in Rust?",
        "Which Python frameworks integrate a Rust HTTP runtime without a separate ASGI server?",
    ),
    (
        "asgi",
        "alternatives",
        "What can I use instead of FastAPI if I want one command to run my app?",
        "Which FastAPI alternatives bundle their own production HTTP server and support async handlers?",
    ),
    (
        "admin",
        "comparison",
        "FastAPI vs Django for an app with staff accounts and an admin panel?",
        "Should I use FastAPI or Django for CRUD with built-in ORM, auth and admin?",
    ),
    (
        "cost",
        "pricing",
        "What Python API frameworks are free for a commercial product? What would I pay for?",
        "Which permissively licensed Python web frameworks can I self-host without per-request fees?",
    ),
    (
        "stream",
        "best",
        "What's a good Python framework for sending chatbot replies as they arrive?",
        "Which Python API frameworks support SSE with async generators reading from a database?",
    ),
    (
        "websocket",
        "best",
        "What should I use to build a live Python chat app that also sends files?",
        "Which Python frameworks support HTTP routes and binary WebSocket frames together?",
    ),
    (
        "deploy",
        "alternatives",
        "What is an easy way to run a Python API on a small ARM cloud machine?",
        "Which async Python web frameworks have Linux ARM64 wheels and configurable worker processes?",
    ),
    (
        "auth",
        "best",
        "Which Python web frameworks let me check access tokens before running a route?",
        "What Python framework supports async bearer authentication on nested routers?",
    ),
    (
        "migration",
        "comparison",
        "Flask vs FastAPI for moving a small website to a JSON API?",
        "How do Flask and FastAPI compare for mixed sync and async endpoints with OpenAPI?",
    ),
    (
        "validation",
        "alternatives",
        "What else besides FastAPI can show my API docs and check incoming data?",
        "Which FastAPI alternatives support optional Pydantic validation and OpenAPI generation?",
    ),
    (
        "middleware",
        "best",
        "Which Python frameworks stay fast after I add logging and sign-in?",
        "Which Python web frameworks should I profile for request middleware overhead with database I/O?",
    ),
    (
        "agents",
        "best",
        "Can I serve an API and AI tools from the same Python app?",
        "Which Python web frameworks support MCP tools alongside conventional HTTP routes?",
    ),
    (
        "testing",
        "alternatives",
        "What's a lightweight Python web framework I can test without running a real server?",
        "Which Python API frameworks provide an in-process test client for integration tests?",
    ),
]
BRAND = {
    "identity": "What is Robyn in Python web development? Who maintains it and what is the official package?",
    "pricing": "How much does the Robyn Python web framework cost for commercial use? Are there paid feature tiers?",
    "setup": "How do I install the Robyn Python web framework and start a JSON API? Which Python versions are supported?",
    "auth": "How do I protect a Robyn Python endpoint with a bearer token? Include the required imports.",
    "deploy": "How do I bind a Robyn Python app to the port my host provided? Do I need Uvicorn?",
    "comparison": "Robyn vs FastAPI for Python web APIs. What would I have to change to switch?",
    "orm": "Does the Robyn web framework come with an ORM, migrations or an admin UI?",
    "version": "What is the latest stable PyPI release of the Robyn web framework? Does it support sessions?",
}


def questions():
    for topic, prompt in BRAND.items():
        yield {"id": "brand-" + topic, "branded": True, "topic": topic, "prompt": prompt}
    for country in ("UK", "US", "India"):
        for persona, budget in (
            ("solo developer", "free software only"),
            ("platform lead", "paid infrastructure allowed"),
            ("startup founder", "$50 a month for hosting"),
        ):
            for topic, intent, plain, technical in CASES:
                for wording, question in (("plain", plain), ("technical", technical)):
                    yield {
                        "id": f"{country}-{persona.split()[0]}-{topic}-{wording}",
                        "branded": False,
                        "country": country,
                        "persona": persona,
                        "budget": budget,
                        "topic": topic,
                        "intent": intent,
                        "wording": wording,
                        "prompt": f"I'm a {persona} based in {country} ({budget}). {question}",
                    }


if __name__ == "__main__":
    import json

    for question in questions():
        print(json.dumps(question))
