# Contributing to the PowerShell Issue Knowledge Base

## What this is

A searchable knowledge base built from closed issues of
[PowerShell/PowerShell](https://github.com/PowerShell/PowerShell): already-answered
questions, workarounds for not-yet-fixed issues, and design-decision explanations.
Primary use is **looking up existing answers**, not duplicate triage.
The full design (data model, extraction rules, retrieval, evaluation) is in
`docs/DESIGN.md`; the build pipeline is in `docs/PIPELINE.md`. Read both before
changing anything.

## Setup

```bash
git clone <repo-url> powershell-kb
cd powershell-kb

# Local Python 3.12; use one virtual-environment interpreter for all project commands
python3 -m venv .venv
.venv/bin/python -m pip install --index-url https://download.pytorch.org/whl/cpu torch==2.15.0
.venv/bin/python -m pip install -r requirements.txt
.venv/bin/python scripts/eval_bm25.py   # expect 131/159 combined for the 7,880-record KB
.venv/bin/python -m uvicorn api.main:app --reload
```

The current pipeline (fetch / split / merge / BM25 eval) is stdlib-only; the
dependencies in `requirements.txt` are for the vector + API stage.

For vector / reranker work, install **CPU torch first** (as above) so
sentence-transformers does not pull the CUDA build; if `/tmp` is small, set
`TMPDIR` to another build directory. Encoding needs about 4 GB free RAM and
5 GB disk. The full rerun recipe is in `docs/PIPELINE.md` → “向量 / rerank 运行”.

## Running the pipeline

The reuse recipe is in `README.md` ("复用手册" section) and `docs/PIPELINE.md`.
In short: `scripts/fetch_api.py` (date-segmented fetch) → `scripts/split_api.py`
→ extraction per `docs/DESIGN.md` §4 → `scripts/merge_batches.py` →
`scripts/eval_bm25.py` as the primary combined evaluation.

## Rules that matter

- **Never commit a token.** GitHub PATs and embedding API keys are passed via
  stdin / environment variables only, never written to any file, log, or report.
  Fetch scripts read the PAT from stdin at startup.
- **Do not hand-edit `data/knowledge_base.json`.** Record changes go through a
  script under `scripts/` that applies the change from evidence, keeps a backup
  (`data/generated/*_pre_*.json`), and is re-runnable. A change without a script
  is not reviewable. Use `scripts/prune_records.py` to delete whole records and
  `scripts/apply_record_changes.py` to rewrite fields or append a source; see
  `docs/PIPELINE.md` → “清理与改写知识记录” for the manifest workflow and
  `apply_record_changes.py --dry-run` example.
- **Author weights are frozen spec.** Maintainer / working-group / contributor
  weighting lives in `data/author_weights.json` and `docs/DESIGN.md` Appendix C.
  Changing it needs a user decision, not a PR.
- **The eval is the smoke gate.** `scripts/eval_bm25.py` must stay at 131/159
  for the 7,880-record KB. Split results remain diagnostic. A change that drops
  the combined score is a regression —
  fix the change, not the test set. Test-set changes need a documented reason
  (see `data/eval.json` `notes` and `docs/DESIGN.md` §6.1 for the policy).
- **Records are self-contained, English, with exact source URLs.** Never
  fabricate a quote, command, or issue number; every conclusion must trace to
  a comment URL in `sources`.
- **Verification is trigger-based, not bulk.** See `docs/DESIGN.md` Appendix C.3
  for when a fix PR must be verified (Resolution-Fixed label + unclear thread,
  or a fix mentioned without merge evidence). Do not expand the check without
  a user decision.

## Review

- Record-content changes need human review; a second pair of eyes checks the
  cited sources, not just the diff.
- CI (GitHub Actions: eval on PRs, weekly incremental update) is planned, not
  yet set up. Until then, run `scripts/eval_bm25.py` locally before pushing.
