"""Fal uygulaması 1.0.0"""
import random
import socket

from flask import Flask

SURUM = "1.0.0"
FALLAR = [
    "Güzel bir haber yolda.",
    "Bugün pipeline ilk seferde yeşil olacak.",
]

app = Flask(__name__)
app.json.ensure_ascii = False  # Türkçe harfler okunur görünsün


@app.get("/")
def fal():
    return {"sunucu": socket.gethostname(), "surum": SURUM, "fal": random.choice(FALLAR)}


@app.get("/health")
def health():
    return {"status": "ok", "surum": SURUM}
