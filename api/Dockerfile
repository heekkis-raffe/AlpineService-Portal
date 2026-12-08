# API-Service - AlpineService Portal (Okubay Mebrahtom)
# Vertrauenswürdiges offizielles Image, fest versioniert (Python-Patchversion + Debian-Release)
# slim = nur das Nötigste -> kleinere Angriffsfläche
FROM python:3.12.8-slim-bookworm

ARG APP_VERSION=1.0.0
LABEL org.opencontainers.image.title="alpineservice-api" \
      org.opencontainers.image.version="${APP_VERSION}" \
      org.opencontainers.image.description="API-Service AlpineService Portal (Modul 169 LB3)"

ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    PIP_DISABLE_PIP_VERSION_CHECK=1 \
    APP_VERSION=${APP_VERSION}

WORKDIR /app

# Nur notwendige Abhängigkeiten (fixe Versionen), kein pip-Cache im Image
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY app.py .

# Non-Root-Betrieb: eigener Systembenutzer ohne Login-Shell und ohne Home
RUN useradd --system --no-create-home --shell /usr/sbin/nologin appuser
USER appuser

# Port nur intern (frontend-net/backend-net); wird NICHT am Host veröffentlicht
EXPOSE 5000

# Healthcheck ohne curl (curl ist im slim-Image nicht installiert)
HEALTHCHECK --interval=15s --timeout=3s --start-period=10s --retries=3 \
  CMD python -c "import urllib.request,sys; sys.exit(0 if urllib.request.urlopen('http://127.0.0.1:5000/health', timeout=2).status == 200 else 1)"

# Produktiver WSGI-Server statt Flask-Dev-Server; Heartbeat-Dateien in /dev/shm (read_only-tauglich)
CMD ["gunicorn", "--bind", "0.0.0.0:5000", "--workers", "2", "--worker-tmp-dir", "/dev/shm", "--access-logfile", "-", "app:app"]
