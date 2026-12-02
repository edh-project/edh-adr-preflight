# Docker Official Image index digest; Linux amd64 is selected explicitly in CI.
FROM docker.io/library/python:3.12-alpine3.24@sha256:e064671ca452259bab50e8e2c7bd896e39e9a343bb06ca25234adf6fe18d0fc7
RUN apk --repositories-file /dev/null --repository https://dl-cdn.alpinelinux.org/alpine/v3.24/main add --no-cache --upgrade 'krb5-libs=1.22.3-r0'
WORKDIR /app
ENV PYTHONDONTWRITEBYTECODE=1 PYTHONUNBUFFERED=1
COPY preflight.py /app/preflight.py
COPY schemas/ /app/schemas/
COPY adr/ /app/adr/
COPY scripts/fixture_container.py /app/fixture_container.py
USER 10001:10001
ENTRYPOINT ["python3", "/app/fixture_container.py"]
