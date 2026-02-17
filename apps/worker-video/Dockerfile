# /apps/worker-video/Dockerfile

FROM python:3.10-slim

ENV PYTHONUNBUFFERED=1

WORKDIR /app

# Install system dependencies that we will need later
RUN apt-get update && apt-get install -y \
    ffmpeg \
    aria2 \
    && rm -rf /var/lib/apt/lists/*

COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Copy the worker application code 
COPY . .

# PERMISSIONS (Critical for IDX)
RUN useradd -m -u 1000 user \
    && chown -R 1000:1000 /app

USER 1000
CMD ["python3", "worker.py"]