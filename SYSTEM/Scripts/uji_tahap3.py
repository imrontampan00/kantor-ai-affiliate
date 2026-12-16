"""Uji Tahap 3: Manager Operasional AI dan pusat pengendali. Dijalankan di salinan, bukan data asli."""
import shutil
import sys
import tempfile
from datetime import datetime, timedelta
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import pusat_kontrol as pk  # noqa: E402

SRC = Path(sys.argv[1]).resolve() if len(sys.argv) > 1 else Path("KANTOR_AI_AFFILIATE").resolve()
hasil = []


def cek(nama, ok):
    hasil.append(ok)
    print(("PASS  " if ok else "FAIL  ") + nama)


tmp_induk = Path(tempfile.mkdtemp())
tmp = tmp_induk / "KANTOR"
shutil.copytree(SRC, tmp, ignore=shutil.ignore_patterns(".git"))
org, _ = pk.muat(tmp)
now = datetime(2026, 12, 16, 10, 0)

cek("Warna status sesuai aturan",
    pk.WARNA_STATUS["SELESAI"] == "HIJAU" and pk.WARNA_STATUS["MENUNGGU_PEMERIKSAAN"] == "KUNING"
    and pk.WARNA_STATUS["GAGAL"] == "MERAH" and pk.WARNA_STATUS["MENUNGGU_DATA"] == "ABU")

s = pk.ringkas(org, {}, now)
cek("Tanpa data, 9 agen tampil ABU (menunggu data)", len(s["agen"]) == 9 and all(a["warna"] == "ABU" for a in s["agen"]))
cek("Browser belum dijalankan terbaca benar", s["browser"]["C"]["status"] == "BELUM_DIJALANKAN")
cek("Keuangan kosong tidak diisi angka",
    s["divisi"]["A"]["status"] == "MENUNGGU_DATA" and s["divisi"]["A"].get("biaya_iklan") is None)

state = {"KEUANGAN_A": {"periode": "2026-12-15", "terverifikasi": False, "biaya_iklan": 100000,
                        "komisi_estimasi": 150000, "klik": 200, "pesanan": 5}}
s = pk.ringkas(org, state, now)
cek("Data belum terverifikasi berlabel ESTIMASI", s["divisi"]["A"]["jenis"] == "ESTIMASI")
cek("Selisih estimasi = komisi estimasi - biaya iklan", s["divisi"]["A"]["selisih_estimasi"] == 50000)

state["KEUANGAN_B"] = {"periode": "2026-12-14", "terverifikasi": True, "biaya_iklan": 1, "komisi_estimasi": 1}
s = pk.ringkas(org, state, now)
cek("Periode berbeda tidak dibandingkan", s["perbandingan"] == "PERIODE_BERBEDA_TIDAK_DIBANDINGKAN")

s = pk.ringkas(org, {"IKLAN_A": {"status": "SELESAI",
                                 "terakhir_aktif": (now - timedelta(hours=5)).isoformat()}}, now)
cek("Agen yang tidak merespons terdeteksi", any("IKLAN_A tidak merespons" in m for m in s["masalah"]))

s = pk.ringkas(org, {"BROWSER_B": {"status": "CAPTCHA"}}, now)
cek("CAPTCHA di Browser B dilaporkan sebagai masalah", any("Browser B: CAPTCHA" in m for m in s["masalah"]))

s = pk.ringkas(org, state, now)
laporan = pk.laporan_du(s, now)
cek("Laporan memuat 11 bagian wajib", all(f"{i}. " in laporan for i in range(1, 12)))
cek("Data kosong ditulis BELUM TERSEDIA", "BELUM TERSEDIA" in laporan)
cek("Estimasi dipisah dari data aktual", "Data estimasi" in laporan and "ESTIMASI" in laporan)

cek("Browser C mati: laporan ditahan",
    pk.kirim_laporan(tmp, "lap1.txt", laporan, browser_c_aktif=False) == "TERTUNDA"
    and (tmp / "CENTRAL/Reports/tertunda/lap1.txt").exists())
cek("Browser C aktif lagi: laporan tertunda dikirim ke Direktur",
    pk.kirim_tertunda(tmp) == 1 and (tmp / "CENTRAL/Communication/inbox/DIREKTUR_UTAMA/lap1.txt").exists())

html = pk.render_dashboard(s)
cek("Dashboard memuat keempat label warna",
    all(x in html for x in ["NORMAL", "PERLU PEMERIKSAAN", "MASALAH", "MENUNGGU DATA"]))

cek("Manager dilarang mengubah anggaran", any("anggaran" in l for l in org["agen"][0]["larangan"]))
cek("Modul pusat tidak punya fungsi ubah iklan",
    not any(n.startswith(("ubah", "update", "set_anggaran")) for n in dir(pk)))

shutil.rmtree(tmp_induk, ignore_errors=True)
print(f"\nHASIL: {sum(hasil)}/{len(hasil)} lulus")
sys.exit(0 if all(hasil) else 1)
