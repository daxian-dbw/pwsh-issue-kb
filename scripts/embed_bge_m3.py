#!/usr/bin/env python3
"""Embed every KB record with BGE-M3 and save the vectors to an .npz file.

One vector per record -- no chunking: the longest record is 443 tokens
(title + summary + detail), mean 166, so everything fits in BGE-M3's
8,192-token context with room to spare. Record text is
    issue_title + newline + summary + newline + detail
(the same fields BM25 indexes: title, and body = summary + detail).

Usage:
    python3 scripts/embed_bge_m3.py [--kb ...] [--out ...]
        [--model BAAI/bge-m3] [--batch-size 32] [--limit N]

Output: data/generated/vectors_bge_m3.npz with
    vectors    float32 array (N, 1024), L2-normalized, one row per record
    record_ids str array (N,), in the same order as the KB file
    model      the model name, for provenance

Requirements (not installed by default):
    pip install torch --index-url https://download.pytorch.org/whl/cpu
    pip install sentence-transformers==6.3.0 numpy==2.5.5
Install notes:
    - Use the CPU torch index: the default PyPI torch wheel is the CUDA
      build (~800 MB); install torch first so sentence-transformers does
      not pull the CUDA build.
    - If /tmp is small (or a tmpfs), point pip's build dir elsewhere:
      TMPDIR=~/workspace/tmp pip install ...
    - Running needs ~2.5-3 GB free RAM (FP16 weights 1.1 GB + overhead);
      if the run OOMs, use a machine with more memory -- the repo is
      portable (see docs/PIPELINE.md, "向量 / rerank 运行").
    - First run downloads BAAI/bge-m3 (~1.1 GB FP16) into the HuggingFace
      cache (~/.cache/huggingface); later runs reuse it offline.
"""
import argparse
import json
import os
import sys
import time

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

DEFAULT_MODEL = "BAAI/bge-m3"


def record_text(r):
    """The single text embedded for one record (see module docstring)."""
    return r["issue_title"] + "\n" + r["summary"] + "\n" + r["detail"]


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--kb", default=os.path.join(ROOT, "data", "knowledge_base.json"),
                    help="knowledge base JSON (default: data/knowledge_base.json)")
    ap.add_argument("--out", default=os.path.join(ROOT, "data", "generated", "vectors_bge_m3.npz"),
                    help="output .npz file (default: data/generated/vectors_bge_m3.npz)")
    ap.add_argument("--model", default=DEFAULT_MODEL,
                    help="sentence-transformers model (default: BAAI/bge-m3)")
    ap.add_argument("--batch-size", type=int, default=32,
                    help="encode batch size (default: 32)")
    ap.add_argument("--limit", type=int, default=None,
                    help="embed only the first N records (smoke test)")
    ap.add_argument("--device", default="auto",
                    help="auto (default), cpu, or cuda")
    args = ap.parse_args()

    try:
        import numpy as np
        from sentence_transformers import SentenceTransformer
    except ImportError as e:
        print("ERROR: missing dependency:", e, file=sys.stderr)
        print("Install with:", file=sys.stderr)
        print("  TMPDIR=~/workspace/tmp pip install torch "
              "--index-url https://download.pytorch.org/whl/cpu", file=sys.stderr)
        print("  pip install sentence-transformers==6.3.0 numpy==2.5.5", file=sys.stderr)
        sys.exit(2)

    with open(args.kb, encoding="utf-8") as f:
        records = json.load(f)
    if args.limit:
        records = records[: args.limit]
    print(f"records: {len(records)}  model: {args.model}  "
          f"batch-size: {args.batch_size}", flush=True)

    device = args.device
    if device == "auto":
        import torch
        device = "cuda" if torch.cuda.is_available() else "cpu"
    print(f"device: {device}", flush=True)

    t0 = time.time()
    model = SentenceTransformer(args.model, device=device)
    print(f"model loaded in {time.time() - t0:.1f}s", flush=True)

    texts = [record_text(r) for r in records]
    vectors = model.encode(
        texts,
        batch_size=args.batch_size,
        normalize_embeddings=True,  # L2-normalized: cosine = dot product
        show_progress_bar=False,
        convert_to_numpy=True,
    )
    vectors = np.asarray(vectors, dtype=np.float32)
    print(f"encoded {vectors.shape} in {time.time() - t0:.1f}s", flush=True)

    record_ids = np.array([r["record_id"] for r in records])
    out_dir = os.path.dirname(os.path.abspath(args.out))
    os.makedirs(out_dir, exist_ok=True)
    tmp = args.out + ".tmp.npz"
    np.savez(tmp, vectors=vectors, record_ids=record_ids, model=np.array(args.model))
    os.replace(tmp, args.out)  # atomic write, like merge_batches.py
    print(f"wrote {args.out} ({os.path.getsize(args.out) / 1e6:.1f} MB)", flush=True)


if __name__ == "__main__":
    main()
