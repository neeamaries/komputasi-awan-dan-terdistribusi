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

logger = logging.getLogger("foodgo")


def get_required_env(name):
    """Ambil env var wajib; gagal cepat dengan pesan jelas jika tidak ada."""
    value = os.environ.get(name)
    if not value:
        raise RuntimeError(f"Environment variable '{name}' wajib diatur.")
    return value


def load_config():
    return {
        "database_url": get_required_env("DATABASE_URL"),
        "payment_api_key": get_required_env("PAYMENT_API_KEY"),
        "payment_api_url": get_required_env("PAYMENT_API_URL"),
    }


def mask_url(url):
    """Sembunyikan password dari URL agar aman ditampilkan di log."""
    parts = urlsplit(url)
    if parts.password:
        host = parts.hostname or ""
        if parts.port:
            host += f":{parts.port}"
        return parts._replace(netloc=f"{parts.username}:***@{host}").geturl()
    return url


def kirim_notifikasi_pembayaran(config, user_id, jumlah):
    """Kirim notifikasi ke payment gateway eksternal."""
    response = requests.post(
        config["payment_api_url"],
        headers={"Authorization": f"Bearer {config['payment_api_key']}"},
        json={"user_id": user_id, "jumlah": jumlah},
        timeout=10,
    )
    return response.status_code


def setup_logging():
    # Factor XI: log ke stdout, biarkan platform yang mengumpulkannya.
    logging.basicConfig(
        stream=sys.stdout,
        level=os.environ.get("LOG_LEVEL", "INFO").upper(),
        format="%(asctime)s %(levelname)s %(message)s",
    )


if __name__ == "__main__":
    setup_logging()
    config = load_config()
    logger.info("Menghubungkan ke database: %s", mask_url(config["database_url"]))
    logger.info("Aplikasi dimulai")
