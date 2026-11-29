# PowerShell Issue Knowledge Base — portable image.
#
# Build (Docker is not installed on this VM; build on any machine with Docker):
#   docker build -t ps-kb .
# Smoke test — formal eval, must stay 57/60 (non-zero exit on regression):
#   docker run --rm ps-kb
# API server (once api/ exists):
#   docker run --rm -p 8000:8000 ps-kb uvicorn api.main:app --host 0.0.0.0 --port 8000
FROM python:3.12-slim
WORKDIR /app

# torch CPU first, so sentence-transformers sees it as satisfied and does
# not pull the CUDA build from PyPI.
RUN pip install --no-cache-dir --index-url https://download.pytorch.org/whl/cpu torch==2.15.0

COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY . .
CMD ["python3", "scripts/eval_formal.py", "--fail-under", "57"]
