"""Tahap 3 - Manager Operasional AI dan pusat pengendali (Kantor AI Affiliate).

- Membaca status agen dan browser dari SYSTEM/Configuration/status_agen.json.
- Menandai agen yang tidak merespons, browser yang CAPTCHA/logout/gagal, dan data yang belum ada.
- Menyusun laporan pusat (11 bagian sesuai Bagian 14) dan dashboard.
- Laporan ditahan jika Browser C tidak aktif, lalu dikirim saat Browser C kembali.
Tidak pernah mengisi angka yang belum ada, dan tidak punya fungsi untuk mengubah iklan.
"""
import json
import sys
from datetime import datetime, timedelta
from pathlib import Path

WARNA_STATUS = {
    "BELUM_DIKERJAKAN": "ABU", "BELUM_DIJALANKAN": "ABU", "MENUNGGU_DATA": "ABU",
    "SEDANG_DIKERJAKAN": "HIJAU", "SELESAI": "HIJAU",
    "MENUNGGU_PEMERIKSAAN": "KUNING", "MEMBUTUHKAN_BANTUAN": "KUNING",
    "GAGAL": "MERAH",
}
ARTI_WARNA = {"HIJAU": "NORMAL", "KUNING": "PERLU PEMERIKSAAN", "MERAH": "MASALAH", "ABU": "MENUNGGU DATA"}
WARNA_BROWSER = {"AKTIF": "HIJAU", "CAPTCHA": "KUNING", "LOGOUT": "KUNING", "GAGAL": "MERAH",
                 "BELUM_DIJALANKAN": "ABU"}
JEDA_MAKS = {"IKLAN": timedelta(hours=3, minutes=30), "SHOPEE": timedelta(hours=25)}
KEU_FIELD = ["biaya_iklan", "klik", "pesanan", "pesanan_selesai", "pesanan_batal",
             "komisi_estimasi", "komisi_disetujui", "komisi_dibayarkan"]


def muat(base: Path):
    org = json.loads((base / "SYSTEM/Configuration/organisasi.json").read_text(encoding="utf-8"))
    p = base / "SYSTEM/Configuration/status_agen.json"
    state = json.loads(p.read_text(encoding="utf-8")) if p.exists() else {}
    return org, state


def keuangan(data):
    """Angka hanya diisi jika ada. Yang kosong tetap None, tidak pernah dibuat-buat."""
    if not data:
        return {"status": "MENUNGGU_DATA"}
    out = {"status": "TERSEDIA", "periode": data.get("periode"),
           "jenis": "AKTUAL" if data.get("terverifikasi") else "ESTIMASI"}
    for f in KEU_FIELD:
        out[f] = data.get(f)
    ie, ba = out["komisi_estimasi"], out["biaya_iklan"]
    out["selisih_estimasi"] = round(ie - ba, 2) if ie is not None and ba is not None else None
    return out


def ringkas(org, state, sekarang: datetime):
    masalah, agen = [], []
    for a in org["agen"]:
        s = state.get(a["id"], {})
        status = s.get("status", a["status_awal"])
        warna = WARNA_STATUS.get(status, "ABU")
        terakhir = s.get("terakhir_aktif")
        jenis = a["id"].split("_")[0]
        if terakhir and jenis in JEDA_MAKS and sekarang - datetime.fromisoformat(terakhir) > JEDA_MAKS[jenis]:
            warna = "MERAH"
            masalah.append(f"{a['id']} tidak merespons sejak {terakhir}")
        if status == "GAGAL":
            masalah.append(f"{a['id']}: GAGAL")
        agen.append({"id": a["id"], "nama": a["nama"], "divisi": a["divisi"], "status": status,
                     "warna": warna, "pekerjaan": s.get("pekerjaan", "-")})

    browser = {}
    for b in ["A", "B", "C"]:
        s = state.get(f"BROWSER_{b}", {})
        st = s.get("status", "BELUM_DIJALANKAN")
        browser[b] = {"status": st, "warna": WARNA_BROWSER.get(st, "ABU")}
        if st in ("CAPTCHA", "LOGOUT", "GAGAL"):
            masalah.append(f"Browser {b}: {st} (perlu intervensi manusia)" if st != "GAGAL" else f"Browser {b}: GAGAL")

    divisi = {d: keuangan(state.get(f"KEUANGAN_{d}")) for d in ["A", "B"]}
    a_, b_ = divisi["A"], divisi["B"]
    if a_["status"] == "TERSEDIA" and b_["status"] == "TERSEDIA" and a_["periode"]:
        perbandingan = "DAPAT_DIBANDINGKAN" if a_["periode"] == b_["periode"] else "PERIODE_BERBEDA_TIDAK_DIBANDINGKAN"
    else:
        perbandingan = "MENUNGGU_DATA"

    return {"agen": agen, "browser": browser, "divisi": divisi, "perbandingan": perbandingan,
            "masalah": masalah, "bantuan": state.get("BANTUAN", [])}


def fmt(x):
    return "BELUM TERSEDIA" if x is None else f"{x:,}"


def laporan_du(s, sekarang: datetime) -> str:
    L = [f"LAPORAN PUSAT KANTOR AI AFFILIATE - {sekarang:%Y-%m-%d %H:%M} WIB", ""]

    def bagian(judul, isi):
        L.append(judul)
        L.extend("   " + x for x in isi)
        L.append("")

    for n, d in ((1, "A"), (2, "B")):
        baris = [f"{a['nama']}: {ARTI_WARNA[a['warna']]}" for a in s["agen"] if a["divisi"] == f"DIVISI_{d}"]
        bagian(f"{n}. Kondisi Divisi {d}", baris)

    def per_divisi(field):
        return [f"Divisi {d}: {fmt(s['divisi'][d].get(field))} ({s['divisi'][d].get('jenis', '-')})" for d in "AB"]

    bagian("3. Biaya iklan", per_divisi("biaya_iklan"))
    bagian("4. Komisi", [f"Divisi {d}: estimasi {fmt(s['divisi'][d].get('komisi_estimasi'))}, "
                         f"disetujui {fmt(s['divisi'][d].get('komisi_disetujui'))}, "
                         f"dibayarkan {fmt(s['divisi'][d].get('komisi_dibayarkan'))}" for d in "AB"])
    bagian("5. Selisih operasional (komisi estimasi - biaya iklan)", per_divisi("selisih_estimasi"))
    bagian("6. Jumlah pesanan", per_divisi("pesanan"))
    bagian("7. Performa klik", per_divisi("klik"))
    bagian("8. Akun yang bermasalah", s["masalah"] or ["Tidak ada"])
    belum = [f"{a['nama']} ({ARTI_WARNA[a['warna']]})" for a in s["agen"] if a["warna"] in ("ABU", "KUNING")]
    bagian("9. Pekerjaan yang belum selesai", belum or ["Tidak ada"])
    bagian("10. Bantuan lintas divisi yang sedang berjalan", s["bantuan"] or ["Tidak ada"])
    bagian("11. Rekomendasi dan tindakan yang membutuhkan persetujuan Direktur Utama",
           [f"Periksa: {m}" for m in s["masalah"]] or ["Tidak ada"])

    aktual = [d for d in "AB" if s["divisi"][d].get("jenis") == "AKTUAL"]
    estimasi = [d for d in "AB" if s["divisi"][d].get("jenis") == "ESTIMASI"]
    kosong = [d for d in "AB" if s["divisi"][d]["status"] == "MENUNGGU_DATA"]
    bagian("Pemisahan data", [
        "Data aktual (terverifikasi): " + (", ".join("Divisi " + d for d in aktual) or "-"),
        "Data estimasi (belum terverifikasi): " + (", ".join("Divisi " + d for d in estimasi) or "-"),
        "Data belum tersedia: " + (", ".join("Divisi " + d for d in kosong) or "-"),
        f"Perbandingan A dan B: {s['perbandingan']}",
    ])
    return "\n".join(L)


def render_dashboard(s) -> str:
    css = {"HIJAU": "#16a34a", "KUNING": "#ca8a04", "MERAH": "#dc2626", "ABU": "#9ca3af"}
    legenda = "".join(
        f'<span style="background:{css[k]};color:#fff;padding:2px 10px;border-radius:99px;margin-right:6px">'
        f'{ARTI_WARNA[k]}</span>' for k in ARTI_WARNA)
    baris_agen = "".join(
        f'<tr><td>{a["nama"]}</td><td>{a["divisi"]}</td><td>{a["status"]}</td>'
        f'<td><span style="color:{css[a["warna"]]}">&#9679;</span> {ARTI_WARNA[a["warna"]]}</td></tr>'
        for a in s["agen"])
    baris_browser = "".join(
        f'<tr><td>Browser {b}</td><td>{v["status"]}</td>'
        f'<td><span style="color:{css[v["warna"]]}">&#9679;</span> {ARTI_WARNA[v["warna"]]}</td></tr>'
        for b, v in s["browser"].items())
    masalah = "".join(f"<li>{m}</li>" for m in s["masalah"]) or "<li>Tidak ada</li>"
    return f"""<!DOCTYPE html>
<html lang="id"><head><meta charset="utf-8"><title>Dashboard Pusat - Kantor AI Affiliate</title></head>
<body style="font-family:system-ui,sans-serif;margin:24px;color:#1d2330">
<h1>Dashboard Pusat</h1>
<p>{legenda}</p>
<h2>Status Karyawan</h2>
<table border="1" cellpadding="6" style="border-collapse:collapse"><tr><th>Nama</th><th>Divisi</th><th>Status</th><th>Warna</th></tr>{baris_agen}</table>
<h2>Status Browser</h2>
<table border="1" cellpadding="6" style="border-collapse:collapse"><tr><th>Browser</th><th>Status</th><th>Warna</th></tr>{baris_browser}</table>
<h2>Pusat Masalah</h2><ul>{masalah}</ul>
<p>Perbandingan A dan B: {s["perbandingan"]}</p>
</body></html>
"""


def kirim_laporan(base: Path, nama: str, isi: str, browser_c_aktif: bool) -> str:
    if browser_c_aktif:
        folder = base / "CENTRAL/Communication/inbox/DIREKTUR_UTAMA"
        status = "TERKIRIM"
    else:
        folder = base / "CENTRAL/Reports/tertunda"
        status = "TERTUNDA"
    folder.mkdir(parents=True, exist_ok=True)
    (folder / nama).write_text(isi, encoding="utf-8")
    return status


def kirim_tertunda(base: Path) -> int:
    asal = base / "CENTRAL/Reports/tertunda"
    tujuan = base / "CENTRAL/Communication/inbox/DIREKTUR_UTAMA"
    if not asal.exists():
        return 0
    tujuan.mkdir(parents=True, exist_ok=True)
    n = 0
    for f in sorted(asal.glob("*.txt")):
        f.replace(tujuan / f.name)
        n += 1
    return n


def main():
    base = Path(sys.argv[1]).resolve() if len(sys.argv) > 1 else Path("KANTOR_AI_AFFILIATE").resolve()
    sekarang = datetime.now()
    org, state = muat(base)
    s = ringkas(org, state, sekarang)
    isi = laporan_du(s, sekarang)
    nama = f"laporan_{sekarang:%Y%m%d_%H%M}.txt"
    (base / "CENTRAL/Reports").mkdir(parents=True, exist_ok=True)
    (base / "CENTRAL/Reports" / nama).write_text(isi, encoding="utf-8")

    c_aktif = s["browser"]["C"]["status"] == "AKTIF"
    status = kirim_laporan(base, nama, isi, c_aktif)
    dikirim = kirim_tertunda(base) if c_aktif else 0

    dash = base / "CENTRAL/Dashboard"
    dash.mkdir(parents=True, exist_ok=True)
    (dash / "dashboard.html").write_text(render_dashboard(s), encoding="utf-8")

    print(f"Laporan {nama}: {status}. Laporan tertunda yang ikut dikirim: {dikirim}.")
    print(f"Dashboard: {dash / 'dashboard.html'}")


if __name__ == "__main__":
    main()
