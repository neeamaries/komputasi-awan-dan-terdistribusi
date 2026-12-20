# Laporan Audit Twelve-Factor App — `bad_app.py`

**Kelompok:** 5

## Factor I — Codebase

**Temuan:** [apakah ada masalah terkait satu codebase/version control di sini atau di alur kerja kelompok kalian sendiri?]

**Perbaikan:** [...]

## Factor II — Dependencies

**Temuan:**

Dependency yang dipakai tetapi tidak dideklarasikan dan tidak dikunci versinya adalah **`requests`**.

- Di bad_app.py terdapat import requests, dan paket ini dipakai di fungsi kirim_notifikasi_pembayaran melalui requests.post(...).
- Tidak ada requirements.txt atau manifest dependency lain (misalnya pyproject.toml atau Pipfile) yang mencantumkannya, sehingga kode mengasumsikan requests "sudah pasti ada" di sistem.
- Versi tidak dikunci, sehingga versi requests di laptop developer dan di server bisa berbeda dan perilakunya tidak terprediksi.
- Tidak ada isolasi lingkungan (virtualenv), sehingga paket bergantung pada Python global mesin.
- Jika dijalankan di server baru yang bersih, aplikasi diperkirakan gagal dengan ModuleNotFoundError: No module named 'requests'.

**Perbaikan:**

Isi app/requirements.txt

```
certifi==2026.11.20
charset-normalizer==3.5.3
idna==3.22
requests==2.32.3
urllib3==2.8.1
```

Versi dikunci dengan `==` (versi persis, bukan `>=` atau tanpa versi) agar semua lingkungan (laptop, CI, produksi) memasang versi yang sama. Pemasangan dilakukan di virtualenv agar terisolasi dari paket sistem:

```bash
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

fixed_app.py tetap memakai import requests, tetapi dependency-nya kini terdeklarasi eksplisit dan terkunci, sesuai Factor II.

### Path hardcoded

**Temuan:** LOG_PATH = "/Users/developer-a/foodgo/logs/app.log" hanya ada di
laptop developer A. Di server atau container, `open()` akan melempar
FileNotFoundError.

**Perbaikan:** path dihapus, log ditulis ke stdout lewat modul logging
sehingga tidak ada asumsi struktur folder lokal.


## Factor III — Config

**Temuan 1:** Terdapat konfigurasi yang hardcoded di dalam source code, yaitu `DATABASE_URL` yang berisikan alamat database berserta username dan juga passwordnya, `PAYMENT_API_KEY` yang berisikan dengan API key untuk pembayaran, dan URL payment gateway pada fungsi `kirim_notifikasi_pembayaran()`. Yang dimana hal ini memiliki risiko menyebabkan kebocoran informasi sensitif dan membuat aplikasi bergantung pada konfigurasi tertentu saja. 
**Perbaikan 1:** Memindahkan konfigurasi tersebut ke environment variable menggunakan `os.getnenv()`, yaitu `DATABASE_URL`, `PAYMENT_API_KEY`, dan `PAYMENT_API_URL`. Selain itu, ditambahkan validasi juga untuk memastikan bahwa konfigurasi wajib sudah diatur sebelum digunakan pada aplikasi. 

**Temuan 2:** Terdapat path lokal yang ditulis langsung pada variabel `LOG_PATH`, yaitu `/Users/developer-a/foodgo/logs/app.log`. Path tersebut bergantung pada struktur direktori dan sistem komputer developer sehingga belum tentu tersedia ketika aplikasi digunakan di lingkungan lain. 
**Perbaikan 2:** Menghilangkan penggunaan `LOG_PATH` dan menggantinya dengan modul `logging` menggunakan `logging.basicConfig(level=logging.INFO)`. Dengan begitu, pencatatan log tidak lagi bergantung pada lokasi file tertentu di komputer developer dan dapat diarahkan melalui standard error. 

## Ringkasan Perubahan di `fixed_app.py`

[Daftar singkat semua perubahan dibanding `bad_app.py`]
