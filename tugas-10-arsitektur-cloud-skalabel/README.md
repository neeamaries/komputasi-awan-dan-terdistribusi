# Tugas 10 (Pekan 10) — Arsitektur Cloud yang Skalabel

**Materi terkait:** Workload Distribution, Resource Pooling, Dynamic/Horizontal/Vertical Scalability, Load Balancing.

**Kelompok:** [Kelompok 5]
| Nama | NIM | 
| --- | --- |
| Bethari Nevyta Amaries | 103072430016 |
| Andi Athallah Radja Maliq Muhammad | 103072400034 |
| Fathir Al Farih | 103072400002 |

## Studi Kasus

Situs web tiket konser "TicketGo" **mogok total** karena tidak mampu menangani lonjakan **1 juta pengguna dalam 1 menit** saat penjualan tiket dibuka (fenomena *thundering herd*). Server tunggal mereka kehabisan koneksi dan CPU 100% dalam hitungan detik.

## 1. Bukti Distribusi Beban & Perbandingan Horizontal Scaling (3 vs 4 Instance)

Pengujian dilakukan menggunakan `load_test.py` dengan mengirimkan **300 request** secara konkuren (**concurrency = 30 thread**) ke Load Balancer Nginx (`http://localhost:8080/`).

| Skenario | Jumlah Request per Instance | Total Request | Waktu Selesai |
|---|---|---|---|
| **3 Instance (`app1`–`app3`)** | `app1`: 100, `app2`: 100, `app3`: 100 | 300 request (0 error) | 0.61 detik |
| **4 Instance (`app1`–`app4`)** | `app1`: 75, `app2`: 75, `app3`: 75, `app4`: 75 | 300 request (0 error) | 0.69 detik |

**Analisis Perbandingan 3 vs 4 Instance:**
1. **Distribusi Beban Merata (Round-Robin):** Pada konfigurasi 3 instance, Nginx membagi rata 300 request menjadi tepat **100 request per instance** (33,3% beban per server). Setelah dilakukan *scale-up* dengan menambahkan `app4`, beban kerja tiap instance turun menjadi **75 request per instance** (25% beban per server).
2. **Dampak Penurunan Beban per Node:** Dengan berkurangnya jumlah request yang harus ditangani tiap container sebesar 25%, risiko satu container kehabisan koneksi atau mengalami *overload* saat lonjakan trafik (*thundering herd*) menjadi jauh lebih kecil.
3. **Waktu Eksekusi:** Waktu total pada 3 instance (`0.61 detik`) dan 4 instance (`0.69 detik`) relatif setara karena seluruh container berjalan di satu mesin fisik (laptop) yang sama dan dibatasi oleh `CONCURRENCY = 30` pada klien penguji.

## 2. Perbandingan hasil Horizontal Scaling vs Vertical Scaling

Pengujian dilakukan menggunakan `load_test.py` dengan mengirimkan **300 request** secara konkuren (**concurrency = 30 thread**) ke Load Balancer Nginx (`http://localhost:8080/`).

| Skenario | Jumlah Request per Instance | Total Request | Waktu Selesai |
|---|---|---|---|
| **3 Instance (`app1`–`app3`)** | `app1`: 100, `app2`: 100, `app3`: 100 | 300 request (0 error) | 0.61 detik |
| **4 Instance (`app1`–`app4`)** | `app1`: 75, `app2`: 75, `app3`: 75, `app4`: 75 | 300 request (0 error) | 0.69 detik |
| **Vertical – 1 instance** | `app-vertical-scale`: 300 | 300 request (0 error) | 1.45 detik |

### Analisis

1. **Horizontal scaling lebih cepat pada kondisi yang sama.** Waktu selesai skenario vertical (1.45 detik) **2× lebih lama** dibanding horizontal 3 instance (0.61 detik). Seluruh 300 request pada skenario vertical menumpuk di satu instance, sementara itu pada horizontal beban terbagi ke beberapa instance sehingga diproses paralel.
2. **Menaikkan resource tidak otomatis menaikkan kapasitas.** Menambah `--cpus` dan `--memory` hanya membesarkan "wadah", dan tetap saja satu proses aplikasi tetap memiliki batas koneksi, thread, dan event loop sendiri. Satu instance tetap menjadi satu antrean yang harus dilewati semua request.
3. **Single point of failure.** Pada vertical scaling, jika satu-satunya instance crash atau kehabisan koneksi, seluruh layanan mati total, persis seperti yang menimpa TicketGo. Pada horizontal scaling, jika satu instance gagal, Nginx masih bisa meneruskan request ke instance lain sehingga layanan hanya turun kapasitasnya, tidak mati total.
4. **Vertical scaling punya batas atas fisik dan biaya.** Spesifikasi satu mesin tidak bisa dinaikkan tanpa batas, harganya naik tidak linier untuk mesin besar, dan umumnya perlu *restart* saat resource diubah (downtime). Horizontal scaling bisa ditambah selama dibutuhkan dan murah karena memakai instance kecil.
5. **Hasil simulasi.** Pada beban 300 request, instance vertical masih berhasil menangani semua request, hanya saja waktu proses yang lebih lambat.

## 3. Keterbatasan Simulasi dibanding Auto-Scaling cloud

Simulasi yang kami buat masih jauh berbeda dari auto-scaling cloud sungguhan seperti AWS Auto Scaling Group. Perbedaan paling jelas ada pada cara menambah instance. Di simulasi ini, saat ingin menambah `app4` kami harus mengedit `docker-compose.yml` dan `nginx.conf` sendiri, lalu menjalankan ulang container. Di cloud, hal itu dilakukan otomatis berdasarkan metrik seperti CPU atau jumlah request, tanpa ada orang yang perlu turun tangan.

Selain itu, semua container kami berjalan di satu laptop yang sama, jadi CPU, RAM, dan jaringannya dipakai bersama. Karena itu menambah instance tidak benar-benar menambah kapasitas. Hal ini terlihat dari waktu selesai 3 instance (0.61 detik) dan 4 instance (0.69 detik) yang hampir sama. Di cloud, instance baru berjalan di server yang berbeda sehingga kapasitasnya memang bertambah.

Skala pengujiannya juga jauh lebih kecil dari kondisi nyata. Kami hanya mengirim 300 request dengan 30 thread dari satu klien, padahal TicketGo menghadapi 1 juta pengguna dalam 1 menit. Load balancer-nya pun hanya satu container Nginx dengan daftar backend yang ditulis manual di `nginx.conf`, tanpa health check dan tanpa service discovery. Artinya, kalau Nginx mati, seluruh sistem ikut mati. Simulasi ini juga tidak mencakup scale-in (mematikan instance saat trafik sudah turun supaya hemat biaya), penyebaran ke beberapa zona ketersediaan, dan penggantian otomatis instance yang rusak.

Supaya proses manual ini bisa menjadi otomatis, ada beberapa komponen yang dibutuhkan. Pertama, metric collector seperti Amazon CloudWatch atau Prometheus dengan cAdvisor, yang mengumpulkan data CPU, memori, jumlah request, dan latensi secara berkala. Kedua, auto-scaler seperti AWS Auto Scaling Group atau Kubernetes HPA, yang membandingkan data tersebut dengan aturan yang sudah ditentukan, misalnya menambah instance bila CPU di atas 70% dan menguranginya bila CPU di bawah 30%. Ketiga, orchestrator seperti Launch Template, Kubernetes, atau Docker Swarm, yang menjalankan keputusan auto-scaler dengan membuat atau menghapus instance dari template yang sama.

Keempat, health check, yang memeriksa apakah setiap instance masih sehat sehingga instance yang bermasalah bisa dikeluarkan dari rotasi dan diganti. Kelima, service discovery seperti Target Group di AWS ALB atau Consul, yang mendaftarkan instance baru ke load balancer secara otomatis sehingga kita tidak perlu mengedit `nginx.conf` lagi. Terakhir, pengaturan cooldown serta batas minimum dan maksimum instance, agar jumlah instance tidak naik-turun terlalu sering dan biayanya tetap terkendali.

Jika semua komponen itu ada, alurnya berjalan sendiri: metric collector membaca beban, auto-scaler menilainya, orchestrator membuat instance baru, instance yang lolos health check didaftarkan ke load balancer, lalu trafik terbagi ke instance tersebut. Saat beban turun, alurnya berjalan sebaliknya sehingga instance yang berlebih dimatikan.

## 4 .  Skenario Satu Instance Dimatikan Saat Load Test
- Setup: 4 instance (`app1`–`app4`) + Nginx, load test 5000 request dengan concurrency 30 (jumlah request dinaikkan sementara dari 300 supaya sempat mematikan instance di tengah tes). Saat load test berjalan, `app2` dimatikan dengan `docker compose stop app2` dari terminal lain.
- Hasil saat `app2` dimatikan di tengah tes: `app1: 1422`, `app2: 735`, `app3: 1421`, `app4: 1422`, selesai dalam `10.01 detik`, `ERROR: 0`. Total 5000 request. `app2` hanya sempat menangani 735 request sebelum mati, sedangkan instance lain menerima lebih banyak dari jatah normal (sekitar 1250).
- Hasil saat `app2` tetap mati: `app1: 1667`, `app3: 1666`, `app4: 1667`, selesai dalam `9.77 detik`, `ERROR: 0`. Nginx tidak lagi mengirim request ke `app2` dan membagi rata ke tiga instance yang hidup.
- Hasil setelah `app2` dinyalakan lagi dengan `docker compose start app2`: `app1: 1252`, `app2: 1243`, `app3: 1253`, `app4: 1252`, selesai dalam `9.28 detik`, `ERROR: 0`. `app2` kembali menerima request dan beban kembali merata.
- Kesimpulan: dalam percobaan ini kematian satu instance tidak membuat layanan mati dan tidak ada request yang gagal. Kapasitas hanya turun karena beban dialihkan ke instance lain. Ini berbeda dengan vertical scaling, di mana satu-satunya instance yang mati berarti layanan berhenti total.
- Bukti: `bukti/instance-mati-saat-load-test.jpg`, `bukti/instance-mati-tetap-mati.jpg`, `bukti/instance-hidup-lagi.png`.

## Tugas Kelompok

Simulasikan (di laptop, memakai Docker Compose) sebuah arsitektur dengan **Load Balancer** di depan **beberapa instance aplikasi identik**, lalu buktikan dengan load test sederhana bahwa distribusi beban benar-benar terjadi.

### Yang Sudah Disediakan

- `app/app.py` — skeleton server HTTP super sederhana yang mengembalikan ID instance-nya sendiri (supaya kalian bisa melihat request mana ditangani instance mana).
- `nginx/nginx.conf` — skeleton konfigurasi Nginx sebagai Load Balancer, dengan 3 backend (`app1`, `app2`, `app3`).
- `docker-compose.yml` — skeleton yang menjalankan 3 instance `app` + 1 `nginx` sebagai LB.
- `load_test.py` — skeleton script pengirim request konkuren untuk menguji distribusi beban.

### Langkah Kerja

1. Lengkapi `# TODO` di `app/app.py` (kembalikan `INSTANCE_ID` dari environment variable di response).
2. Lengkapi `# TODO` di `nginx/nginx.conf` (buat `upstream` block berisi 3 backend, gunakan di `proxy_pass`).
3. Jalankan:
   ```bash
   docker compose up --build
   ```
4. Lengkapi `load_test.py` untuk mengirim **N request konkuren** (mis. 300 request, 30 thread) ke `http://localhost:8080/`, lalu hitung berapa kali masing-masing instance (`app1`/`app2`/`app3`) menangani request — buktikan beban **terdistribusi**, bukan selalu ke satu instance saja.
5. **Simulasikan scale-up manual**: tambah 1 instance lagi (`app4`) di `docker-compose.yml` + `nginx.conf`, restart, ulangi load test, bandingkan distribusi beban.
6. **Simulasikan Vertical Scaling** untuk perbandingan: jalankan **1 instance saja** tapi beri batas resource lebih besar (`docker run --cpus=2 --memory=1g ...` atau field `deploy.resources` di compose), lakukan load test yang sama, catat latensi/kegagalan dibanding skenario horizontal 3 instance.

## Analisis yang Wajib Ditulis di `README.md`

1. Bukti distribusi beban (angka request per instance) dari load test horizontal.
2. Perbandingan hasil **Horizontal Scaling (3-4 instance kecil)** vs **Vertical Scaling (1 instance besar)** — mana yang lebih tangguh untuk skenario *thundering herd* seperti TicketGo, dan kenapa.
3. Jelaskan **keterbatasan simulasi ini** dibanding *auto-scaling* cloud sungguhan (mis. AWS Auto Scaling Group): di sini kalian menambah instance **manual**, sedangkan cloud asli menambah/mengurangi instance **otomatis berdasarkan metrik** (CPU, jumlah request) tanpa campur tangan manusia. Jelaskan komponen apa yang dibutuhkan agar proses manual kalian bisa jadi otomatis (mis. metric collector + auto-scaler + health check).

## Struktur Submission

```
tugas-10-arsitektur-cloud-skalabel/
├── README.md
├── JURNAL.md
├── docker-compose.yml
├── app/
│   └── app.py
├── nginx/
│   └── nginx.conf
├── load_test.py
└── bukti/          # Output load test (horizontal vs vertical), screenshot docker compose ps
```

## Rubrik Penilaian (Tugas 10)

| Komponen | Bobot | Kriteria |
|---|---|---|
| LB & multi-instance berjalan | 30% | Nginx berhasil mendistribusikan request ke ≥3 instance berbeda |
| Load test & bukti distribusi | 25% | Angka konkret request per instance, bukan klaim tanpa data |
| Analisis Horizontal vs Vertical | 25% | Perbandingan berbasis hasil eksperimen sendiri, bukan teori generik |
| Analisis keterbatasan vs auto-scaling nyata | 10% | Paham perbedaan simulasi manual vs mekanisme otomatis di cloud asli |
| Proses & kontribusi kelompok | 10% | `JURNAL.md`, commit history |

## Batasan Penggunaan AI (Level 2)

Kebijakan **Level 2 (AI Assisted Idea Generation & Structuring)** berlaku — lihat [`../RUBRIK-UMUM.md`](../RUBRIK-UMUM.md). Boleh bertanya konsep umum load balancing ke AI; **tidak boleh** meminta AI menuliskan isi `# TODO` di `app/app.py`, `nginx/nginx.conf`, atau `load_test.py`. Catat pemakaian AI di "Log Penggunaan AI" pada `JURNAL.md`.

- `JURNAL.md` wajib mencatat apa yang terjadi jika satu instance `app` dimatikan saat load test berjalan (jalankan skenario ini dan catat hasilnya, jangan cuma diklaim tanpa data).
