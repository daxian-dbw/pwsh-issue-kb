#!/usr/bin/env python3
"""Focused tests for the reusable retrieval engine."""
import json
import os
import sys
import tempfile
import threading
import time
import unittest
from unittest.mock import patch

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from retrieval import RetrievalEngine, rrf_merge


class RetrievalUnitTests(unittest.TestCase):
    def _record(self, record_id, issue_number, title):
        return {
            "record_id": record_id,
            "issue_number": issue_number,
            "issue_title": title,
            "issue_url": f"https://example/{issue_number}",
            "type": "answer",
            "summary": title,
            "detail": f"{title} detail",
            "status": "resolved",
            "confidence": "high",
            "confidence_reason": "test",
            "sources": [
                {
                    "author": "tester",
                    "author_association": "CONTRIBUTOR",
                    "is_maintainer": True,
                    "url": f"https://example/{issue_number}#comment",
                }
            ],
            "labels": [],
            "closed_at": "2026-01-01T00:00:00Z",
            "timeline_fully_covered": True,
        }

    def setUp(self):
        self.tmpdir = tempfile.TemporaryDirectory()
        self.kb_path = os.path.join(self.tmpdir.name, "kb.json")
        self.records = [
            self._record("PS-1-1", 1, "Export Csv newline"),
            self._record("PS-2-1", 2, "Start Process exit code"),
        ]
        with open(self.kb_path, "w", encoding="utf-8") as stream:
            json.dump(self.records, stream)

    def tearDown(self):
        self.tmpdir.cleanup()

    def test_rrf_overlap_accumulates_both_rankings(self):
        first = (10.0, self.records[0])
        second = (8.0, self.records[1])
        merged = rrf_merge([first, second], [second, first], rrf_k=60)
        self.assertEqual({record["record_id"] for _, record in merged},
                         {"PS-1-1", "PS-2-1"})
        self.assertAlmostEqual(merged[0][0], 1 / 61 + 1 / 62)
        self.assertAlmostEqual(merged[1][0], 1 / 61 + 1 / 62)

    def test_bm25_mode_does_not_require_vectors_or_models(self):
        engine = RetrievalEngine(
            kb_path=self.kb_path,
            vectors_path=os.path.join(self.tmpdir.name, "missing.npz"),
            device="cpu",
        )
        results = engine.search("export csv newline", mode="bm25", top_k=1)
        self.assertEqual(results[0].record["record_id"], "PS-1-1")

    def test_result_cache_reuses_result_objects(self):
        engine = RetrievalEngine(
            kb_path=self.kb_path,
            vectors_path=os.path.join(self.tmpdir.name, "missing.npz"),
        )
        first = engine.search("export csv", mode="bm25")
        second = engine.search("export csv", mode="bm25")
        self.assertEqual(first, second)
        self.assertEqual(list(engine._cache), [("bm25", "export csv", 5)])

    def test_duplicate_kb_ids_fail_loudly(self):
        with open(self.kb_path, "w", encoding="utf-8") as stream:
            json.dump([self.records[0], self.records[0]], stream)
        with self.assertRaises(ValueError):
            RetrievalEngine(kb_path=self.kb_path)

    def test_empty_query_returns_no_results(self):
        engine = RetrievalEngine(
            kb_path=self.kb_path,
            vectors_path=os.path.join(self.tmpdir.name, "missing.npz"),
        )
        self.assertEqual(engine.search("   ", mode="bm25"), [])

    def test_top_k_must_be_positive_integer(self):
        engine = RetrievalEngine(
            kb_path=self.kb_path,
            vectors_path=os.path.join(self.tmpdir.name, "missing.npz"),
        )
        for value in (0, -1, 1.5):
            with self.assertRaises(ValueError):
                engine.search("export", mode="bm25", top_k=value)

    def test_cached_records_are_not_exposed_by_reference(self):
        engine = RetrievalEngine(
            kb_path=self.kb_path,
            vectors_path=os.path.join(self.tmpdir.name, "missing.npz"),
        )
        result = engine.search("export", mode="bm25", top_k=1)[0]
        result.record["summary"] = "mutated"
        fresh = engine.search("export", mode="bm25", top_k=1)[0]
        self.assertNotEqual(fresh.record["summary"], "mutated")

    def test_model_initialization_is_singleton_under_concurrency(self):
        engine = RetrievalEngine(
            kb_path=self.kb_path,
            vectors_path=os.path.join(self.tmpdir.name, "missing.npz"),
            device="cpu",
        )
        constructed = []

        class FakeTransformer:
            def __init__(self, *args, **kwargs):
                time.sleep(0.02)
                constructed.append(self)

        with patch.dict("sys.modules", {
            "sentence_transformers": type(
                "SentenceTransformers",
                (),
                {"SentenceTransformer": FakeTransformer},
            )()
        }):
            threads = [
                threading.Thread(target=engine._load_query_model)
                for _ in range(8)
            ]
            for thread in threads:
                thread.start()
            for thread in threads:
                thread.join()
        self.assertEqual(len(constructed), 1)


if __name__ == "__main__":
    unittest.main()
