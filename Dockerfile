FROM python:3.13-slim

WORKDIR /app

COPY pyproject.toml README.md LICENSE ./
COPY src ./src
RUN pip install --no-cache-dir .

COPY config ./config
COPY examples ./examples
# Bake the deterministic demo databases into the image so a fresh clone can
# run `docker compose up --build` without a host-side seed step.
RUN python -m workbenchbridge seed-demo --root /app

EXPOSE 8787
HEALTHCHECK --interval=30s --timeout=5s --start-period=10s --retries=3 \
  CMD python -c "import urllib.request; urllib.request.urlopen('http://127.0.0.1:8787/health').read()"

CMD ["workbenchbridge", "--config", "config/config.json", "serve"]
