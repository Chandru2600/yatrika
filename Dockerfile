FROM python:3.10-slim

ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    PORT=7860 \
    FLASK_ENV=production

RUN useradd -m -u 1000 user
WORKDIR /app

COPY --chown=user:user requirements.txt .
RUN grep -vE '^(playwright|pytest)' requirements.txt > /tmp/requirements-prod.txt \
    && pip install --no-cache-dir --upgrade pip \
    && pip install --no-cache-dir -r /tmp/requirements-prod.txt \
    && rm -f /tmp/requirements-prod.txt

COPY --chown=user:user . .

RUN mkdir -p /app/backend/database /app/backend/pdf_reports /app/backend/uploads \
    && python scripts/import_railways_timetable.py || true \
    && chown -R user:user /app/backend/database /app/backend/pdf_reports /app/backend/uploads

USER user
EXPOSE 7860

CMD ["sh", "-c", "gunicorn -w 2 -b 0.0.0.0:${PORT:-7860} --timeout 120 \"app:create_app('production')\""]
