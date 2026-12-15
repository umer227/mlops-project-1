# Docker image for the Flask app + Iris model (MLOps Project 1)
FROM python:3.12-slim

ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    PIP_NO_CACHE_DIR=1

WORKDIR /app

# install dependencies first so this layer is cached between builds
COPY requirements.txt .
RUN pip install -r requirements.txt

# application code
COPY app.py train.py ./

# train the model inside the image, so every image contains a model built from the same commit
RUN python train.py

ARG APP_VERSION=dev
ENV APP_VERSION=${APP_VERSION}

# run as a non-root user
RUN useradd --create-home --uid 10001 appuser && chown -R appuser /app
USER appuser

EXPOSE 5000
HEALTHCHECK --interval=30s --timeout=3s --start-period=10s --retries=3 \
  CMD python -c "import urllib.request,sys; sys.exit(0 if urllib.request.urlopen('http://127.0.0.1:5000/health').status==200 else 1)"

CMD ["gunicorn", "--bind", "0.0.0.0:5000", "--workers", "2", "app:app"]
