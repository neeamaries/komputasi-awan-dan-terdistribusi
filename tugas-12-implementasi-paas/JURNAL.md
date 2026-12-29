# Jurnal Proses — Tugas 12

## Platform PaaS dipilih
- Nama platform : Deploy `(PythonAnywhere)` 
- Alasan : Awalnya mencoba `Render`, tetapi kartu ditolak, lalu pindah ke PythonAnywhere dan dapat menlakukan deploy web dengan berhasil.

###  Deploy (PythonAnywhere)
1. Awalnya mencoba Render, tetapi kartu ditolak, lalu pindah ke PythonAnywhere.
2. git clone dengan URL /tree/... gagal, solusi yang didapat adalah clone URL repo, lalu git checkout jawaban.
3. cd ke folder app gagal karena belum masuk folder repo dan branch yang benar.
4. Membuat virtualenv foodgo (Python 3.10) dan install requirements.
5. Membuat web app (Manual configuration), mengisi Source code, Virtualenv, Force HTTPS.
6. Mengedit file WSGI, lalu Reload.


## Kendala saat deploy
### Error build/start yang ditemui dan cara mengatasinya:
1. Error hanya terjadi pada waktu mencoba deploy pada `Render`, web tetap meminta detail kartu kredit meski menggunakan instances gratis
2. `PhytonAnywhere` memiiki ui yang cukup plain sehingga membingungkan untuk digunakan, akhirnya mencari pada internet untuk step by step tutorial
3. git clone dengan URL /tree/... gagal, kemudian mencoba clone URL repo, lalu git checkout jawaban dan berhasil.


## Link aplikasi aktif
- URL: https://reykaminari.pythonanywhere.com
- Health check: https://reykaminari.pythonanywhere.com/health
- `Notes : web kadaluarsa pada Sunday 24 January 2027`
## Log Penggunaan AI (Level 2)

> Wajib diisi sesuai kebijakan Level 2 di [`../RUBRIK-UMUM.md`](../RUBRIK-UMUM.md). Tulis "Tidak memakai AI" pada baris pertama jika memang tidak dipakai. Hanya untuk brainstorming ide/outline — bukan untuk kode/analisis/teks akhir.

| Tanggal | Tool AI | Prompt yang diberikan | Ringkasan saran/ide AI | Bagaimana diolah jadi tulisan/kode sendiri |
|---|---|---|---|---|
| 25/12/2026 | Gemini AI | Jelaskan secara umum perbedaan tanggung jawab pengguna vs penyedia pada IaaS dan PaaS, serta kerangka tabel tanggung jawab | Menjelaskan konsep Shared Responsibility per lapisan (OS, web server, TLS, kode) dan menyarankan struktur tabel perbandingan | Membaca `app.py` dan kondisi PythonAnywhere sendiri, lalu menulis isi tabel, paragraf Shared Responsibility, dan bagian library OS khusus dengan kalimat sendiri |
