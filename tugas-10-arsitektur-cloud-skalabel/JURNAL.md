# Jurnal Proses — Tugas 10

## Setup Nginx & multi-instance
- Kendala saat konfigurasi upstream: - (Tidak ada)

## Hasil Load Test Horizontal (3 instance)
- Distribusi request per instance: Dari 300 request (concurrency 30), beban terbagi rata dengan algoritma round-robin Nginx yaitu `app1: 100 request`, `app2: 100 request`, dan `app3: 100 request` dengan waktu selesai `0.61 detik` tanpa error.

## Hasil Setelah Scale-up (4 instance)
- Distribusi request per instance: Setelah menambahkan service `app4` pada `docker-compose.yml` dan upstream `nginx.conf`, beban 300 request otomatis terbagi rata ke 4 instance yaitu `app1: 75 request`, `app2: 75 request`, `app3: 75 request`, dan `app4: 75 request` dengan waktu selesai `0.69 detik`. Beban per instance berkurang dari 100 menjadi 75 request.

## Hasil Vertical Scaling (1 instance besar)
- Latensi/kegagalan dibanding horizontal: Dengan test yang sama pada Horizontal scaling (300 request 30 concurrency), dan menggunakan setup Nginx yang hampir sama (agar test apple to apple), Vertical Scaling melakukan proses `300 request` dengan `0 error` dan dengan waktu `1.45 detik`.

## Skenario Satu Instance Dimatikan Saat Load Test
- Setup: 4 instance + Nginx, load test 5000 request (concurrency 30). Saat tes berjalan, `app2` dimatikan dengan `docker compose stop app2`.
- Hasil saat `app2` dimatikan di tengah tes: app1:1422, app2:735, app3:1421, app4:1422 | ERROR:0 | 10.01 detik.
- Hasil saat `app2` tetap mati: app1:1667, app3:1666, app4:1667 | ERROR:0 | 9.77 detik. Nginx membagi beban ke 3 instance yang hidup.
- Hasil setelah `app2` dinyalakan lagi: app1:1252, app2:1243, app3:1253, app4:1252 | ERROR:0 | 9.28 detik. Beban kembali merata.
- Observasi: Satu instance mati tidak membuat layanan down dan tidak ada request gagal. Hanya kapasitas yang turun. Berbeda dengan vertical scaling yang single point of failure.
- Bukti: `bukti/instance-mati-saat-load-test.jpg`, `bukti/instance-mati-tetap-mati.jpg`, `bukti/instance-hidup-lagi.png`

## Log Penggunaan AI (Level 2)

> Wajib diisi sesuai kebijakan Level 2 di [`../RUBRIK-UMUM.md`](../RUBRIK-UMUM.md). Tulis "Tidak memakai AI" pada baris pertama jika memang tidak dipakai. Hanya untuk brainstorming ide/outline — bukan untuk kode/analisis/teks akhir.

| Tanggal | Tool AI | Prompt yang diberikan | Ringkasan saran/ide AI | Bagaimana diolah jadi tulisan/kode sendiri |
|---|---|---|---|---|
| 30 Nov 2026 | ChatGPT | cara kerja Round Robin di Nginx, atau kenapa horizontal biasanya lebih baik untuk thundering herd | AI menjelaskan algoritma default Round Robin pada blok upstream Nginx yang membagi request secara bergiliran, serta membandingkan keunggulan Horizontal vs Vertical Scaling dari sisi kapasitas, fault tolerance, elastisitas, dan biaya. | Konsep Round Robin digunakan sebagai acuan saat menyusun upstream app_backend (3 dan 4 instance) di nginx/nginx.conf, lalu poin perbandingan Horizontal vs Vertical diolah menggunakan data hasil eksperimen load test sendiri di README.md dan JURNAL.md. |
| 30 Nov 2026 | ChatGPT | bisakah menggunakan semaphore | AI menjelaskan fungsi threading.Semaphore sebagai pembatas jumlah thread yang aktif bersamaan agar tidak semua 300 thread mengirim koneksi serentak di satu waktu dan menyebabkan overload. | Pemahaman konsep tersebut diterapkan sendiri pada load_test.py dengan menambahkan semaphore = threading.Semaphore(CONCURRENCY) dan membungkus pemanggilan request dengan with semaphore: untuk menjaga batas 30 thread aktif. |
| 1 Dec 2026 | Claude | dalam konteks kasus ini, bagaimanakan cloud infrastructure bekerja? | AI menjelaskan bagaimana dasar arsitektur cloud profesional bekerja dengan detail detail teknisnya. | Kami mencoba menganalisis bagaimaa infrastruktur cloud bekerja agar bisa dibandingkan dengan test simulasi kami. |
