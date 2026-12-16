"""Uji Tahap 1: memastikan struktur, hierarki, jadwal, dan pemisahan akun sudah benar."""
import json
import sys
from pathlib import Path

BASE = Path(sys.argv[1]).resolve() if len(sys.argv) > 1 else Path("KANTOR_AI_AFFILIATE").resolve()
hasil = []


def cek(nama, ok, detail=""):
    hasil.append(ok)
    print(("PASS  " if ok else "FAIL  ") + nama + (f" - {detail}" if detail else ""))


# 1. Folder wajib
wajib = ["CENTRAL/Manager", "CENTRAL/Dashboard", "CENTRAL/Communication", "CENTRAL/Logs", "CENTRAL/Reports",
         "DIVISI_A/TikTok_Ads", "DIVISI_A/Shopee_Orders", "DIVISI_A/Shopee_Clicks", "DIVISI_A/Performance",
         "DIVISI_A/Reports", "DIVISI_A/Logs", "DIVISI_B/TikTok_Ads", "DIVISI_B/Shopee_Orders",
         "DIVISI_B/Shopee_Clicks", "DIVISI_B/Performance", "DIVISI_B/Reports", "DIVISI_B/Logs",
         "SYSTEM/Scheduler", "SYSTEM/Agents", "SYSTEM/Browser_Profiles", "SYSTEM/Backups", "SYSTEM/Configuration"]
hilang = [f for f in wajib if not (BASE / f).is_dir()]
cek("Struktur folder lengkap", not hilang, f"hilang: {hilang}" if hilang else "22 folder ada")

# 2. Konfigurasi JSON valid
try:
    org = json.loads((BASE / "SYSTEM/Configuration/organisasi.json").read_text(encoding="utf-8"))
    json.loads((BASE / "SYSTEM/Configuration/browser.json").read_text(encoding="utf-8"))
    json.loads((BASE / "SYSTEM/Configuration/jadwal.json").read_text(encoding="utf-8"))
    cek("File konfigurasi JSON valid", True)
except Exception as e:
    cek("File konfigurasi JSON valid", False, str(e))
    org = {"agen": []}

agen = {a["id"]: a for a in org["agen"]}

# 3. Jumlah agen
cek("Jumlah agen = 9", len(agen) == 9, f"ditemukan {len(agen)}")

# 4. Setiap agen punya dokumen identitas sendiri
docs = [i for i in agen if (BASE / f"SYSTEM/Agents/{i}.md").is_file()]
cek("Setiap agen punya identitas terpisah", len(docs) == len(agen), f"{len(docs)}/{len(agen)}")

# 5. Hierarki: atasan ada, dan bawahan menunjuk balik ke atasannya
rusak = []
for a in agen.values():
    if a["atasan"] != "DIREKTUR_UTAMA" and a["atasan"] not in agen:
        rusak.append(f"{a['id']} atasan tidak dikenal")
    for b in a["bawahan"]:
        if b not in agen or agen[b]["atasan"] != a["id"]:
            rusak.append(f"{a['id']} -> {b} tidak konsisten")
cek("Hierarki atasan-bawahan konsisten", not rusak, "; ".join(rusak))

# 6. Setiap divisi: 1 SPV + 3 karyawan
for d in ["A", "B"]:
    anggota = [a for a in agen.values() if a["divisi"] == f"DIVISI_{d}"]
    spv = [a for a in anggota if a["jabatan"] == "SPV"]
    cek(f"Divisi {d} = 1 SPV + 3 karyawan", len(spv) == 1 and len(anggota) == 4, f"{len(anggota)} orang")

# 7. Jadwal iklan sesuai spesifikasi
jadwal_ok = ["00:05", "03:05", "06:05", "09:05", "12:05", "15:05", "18:05", "21:05"]
j = json.loads((BASE / "SYSTEM/Configuration/jadwal.json").read_text(encoding="utf-8"))
cek("Jadwal Analis Iklan TikTok sesuai", j["analis_iklan_tiktok"] == jadwal_ok)
cek("Jadwal Monitoring Shopee 13:05", j["monitoring_shopee"] == "13:05")

# 8. Pemisahan akun: Browser A hanya akun A, Browser B hanya akun B
akun_salah = []
for a in agen.values():
    for ak in a["akun"]:
        if a["divisi"] == "DIVISI_A" and not ak.endswith(" A"):
            akun_salah.append(f"{a['id']}:{ak}")
        if a["divisi"] == "DIVISI_B" and not ak.endswith(" B"):
            akun_salah.append(f"{a['id']}:{ak}")
        if a["divisi"] == "KANTOR_PUSAT" and a["akun"]:
            akun_salah.append(f"{a['id']} tidak boleh punya akun iklan")
cek("Akun tidak tercampur antar divisi", not akun_salah, "; ".join(akun_salah))

# 9. Manager dan agen lain tidak punya hak ubah iklan (aturan larangan wajib ada)
tanpa_larangan = [i for i, a in agen.items() if not any("anggaran" in l for l in a["larangan"])]
cek("Semua agen dilarang mengubah anggaran/kampanye", not tanpa_larangan, ", ".join(tanpa_larangan))

# 10. Browser C tidak dijadikan scheduler
br = json.loads((BASE / "SYSTEM/Configuration/browser.json").read_text(encoding="utf-8"))
cek("Browser C bukan scheduler", "scheduler" in br["browser_c"]["catatan"].lower() and "bukan" in br["browser_c"]["catatan"].lower())

print()
print(f"HASIL: {sum(hasil)}/{len(hasil)} lulus")
sys.exit(0 if all(hasil) else 1)
