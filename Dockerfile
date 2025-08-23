FROM python:3.11-alpine
WORKDIR /app
COPY pyproject.toml .
RUN pip install --no-cache-dir httpx python-dotenv pydantic
COPY src/ src/
COPY .env.example .
ENTRYPOINT ["python", "-m", "whale_monitoring.cli"]
