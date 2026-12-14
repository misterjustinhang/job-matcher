# Build React + Vite Frontend
FROM node:20-alpine AS frontend-builder

WORKDIR /app/job-match-web

COPY job-match-web/package*.json ./
RUN npm ci

COPY job-match-web/ ./
RUN npm run build


# Python + FastAPI Backend + Static Frontend
FROM python:3.10-slim

ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    PYTHONPATH=/app/job-backend

WORKDIR /app

# Install system build/Postgres libs and nginx to serve the built frontend
RUN apt-get update && apt-get install -y --no-install-recommends \
    build-essential \
    libpq-dev \
    nginx \
    && rm -rf /var/lib/apt/lists/*

# Install Python dependencies from job-backend/requirements.txt
COPY job-backend/requirements.txt ./requirements.txt
RUN pip install --no-cache-dir -r requirements.txt

# Copy backend code, tests, and built frontend assets
COPY job-backend/ ./job-backend/
COPY tests/ ./tests/
COPY --from=frontend-builder /app/job-match-web/dist /usr/share/nginx/html

# Configure Nginx to serve frontend on :5173 and proxy /upload/ to FastAPI on :8000
RUN printf 'server {\n\
    listen 5173;\n\
    root /usr/share/nginx/html;\n\
    index index.html;\n\
    location / {\n\
        try_files $uri $uri/ /index.html;\n\
    }\n\
    location /upload/ {\n\
        proxy_pass http://127.0.0.1:8000/upload/;\n\
        proxy_set_header Host $host;\n\
        proxy_set_header X-Real-IP $remote_addr;\n\
    }\n\
}\n' > /etc/nginx/sites-available/default

# Ensure uploads directory exists
RUN mkdir -p /app/job-backend/uploads

# Start script to run Nginx and FastAPI together
RUN printf '#!/bin/sh\n\
set -e\n\
nginx\n\
cd /app/job-backend && exec uvicorn apiEndpoints:app --host 0.0.0.0 --port 8000\n' > /start.sh && chmod +x /start.sh

EXPOSE 5173 8000

CMD ["/start.sh"]