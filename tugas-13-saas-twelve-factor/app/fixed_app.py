"""
Tugas 13 - Contoh Aplikasi "Sesudah" Audit Twelve-Factor App

Versi perbaikan dari bad_app.py
Semua konfigurasi dibaca dari environment variable.
"""

import logging
import os
import sys
from urllib.parse import urlsplit

import requests  # versi dikunci di requirements.txt

# Konfigurasi diambil dari environment variable
DATABASE_URL = os.getenv("DATABASE_URL")
PAYMENT_API_KEY = os.getenv("PAYMENT_API_KEY")
PAYMENT_API_URL = os.getenv("PAYMENT_API_URL")

# Validasi konfigurasi
if not DATABASE_URL:
    raise ValueError("DATABASE_URL belum diatur!")

# Konfigurasi logging tanpa path lokal
logging.basicConfig(level=logging.INFO)

def kirim_notifikasi_pembayaran(user_id, jumlah):
    """Kirim notifikasi ke payment gateway eksternal (contoh saja)."""

    if not PAYMENT_API_KEY:
        raise ValueError("PAYMENT_API_KEY belum diatur!")

    if not PAYMENT_API_URL:
        raise ValueError("PAYMENT_API_URL belum diatur!")

    response = requests.post(
        PAYMENT_API_URL,
        headers={"Authorization": f"Bearer {PAYMENT_API_KEY}"},
        json={"user_id": user_id, "jumlah": jumlah},
        timeout=30,
    )
    return response.status_code


def catat_log(pesan):
    logging.info(pesan)


if __name__ == "__main__":
    print("Menghubungkan ke database:", "Konfigurasi tersedia")
    catat_log("Aplikasi dimulai")
