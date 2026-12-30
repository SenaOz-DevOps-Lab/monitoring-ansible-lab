"""Fal uygulaması 1.2.0: bilerek bozuk, sunucularda tanımlı olmayan bir ayar bekler."""
import os
import random
import socket

from flask import Flask

SURUM = "1.2.0"
FALLAR = [
    "Bu falı kimse göremeyecek.",
]

# Yazılımcının bilgisayarında tanımlıydı, sunucuda unutuldu: uygulama açılırken çöker.
FAL_API_ANAHTARI = os.environ["FAL_API_ANAHTARI"]

app = Flask(__name__)
app.json.ensure_ascii = False  # Türkçe harfler okunur görünsün


@app.get("/")
def fal():
    return {"sunucu": socket.gethostname(), "surum": SURUM, "fal": random.choice(FALLAR)}


@app.get("/health")
def health():
    return {"status": "ok", "surum": SURUM}
