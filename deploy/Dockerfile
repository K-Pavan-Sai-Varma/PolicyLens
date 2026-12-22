# Use only the explicit context emitted by python -m deploy.package.
FROM node:24-bookworm-slim AS ui
WORKDIR /ui
COPY frontend/package*.json ./
RUN npm ci --ignore-scripts --no-audit --no-fund
COPY frontend/ ./
RUN VITE_API_URL=same-origin npm run build

FROM python:3.13-slim-bookworm
ENV PYTHONDONTWRITEBYTECODE=1 PYTHONUNBUFFERED=1 POLICYLENS_LIVE=false \
    ANONYMIZED_TELEMETRY=False OMP_NUM_THREADS=2 PORT=8000
WORKDIR /srv
COPY deploy/linux.lock /srv/deploy/linux.lock
RUN python -m venv /srv/.venv && /srv/.venv/bin/python -m pip install --no-cache-dir --only-binary=:all: --require-hashes -r deploy/linux.lock && /srv/.venv/bin/python -m pip check
ENV PATH="/srv/.venv/bin:$PATH"
COPY app/ app/
COPY scripts/ scripts/
COPY data/ data/
COPY experiments/ experiments/
COPY deploy/smoke.py deploy/smoke.py
COPY --from=ui /ui/dist/ web/
RUN useradd --create-home --uid 10001 lens && mkdir .cache data/processed && chown lens .cache data/processed
USER lens
RUN python -c "from app.ingestion.pipeline import extract,publish; publish(extract()); from app.phase5.scoring import pages; pages()" && python -m scripts.prepare_encoder
ENV HF_HUB_OFFLINE=1
EXPOSE 8000
HEALTHCHECK --interval=60s --start-period=120s --timeout=5s CMD python -c "import os,urllib.request; urllib.request.urlopen('http://127.0.0.1:'+os.environ['PORT']+'/health',timeout=4)"
CMD ["sh","-c","exec python -m uvicorn app.api.hosted:build --factory --host 0.0.0.0 --port \"$PORT\" --workers 1 --no-access-log --no-proxy-headers"]
