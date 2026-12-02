#!/usr/bin/env python3
"""Cross-encoder reranking for the PS-KB retrieval experiments.

This module is deliberately small: it loads one CrossEncoder, scores
(query, record-text) pairs, and reorders an existing candidate list. It does
**not** decide how candidates were retrieved -- `eval_rerank.py` owns the
BM25/vector/RRF candidate pipeline.

The first experiment uses BAAI/bge-reranker-v2-m3 and reranks RRF Top-20
candidates. The final order is based on reranker logits only; RRF scores are
not blended in (see docs/RERANK_EXPERIMENT.md).
"""
import os
import sys
from dataclasses import dataclass

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from embed_bge_m3 import record_text

DEFAULT_MODEL = "BAAI/bge-reranker-v2-m3"


def detect_device(requested="auto"):
    """Resolve 'auto' to CUDA when available, otherwise CPU.

    MPS is not selected automatically: it has different operator coverage and
    should be an explicit, separately measured choice.
    """
    if requested != "auto":
        return requested
    import torch
    return "cuda" if torch.cuda.is_available() else "cpu"


def rerank_by_scores(scores, candidates):
    """Order candidates by cross-encoder score, best first.

    Pure function, kept separate from the model so it can be unit-tested.
    `candidates` is [(original_score, record)] as produced by the shared
    retrieval functions. The original score is intentionally dropped from the
    result: the first experiment scores final ranking by reranker score only.
    """
    if len(scores) != len(candidates):
        raise ValueError(
            f"score/candidate length mismatch: {len(scores)} != {len(candidates)}"
        )
    ordered = sorted(zip(scores, candidates), key=lambda item: item[0], reverse=True)
    return [(float(score), record) for score, (_, record) in ordered]


@dataclass
class Reranker:
    """Thin wrapper around sentence-transformers' CrossEncoder."""

    model_name: str = DEFAULT_MODEL
    device: str = "auto"
    batch_size: int = 16
    max_length: int | None = None

    def __post_init__(self):
        from sentence_transformers import CrossEncoder

        self.device = detect_device(self.device)
        kwargs = {"device": self.device}
        if self.max_length is not None:
            kwargs["max_length"] = self.max_length
        self.model = CrossEncoder(self.model_name, **kwargs)

    def score(self, query, texts):
        """Return one relevance score per text, in input order."""
        if not texts:
            return []
        scores = self.model.predict(
            [(query, text) for text in texts],
            batch_size=self.batch_size,
            show_progress_bar=False,
            convert_to_numpy=True,
        )
        # CrossEncoder returns (n,) for single-output models, but flattening
        # also tolerates an (n, 1) shape from custom heads.
        return [float(score) for score in scores.reshape(-1)]

    def rerank(self, query, candidates):
        """Rerank [(retrieval_score, record)] and return [(ce_score, record)]."""
        return rerank_by_scores(
            self.score(query, [record_text(record) for _, record in candidates]),
            candidates,
        )
