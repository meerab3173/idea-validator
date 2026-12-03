# syntax=docker/dockerfile:1
# Build from the REPOSITORY ROOT:  docker build -f services/agentops/Dockerfile -t agentops:<sha> .
FROM python:3.12.6-slim AS build
WORKDIR /app
COPY services/agentops/requirements.txt .
RUN pip install --no-cache-dir --timeout 120 --retries 10 --prefix=/install -r requirements.txt

FROM python:3.12.6-slim
RUN apt-get update && apt-get upgrade -y && rm -rf /var/lib/apt/lists/* && useradd -m -u 10001 app
WORKDIR /app
ENV PYTHONPATH=/app PYTHONUNBUFFERED=1
COPY --from=build /install /usr/local
COPY libs/common/common ./common
COPY rubrics /rubrics
COPY services/agentops/src ./src
RUN mkdir -p /data/traces /data/eval-results && chown -R 10001 /data
USER 10001
EXPOSE 8000
CMD ["uvicorn", "src.main:app", "--host", "0.0.0.0", "--port", "8000"]
