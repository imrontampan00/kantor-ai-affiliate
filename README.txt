KANTOR AI AFFILIATE

Isi proyek:
- CENTRAL/   : pusat pengendali, komunikasi, laporan pusat, log
- DIVISI_A/  : data dan laporan Divisi A
- DIVISI_B/  : data dan laporan Divisi B
- SYSTEM/    : agen, konfigurasi, skrip, profil browser, cadangan

Cara menjalankan semua uji (Windows):
  Klik dua kali SYSTEM\Scripts\jalankan_semua.bat

Status saat ini:
- Tahap 1 (struktur dan 9 agen): 12/12 uji lulus
- Tahap 2 (komunikasi dan pengawasan SPV): 10/10 uji lulus
- Tahap 3 (manager dan pusat pengendali): 17/17 uji lulus
- Tahap 4 (scheduler) belum dimulai, menunggu persetujuan Direktur Utama

Aturan penting:
- Jangan menyimpan password di folder ini. Login browser dilakukan manual.
- File di SYSTEM\Browser_Profiles, CENTRAL\Logs, dan CENTRAL\Communication\inbox tidak ikut git (lihat .gitignore).
