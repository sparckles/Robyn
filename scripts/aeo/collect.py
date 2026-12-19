"""Collect one API sample per question. Resume by reusing the same output path."""

import argparse
import json
import os
import time
from pathlib import Path
from urllib.error import HTTPError
from urllib.request import Request, urlopen

from questions import questions

ENDPOINTS = {
    "Claude": ("ANTHROPIC_API_KEY", "https://api.anthropic.com/v1/messages"),
    "OpenAI": ("OPENAI_API_KEY", "https://api.openai.com/v1/chat/completions"),
    "Gemini": ("GEMINI_API_KEY", "https://generativelanguage.googleapis.com/v1beta/openai/chat/completions"),
    "Perplexity": ("PERPLEXITY_API_KEY", "https://api.perplexity.ai/chat/completions"),
}
FORMAT = """Answer in 85 words or fewer. Return only a JSON object with keys "answer" (text),
"mentioned" (array of framework names in order of first mention), "recommended" (ranked subset
you genuinely recommend, empty if none), "urls" (array of source URLs you cite, empty if none).
Do not invent URLs. Use short project names."""


def request_for(engine, model, prompt):
    key, url = ENDPOINTS[engine]
    if not os.getenv(key):
        raise SystemExit(f"Missing {key}")
    headers = {"Content-Type": "application/json"}
    body = {"model": model, "messages": [{"role": "user", "content": prompt}]}
    if engine == "Claude":
        headers.update({"x-api-key": os.environ[key], "anthropic-version": "2023-06-01"})
        body.update(system=FORMAT, max_tokens=450)
    else:
        headers["Authorization"] = "Bearer " + os.environ[key]
        body["messages"].insert(0, {"role": "system", "content": FORMAT})
        body["max_completion_tokens" if engine == "OpenAI" else "max_tokens"] = 600
    return Request(url, json.dumps(body).encode(), headers=headers)


def unpack(engine, data):
    raw = data["content"][0]["text"] if engine == "Claude" else data["choices"][0]["message"]["content"]
    if not isinstance(raw, str):
        raise TypeError("Expected text in the provider response")
    result = json.loads(raw.strip().removeprefix("```json").removesuffix("```"))
    return {
        "raw": raw,
        "answer": result["answer"],
        "mentioned": result["mentioned"],
        "recommended": result["recommended"],
        "urls": result["urls"],
        "citations": data.get("citations", []),
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("output", type=Path)
    parser.add_argument("--engine", required=True, choices=ENDPOINTS)
    parser.add_argument("--model", required=True)
    parser.add_argument("--limit", required=True, type=int, choices=range(1, 261), metavar="1..260")
    args = parser.parse_args()
    completed = set()
    if args.output.exists():
        for line in args.output.read_text().splitlines():
            row = json.loads(line)
            if (row["engine"], row["model"], row["surface"]) != (args.engine, args.model, "api"):
                raise SystemExit("Use a separate output file for each engine and model")
            completed.add(row["id"])
    args.output.parent.mkdir(parents=True, exist_ok=True)
    with args.output.open("a") as file:
        for q in list(questions())[: args.limit]:
            if q["id"] in completed:
                continue
            request = request_for(args.engine, args.model, q["prompt"])
            try:
                with urlopen(request, timeout=60) as response:
                    data = json.load(response)
            except HTTPError as error:
                raise SystemExit(f"{q['id']}: {args.engine} returned HTTP {error.code}. Stopping the batch.") from None
            row = {
                **q,
                "engine": args.engine,
                "model": args.model,
                "resolved_model": data.get("model") if isinstance(data, dict) else None,
                "surface": "api",
                "time": time.strftime("%Y-%m-%dT%H:%M:%S+00:00", time.gmtime()),
            }
            try:
                row.update(unpack(args.engine, data))
            except (KeyError, IndexError, ValueError, TypeError):
                # Preserve nonconforming responses for manual annotation. Never count them as misses.
                row.update(unparsed=data)
            print(json.dumps(row), file=file, flush=True)
            print(row["id"], "review" if "unparsed" in row else "ok", flush=True)
            time.sleep(1)


if __name__ == "__main__":
    main()
