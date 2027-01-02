# Build from the repo root: docker build -f capstone/Dockerfile -t copperpot .
FROM python:3.13-slim
WORKDIR /app
COPY pyproject.toml README.md LICENSE ./
COPY labs labs
COPY examples examples
COPY capstone capstone
RUN pip install --no-cache-dir . && useradd app && mkdir /data && chown app /data
USER app
ENV DB_PATH=/data/support.db
EXPOSE 8000
CMD ["uvicorn", "capstone.api:app", "--host", "0.0.0.0", "--port", "8000"]
