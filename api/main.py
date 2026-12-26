#!/usr/bin/env python3
"""Minimal FastAPI service for the PS-KB product retrieval pipeline."""
import os
import sys
from contextlib import asynccontextmanager
from pathlib import Path

from fastapi import FastAPI, Query, Request
from fastapi.responses import FileResponse, JSONResponse
from starlette.concurrency import run_in_threadpool

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))

from retrieval import RetrievalEngine


@asynccontextmanager
async def lifespan(app: FastAPI):
    app.state.engine = RetrievalEngine(
        kb_path=os.getenv("PSKB_KB_PATH", str(ROOT / "data" / "knowledge_base.json")),
        vectors_path=os.getenv(
            "PSKB_VECTORS_PATH",
            str(ROOT / "data" / "generated" / "vectors_bge_m3.npz"),
        ),
        query_model_name=os.getenv("PSKB_QUERY_MODEL", "BAAI/bge-m3"),
        rerank_model_name=os.getenv(
            "PSKB_RERANK_MODEL",
            "BAAI/bge-reranker-v2-m3",
        ),
        device=os.getenv("PSKB_DEVICE", "auto"),
        cache_size=int(os.getenv("PSKB_CACHE_SIZE", "256")),
    )
    yield


app = FastAPI(
    title="PowerShell Issue Knowledge Base",
    version="1.0.0",
    lifespan=lifespan,
)


@app.get("/health")
async def health():
    return {"status": "ok"}


@app.get("/ready")
async def ready(request: Request):
    engine = request.app.state.engine
    vector_file = os.path.exists(engine.vectors_path)
    return {
        "status": "ready" if vector_file or os.getenv("PSKB_BM25_ONLY") == "1" else "degraded",
        "records": len(engine.records),
        "vector_file": vector_file,
        "modes": (
            ["bm25", "vector", "hybrid", "global_rerank"]
            if vector_file
            else ["bm25"]
        ),
    }


@app.get("/stats")
async def stats(request: Request):
    engine = request.app.state.engine
    records = engine.records
    vector_file = os.path.exists(engine.vectors_path)
    return {
        "records": len(records),
        "issues": len({record["issue_number"] for record in records}),
        "modes": (
            ["bm25", "vector", "hybrid", "global_rerank"]
            if vector_file
            else ["bm25"]
        ),
    }


@app.get("/search")
async def search(
    request: Request,
    q: str = Query(..., min_length=1, max_length=4000),
    mode: str = Query("global_rerank"),
    top_k: int = Query(5, ge=1, le=20),
):
    allowed_modes = {"bm25", "vector", "hybrid", "global_rerank"}
    normalized_query = q.strip()
    if not normalized_query:
        return JSONResponse(status_code=422, content={"error": "query is empty"})
    if mode not in allowed_modes:
        return JSONResponse(
            status_code=422,
            content={"error": f"mode must be one of {sorted(allowed_modes)}"},
        )
    if (
        mode != "bm25"
        and not os.path.exists(request.app.state.engine.vectors_path)
    ):
        return JSONResponse(
            status_code=503,
            content={"error": "vector search is unavailable; use mode=bm25"},
        )
    results = await run_in_threadpool(
        request.app.state.engine.search,
        normalized_query,
        mode,
        top_k,
    )
    return {
        "query": normalized_query,
        "mode": mode,
        "results": [
            {"rank": rank, **result.to_dict()}
            for rank, result in enumerate(results, start=1)
        ],
    }


@app.get("/")
async def frontend():
    return FileResponse(ROOT / "mvp" / "index.html")
