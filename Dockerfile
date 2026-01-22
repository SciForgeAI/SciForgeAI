FROM python:3.11-slim

WORKDIR /app
ENV PIP_NO_CACHE_DIR=1

COPY pyproject.toml README.md LICENSE NOTICE /app/
COPY sciforgeai /app/sciforgeai

RUN pip install -U pip && pip install .

EXPOSE 8000
CMD ["uvicorn", "sciforgeai.app:app", "--host", "0.0.0.0", "--port", "8000"]
