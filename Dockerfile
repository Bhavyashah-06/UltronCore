# Build the React dashboard, then package it with the FastAPI service.
FROM node:20-slim AS frontend-build
WORKDIR /app/frontend
COPY frontend/package.json ./
RUN npm install
COPY frontend/ ./
RUN npm run build

FROM python:3.12-slim AS runtime
ENV PYTHONDONTWRITEBYTECODE=1 PYTHONUNBUFFERED=1
WORKDIR /app
COPY pyproject.toml README.md LICENSE ./
COPY src/ ./src/
RUN python -m pip install --no-cache-dir .
COPY --from=frontend-build /app/frontend/dist ./frontend/dist
RUN mkdir -p /var/data
ENV ULTRON_HOST=0.0.0.0 ULTRON_DATABASE_PATH=/var/data/ultron.db
EXPOSE 8000
CMD ["sh", "-c", "uvicorn ultron.api:app --host 0.0.0.0 --port ${PORT:-8000}"]
