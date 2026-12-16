"""Tahap 1 - Kantor AI Affiliate: membuat struktur folder dan 9 agen AI terpisah.

Cara pakai (Windows):
    py -3 buat_kantor.py "C:\\KANTOR_AI_AFFILIATE"
"""
import json
import sys
from pathlib import Path

BASE = Path(sys.argv[1]).resolve() if len(sys.argv) > 1 else Path("KANTOR_AI_AFFILIATE").resolve()

TREE = {
    "CENTRAL": ["Manager", "Dashboard", "Communication", "Logs", "Reports"],
    "DIVISI_A": ["TikTok_Ads", "Shopee_Orders", "Shopee_Clicks", "Performance", "Reports", "Logs"],
    "DIVISI_B": ["TikTok_Ads", "Shopee_Orders", "Shopee_Clicks", "Performance", "Reports", "Logs"],
    "SYSTEM": ["Scheduler", "Agents", "Browser_Profiles", "Backups", "Configuration"],
}

JADWAL_IKLAN = ["00:05", "03:05", "06:05", "09:05", "12:05", "15:05", "18:05", "21:05"]

LARANGAN_UMUM = [
    "Mengubah anggaran, kampanye, target, atau pengaturan iklan.",
    "Mengubah pengaturan akun atau transaksi.",
    "Membagikan kredensial login atau memakai akun divisi lain.",
    "Melewati CAPTCHA atau sistem keamanan.",
    "Membuat angka pengganti jika data gagal diambil.",
]


def agen(id_, nama, jabatan, divisi, atasan, bawahan, browser, akun, jadwal, tugas, lapor_ke):
    return {
        "id": id_,
        "nama": nama,
        "jabatan": jabatan,
        "divisi": divisi,
        "atasan": atasan,
        "bawahan": bawahan,
        "browser": browser,
        "akun": akun,
        "jadwal": jadwal,
        "tugas": tugas,
        "jalur_pelaporan": lapor_ke,
        "larangan": LARANGAN_UMUM,
        "status_awal": "BELUM_DIJALANKAN",
    }


def daftar_agen():
    agents = [
        agen("MOA", "Manager Operasional AI", "Manager Operasional AI", "KANTOR_PUSAT",
             "DIREKTUR_UTAMA", ["SPV_A", "SPV_B"], "C", [],
             "Pengawasan berkelanjutan",
             ["Mengawasi seluruh karyawan dan kedua divisi.",
              "Memantau status Browser A, B, dan C.",
              "Memeriksa laporan kedua SPV.",
              "Mengatur prioritas dan bantuan lintas divisi.",
              "Membuat laporan perusahaan untuk Direktur Utama."],
             "DIREKTUR_UTAMA"),
    ]
    for d in ["A", "B"]:
        br = d  # Browser A untuk Divisi A, Browser B untuk Divisi B
        agents.append(agen(f"SPV_{d}", f"SPV Divisi {d}", "SPV", f"DIVISI_{d}",
                           "MOA", [f"IKLAN_{d}", f"SHOPEE_{d}", f"PERF_{d}"], "-", [],
                           "Pengawasan berkelanjutan dan pemeriksaan laporan",
                           ["Mengawasi anggota divisi.", "Memastikan jadwal monitoring dipatuhi.",
                            "Memeriksa kualitas dan kelengkapan laporan.",
                            "Mengajukan atau menyetujui bantuan lintas divisi.",
                            "Melaporkan hasil kepada Manager Operasional AI."],
                           "MOA"))
        agents.append(agen(f"IKLAN_{d}", f"Analis Iklan TikTok {d}", "Analis Iklan TikTok",
                           f"DIVISI_{d}", f"SPV_{d}", [], br, [f"TikTok Ads {d}"],
                           "Setiap 3 jam pada menit 05: " + ", ".join(JADWAL_IKLAN),
                           ["Membuka dashboard TikTok Ads sesuai divisi.",
                            "Mencatat biaya iklan, tayangan, klik, CPC, CPM, konversi, dan ROAS jika tersedia.",
                            "Membandingkan dengan pemeriksaan sebelumnya dan mencatat perubahan tidak wajar.",
                            "Membuat laporan setiap pemeriksaan dan mengirimkannya kepada SPV."],
                           f"SPV_{d}"))
        agents.append(agen(f"SHOPEE_{d}", f"Monitoring Pesanan Shopee {d}", "Monitoring Pesanan Shopee",
                           f"DIVISI_{d}", f"SPV_{d}", [], br, [f"Shopee Affiliate {d}"],
                           "Setiap hari pukul 13:05 WIB",
                           ["Mengunduh laporan pesanan dan laporan klik.",
                            "Memastikan file berhasil diunduh dan dapat dibaca.",
                            "Mengunggah kedua laporan ke folder divisi.",
                            "Mencatat waktu download dan membuat laporan jika gagal."],
                           f"SPV_{d}"))
        agents.append(agen(f"PERF_{d}", f"Analis Performa {d}", "Analis Performa",
                           f"DIVISI_{d}", f"SPV_{d}", [], "-", [],
                           "Setelah data TikTok, pesanan Shopee, dan klik Shopee lengkap dan tervalidasi",
                           ["Menunggu data dari ketiga sumber.",
                            "Memeriksa kelengkapan, periode, data ganda, format angka, dan kesamaan periode.",
                            "Membuat analisis hanya jika data lengkap; jika belum, status MENUNGGU_DATA.",
                            "Mengirim hasil kepada SPV."],
                           f"SPV_{d}"))
    return agents


def tulis(path: Path, isi: str):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(isi, encoding="utf-8")


def main():
    # 1. Struktur folder
    for root, subs in TREE.items():
        for s in subs:
            (BASE / root / s).mkdir(parents=True, exist_ok=True)
    for b in ["browser_a", "browser_b", "browser_c"]:
        tulis(BASE / "SYSTEM" / "Browser_Profiles" / b / "LIHAT_DULU.txt",
              "Folder profil browser. Login dilakukan manual oleh Direktur Utama di komputer ini.\n"
              "Jangan menyimpan password di folder ini.\n")

    agents = daftar_agen()

    # 2. Konfigurasi organisasi
    org = {
        "nama_kantor": "KANTOR AI AFFILIATE",
        "zona_waktu": "Asia/Jakarta",
        "direktur": "DIREKTUR_UTAMA (bukan bagian dari 9 agen)",
        "jumlah_agen": len(agents),
        "agen": agents,
    }
    tulis(BASE / "SYSTEM" / "Configuration" / "organisasi.json",
          json.dumps(org, ensure_ascii=False, indent=2))

    # 3. Konfigurasi browser
    browser = {
        "browser_a": {"divisi": "A", "akun": ["TikTok Ads A", "Shopee Affiliate A"], "profil": "SYSTEM/Browser_Profiles/browser_a"},
        "browser_b": {"divisi": "B", "akun": ["TikTok Ads B", "Shopee Affiliate B"], "profil": "SYSTEM/Browser_Profiles/browser_b"},
        "browser_c": {"divisi": "PUSAT", "akun": [], "profil": "SYSTEM/Browser_Profiles/browser_c",
                      "catatan": "Hanya pengendali dan dashboard. Bukan mesin scheduler."},
        "aturan": ["Browser A dan B memakai sesi login sendiri dan tidak boleh saling memakai akun.",
                   "Jika satu browser gagal, browser lain tetap bekerja."],
    }
    tulis(BASE / "SYSTEM" / "Configuration" / "browser.json", json.dumps(browser, ensure_ascii=False, indent=2))

    # 4. Jadwal
    jadwal = {
        "zona_waktu": "Asia/Jakarta",
        "analis_iklan_tiktok": JADWAL_IKLAN,
        "monitoring_shopee": "13:05",
        "analis_performa": "Setelah data lengkap dan tervalidasi",
        "catatan": "Scheduler harus berjalan sendiri, tidak bergantung pada Browser C.",
    }
    tulis(BASE / "SYSTEM" / "Configuration" / "jadwal.json", json.dumps(jadwal, ensure_ascii=False, indent=2))

    # 5. Status pekerjaan
    status = ["BELUM_DIKERJAKAN", "MENUNGGU_DATA", "SEDANG_DIKERJAKAN", "MENUNGGU_PEMERIKSAAN",
              "MEMBUTUHKAN_BANTUAN", "SELESAI", "GAGAL"]
    tulis(BASE / "SYSTEM" / "Configuration" / "status.json",
          json.dumps({"status_pekerjaan": status}, ensure_ascii=False, indent=2))

    # 6. Dokumen identitas per agen
    for a in agents:
        isi = [f"# {a['nama']} ({a['id']})", "",
               f"- Jabatan: {a['jabatan']}",
               f"- Unit: {a['divisi']}",
               f"- Atasan: {a['atasan']}",
               f"- Bawahan: {', '.join(a['bawahan']) or '-'}",
               f"- Browser: {a['browser']}",
               f"- Akun: {', '.join(a['akun']) or '-'}",
               f"- Jadwal: {a['jadwal']}",
               f"- Jalur pelaporan: {a['jalur_pelaporan']}", "",
               "## Tugas"] + [f"{i}. {t}" for i, t in enumerate(a["tugas"], 1)] + \
              ["", "## Larangan"] + [f"- {l}" for l in a["larangan"]] + \
              ["", "## Wajib dilaporkan jika terjadi",
               "- Akun logout, CAPTCHA, verifikasi keamanan, browser crash, koneksi terputus.",
               "- Data tidak muncul, download/upload gagal, data kosong atau ganda.",
               "- Setiap masalah mencantumkan: nama akun, browser, karyawan, waktu, jenis, bukti, dampak, status."]
        tulis(BASE / "SYSTEM" / "Agents" / f"{a['id']}.md", "\n".join(isi) + "\n")

    # 7. Jalur komunikasi: template pesan
    template = {
        "pengirim": "",
        "penerima": "",
        "waktu": "YYYY-MM-DD HH:MM WIB",
        "nama_pekerjaan": "",
        "prioritas": "RENDAH | SEDANG | TINGGI",
        "batas_waktu": "",
        "status": "BELUM_DIKERJAKAN",
        "hasil_pekerjaan": "",
    }
    tulis(BASE / "CENTRAL" / "Communication" / "template_pesan.json",
          json.dumps(template, ensure_ascii=False, indent=2))
    tulis(BASE / "CENTRAL" / "Communication" / "ALUR.txt",
          "Analis -> SPV -> Manager Operasional AI -> Direktur Utama\n"
          "Antar-SPV diperbolehkan untuk meminta bantuan, membagi pekerjaan, menyampaikan masalah, dan memeriksa status.\n"
          "Manager Operasional AI harus dapat melihat seluruh komunikasi penting.\n")

    # 8. README
    tulis(BASE / "README.txt",
          "KANTOR AI AFFILIATE - Tahap 1 (fondasi)\n\n"
          "Isi:\n"
          "- Struktur folder sesuai Bagian 9 master prompt.\n"
          "- 9 agen dengan identitas terpisah di SYSTEM\\Agents\\.\n"
          "- Konfigurasi organisasi, browser, jadwal, dan status di SYSTEM\\Configuration\\.\n"
          "- Tahap 1 belum menjalankan browser, login, atau scheduler.\n\n"
          "Uji struktur: py -3 uji_kantor.py \"<folder ini>\"\n")

    print(f"Selesai membuat: {BASE}")
    print(f"Jumlah agen: {len(agents)}")


if __name__ == "__main__":
    main()
