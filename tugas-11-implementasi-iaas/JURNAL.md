# Jurnal Proses — Tugas 11

## Pemilihan skenario otomasi
- Skenario dipilih : Backup otomatis terjadwal (Scheduled Automatic Backup). 
- Alasan : Skenario ini dipilih karena proses pencadangan data merupakan salah satu kebutuhan yang penting dalam pengelolaan infrastruktur. Dengan menggunakan Docker sebagai simulasi VM Linux, lingkungan yang dibutuhkan untuk menjalankan proses backup dapat dikonfigurasi secara otomatis melalui Dockerfile dan provision.sh. Proses backup yang dijadwalkan tersebut menggunakan cron setiap satu menit dalam pengujiannya. 

## Kendala saat build/run
- Pada percobaan pertama, Docker tidak dapat terhubung ke Docker API karena Docker Desktop Linux Engine belum dijalankan. Kendala tersebut berhasil diatasi dengan menjalankan Docker Desktop. 
- Proses build image yang membutuhkan waktu sekitar 289,7 detik karena Docker harus mengunduh base image Ubuntu 22.04 dan menginstall beberapa package yang dibutuhkan. 
- Saat melakukan pengecekan tools, perintah cron dan rsync sempat dijalankan melalui Windows CMD sehingga tidak dapat dikenali. Kemudian pengecekan dilakukan melalui command docker exec agar dijalankan didalam container Linux.  

## Bukti otomasi berjalan
- Ringkasan hasil (detail lengkap di folder bukti/): ...

## Log Penggunaan AI (Level 2)

> Wajib diisi sesuai kebijakan Level 2 di [`../RUBRIK-UMUM.md`](../RUBRIK-UMUM.md). Tulis "Tidak memakai AI" pada baris pertama jika memang tidak dipakai. Hanya untuk brainstorming ide/outline — bukan untuk kode/analisis/teks akhir.

| Tanggal | Tool AI | Prompt yang diberikan | Ringkasan saran/ide AI | Bagaimana diolah jadi tulisan/kode sendiri |
|---|---|---|---|---|
| ... | ... | ... | ... | ... |
