FROM python:3.12-slim-bookworm

RUN apt-get update \
    && apt-get install -y --no-install-recommends ca-certificates git jq ripgrep \
    && rm -rf /var/lib/apt/lists/*

RUN pip install --no-cache-dir \
    numpy==2.5.3 \
    scipy==1.18.1 \
    pytest==8.4.1

WORKDIR /app
COPY app/ /app/
