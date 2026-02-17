# /apps/manager/Dockerfile

FROM python:3.10-slim

ENV PYTHONUNBUFFERED=1

WORKDIR /app

# Install dependencies from requirements
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Copy the manager application code 
COPY . .

# PERMISSIONS (Critical for Oracle/IDX Host Volumes 
# We ensure the app user (1000) owns the files so it can write to mapped volumes
RUN useradd -m -u 1000 user \
    && chown -R 1000:1000 /app

# Switch User & Run
USER 1000
CMD ["uvicorn", "main:app", "--host", "0.0.0.0", "--port", "8000"]