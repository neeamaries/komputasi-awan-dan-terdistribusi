# Laporan Audit Twelve-Factor App — `bad_app.py`

**Kelompok:** 5

## Factor I — Codebase

**Temuan:** 
- Pada `bad_app.py`, konfigurasi lingkungan (`DATABASE_URL` internal, `PAYMENT_API_KEY` live, dan `LOG_PATH` milik `developer-a`) menyatu langsung dengan kode aplikasi. Jika tim ingin menjalankan aplikasi di lingkungan berbeda (development, staging, production) tanpa memisahkan config, tim berisiko menduplikasi file atau membuat branch kode berbeda per lingkungan—yang melanggar prinsip *one codebase tracked in revision control, many deploys*.
- Selain itu, `bad_app.py` tidak memiliki deklarasi dependency dan asumsi direktori lokal yang sama, sehingga satu codebase tidak dapat langsung di-deploy ulang secara konsisten ke beberapa lingkungan tanpa modifikasi kode.
  
**Perbaikan:** 
- Memisahkan perbaikan ke `app/fixed_app.py` sementara `app/bad_app.py` dibiarkan utuh sebagai bukti *before*, lalu seluruh perubahan dilacak dalam satu repositori Git dengan alur commit bertahap per tanggung jawab anggota.
- Dengan memindahkan konfigurasi ke environment variable dan mengunci dependency di `requirements.txt`, satu codebase `fixed_app.py` yang sama kini dapat di-deploy ke banyak lingkungan (dev, test, production) hanya dengan mengganti nilai environment variable tanpa mengubah kode sumber.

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

**Perbaikan 1:** Memindahkan konfigurasi tersebut ke environment variable menggunakan `os.environ.get()` lewat fungsi `get_required_env()` dan `load_config()`, yaitu `DATABASE_URL`, `PAYMENT_API_KEY`, dan `PAYMENT_API_URL`. Validasi *fail-fast* (`RuntimeError`) ditambahkan agar aplikasi langsung gagal dengan pesan jelas jika env var wajib belum diatur, serta fungsi `mask_url()` digunakan untuk menyamarkan password pada log.

**Temuan 2:** Terdapat path lokal yang ditulis langsung pada variabel `LOG_PATH`, yaitu `/Users/developer-a/foodgo/logs/app.log`. Path tersebut bergantung pada struktur direktori dan sistem komputer developer sehingga belum tentu tersedia ketika aplikasi digunakan di lingkungan lain. 

**Perbaikan 2:** Menghilangkan penggunaan `LOG_PATH` dan menggantinya dengan modul `logging` pada fungsi `setup_logging()` menggunakan `logging.basicConfig(stream=sys.stdout, level=os.environ.get("LOG_LEVEL", "INFO").upper(), ...)`. Dengan begitu, log diarahkan ke `stdout` (sesuai Factor XI / container-friendly) dan `LOG_LEVEL` dapat diatur lewat environment variable tanpa bergantung pada folder lokal.

**Mengapa Environment Variable Lebih Baik daripada Hardcoded:**
1. **Keamanan & Pencegahan Kebocoran Kredensial:** Kredensial sensitif (`DATABASE_URL`, `PAYMENT_API_KEY`) terpisah dari kode sumber sehingga tidak ikut ter-commit ke Git. *Skenario gagal:* jika repository bersifat publik atau diakses pihak luar, kunci produksi (`sk_live_...`) dan password database di `bad_app.py` langsung bocor dan bisa disalahgunakan.
2. **Isolasi Antar Lingkungan (*Many Deploys*):** Kode yang sama dapat dijalankan di lingkungan development, test, staging, maupun production hanya dengan mengganti nilai environment variable. *Skenario gagal:* jika URL database produksi ditulis hardcoded di kode, pengujian dari laptop developer berisiko membaca atau merusak data produksi yang sebenarnya.
3. **Rotasi & Perubahan Konfigurasi Cepat:** Ketika API key diganti atau endpoint berpindah, cukup ubah env var di lingkungan server/container lalu restart tanpa perlu mengedit kode atau membuat commit baru.

## Ringkasan Perubahan di `fixed_app.py`
| Faktor Twelve-Factor | Pelanggaran di `bad_app.py` | Perbaikan di `fixed_app.py` & Repo | Bukti Terkait |
|---|---|---|---|
| **I — Codebase** | Kode bercampur dengan config/path lokal developer sehingga tidak siap di-deploy ke banyak lingkungan tanpa ubah kode | Satu codebase bersih (`fixed_app.py`) dilacak di Git; siap dipakai di banyak deploy hanya dengan mengganti env var | Commit history & `Aplikasi berjalan pada database test.png` |
| **II — Dependencies** | `import requests` tidak dideklarasikan & versinya tidak dikunci; bergantung pada Python global | Membuat `app/requirements.txt` dengan versi terkunci (`==`) dan isolasi via `venv` | `Bukti pip freeze.png`, `Bukti dependency dari env.png` |
| **III — Config** | `DATABASE_URL`, `PAYMENT_API_KEY`, dan URL payment gateway ditulis hardcoded di kode | Dipindah ke env var (`DATABASE_URL`, `PAYMENT_API_KEY`, `PAYMENT_API_URL`) via `get_required_env()` + validasi fail-fast dan `mask_url()` | `Bukti aplikasi tidak bisa run tanpa env.png`, `Aplikasi berjalan pada database test.png` |
| **Path Lokal (Portabilitas)** | `LOG_PATH = "/Users/developer-a/foodgo/logs/app.log"` hardcoded ke mesin lokal | Dihapus; diganti `setup_logging()` yang menulis log ke `sys.stdout` lewat modul `logging` | `Aplikasi berjalan pada database test.png` |
