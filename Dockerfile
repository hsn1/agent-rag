#FROM python:3.11-slim
FROM mosaicml/pytorch:2.3.1_cpu-python3.11-ubuntu20.04

ENV DATADIR=/app/data

RUN apt-get update && apt-get install -y \
    build-essential \
    poppler-utils \
    && rm -rf /var/lib/apt/lists/*

WORKDIR /app

COPY requirements.txt .
# RUN pip install --no-cache-dir -r requirements.txt
RUN pip wheel --wheel-dir=/wheels -r requirements.txt
RUN pip install --no-cache-dir --no-index --find-links=/wheels -r requirements.txt

# COPY . .

CMD ["uvicorn", "api.main:app", "--host", "0.0.0.0", "--port", "8006", "--reload", "--log-level", "debug"]
