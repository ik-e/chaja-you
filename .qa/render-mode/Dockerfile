FROM python:3.12-slim
COPY --from=ghcr.io/astral-sh/uv:0.10.0 /uv /uvx /bin/
WORKDIR /app
ENV PLAYWRIGHT_BROWSERS_PATH=/ms-playwright PYTHONDONTWRITEBYTECODE=1 PYTHONPATH=/app
COPY pyproject.toml uv.lock ./
RUN apt-get update && apt-get install -y --no-install-recommends libatomic1 xvfb \
    && rm -rf /var/lib/apt/lists/* \
    && uv sync --locked --no-dev --extra browser --no-install-project \
    && uv run --locked --no-dev --extra browser playwright install --with-deps chromium \
    && chmod -R a+rX /ms-playwright
COPY app ./app
RUN useradd --create-home --uid 10001 browser && mkdir -p /var/lib/chajayou/browser-profiles \
    && chown -R browser:browser /var/lib/chajayou
USER browser
ENV BROWSER_PROFILE_ROOT=/var/lib/chajayou/browser-profiles
ENTRYPOINT ["/app/.venv/bin/python"]
