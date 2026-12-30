FROM python:3.12.9-slim
WORKDIR /app

# Önce paketler: kod değişince bu adım önbellekten gelir, build hızlanır.
COPY requirements.txt .
RUN pip install --no-cache-dir --timeout 60 --retries 10 -r requirements.txt

COPY app.py .

# Uygulama root yetkisiyle çalışmaz.
RUN useradd --no-create-home uygulama
USER uygulama

# Tek worker: sayaçlar process belleğinde durur. Birden fazla worker olsaydı
# her biri ayrı sayar, Prometheus rastgele birinin sayısını görürdü.
CMD ["gunicorn", "--bind", "0.0.0.0:5000", "--workers", "1", "--threads", "8", "app:app"]
