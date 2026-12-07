import json
import os
from datetime import datetime

FILE_DB = "data_barang.json"
FOLDER_FOTO = "uploads"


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
    """Menyimpan file foto ke folder uploads/ dan mengembalikan path-nya."""
    if uploaded_file is None:
        return None
    inisialisasi()
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    nama_file = f"{timestamp}_{uploaded_file.name}"
    path_lengkap = os.path.join(FOLDER_FOTO, nama_file)

    with open(path_lengkap, "wb") as file:
        file.write(uploaded_file.getbuffer())
    return path_lengkap


def tambah_barang(
    nama_barang,
    jenis_laporan,
    status,
    detail_lokasi,
    detail_barang,
    kontak,
    path_foto=None,
):
    """Menambahkan laporan baru ke database."""
    data = muat_data()
    id_baru = 1 if len(data) == 0 else data[-1].get("id", 0) + 1

    barang_baru = {
        "id": id_baru,
        "nama_barang": nama_barang,
        "jenis_laporan": jenis_laporan,
        "status": status,
        "detail_lokasi": detail_lokasi,
        "detail_barang": detail_barang,
        "kontak": kontak,
        "path_foto": path_foto,
        "waktu": datetime.now().strftime("%d %b %Y, %H:%M"),
    }

    data.append(barang_baru)
    simpan_data(data)
    return barang_baru


def ubah_status(id_barang, status_baru):
    """Mengubah status barang menjadi 'Belum Ditemukan' atau 'Sudah Ditemukan'."""
    data = muat_data()
    for item in data:
        if item.get("id") == id_barang:
            item["status"] = status_baru
            simpan_data(data)
            return True
    return False


def hapus_barang(id_barang):
    """Menghapus data barang berdasarkan ID-nya."""
    data = muat_data()
    data_baru = [item for item in data if item.get("id") != id_barang]

    if len(data_baru) < len(data):
        simpan_data(data_baru)
        return True
    return False