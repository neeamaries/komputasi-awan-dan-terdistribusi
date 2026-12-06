# Jurnal Proses — Tugas 11

## Pemilihan skenario otomasi
- Skenario dipilih : Backup otomatis terjadwal (Scheduled Automatic Backup). 
- Alasan : Skenario ini dipilih karena proses pencadangan data merupakan salah satu kebutuhan yang penting dalam pengelolaan infrastruktur. Dengan menggunakan Docker sebagai simulasi VM Linux, lingkungan yang dibutuhkan untuk menjalankan proses backup dapat dikonfigurasi secara otomatis melalui Dockerfile dan provision.sh. Proses backup yang dijadwalkan tersebut menggunakan cron setiap satu menit dalam pengujiannya. 

## Kendala saat build/run
- Pada percobaan pertama, Docker tidak dapat terhubung ke Docker API karena Docker Desktop Linux Engine belum dijalankan. Kendala tersebut berhasil diatasi dengan menjalankan Docker Desktop. 
- Proses build image yang membutuhkan waktu sekitar 289,7 detik karena Docker harus mengunduh base image Ubuntu 22.04 dan menginstall beberapa package yang dibutuhkan. 
- Saat melakukan pengecekan tools, perintah cron dan rsync sempat dijalankan melalui Windows CMD sehingga tidak dapat dikenali. Kemudian pengecekan dilakukan melalui command docker exec agar dijalankan didalam container Linux.  

## Penjelasan Tiap Bagian `provision.sh` & Hasil Eksperimen Hapus Baris
1. `set -euo pipefail`: Menghentikan eksekusi script secara otomatis jika terjadi error, penggunaan variabel yang belum didefinisikan, atau kegagalan pada pipe.
2. `mkdir -p "$SOURCE_DIR" "$BACKUP_DIR"`: Membuat direktori sumber (`/data/penting`) dan tujuan backup (`/data/backup`).
3. Blok `if [ -z "$(ls -A "$SOURCE_DIR")" ]`: Mengisi 3 file sampel (`transaksi.csv`, `konfigurasi.conf`, `laporan-harian.txt`) apabila `/data/penting` masih kosong.
4. Pembuatan `/opt/provision/backup.sh` + `chmod +x`: Script backup yang menyalin isi `/data/penting` ke `/data/backup/backup-YYYYMMDD-HHMMSS` menggunakan `rsync -a` (dengan fallback `cp -a`) serta mencatat jumlah file ke `/opt/provision/provision.log`.
5. `"$BACKUP_SCRIPT"`: Menjalankan backup pertama kali saat container pertama menyala (simulasi *user-data script*).
6. Pembuatan `/etc/cron.d/auto-backup` (`chmod 0644`) & `service cron start`: Menjadwalkan `/opt/provision/backup.sh` berjalan otomatis setiap 1 menit (`* * * * *`) dan menyalakan service `cron`.
7. `tail -f /dev/null` (atau `tail -f "$LOG_FILE"`): Menjaga container tetap hidup agar daemon `cron` terus berjalan dan dapat diamati.
**Hasil Eksperimen Menghapus/Menonaktifkan Salah Satu Baris:**
- **Baris `service cron start` di-comment/dihapus:** Ketika image di-build dan dijalankan ulang (pukul 14:24:45 UTC), provisioning dan backup awal tetap berhasil berjalan 1 kali dan menghasilkan `backup-20261204-142445` (3 file). Namun setelah ditunggu lebih dari 1 menit, tidak ada log `[BACKUP]` baru dan isi `/data/backup` tetap hanya 1 folder karena service `cron` tidak pernah aktif.

## Bukti otomasi berjalan
- Ringkasan hasil (detail lengkap di folder bukti/):
  - Detail lengkap tersimpan di folder `bukti/` (`provision-test.log`, `bukti-folder-dan-infrastruktur-berjalan/`, dan `bukti-otomasi-backup/`).
  - Saat container dijalankan pada pengujian normal, backup awal langsung terbuat (`backup-20261204-141218` berisi 3 file).
  - `cron` terbukti berjalan otomatis setiap 1 menit dengan terbentuknya folder baru secara berkala di `/data/backup`:
  - `2026-12-04 14:13:01` → `backup-20261204-141301` (3 file)
  - `2026-12-04 14:14:01` → `backup-20261204-141401` (3 file)


## Log Penggunaan AI (Level 2)

> Wajib diisi sesuai kebijakan Level 2 di [`../RUBRIK-UMUM.md`](../RUBRIK-UMUM.md). Tulis "Tidak memakai AI" pada baris pertama jika memang tidak dipakai. Hanya untuk brainstorming ide/outline — bukan untuk kode/analisis/teks akhir.

| Tanggal | Tool AI | Prompt yang diberikan | Ringkasan saran/ide AI | Bagaimana diolah jadi tulisan/kode sendiri |
|---|---|---|---|---|
| 2026-12-04 | Antigravity AI | Meminta saran opsi skenario otomasi IaaS beserta struktur umum `provision.sh`, cara konfigurasi `cron` di container Ubuntu, serta langkah pengujian dan pengecekan line ending `LF` di Windows. | Merekomendasikan skenario backup otomatis terjadwal dengan `rsync` dan `/etc/cron.d`, pemisahan script worker untuk cron, serta panduan verifikasi log via `docker exec` dan konversi `CRLF` ke `LF`. | Menentukan alur backup `/data/penting` ke `/data/backup`, menyesuaikan isi `provision.sh`, melakukan build & pengujian langsung di Docker Desktop (termasuk mengatasi error `CRLF` dan eksperimen menonaktifkan `service cron start`), lalu mengambil screenshot bukti. |
| 2026-12-05 | Claude AI | jelaskan apa saja cost untuk deploy file dan script ringan pada AWS, pastikan yang paling murah | Penjelasan detail pricelist AWS dan di arahkan ke site AWS | Melakukan penghitungan sederhana dengan region US east 1 (North Virginia) |
