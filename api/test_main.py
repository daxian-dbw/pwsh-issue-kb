import asyncio
import json
import unittest
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import patch

from scripts.retrieval import SearchResult
from api.main import health, ready, search, stats


class FakeEngine:
    def __init__(self):
        self.records = [
            {"record_id": "PS-1-1", "issue_number": 1},
            {"record_id": "PS-2-1", "issue_number": 2},
        ]
        self.vectors_path = "/tmp/vectors.npz"

    def search(self, query, mode="global_rerank", top_k=5):
        return [
            SearchResult(
                score=1.0,
                record={
                    "record_id": "PS-1-1",
                    "issue_number": 1,
                    "summary": query,
                },
            )
        ][:top_k]


class ApiUnitTests(unittest.TestCase):
    def setUp(self):
        self.request = SimpleNamespace(app=SimpleNamespace(state=SimpleNamespace(engine=FakeEngine())))

    def test_health(self):
        self.assertEqual(asyncio.run(health()), {"status": "ok"})

    def test_ready_and_stats(self):
        ready_result = asyncio.run(ready(self.request))
        stats_result = asyncio.run(stats(self.request))
        self.assertEqual(ready_result["records"], 2)
        self.assertEqual(stats_result["issues"], 2)
        self.assertEqual(ready_result["modes"], ["bm25"])
        self.assertEqual(ready_result["status"], "degraded")

    def test_search_contract(self):
        result = asyncio.run(search(self.request, q="csv", mode="bm25", top_k=1))
        self.assertEqual(result["mode"], "bm25")
        self.assertEqual(result["results"][0]["rank"], 1)
        self.assertEqual(result["results"][0]["record"]["record_id"], "PS-1-1")

    def test_invalid_mode(self):
        result = asyncio.run(search(self.request, q="csv", mode="invalid", top_k=1))
        self.assertEqual(result.status_code, 422)

    def test_whitespace_query(self):
        result = asyncio.run(search(self.request, q="   ", mode="bm25", top_k=1))
        self.assertEqual(result.status_code, 422)

    def test_unavailable_vector_mode(self):
        result = asyncio.run(
            search(self.request, q="csv", mode="global_rerank", top_k=1)
        )
        self.assertEqual(result.status_code, 503)


if __name__ == "__main__":
    unittest.main()
