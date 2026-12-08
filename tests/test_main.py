from pathlib import Path
from unittest.mock import patch
import pytest
from streamlit.testing.v1 import AppTest

# Mengarah langsung ke file main.py di folder utama (satu tingkat di luar folder tests)
APP_PATH = str(Path(__file__).resolve().parent.parent / "main.py")


@pytest.fixture
def data_dummy():
    return [
        {
            "id": 1,
            "nama_barang": "Dompet Kulit Hitam",
            "jenis_laporan": "Kehilangan Barang",
            "status": "Belum Ditemukan",
            "detail_lokasi": "Kantin Utama",
            "detail_barang": "Berisi KTP",
            "kontak": "WA 08123456789",
            "waktu": "2026-12-07 10:00",
            "path_foto": None,
        }
    ]


@pytest.fixture
def mock_dependencies():
    with (
        patch("search_engine.hitung_statistik") as mock_stat,
        patch("search_engine.proses_pencarian") as mock_cari,
        patch("database.ubah_status") as mock_ubah,
        patch("database.tambah_barang") as mock_tambah,
        patch("database.simpan_foto") as mock_simpan_foto,
    ):
        mock_stat.return_value = {"total": 1, "belum": 1, "sudah": 0}
        mock_cari.return_value = []
        mock_simpan_foto.return_value = "uploads/foto.jpg"

        yield {
            "stat": mock_stat,
            "cari": mock_cari,
            "ubah": mock_ubah,
            "tambah": mock_tambah,
            "simpan_foto": mock_simpan_foto,
        }


def test_tampilan_awal_dan_statistik(mock_dependencies, data_dummy):
    mock_dependencies["stat"].return_value = {"total": 5, "belum": 3, "sudah": 2}
    mock_dependencies["cari"].return_value = data_dummy

    at = AppTest.from_file(APP_PATH).run()

    assert not at.exception
    assert at.metric[0].value == "5 Barang"
    assert at.metric[1].value == "3 Barang"
    assert at.metric[2].value == "2 Barang"
    assert at.subheader[0].value == "Dompet Kulit Hitam"


def test_pencarian_kosong_tampilkan_info(mock_dependencies):
    at = AppTest.from_file(APP_PATH).run()

    assert not at.exception
    assert at.info[0].value == "Belum ada data barang yang sesuai dengan pencarian."


def test_filter_dan_pencarian_terpanggil_benar(mock_dependencies):
    at = AppTest.from_file(APP_PATH).run()

    # Simulasi input di bar pencarian dan filter
    at.text_input[0].input("Dompet")
    at.selectbox[0].select("Kehilangan Barang")
    at.selectbox[1].select("Belum Ditemukan")
    at.selectbox[2].select("Terlama").run()

    mock_dependencies["cari"].assert_called_with(
        keyword="Dompet",
        filter_status="Belum Ditemukan",
        filter_jenis="Kehilangan Barang",
        urutan="Terlama",
    )


def test_update_status_barang(mock_dependencies, data_dummy):
    mock_dependencies["cari"].return_value = data_dummy

    at = AppTest.from_file(APP_PATH).run()

    # Ubah dropdown status item id=1 dan klik Simpan Status
    at.selectbox(key="select_1").select("Sudah Ditemukan").run()
    at.button(key="btn_1").click().run()

    mock_dependencies["ubah"].assert_called_once_with(1, "Sudah Ditemukan")


def test_form_tambah_barang_valid(mock_dependencies):
    at = AppTest.from_file(APP_PATH).run()

    # Isi input form di Tab 2 (index 0 dipakai search bar di Tab 1)
    at.text_input[1].input("Kunci Motor Vario")
    at.text_input[2].input("Parkiran Gedung C")
    at.text_area[0].input("Gantungan warna merah")
    at.text_input[3].input("IG @budi")

    # Klik tombol submit form
    at.button[0].click().run()

    mock_dependencies["tambah"].assert_called_once_with(
        nama_barang="Kunci Motor Vario",
        jenis_laporan="Kehilangan Barang",
        status="Belum Ditemukan",
        detail_lokasi="Parkiran Gedung C",
        detail_barang="Gantungan warna merah",
        kontak="IG @budi",
        path_foto="uploads/foto.jpg",
    )
    assert (
        at.success[0].value
        == "Laporan berhasil ditambahkan! Cek di tab 'Daftar & Cari Barang'."
    )


def test_form_tambah_barang_tidak_lengkap(mock_dependencies):
    at = AppTest.from_file(APP_PATH).run()

    # Langsung klik submit tanpa isi form
    at.button[0].click().run()

    assert at.error[0].value == "Semua kolom bertanda bintang (*) wajib diisi!"
    mock_dependencies["tambah"].assert_not_called()