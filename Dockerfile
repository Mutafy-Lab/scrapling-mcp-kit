FROM python:3.12-slim
WORKDIR /app
COPY server.py README.md ./
RUN pip install --no-cache-dir scrapling || true
CMD ["python3", "server.py"]
