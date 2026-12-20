# Jurnal Proses — Tugas 13

## Proses audit
**Pelanggaran yang ditemukan pertama kali vs yang baru ketemu setelah diskusi ulang:** 
- **Ditemukan pertama kali:** Kredensial dan URL yang ditulis hardcoded di kode (`DATABASE_URL`, `PAYMENT_API_KEY`, URL payment gateway) serta tidak adanya `requirements.txt` untuk `import requests`.
- **Baru disadari setelah diskusi ulang:**
  1. `LOG_PATH = "/Users/developer-a/foodgo/logs/app.log"` merupakan asumsi path lokal yang merusak portabilitas (dan log di aplikasi cloud/Twelve-Factor sebaiknya diarahkan ke `stdout`, bukan file lokal).
  2. Ketergantungan kode pada konfigurasi tetap melanggar semangat Factor I (*one codebase, many deploys*) karena memaksa perubahan kode tiap berpindah lingkungan.
  3. Perlunya perilaku *fail-fast* jika env var tidak diisi (`RuntimeError`) serta masking password URL database pada output log agar kredensial tidak bocor ke log.

## Proses perbaikan
**Kendala saat membuat `fixed_app.py`:**
- Memahami kode dan memahami venv, serta tujuan penulisan dari kode phyton.
- mencari tau apa yang di uji dan apa yang ditulis.
- menganalisis kesalaham twelve factor yang kurang familiar


## Log Penggunaan AI (Level 2)

> Wajib diisi sesuai kebijakan Level 2 di [`../RUBRIK-UMUM.md`](../RUBRIK-UMUM.md). Tulis "Tidak memakai AI" pada baris pertama jika memang tidak dipakai. Hanya untuk brainstorming ide/outline — bukan untuk kode/analisis/teks akhir.

| Tanggal | Tool AI | Prompt yang diberikan | Ringkasan saran/ide AI | Bagaimana diolah jadi tulisan/kode sendiri |
|---|---|---|---|---|
| 20/12/2026 | Claude AI | cara run nenv dan test | diberikan step by step cara menjalankan test dan mengarahkan bila terjadi error atau kesalahan | menggunakan arahan untuk melakukan test dan membuat bukti hasil |
| 20/12/2026 | Gemini AI | Jelaskan secara umum perbedaan Factor I (Codebase), Factor II (Dependencies), dan Factor III (Config) pada Twelve-Factor App serta kerangka laporan audit yang rapi | Menjelaskan konsep satu codebase untuk banyak deploy, deklarasi dependency eksplisit, pemisahan config ke env var, serta saran struktur tabel pemetaan pelanggaran ke perbaikan | Memeriksa sendiri file `bad_app.py` dan `fixed_app.py`, lalu menyusun bagian Factor I, tabel pemetaan di `AUDIT-TEMPLATE.md`, dan ringkasan di `README.md` dengan kata-kata sendiri |
| 20/12/2026 | Gemini AI | Bagaimana cara menjalankan aplikasi Python untuk menguji error sebelum diperbaiki serta cara membuat git tag dan release di GitHub | Memberikan arahan menjalankan script Python di environment bersih untuk melihat `ModuleNotFoundError` dan urutan perintah `git tag -a` serta push tag ke remote | Menjalankan langsung `python app/bad_app.py` sebagai bukti before, mengambil screenshot terminal, dan menyiapkan tag release submission |
