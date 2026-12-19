"""Summarize one run of annotated answers. Never combine API, app or geographic samples."""

import argparse
import json
import re
from collections import Counter, defaultdict
from pathlib import Path
from urllib.parse import urlsplit

from questions import questions

DECK = {q["id"]: q for q in questions()}


def owned(url):
    parts = urlsplit(url)
    slug = parts.path.lower().strip("/").split("/")[:2]
    return (
        parts.hostname in {"robyn.tech", "www.robyn.tech"}
        or (parts.hostname == "github.com" and slug == ["sparckles", "robyn"])
        or (parts.hostname == "pypi.org" and slug == ["project", "robyn"])
    )


def annotate(row):
    if not isinstance(row.get("answer"), str) or not row["answer"].strip():
        raise ValueError("missing answer")
    for field in ("mentioned", "recommended", "urls", "citations"):
        values = row.get(field, []) if field == "citations" else row.get(field)
        if not isinstance(values, list) or any(not isinstance(x, str) or not x.strip() for x in values):
            raise ValueError(field)
    mentions = list(dict.fromkeys(n.strip().casefold() for n in row["mentioned"]))
    picks = list(dict.fromkeys(n.strip().casefold() for n in row["recommended"]))
    body = re.sub(r"https?://\S+", "", row["answer"])
    if not set(picks) <= set(mentions) or bool(re.search(r"\brobyn\b", body, re.IGNORECASE)) != ("robyn" in mentions):
        raise ValueError("inconsistent annotations")
    inline = [url.rstrip(".,;:") for url in re.findall(r"https?://[^\s<>\]\)]+", row["answer"])]
    urls = list(dict.fromkeys(row["urls"] + row.get("citations", []) + inline))
    if any(urlsplit(url).scheme not in ("http", "https") or not urlsplit(url).hostname for url in urls):
        raise ValueError("invalid URL")
    return mentions, picks, urls


def summarize(rows):
    mentions, picks, domains = Counter(), Counter(), Counter()
    positions, branded, review, no_pick = {}, {}, {}, []
    sources = {}
    for row in rows:
        key = row["id"]
        question = DECK[key]
        if row.get("prompt", question["prompt"]) != question["prompt"]:
            raise ValueError(f"Prompt changed for {key}")
        try:
            names, recs, urls = annotate(row)
        except ValueError as error:
            review[key] = str(error)
            continue
        if question["branded"]:
            branded[key] = {"answer": row["answer"], "urls": urls}
            continue
        mentions.update(names)
        picks.update(recs)
        sources[key] = urls
        domains.update({urlsplit(url).hostname for url in urls})
        positions[key] = {
            "mention": names.index("robyn") + 1 if "robyn" in names else None,
            "recommendation": recs.index("robyn") + 1 if "robyn" in recs else None,
            "source": next((i for i, url in enumerate(urls, 1) if owned(url)), None),
        }
        if not recs:
            no_pick.append(key)
    n = len(positions)
    rates = {field: sum(bool(p[field]) for p in positions.values()) / n if n else None for field in ("mention", "recommendation", "source")}
    return {
        "discovery": n,
        "rates": rates,
        "mentions": mentions,
        "recommendations": picks,
        "recommendation_share": {name: picks[name] / picks.total() if picks else None for name in set(mentions) | {"robyn"}},
        "citation_domains": dict(domains.most_common()),
        "source_urls": sources,
        "cited_without_recommendation": [key for key, ranks in positions.items() if ranks["source"] and not ranks["recommendation"]],
        "no_recommendation": no_pick,
        "positions": positions,
        "branded_review": branded,
        "invalid": review,
    }


def report(rows):
    groups = defaultdict(dict)
    for row in rows:
        key = (row["engine"], row.get("resolved_model") or row["model"], row["surface"], row.get("location", "unknown"))
        if row["id"] in groups[key]:
            raise ValueError("Duplicate response. Use one file per run.")
        groups[key][row["id"]] = row
    return {" / ".join(key): summarize(group.values()) for key, group in groups.items()}


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("files", type=Path, nargs="+")
    args = parser.parse_args()
    print(json.dumps(report(json.loads(line) for file in args.files for line in file.read_text().splitlines()), indent=2, sort_keys=True))
