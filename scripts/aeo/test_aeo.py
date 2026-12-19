import json
import unittest
from unittest.mock import patch

from collect import ENDPOINTS, request_for, unpack
from report import DECK, report, summarize


def sample(key, names, recommendations, urls):
    return {
        "id": key,
        "engine": "test",
        "surface": "api",
        "model": "fixture",
        "answer": " or ".join(names) or "It depends.",
        "mentioned": names,
        "recommended": recommendations,
        "urls": urls,
    }


class VisibilityTests(unittest.TestCase):
    def test_deck(self):
        self.assertEqual(len(DECK), 260)
        self.assertEqual(len({q["prompt"] for q in DECK.values()}), 260)
        for q in DECK.values():
            self.assertEqual(q["branded"], "robyn" in q["prompt"].lower())

    def test_separate_signals(self):
        stats = summarize(
            [
                sample("brand-setup", ["Robyn"], ["Robyn"], []),
                sample("UK-solo-cost-plain", ["Other", "Robyn"], ["Other"], ["https://robyn.tech/"]),
                sample("US-solo-rust-plain", ["Robyn", "New"], ["Robyn", "New"], ["https://github.com/sparckles/robyn-fork"]),
                sample("UK-solo-rust-plain", [], [], []),
            ]
        )
        self.assertEqual(stats["discovery"], 3)
        self.assertEqual(stats["rates"], {"mention": 2 / 3, "recommendation": 1 / 3, "source": 1 / 3})
        self.assertEqual(stats["positions"]["UK-solo-cost-plain"], {"mention": 2, "recommendation": None, "source": 1})
        self.assertEqual(stats["recommendation_share"]["new"], 1 / 3)
        self.assertEqual(stats["no_recommendation"], ["UK-solo-rust-plain"])
        self.assertIn("brand-setup", stats["branded_review"])

    def test_cited_without_recommendation(self):
        row = sample("US-solo-rust-plain", [], [], [])
        row["answer"] = "Read [the docs](https://robyn.tech/documentation/en)."
        stats = summarize([row])
        self.assertEqual(stats["cited_without_recommendation"], [row["id"]])
        self.assertEqual(stats["rates"], {"mention": 0, "recommendation": 0, "source": 1})
        self.assertIsNone(stats["recommendation_share"]["robyn"])

    def test_bad_annotation_and_separate_surfaces(self):
        row = sample("UK-solo-rust-plain", [], ["Robyn"], [])
        self.assertIsNone(summarize([row])["rates"]["mention"])
        self.assertEqual(len(report([row, dict(row, surface="app")])), 2)
        with self.assertRaises(ValueError):
            report([row, row])

    def test_adapters_offline(self):
        raw = json.dumps({"answer": "It depends.", "mentioned": [], "recommended": [], "urls": []})
        for engine, (key, url) in ENDPOINTS.items():
            with patch.dict("os.environ", {key: "test"}):
                request = request_for(engine, "fixture", "Which framework?")
            self.assertEqual(request.full_url, url)
            self.assertNotIn("robyn", request.data.decode().lower())
            data = {"content": [{"text": raw}]} if engine == "Claude" else {"choices": [{"message": {"content": raw}}]}
            self.assertEqual(unpack(engine, data)["answer"], "It depends.")
