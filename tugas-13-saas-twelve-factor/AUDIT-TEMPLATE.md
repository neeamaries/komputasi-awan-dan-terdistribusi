# Laporan Audit Twelve-Factor App — `bad_app.py`

**Kelompok:** 5

## Factor I — Codebase

**Temuan:** [apakah ada masalah terkait satu codebase/version control di sini atau di alur kerja kelompok kalian sendiri?]

**Perbaikan:** [...]

## Factor II — Dependencies

**Temuan:** [dependency apa yang dipakai tapi tidak dideklarasikan/dikunci versinya?]

**Perbaikan:** [tunjukkan isi `requirements.txt` yang kalian buat, dengan versi terkunci]

## Factor III — Config

**Temuan 1:** Terdapat konfigurasi yang hardcoded di dalam source code, yaitu `DATABASE_URL` yang berisikan alamat database berserta username dan juga passwordnya, `PAYMENT_API_KEY` yang berisikan dengan API key untuk pembayaran, dan URL payment gateway pada fungsi `kirim_notifikasi_pembayaran()`. Yang dimana hal ini memiliki risiko menyebabkan kebocoran informasi sensitif dan membuat aplikasi bergantung pada konfigurasi tertentu saja. 
**Perbaikan 1:** Memindahkan konfigurasi tersebut ke environment variable menggunakan `os.getnenv()`, yaitu `DATABASE_URL`, `PAYMENT_API_KEY`, dan `PAYMENT_API_URL`. Selain itu, ditambahkan validasi juga untuk memastikan bahwa konfigurasi wajib sudah diatur sebelum digunakan pada aplikasi. 

**Temuan 2:** Terdapat path lokal yang ditulis langsung pada variabel `LOG_PATH`, yaitu `/Users/developer-a/foodgo/logs/app.log`. Path tersebut bergantung pada struktur direktori dan sistem komputer developer sehingga belum tentu tersedia ketika aplikasi digunakan di lingkungan lain. 
**Perbaikan 2:** Menghilangkan penggunaan `LOG_PATH` dan menggantinya dengan modul `logging` menggunakan `logging.basicConfig(level=logging.INFO)`. Dengan begitu, pencatatan log tidak lagi bergantung pada lokasi file tertentu di komputer developer dan dapat diarahkan melalui standard error. 

## Ringkasan Perubahan di `fixed_app.py`

[Daftar singkat semua perubahan dibanding `bad_app.py`]
