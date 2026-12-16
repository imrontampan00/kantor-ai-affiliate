"""Tahap 2 - Komunikasi antaragen dan pengawasan SPV.

Aturan jalur:
  Analis/Monitoring/Perf -> SPV divisinya
  SPV -> Manager Operasional AI (MOA)
  MOA -> Direktur Utama (DU)
  SPV <-> SPV (hanya untuk bantuan lintas divisi / pembagian tugas / status)
Pesan yang melanggar jalur ditolak dan dicatat.
"""
import json
import sys
from datetime import datetime
from pathlib import Path

BASE = Path(sys.argv[1]).resolve() if len(sys.argv) > 1 else Path("KANTOR_AI_AFFILIATE").resolve()
ORG = json.loads((BASE / "SYSTEM/Configuration/organisasi.json").read_text(encoding="utf-8"))
AGEN = {a["id"]: a for a in ORG["agen"]}
STATUS = json.loads((BASE / "SYSTEM/Configuration/status.json").read_text(encoding="utf-8"))["status_pekerjaan"]
WAJIB = ["pengirim", "penerima", "waktu", "nama_pekerjaan", "prioritas", "batas_waktu", "status", "hasil_pekerjaan"]
PRIORITAS = ["RENDAH", "SEDANG", "TINGGI"]
INBOX = BASE / "CENTRAL/Communication/inbox"
LOG = BASE / "CENTRAL/Logs/komunikasi.log"


def jalur_boleh(pengirim: str, penerima: str, jenis: str) -> bool:
    p, r = AGEN[pengirim], AGEN.get(penerima)
    if penerima == "DIREKTUR_UTAMA":
        return pengirim == "MOA"
    if r is None:
        return False
    if pengirim == "MOA":
        return penerima in ("SPV_A", "SPV_B", "DIREKTUR_UTAMA")
    if p["jabatan"] == "SPV" and penerima == "MOA":
        return True
    if p["jabatan"] == "SPV" and r["jabatan"] == "SPV":
        return jenis in ("bantuan", "bagi_tugas", "masalah", "status")
    # karyawan hanya ke SPV divisinya
    return p["atasan"] == penerima


def catat(baris: str):
    LOG.parent.mkdir(parents=True, exist_ok=True)
    with LOG.open("a", encoding="utf-8") as f:
        f.write(f"{datetime.now().isoformat(timespec='seconds')} {baris}\n")


def kirim(pesan: dict, jenis: str = "tugas") -> tuple[bool, str]:
    kurang = [k for k in WAJIB if k not in pesan or pesan[k] in ("", None)]
    if kurang:
        catat(f"DITOLAK field kosong {kurang}")
        return False, f"field wajib kosong: {kurang}"
    if pesan["prioritas"] not in PRIORITAS:
        return False, "prioritas tidak valid"
    if pesan["status"] not in STATUS:
        return False, "status tidak valid"
    if pesan["pengirim"] not in AGEN:
        return False, "pengirim tidak dikenal"
    if not jalur_boleh(pesan["pengirim"], pesan["penerima"], jenis):
        catat(f"DITOLAK jalur {pesan['pengirim']} -> {pesan['penerima']}")
        return False, "jalur komunikasi tidak diizinkan"
    folder = INBOX / pesan["penerima"]
    folder.mkdir(parents=True, exist_ok=True)
    nama = f"{datetime.now():%Y%m%d_%H%M%S_%f}_{pesan['pengirim']}.json"
    (folder / nama).write_text(json.dumps(pesan, ensure_ascii=False, indent=2), encoding="utf-8")
    # MOA selalu bisa melihat semua pesan penting
    (INBOX / "MOA_SALINAN").mkdir(parents=True, exist_ok=True)
    (INBOX / "MOA_SALINAN" / nama).write_text(json.dumps(pesan, ensure_ascii=False, indent=2), encoding="utf-8")
    catat(f"KIRIM {pesan['pengirim']} -> {pesan['penerima']} : {pesan['nama_pekerjaan']} [{pesan['status']}]")
    return True, nama


def pantau_spv(divisi: str) -> dict:
    """SPV memeriksa anggota divisinya: siapa yang belum mengirim laporan, siapa yang butuh bantuan."""
    anggota = [a for a in AGEN.values() if a["atasan"] == f"SPV_{divisi}"]
    ringkas = {}
    for a in anggota:
        kotak = INBOX / f"SPV_{divisi}"
        terkirim = [p for p in kotak.glob("*.json") if p.name.endswith(f"_{a['id']}.json")] if kotak.exists() else []
        ringkas[a["id"]] = {"laporan_masuk": len(terkirim)}
    return ringkas


def selesaikan_gagal_kirim():
    """Pesan yang gagal dikirim dicoba ulang lewat antrean; di Tahap 2 cukup ditandai."""
    return []


def main():
    tugas = {
        "pengirim": "IKLAN_A", "penerima": "SPV_A", "waktu": "2026-12-16 00:05 WIB",
        "nama_pekerjaan": "Pemeriksaan biaya iklan TikTok A", "prioritas": "SEDANG",
        "batas_waktu": "2026-12-16 00:30 WIB", "status": "MENUNGGU_PEMERIKSAAN",
        "hasil_pekerjaan": "Laporan pemeriksaan 00.05 tersimpan",
    }
    hasil = []
    hasil.append(("Analis -> SPV divisinya diizinkan", kirim(tugas)[0]))
    hasil.append(("Analis -> SPV divisi lain ditolak", not kirim({**tugas, "penerima": "SPV_B"})[0]))
    hasil.append(("Analis -> Direktur langsung ditolak", not kirim({**tugas, "penerima": "DIREKTUR_UTAMA"})[0]))
    hasil.append(("SPV -> MOA diizinkan", kirim({**tugas, "pengirim": "SPV_A", "penerima": "MOA"})[0]))
    hasil.append(("MOA -> Direktur diizinkan", kirim({**tugas, "pengirim": "MOA", "penerima": "DIREKTUR_UTAMA"})[0]))
    hasil.append(("SPV -> SPV untuk bantuan diizinkan",
                  kirim({**tugas, "pengirim": "SPV_A", "penerima": "SPV_B"}, jenis="bantuan")[0]))
    hasil.append(("SPV -> SPV tanpa jenis bantuan ditolak",
                  not kirim({**tugas, "pengirim": "SPV_A", "penerima": "SPV_B"}, jenis="tugas")[0]))
    hasil.append(("Pesan tanpa batas waktu ditolak", not kirim({**tugas, "batas_waktu": ""})[0]))
    hasil.append(("Status di luar daftar ditolak", not kirim({**tugas, "status": "ENTAH"})[0]))
    hasil.append(("MOA menerima salinan semua pesan", len(list((INBOX / "MOA_SALINAN").glob("*.json"))) >= 3))

    for nama, ok in hasil:
        print(("PASS  " if ok else "FAIL  ") + nama)
    print(f"\nHASIL: {sum(o for _, o in hasil)}/{len(hasil)} lulus")
    print("Ringkasan pengawasan SPV A:", json.dumps(pantau_spv("A"), ensure_ascii=False))
    sys.exit(0 if all(o for _, o in hasil) else 1)


if __name__ == "__main__":
    main()
