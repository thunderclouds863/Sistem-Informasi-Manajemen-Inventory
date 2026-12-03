# Production-ready Dockerfile for PT Tarindo Inventory Management System
# Uses Gunicorn (4 workers) to handle concurrent PBKDF2 logins & dashboard traffic!
FROM python:3.11-slim

ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1

WORKDIR /app

# Install runtime dependencies
RUN pip install --no-cache-dir --upgrade pip \
    && pip install --no-cache-dir django==4.2.16 whitenoise==6.7.0 gunicorn==22.0.0 psycopg2-binary==2.9.9

# Copy application source
COPY . /app/

# Collect static files for Whitenoise
RUN python manage.py collectstatic --noinput || true

EXPOSE 8000

# Run migrations, seed demo data (idempotent), and start Gunicorn with 4 workers
CMD ["sh", "-c", "python manage.py migrate --noinput && python manage.py seed_demo && gunicorn Inventory_Project.wsgi:application --bind 0.0.0.0:8000 --workers 4 --timeout 60"]
