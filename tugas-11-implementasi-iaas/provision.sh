#!/bin/bash
# Tugas 11 - Script Otomasi Perusahaan
# Backup otomatis terjadwal

# Pilih SATU skenario di bawah (atau buat versi kalian sendiri, jelaskan di README.md):
#   1. Backup otomatis terjadwal
#   2. Log rotation & cleanup
#   3. Health check periodik
#
# Skeleton ini memberi kerangka umum. Isi TODO sesuai skenario pilihan kelompok.

set -euo pipefail

LOG_FILE="/opt/provision/provision.log"
SOURCE_DIR="/data/penting"
BACKUP_DIR="/data/backup"
BACKUP_SCRIPT="/opt/provision/backup.sh"
CRON_FILE="/etc/cron.d/auto-backup"

log() {
    echo "$(date '+%Y-%m-%d %H:%M:%S') - $1" | tee -a "$LOG_FILE"
}

log "Provisioning dimulai - simulasi VM baru menyala"
mkdir -p "$SOURCE_DIR" "$BACKUP_DIR"
# TODO 1: implementasikan skenario otomasi yang kalian pilih di sini.
# Contoh skenario Backup:
#   SOURCE_DIR="/data/penting"
#   BACKUP_DIR="/data/backup"
#   mkdir -p "$SOURCE_DIR" "$BACKUP_DIR"
#   cp -r "$SOURCE_DIR"/* "$BACKUP_DIR/backup-$(date +%Y%m%d-%H%M%S)/" 2>/dev/null || true
#   log "Backup selesai ke $BACKUP_DIR"
#
# Contoh skenario Log Rotation:
#   LOG_DIR="/var/log/aplikasi"
#   find "$LOG_DIR" -type f -mtime +7 -exec rm {} \;
#   log "Log lebih dari 7 hari dibersihkan"
#
# Contoh skenario Health Check:
#   while true; do
#     if ! curl -sf http://localhost:8000/health > /dev/null; then
#       log "PERINGATAN: service tidak merespons!"
#     else
#       log "Service sehat"
#     fi
#     sleep 30
#   done

#log "TODO: implementasikan skenario otomasi yang dipilih kelompok"
if [ -z "$(ls -A "$SOURCE_DIR")" ]; then
    echo "id,menu,jumlah,total" > "$SOURCE_DIR/transaksi.csv"
    echo "1,Nasi Goreng,2,50000" >> "$SOURCE_DIR/transaksi.csv"
    echo "APP_ENV=production" > "$SOURCE_DIR/konfigurasi.conf"
    echo "Laporan harian operasional perusahaan." > "$SOURCE_DIR/laporan-harian.txt"
    log "Data sampel dibuat di $SOURCE_DIR"
fi

cat << 'EOF' > "$BACKUP_SCRIPT"
#!/bin/bash
set -euo pipefail

SOURCE_DIR="/data/penting"
BACKUP_DIR="/data/backup"
LOG_FILE="/opt/provision/provision.log"
TIMESTAMP="$(date '+%Y%m%d-%H%M%S')"
TARGET_DIR="$BACKUP_DIR/backup-$TIMESTAMP"

mkdir -p "$TARGET_DIR"

if command -v rsync >/dev/null 2>&1; then
    rsync -a "$SOURCE_DIR/" "$TARGET_DIR/"
else
    cp -a "$SOURCE_DIR/." "$TARGET_DIR/"
fi

FILE_COUNT=$(find "$TARGET_DIR" -type f | wc -l)
echo "$(date '+%Y-%m-%d %H:%M:%S') - [BACKUP] Berhasil mem-backup $FILE_COUNT file ke $TARGET_DIR" >> "$LOG_FILE"
EOF
chmod +x "$BACKUP_SCRIPT"
log "Script backup dibuat di $BACKUP_SCRIPT"

"$BACKUP_SCRIPT"

cat << 'EOF' > "$CRON_FILE"
SHELL=/bin/bash
PATH=/usr/local/sbin:/usr/local/bin:/sbin:/bin:/usr/sbin:/usr/bin
* * * * * root /opt/provision/backup.sh
EOF
chmod 0644 "$CRON_FILE"
service cron start
log "Cron job aktif ($CRON_FILE) - backup otomatis berjalan setiap 1 menit"
log "Provisioning selesai"


# Jaga container tetap hidup agar bisa diamati (hapus baris ini jika skenario
# kalian memang dimaksudkan untuk exit setelah selesai, mis. one-shot backup).
tail -f /dev/null
