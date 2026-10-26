FROM python:3.12-slim-bookworm

RUN apt-get update \
    && apt-get install -y --no-install-recommends util-linux \
    && rm -rf /var/lib/apt/lists/* \
    && useradd --create-home --uid 10001 candidate \
    && find / -xdev -type f -perm /6000 -exec chmod a-s {} +

RUN pip install --no-cache-dir \
    numpy==2.5.3 \
    scipy==1.18.1 \
    pytest==8.4.1 \
    pytest-json-ctrf==0.3.5

WORKDIR /app
COPY . /tests/
RUN chmod -R go-rwx /tests
