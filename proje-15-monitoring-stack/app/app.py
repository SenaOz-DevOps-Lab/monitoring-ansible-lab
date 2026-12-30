"""Fal uygulaması: her isteği sayar, süresini ölçer ve /metrics adresinde yayınlar."""
import logging
import random
import time

from flask import Flask, Response, g, request
from prometheus_client import CONTENT_TYPE_LATEST, Counter, Histogram, generate_latest

logging.basicConfig(level=logging.INFO, format="%(asctime)s level=%(levelname)s %(message)s")
log = logging.getLogger("fal")

app = Flask(__name__)

# --- 1) SAYAÇLAR: neyi ölçeceğiz? ---
# Counter sadece artar: toplam kaç istek geldi?
ISTEK_SAYISI = Counter(
    "http_requests_total", "Toplam HTTP istekleri", ["method", "endpoint", "status"]
)
# Histogram süreleri aralıklara dağıtır: isteklerin %95'i kaç saniyede bitti?
ISTEK_SURESI = Histogram(
    "http_request_duration_seconds", "İstek süresi (saniye)", ["endpoint"],
    # Aralık sınırları. Varsayılanda 1 ile 2.5 sn arası tek aralıktı ve
    # 1.4 sn süren istekler p95'te 2.3 sn gibi görünüyordu.
    buckets=(0.005, 0.01, 0.025, 0.05, 0.1, 0.25, 0.5, 0.75, 1, 1.25, 1.5, 2, 3, 5),
)


# --- 2) ÖLÇÜM: her istekte otomatik çalışır ---
@app.before_request
def kronometreyi_baslat():
    g.baslangic = time.perf_counter()


@app.after_request
def olc_ve_kaydet(cevap):
    # Gerçek adres değil yol şablonu yazılır. Aksi halde /urun/1, /urun/2...
    # her biri ayrı zaman serisi olur ve Prometheus'un belleği şişer.
    endpoint = request.url_rule.rule if request.url_rule else "bilinmeyen"
    if endpoint == "/metrics":  # Prometheus'un kendi ziyaretini sayma
        return cevap

    sure = time.perf_counter() - g.baslangic
    ISTEK_SAYISI.labels(request.method, endpoint, cevap.status_code).inc()
    ISTEK_SURESI.labels(endpoint).observe(sure)

    if endpoint != "/health":
        seviye = logging.ERROR if cevap.status_code >= 500 else logging.INFO
        log.log(seviye, "%s %s status=%s sure=%.3fs",
                request.method, endpoint, cevap.status_code, sure)
    return cevap


# --- 3) SAYFALAR ---
@app.get("/")
def anasayfa():
    return {"sayfalar": ["/fal", "/yavas", "/hata", "/health", "/metrics"]}


@app.get("/fal")
def fal():
    return {"fal": random.choice([
        "Bugün pipeline'ın ilk seferde yeşil olacak.",
        "Girintilerine dikkat et, YAML seni izliyor.",
        "Güzel bir haber yolda, loglara bak.",
    ])}


@app.get("/yavas")
def yavas():
    time.sleep(random.uniform(0.5, 1.5))  # Yavaş bir veritabanını taklit eder
    return {"durum": "geç oldu ama geldi"}


@app.get("/hata")
def hata():
    return {"hata": "bilerek üretildi"}, 500


@app.get("/health")
def health():
    return {"status": "ok"}


# --- 4) VİTRİN: Prometheus 15 saniyede bir burayı okur ---
@app.get("/metrics")
def metrics():
    return Response(generate_latest(), content_type=CONTENT_TYPE_LATEST)
