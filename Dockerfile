# Docker Official Image index digest; Linux amd64 is selected explicitly in CI.
FROM docker.io/library/python:3.12-slim-bookworm@sha256:44cf1793efa7c7a476bb0f2cff81443f4a072c90c1cb127e2924933daa3e8c64
WORKDIR /app
ENV PYTHONDONTWRITEBYTECODE=1 PYTHONUNBUFFERED=1
COPY preflight.py /app/preflight.py
COPY schemas/ /app/schemas/
COPY adr/ /app/adr/
COPY scripts/fixture_container.py /app/fixture_container.py
USER 10001:10001
ENTRYPOINT ["python3", "/app/fixture_container.py"]
