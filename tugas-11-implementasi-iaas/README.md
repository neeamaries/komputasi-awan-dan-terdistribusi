# Tugas 11 (Pekan 11) — Implementasi IaaS

**Materi terkait:** Infrastructure as a Service (IaaS).

## Studi Kasus

Sebuah perusahaan butuh **server Linux kustom** untuk menjalankan script otomasi internal (mis. backup rutin, pembersihan log, health check) dengan **biaya minimal**.

## Kenapa Docker, Bukan AWS/Azure Free Tier?

Materi IaaS biasanya diajarkan dengan provisioning VM sungguhan di AWS EC2/Azure Free Tier. Di kelas ini, kita **sengaja mengganti dengan Docker container** sebagai simulasi VM, supaya:
- Tidak ada risiko tidak sengaja kena biaya (VM cloud tetap bisa menagih walau "free tier" jika lupa dimatikan, kena data transfer, dsb).
- Tidak perlu kartu kredit/verifikasi identitas untuk daftar akun cloud.
- Semua bisa dikerjakan offline di laptop, kapan saja, tanpa kuota internet besar.

**Konsekuensi yang harus kalian sadari dan analisis** (bagian penting dari penilaian tugas ini): container Docker **bukan virtualisasi penuh** seperti VM sungguhan — container berbagi kernel dengan host, sedangkan VM (baik on-premise via VirtualBox maupun di cloud) punya kernel sendiri yang terisolasi penuh lewat hypervisor. Ini akan kalian bahas di bagian analisis.

## Tugas Kelompok

1. Buat `Dockerfile` yang mensimulasikan "VM Linux kustom" — mulai dari base image OS penuh (bukan `-slim`/`-alpine`), lalu install tools yang dibutuhkan skrip otomasi kalian (mis. `cron`, `rsync`, `curl`).
2. Tulis `provision.sh` — script Bash otomasi **perusahaan** yang benar-benar berguna, pilih salah satu skenario (atau buat versi kalian sendiri, jelaskan di README):
   - **Backup otomatis**: mem-backup sebuah folder ke folder lain terjadwal (pakai `cron`).
   - **Log rotation & cleanup**: menghapus/mengompres log lebih dari N hari.
   - **Health check**: mengecek periodik apakah sebuah service (mis. port tertentu) masih hidup, dan mencatat ke file log jika mati.
3. `Dockerfile` harus meng-copy `provision.sh` ke dalam image dan menjalankannya sebagai bagian dari startup container (simulasi: begitu "VM" menyala, otomasi langsung aktif — seperti *user data script* di EC2).
4. Buktikan otomasi benar-benar berjalan di dalam container (mis. tunjukkan file backup baru muncul, atau log rotation terjadi, atau health check mendeteksi service mati) — screenshot/log di `bukti/`.

## Cara Menjalankan

```bash
docker build -t foodgo-custom-vm .
docker run --rm -it foodgo-custom-vm
```

## Analisis yang Wajib Ditulis di `README.md`

1. Jelaskan mengapa skenario ini termasuk **IaaS** (bukan PaaS/SaaS) — kaitkan dengan siapa yang bertanggung jawab mengelola apa (OS, runtime, aplikasi) di model IaaS.
2. Jelaskan **perbedaan Docker container vs VM sungguhan** (isolasi kernel, overhead, use case mana yang lebih cocok untuk container vs VM) — dan kapan simulasi Docker ini **tidak cukup** merepresentasikan IaaS asli (mis. jika perusahaan butuh kernel Linux custom atau OS berbeda dari host).
3. Estimasi kasar: jika ini benar-benar di-deploy ke VM cloud (mis. AWS EC2 t2.micro Free Tier), instance seperti apa yang dibutuhkan dan berapa biayanya jika keluar dari batas free tier?

## Hasil Analisis Kelompok

## 1. Mengapa Skenario Ini Termasuk IaaS (Bukan PaaS/SaaS)

Perusahaan dalam studi kasus membutuhkan **server Linux kustom** untuk menjalankan script otomasi internal (backup, pembersihan log, health check). Perusahaan sendiri yang menentukan OS-nya, memasang tools (cron, rsync, curl), menulis provision.sh, dan menjadwalkan job. Yang disediakan pihak lain hanya infrastruktur dasarnya: mesin, penyimpanan, dan jaringan. Pola pembagian tanggung jawab seperti ini adalah ciri **Infrastructure as a Service (IaaS)**.

### Tanggung Jawab Service 

| Lapisan | IaaS | PaaS | SaaS |
|---|---|---|---|
| Aplikasi / script otomasi (`provision.sh`, cron job) | Perusahaan | Perusahaan | Provider |
| Data (isi folder backup, log) | Perusahaan | Perusahaan | Perusahaan |
| Runtime & tools (`cron`, `rsync`, `curl`) | **Perusahaan** | Provider | Provider |
| Sistem operasi (Ubuntu, patch, user, konfigurasi) | **Perusahaan** | Provider | Provider |
| Virtualisasi (hypervisor) | Provider | Provider | Provider |
| Server fisik, storage, jaringan | Provider | Provider | Provider |

Pada IaaS, tanggung jawab perusahaan mencakup **OS ke atas**. Itu sebabnya kebutuhan "server kustom" cocok dengan IaaS.

### Mengapa Bukan PaaS

Pada PaaS (misalnya Heroku, Google App Engine, AWS Elastic Beanstalk), perusahaan hanya mengunggah kode aplikasi. OS dan runtime diatur provider, sehingga perusahaan tidak bisa memasang paket sembarang atau menjalankan `cron` dan `rsync` di level sistem. Kebutuhan akan kontrol penuh atas OS tidak terpenuhi.

### Mengapa Bukan SaaS

SaaS (misalnya Google Workspace, Dropbox) adalah aplikasi jadi yang tinggal dipakai. Perusahaan tidak dapat menjalankan script buatan sendiri di dalamnya. Skenario ini justru menuntut perusahaan menulis dan menjalankan otomasinya sendiri, jadi bukan SaaS.

## 2. Docker Container vs VM

### Perbedaan Arsitektur

- **VM (Virtual Machine)** berjalan di atas hypervisor (VirtualBox, KVM, atau Nitro pada AWS EC2). Setiap VM membawa guest OS lengkap dengan kernel sendiri dan hardware virtual (CPU, RAM, disk, NIC). Antar-VM terisolasi di level hardware virtual.
- **Docker container** berjalan di atas container engine dan **berbagi kernel dengan host**. Isolasinya dibuat oleh fitur kernel Linux, yaitu namespaces (membatasi apa yang terlihat: proses, jaringan, filesystem) dan *cgroups* (membatasi resource: CPU, RAM).

### Perbandingan

| Aspek | Docker Container | VM Sungguhan |
|---|---|---|
| Kernel | Berbagi kernel host | Kernel sendiri per VM |
| Isolasi | Level proses | Level hardware virtual |
| Overhead | Kecil, tidak ada guest OS terpisah | Besar, setiap VM menjalankan OS penuh |
| Ukuran | Sekitar ratusan MB | Beberapa GB |
| Waktu start | Detik | Menit |
| Kepadatan | Ratusan container per host | Puluhan VM per host |
| OS yang bisa dipakai | Harus kompatibel dengan kernel host (container Linux butuh kernel Linux) | Bebas (Linux, Windows, BSD, dll.) |
| Init system | Umumnya tanpa systemd, satu proses utama | Boot penuh dengan systemd/init |
| Penyimpanan | Efemeral secara default (hilang bila container dihapus) | Disk persisten (mis. EBS) |

### Use Case

**Container** cocok untuk
- Microservices dan aplikasi stateless.
- Pipeline CI/CD serta lingkungan development dan testing.
- Scaling cepat dan deployment berulang yang konsisten.

**VM** cocok untuk
- Workload yang butuh isolasi keamanan kuat (multi-tenant, compliance).
- Aplikasi yang butuh OS atau kernel berbeda atau khusus.
- Server stateful yang berjalan lama dan butuh disk persisten.
- Aplikasi legacy yang mengharapkan lingkungan server utuh.

### Kapan Simulasi Docker Ini Tidak Cukup Merepresentasikan IaaS Asli

1. **Perusahaan butuh kernel Linux kustom.** Container memakai kernel host, sehingga versi kernel, modul kernel, parameter `sysctl` tertentu, atau eBPF tidak bisa diubah bebas dari dalam container. Pada VM asli, kernel bisa diganti sepenuhnya.
2. **Perusahaan butuh OS yang berbeda dari host.** Container Linux tidak bisa menjalankan Windows Server atau BSD. Pada IaaS asli, pilihan OS bebas. (Pada Docker Desktop di Windows, container Linux sebenarnya berjalan di dalam VM ringan seperti WSL2, jadi "kernel host" yang dibagi adalah kernel VM tersebut.)
3. **Isolasi keamanan.** Celah pada kernel host bisa berdampak ke semua container. Isolasi hypervisor pada VM jauh lebih kuat, terutama untuk lingkungan multi-tenant.
4. **Tidak ada boot penuh dan systemd.** Pada VM asli, `cron` berjalan sebagai service lewat systemd. Di container, `cron` harus dinyalakan manual oleh `provision.sh` dan prosesnya harus ditahan di foreground.
5. **Penyimpanan tidak persisten.** Dengan `docker run --rm`, semua data (hasil backup, log) hilang saat container berhenti. VM asli punya disk persisten yang bertahan setelah reboot.
6. **Jaringan dan layanan cloud tidak tersimulasi.** Konsep seperti security group, IP publik, VPC, dan snapshot disk tidak ada pada simulasi ini.


## Struktur Submission

```
tugas-11-implementasi-iaas/
├── README.md      # Analisis IaaS + perbedaan Docker vs VM
├── JURNAL.md
├── Dockerfile
├── provision.sh
└── bukti/          # Bukti otomasi berjalan (log, screenshot)
```

## Rubrik Penilaian (Tugas 11)

| Komponen | Bobot | Kriteria |
|---|---|---|
| `Dockerfile` valid & ter-build | 20% | Image berhasil dibangun dari base OS penuh |
| Script otomasi benar-benar berfungsi | 35% | Bukti nyata (log/screenshot) otomasi berjalan sesuai skenario dipilih |
| Analisis IaaS & keterbatasan simulasi Docker | 30% | Paham perbedaan container vs VM, bukan sekadar definisi |
| Proses & kontribusi kelompok | 15% | `JURNAL.md`, commit history |

## Batasan Penggunaan AI (Level 2)

Kebijakan **Level 2 (AI Assisted Idea Generation & Structuring)** berlaku — lihat [`../RUBRIK-UMUM.md`](../RUBRIK-UMUM.md). Boleh bertanya opsi skenario otomasi apa saja yang umum dipakai; **tidak boleh** meminta AI menuliskan isi `provision.sh` atau `Dockerfile` secara lengkap. Catat pemakaian AI di "Log Penggunaan AI" pada `JURNAL.md`.

- `JURNAL.md` wajib menjelaskan fungsi tiap bagian `provision.sh` yang kalian tulis, termasuk apa yang terjadi jika salah satu baris dihapus (coba sendiri dan catat hasilnya).
