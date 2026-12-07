import os
from io import BytesIO
import pytest
import database as db


@pytest.fixture(autouse=True)
def setup_temp_db(tmp_path, monkeypatch):
    """Mengarahkan FILE_DB dan FOLDER_FOTO ke direktori sementara selama test."""
    temp_db_file = tmp_path / "test_data_barang.json"
    temp_upload_dir = tmp_path / "test_uploads"

    monkeypatch.setattr(db, "FILE_DB", str(temp_db_file))
    monkeypatch.setattr(db, "FOLDER_FOTO", str(temp_upload_dir))

    yield {
        "db_file": temp_db_file,
        "upload_dir": temp_upload_dir,
    }


def test_inisialisasi_membuat_folder_dan_file(setup_temp_db):
    db.inisialisasi()

    assert os.path.exists(setup_temp_db["upload_dir"])
    assert os.path.exists(setup_temp_db["db_file"])
    assert db.muat_data() == []


def test_muat_data_json_rusak(setup_temp_db):
    # Simulasi isi file JSON yang korup
    setup_temp_db["db_file"].write_text("{bukan json valid", encoding="utf-8")

    hasil = db.muat_data()
    assert hasil == []


def test_simpan_foto_none():
    assert db.simpan_foto(None) is None


def test_simpan_foto_valid(setup_temp_db):
    # Simulasi objek file upload Streamlit
    fake_file = BytesIO(b"isi byte gambar dummy")
    fake_file.name = "kucing.jpg"

    path_hasil = db.simpan_foto(fake_file)

    assert path_hasil is not None
    assert os.path.exists(path_hasil)
    assert "kucing.jpg" in path_hasil
    with open(path_hasil, "rb") as f:
        assert f.read() == b"isi byte gambar dummy"


def test_tambah_barang_dan_auto_increment_id():
    item1 = db.tambah_barang(
        nama_barang="Dompet",
        jenis_laporan="Kehilangan Barang",
        status="Belum Ditemukan",
        detail_lokasi="Kantin",
        detail_barang="Kulit hitam",
        kontak="08123",
    )
    item2 = db.tambah_barang(
        nama_barang="Kunci",
        jenis_laporan="Menemukan Barang",
        status="Belum Ditemukan",
        detail_lokasi="Parkiran",
        detail_barang="Gantungan biru",
        kontak="08456",
        path_foto="uploads/kunci.jpg",
    )

    semua_data = db.muat_data()
    assert len(semua_data) == 2
    assert item1["id"] == 1
    assert item2["id"] == 2
    assert semua_data[1]["path_foto"] == "uploads/kunci.jpg"
    assert "waktu" in semua_data[0]


def test_ubah_status_berhasil_dan_gagal():
    db.tambah_barang(
        nama_barang="Botol Minum",
        jenis_laporan="Kehilangan Barang",
        status="Belum Ditemukan",
        detail_lokasi="Perpus",
        detail_barang="Warna hijau",
        kontak="08999",
    )

    # Ubah status ID yang ada
    berhasil = db.ubah_status(1, "Sudah Ditemukan")
    assert berhasil is True
    assert db.muat_data()[0]["status"] == "Sudah Ditemukan"

    # Ubah status ID yang tidak ada
    gagal = db.ubah_status(999, "Sudah Ditemukan")
    assert gagal is False


def test_hapus_barang_berhasil_dan_gagal():
    db.tambah_barang(
        nama_barang="Payung",
        jenis_laporan="Menemukan Barang",
        status="Belum Ditemukan",
        detail_lokasi="Lobby",
        detail_barang="Lipat hitam",
        kontak="08777",
    )

    # Hapus ID yang ada
    berhasil = db.hapus_barang(1)
    assert berhasil is True
    assert db.muat_data() == []

    # Hapus ID yang tidak ada
    gagal = db.hapus_barang(999)
    assert gagal is False