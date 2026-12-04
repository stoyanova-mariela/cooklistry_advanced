FROM python:3.11-slim

ENV PYTHONDONTWRITEBYTECODE=1
ENV PYTHONUNBUFFERED=1

WORKDIR /app

COPY requirements.txt .

RUN python -m pip install --no-cache-dir --upgrade \
    pip==26.2.0 setuptools==84.1.0 \
    && python -m pip install --no-cache-dir -r requirements.txt

RUN groupadd --system appgroup \
    && useradd --system --create-home --gid appgroup appuser

ENV HOME=/home/appuser

COPY --chown=appuser:appgroup . .

RUN mkdir -p /app/staticfiles /app/media \
    && chown appuser:appgroup /app/staticfiles /app/media

USER appuser

EXPOSE 8000

CMD ["gunicorn", "cooklistry_advanced.wsgi:application", "--bind", "0.0.0.0:8000", "--workers", "2"]
