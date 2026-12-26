#!/usr/bin/env python3
"""Reusable retrieval engine for the PowerShell Issue Knowledge Base.

The default production candidate is:

    BM25 Top-50 + BGE-M3 Top-50
        -> RRF Top-20
        -> global reranker
        -> Top-5

Unlike the evaluation scripts, this module owns the model lifecycle and is
safe to reuse from a long-lived CLI, FastAPI service, MCP server, or worker.
The eval_*.py scripts own benchmark scoring (pass/Recall/MRR/deltas); this
module owns product retrieval and returns SearchResult objects. Production
callers must not depend on eval_rerank.py/eval_vector.py.
"""
import json
import os
import copy
from collections import OrderedDict
from dataclasses import dataclass
from threading import RLock

try:
    from .bm25 import BM25Index
except ImportError:
    from bm25 import BM25Index

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DEFAULT_KB = os.path.join(ROOT, "data", "knowledge_base.json")
DEFAULT_VECTORS = os.path.join(ROOT, "data", "generated", "vectors_bge_m3.npz")
DEFAULT_QUERY_MODEL = "BAAI/bge-m3"
DEFAULT_RERANK_MODEL = "BAAI/bge-reranker-v2-m3"
DEFAULT_INSTRUCTION = "Represent this sentence for searching relevant passages: "


def rrf_merge(bm25_hits, vector_hits, rrf_k=60):
    """Merge ranked (score, record) lists with reciprocal rank fusion."""
    fused = {}
    for hits in (bm25_hits, vector_hits):
        for rank, (_, record) in enumerate(hits, start=1):
            record_id = record["record_id"]
            score, existing = fused.get(record_id, (0.0, record))
            fused[record_id] = (
                score + 1.0 / (rrf_k + rank),
                existing,
            )
    return sorted(fused.values(), key=lambda item: -item[0])


def top_cosine(matrix, query_vector, records, top_k):
    """Return cosine-ranked (score, record) pairs for normalized vectors."""
    import numpy as np

    scores = matrix @ query_vector
    order = np.argsort(-scores)[:top_k]
    return [(float(scores[index]), records[index]) for index in order]


def validate_vectors(data, records, expected_model):
    """Validate and align an embedding matrix with an exact KB snapshot."""
    stored_ids = [str(value) for value in data["record_ids"]]
    matrix = data["vectors"]
    model_values = data["model"]
    stored_model = str(model_values.item()) if model_values.ndim == 0 else str(model_values[0])
    expected_ids = [record["record_id"] for record in records]
    if stored_model != expected_model:
        raise ValueError(
            f"vector model mismatch: file={stored_model!r}, "
            f"expected={expected_model!r}"
        )
    if len(stored_ids) != len(set(stored_ids)):
        raise ValueError("vector file contains duplicate record_id values")
    if matrix.ndim != 2 or matrix.shape[0] != len(stored_ids):
        raise ValueError(f"invalid vectors matrix shape: {matrix.shape}")
    missing = sorted(set(expected_ids) - set(stored_ids))
    extra = sorted(set(stored_ids) - set(expected_ids))
    if missing or extra or len(stored_ids) != len(expected_ids):
        raise ValueError(
            f"vector/KB mismatch: {len(missing)} missing, {len(extra)} extra; "
            "re-run scripts/embed_bge_m3.py"
        )
    row_of = {record_id: index for index, record_id in enumerate(stored_ids)}
    return matrix[[row_of[record_id] for record_id in expected_ids]]


@dataclass(frozen=True)
class SearchResult:
    score: float
    record: dict

    def to_dict(self):
        return {
            "score": self.score,
            "record": self.record,
        }


class RetrievalEngine:
    """Long-lived retrieval core with lazy model loading and query caching."""

    def __init__(
        self,
        kb_path=DEFAULT_KB,
        vectors_path=DEFAULT_VECTORS,
        query_model_name=DEFAULT_QUERY_MODEL,
        rerank_model_name=DEFAULT_RERANK_MODEL,
        device="auto",
        instruction=DEFAULT_INSTRUCTION,
        vector_top=50,
        candidate_top=20,
        rrf_k=60,
        cache_size=256,
        batch_size=16,
    ):
        with open(kb_path, encoding="utf-8") as stream:
            self.records = json.load(stream)
        ids = [record["record_id"] for record in self.records]
        if len(ids) != len(set(ids)):
            raise ValueError("knowledge base contains duplicate record_id values")

        self.kb_path = kb_path
        self.vectors_path = vectors_path
        self.query_model_name = query_model_name
        self.rerank_model_name = rerank_model_name
        self.device = device
        self.instruction = instruction
        self.vector_top = vector_top
        self.candidate_top = candidate_top
        self.rrf_k = rrf_k
        self.cache_size = cache_size
        self.batch_size = batch_size

        self.bm25 = BM25Index(self.records)
        self._matrix = None
        self._query_model = None
        self._reranker = None
        self._cache = OrderedDict()
        self._lock = RLock()
        self._inference_lock = RLock()

    def _load_vectors(self):
        with self._lock:
            if self._matrix is not None:
                return self._matrix
            try:
                import numpy as np
            except ImportError as exc:
                raise RuntimeError("numpy is required for vector retrieval") from exc
            if not os.path.exists(self.vectors_path):
                raise FileNotFoundError(
                    f"vectors file not found: {self.vectors_path}; "
                    "run scripts/embed_bge_m3.py first"
                )
            with np.load(self.vectors_path, allow_pickle=False) as data:
                self._matrix = np.asarray(
                    validate_vectors(data, self.records, self.query_model_name),
                    dtype=np.float32,
                )
            return self._matrix

    def _load_query_model(self):
        with self._lock:
            if self._query_model is None:
                try:
                    from sentence_transformers import SentenceTransformer
                except ImportError as exc:
                    raise RuntimeError(
                        "sentence-transformers is required for vector retrieval"
                    ) from exc
                device = self.device
                if device == "auto":
                    import torch

                    device = "cuda" if torch.cuda.is_available() else "cpu"
                self._query_model = SentenceTransformer(
                    self.query_model_name,
                    device=device,
                )
        return self._query_model

    def _load_reranker(self):
        with self._lock:
            if self._reranker is None:
                try:
                    from .rerank import Reranker
                except ImportError:
                    from rerank import Reranker
                self._reranker = Reranker(
                    self.rerank_model_name,
                    device=self.device,
                    batch_size=self.batch_size,
                )
        return self._reranker

    def _vector_hits(self, query, top_k):
        model = self._load_query_model()
        with self._inference_lock:
            query_vector = model.encode(
                [self.instruction + query],
                normalize_embeddings=True,
                show_progress_bar=False,
                convert_to_numpy=True,
            )[0]
        return top_cosine(self._load_vectors(), query_vector, self.records, top_k)

    def _candidate_hits(self, query):
        bm25_hits = [
            (score, record)
            for score, record, _ in self.bm25.search(query, top=self.vector_top)
        ]
        return rrf_merge(
            bm25_hits,
            self._vector_hits(query, self.vector_top),
            rrf_k=self.rrf_k,
        )[: self.candidate_top]

    def search_uncached(self, query, mode="global_rerank", top_k=5):
        """Run one uncached query and return SearchResult objects."""
        if not isinstance(top_k, int) or top_k <= 0:
            raise ValueError("top_k must be a positive integer")
        query = query.strip()
        if not query:
            return []
        if mode == "bm25":
            hits = [
                (score, record)
                for score, record, _ in self.bm25.search(query, top=top_k)
            ]
        elif mode == "vector":
            hits = self._vector_hits(query, top_k)
        elif mode == "hybrid":
            hits = self._candidate_hits(query)[:top_k]
        elif mode == "global_rerank":
            with self._inference_lock:
                hits = self._load_reranker().rerank(
                    query, self._candidate_hits(query)
                )[:top_k]
        else:
            raise ValueError(
                f"unknown mode {mode!r}; expected bm25, vector, hybrid, "
                "or global_rerank"
            )
        return [SearchResult(score=score, record=record) for score, record in hits]

    def search(self, query, mode="global_rerank", top_k=5):
        """Search with a bounded process-local result cache."""
        key = (mode, query.strip(), top_k)
        with self._lock:
            cached = self._cache.get(key)
            if cached is not None:
                self._cache.move_to_end(key)
                return [SearchResult(item.score, copy.deepcopy(item.record))
                        for item in cached]
        results = self.search_uncached(key[1], mode=mode, top_k=top_k)
        with self._lock:
            self._cache[key] = [
                SearchResult(item.score, copy.deepcopy(item.record))
                for item in results
            ]
            self._cache.move_to_end(key)
            while len(self._cache) > self.cache_size:
                self._cache.popitem(last=False)
        return [SearchResult(item.score, copy.deepcopy(item.record))
                for item in results]

    def clear_cache(self):
        with self._lock:
            self._cache.clear()
