# Tugas 13 (Pekan 13) — SaaS & Twelve-Factor App

**Materi terkait:** Software as a Service (SaaS), Twelve-Factor App Methodology.

**Kelompok:** [Kelompok 5]
| Nama | NIM | 
| --- | --- |
| Bethari Nevyta Amaries | 103072430016 |
| Andi Athallah Radja Maliq Muhammad | 103072400034 |
| Fathir Al Farih | 103072400002 |

## Ringkasan Hasil Audit
Audit terhadap `app/bad_app.py` menemukan pelanggaran pada tiga faktor utama Twelve-Factor App yang menyebabkan aplikasi gagal atau tidak aman saat dipindahkan antar lingkungan:

1. **Factor I (Codebase):** Kode sumber masih terikat konfigurasi dan asumsi direktori satu mesin developer, sehingga tidak bisa di-deploy ulang ke lingkungan lain (test/staging/production) tanpa mengedit kode.
2. **Factor II (Dependencies):** Paket `requests` diimpor tanpa file manifest (`requirements.txt`) dan tanpa penguncian versi, serta tidak dijalankan di virtual environment terisolasi.
3. **Factor III (Config) & Path Lokal:** Kredensial sensitif (`DATABASE_URL`, `PAYMENT_API_KEY`), URL payment gateway, dan `LOG_PATH` (`/Users/developer-a/...`) ditulis hardcoded di dalam kode.

**Ringkasan Perbaikan (`app/fixed_app.py` & `app/requirements.txt`):**
- Memindahkan seluruh konfigurasi sensitif dan URL ke environment variable (`DATABASE_URL`, `PAYMENT_API_KEY`, `PAYMENT_API_URL`) dengan validasi wajib saat startup serta penyamaran password di log (`mask_url`).
- Mengunci seluruh dependency secara eksplisit di `app/requirements.txt` (`requests==2.32.3` dan dependensinya) serta menguji di `venv` baru.
- Mengganti penulisan log ke file lokal dengan output `stdout` menggunakan modul `logging`.

Laporan pemetaan lengkap tersedia di [`AUDIT-TEMPLATE.md`](AUDIT-TEMPLATE.md) dan bukti pengujian tersimpan di folder [`bukti/`](bukti/).

## Studi Kasus

Aplikasi SaaS sering **rusak saat dipindahkan** dari laptop developer ke lingkungan produksi ("kerja di laptop saya, kok di server error?"). Penyebab paling umum: konfigurasi hardcoded, dependency tidak terkunci versinya, dan asumsi lingkungan lokal yang tidak berlaku di server.

## Tugas Kelompok

Di folder `app/` disediakan **aplikasi contoh yang sengaja melanggar beberapa prinsip Twelve-Factor App** (`bad_app.py`). Tugas kalian:

1. **Audit** — temukan dan catat pelanggaran terhadap 3 faktor berikut (fokus tugas ini, sesuai arahan materi):
   - **Factor I — Codebase**: satu codebase yang dilacak di version control, banyak deploy.
   - **Factor II — Dependencies**: deklarasikan & isolasi dependency secara eksplisit, jangan asumsikan package "sudah pasti ada" di sistem.
   - **Factor III — Config**: simpan konfigurasi (kredensial, endpoint, feature flag) di **environment variable**, bukan hardcoded di kode.
2. **Perbaiki** `bad_app.py` menjadi versi yang sesuai Twelve-Factor App — simpan versi perbaikan sebagai `app/fixed_app.py` (biarkan `bad_app.py` apa adanya sebagai bukti "before").
3. Tulis **laporan audit** (gunakan [`AUDIT-TEMPLATE.md`](AUDIT-TEMPLATE.md)) yang memetakan tiap pelanggaran ke perbaikannya.

## Petunjuk yang Harus Dicari di `bad_app.py`

Tanpa memberi tahu semua jawabannya (kalian yang harus menemukan), berikut kategori masalah yang perlu diwaspadai:
- Kredensial atau URL database yang ditulis langsung di kode.
- Dependency yang diimpor tapi tidak dicantumkan versinya di manapun (atau tidak ada `requirements.txt` sama sekali).
- Asumsi path file lokal (mis. `/Users/nama-developer/...`) yang tidak akan ada di server lain.

## Struktur Submission

```
tugas-13-saas-twelve-factor/
├── README.md          # Ringkasan hasil audit
├── AUDIT-TEMPLATE.md   # Isi dan simpan sebagai laporan audit
├── JURNAL.md
├── app/
│   ├── bad_app.py      # JANGAN diubah - bukti "before"
│   ├── fixed_app.py     # Versi perbaikan kalian
│   └── requirements.txt # Dependency dengan versi terkunci (bagian dari perbaikan)
└── bukti/
```

## Rubrik Penilaian (Tugas 13)

| Komponen | Bobot | Kriteria |
|---|---|---|
| Kelengkapan temuan audit | 30% | Semua pelanggaran utama di 3 faktor (Codebase, Dependencies, Config) ditemukan |
| Kualitas perbaikan (`fixed_app.py`) | 35% | Config lewat env var, dependency terkunci versi, tidak ada path hardcoded |
| Kejelasan laporan audit | 20% | Pemetaan pelanggaran → perbaikan jelas dan spesifik |
| Proses & kontribusi kelompok | 15% | `JURNAL.md`, commit history |

## Batasan Penggunaan AI (Level 2)

Kebijakan **Level 2 (AI Assisted Idea Generation & Structuring)** berlaku — lihat [`../RUBRIK-UMUM.md`](../RUBRIK-UMUM.md). Boleh bertanya ke AI daftar 12 faktor secara umum untuk orientasi; **tidak boleh** meminta AI menemukan pelanggaran di `bad_app.py` atau menuliskan isi `fixed_app.py` untuk kalian. Catat pemakaian AI di "Log Penggunaan AI" pada `JURNAL.md`.

- `AUDIT-TEMPLATE.md` wajib menjelaskan **kenapa** menyimpan config di environment variable lebih baik daripada hardcoded — termasuk skenario konkret yang bisa gagal jika prinsip ini dilanggar (mis. kredensial ter-commit ke repo publik — akan dibahas lebih dalam di Tugas 14).
