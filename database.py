import json
import os
from datetime import datetime

from utils import hapus_foto, hash_pin

FILE_DB = "data_barang.json"
FOLDER_FOTO = "uploads"

STATUS_VALID = ["Belum Ditemukan", "Sudah Ditemukan"]
EKSTENSI_FOTO = (".jpg", ".jpeg", ".png")


def inisialisasi():
    """Memastikan folder uploads dan file JSON database tersedia."""
    if not os.path.exists(FOLDER_FOTO):
        os.makedirs(FOLDER_FOTO)
    if not os.path.exists(FILE_DB):
        simpan_data([])


def muat_data():
    """Membaca semua data barang dari file JSON."""
    inisialisasi()
    try:
        with open(FILE_DB, "r", encoding="utf-8") as file:
            return json.load(file)
    except (json.JSONDecodeError, IOError):
        return []


def simpan_data(data):
    """Menyimpan list data ke dalam file JSON."""
    with open(FILE_DB, "w", encoding="utf-8") as file:
        json.dump(data, file, indent=4, ensure_ascii=False)


def simpan_foto(uploaded_file):
    """Menyimpan file foto ke folder uploads/ dan mengembalikan path-nya.
    Hanya menerima JPG/PNG. Mengembalikan None jika tidak ada foto.
    """
    if uploaded_file is None:
        return None

    ekstensi = os.path.splitext(uploaded_file.name)[1].lower()
    if ekstensi not in EKSTENSI_FOTO:
        raise ValueError("Format foto harus JPG atau PNG.")

    inisialisasi()
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    nama_file = f"{timestamp}_{uploaded_file.name}"
    path_lengkap = os.path.join(FOLDER_FOTO, nama_file)

    with open(path_lengkap, "wb") as file:
        file.write(uploaded_file.getbuffer())
    return path_lengkap


# ---------------------------------------------------------------
# CREATE
# ---------------------------------------------------------------
def tambah_barang(
    nama_barang,
    jenis_laporan,
    status,
    detail_lokasi,
    detail_barang,
    kontak,
    path_foto=None,
    pin=None,
):
    """Menambahkan laporan baru ke database.

    pin (opsional): kode rahasia pelapor. Jika diisi, laporan hanya bisa
    diubah statusnya atau dihapus dengan PIN yang sama.
    Melempar ValueError jika input tidak valid.
    """
    if not nama_barang.strip() or not detail_lokasi.strip() or not kontak.strip():
        raise ValueError("Nama barang, lokasi, dan kontak wajib diisi.")
    if status not in STATUS_VALID:
        raise ValueError(f"Status harus salah satu dari: {', '.join(STATUS_VALID)}")
    if pin is not None and len(str(pin)) < 4:
        raise ValueError("PIN minimal 4 karakter.")

    data = muat_data()
    id_baru = 1 if len(data) == 0 else data[-1].get("id", 0) + 1

    barang_baru = {
        "id": id_baru,
        "nama_barang": nama_barang.strip(),
        "jenis_laporan": jenis_laporan,
        "status": status,
        "detail_lokasi": detail_lokasi.strip(),
        "detail_barang": detail_barang.strip(),
        "kontak": kontak.strip(),
        "path_foto": path_foto,
        "pin": hash_pin(pin) if pin is not None else None,
        "waktu": datetime.now().strftime("%d %b %Y, %H:%M"),
    }

    data.append(barang_baru)
    simpan_data(data)
    return barang_baru


# ---------------------------------------------------------------
# READ
# ---------------------------------------------------------------
def ambil_barang(id_barang):
    """Mengambil satu barang berdasarkan id. Mengembalikan None jika tidak ada."""
    for item in muat_data():
        if item.get("id") == id_barang:
            return item
    return None


# ---------------------------------------------------------------
# UPDATE
# ---------------------------------------------------------------
def cek_pin(item, pin):
    """True jika laporan tidak memakai PIN, atau PIN yang dimasukkan benar."""
    if item.get("pin") is None:
        return True
    return pin is not None and item["pin"] == hash_pin(pin)


def ubah_status(id_barang, status_baru, pin=None):
    """Mengubah status barang menjadi 'Belum Ditemukan' atau 'Sudah Ditemukan'.

    Mengembalikan True jika berhasil, False jika barang tidak ada atau PIN salah.
    """
    if status_baru not in STATUS_VALID:
        raise ValueError(f"Status harus salah satu dari: {', '.join(STATUS_VALID)}")

    data = muat_data()
    for item in data:
        if item.get("id") == id_barang:
            if not cek_pin(item, pin):
                return False
            item["status"] = status_baru
            simpan_data(data)
            return True
    return False


# ---------------------------------------------------------------
# DELETE
# ---------------------------------------------------------------
def hapus_barang(id_barang, pin=None):
    """Menghapus laporan (misalnya karena salah input). Foto ikut dihapus.

    Mengembalikan True jika berhasil, False jika barang tidak ada atau PIN salah.
    """
    data = muat_data()
    for item in data:
        if item.get("id") == id_barang:
            if not cek_pin(item, pin):
                return False
            data.remove(item)
            simpan_data(data)
            hapus_foto(item.get("path_foto"))
            return True
    return False