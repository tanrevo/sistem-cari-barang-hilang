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
            "pin": None,
        }
    ]


@pytest.fixture
def mock_dependencies():
    with (
        patch("search_engine.hitung_statistik") as mock_stat,
        patch("search_engine.proses_pencarian") as mock_cari,
        patch("database.ubah_status") as mock_ubah,
        patch("database.hapus_barang") as mock_hapus,
        patch("database.tambah_barang") as mock_tambah,
        patch("database.simpan_foto") as mock_simpan_foto,
    ):
        mock_stat.return_value = {"total": 1, "belum": 1, "sudah": 0}
        mock_cari.return_value = []
        mock_ubah.return_value = True
        mock_hapus.return_value = True
        mock_simpan_foto.return_value = "uploads/foto.jpg"

        yield {
            "stat": mock_stat,
            "cari": mock_cari,
            "ubah": mock_ubah,
            "hapus": mock_hapus,
            "tambah": mock_tambah,
            "simpan_foto": mock_simpan_foto,
        }


def test_beranda_tampilan_awal_dan_statistik(mock_dependencies, data_dummy):
    mock_dependencies["stat"].return_value = {"total": 5, "belum": 3, "sudah": 2}
    mock_dependencies["cari"].return_value = data_dummy

    at = AppTest.from_file(APP_PATH).run()

    assert not at.exception
    assert any(s.value == "Dompet Kulit Hitam" for s in at.subheader)
    html_text = "\n".join(m.value for m in at.markdown)
    assert "5" in html_text
    assert "3" in html_text
    assert "2" in html_text


def test_cari_barang_kosong_tampilkan_info(mock_dependencies):
    at = AppTest.from_file(APP_PATH).run()
    at.button(key="nav_Cari Barang").click().run()

    assert not at.exception
    assert at.info[0].value == "Belum ada data barang yang sesuai dengan pencarian."


def test_cari_barang_filter_dan_pencarian(mock_dependencies):
    at = AppTest.from_file(APP_PATH).run()
    at.button(key="nav_Cari Barang").click().run()

    at.text_input(key="cari_keyword").input("Dompet")
    at.selectbox(key="cari_jenis").select("Kehilangan Barang")
    at.selectbox(key="cari_status").select("Belum Ditemukan")
    at.selectbox(key="cari_urutan").select("Terlama").run()

    mock_dependencies["cari"].assert_called_with(
        keyword="Dompet",
        filter_status="Belum Ditemukan",
        filter_jenis="Kehilangan Barang",
        urutan="Terlama",
    )


def test_dashboard_update_status_dan_hapus(mock_dependencies, data_dummy):
    mock_dependencies["cari"].return_value = data_dummy

    at = AppTest.from_file(APP_PATH).run()
    at.button(key="nav_Dashboard").click().run()

    # Ubah dropdown status item id=1 dan klik Simpan Status
    at.selectbox(key="select_1").select("Sudah Ditemukan").run()
    at.button(key="btn_1").click().run()

    mock_dependencies["ubah"].assert_called_once_with(1, "Sudah Ditemukan", pin=None)

    # Klik tombol Hapus item id=1
    at.button(key="hapus_1").click().run()
    mock_dependencies["hapus"].assert_called_once_with(1, pin=None)


def test_dashboard_verifikasi_pin_salah(mock_dependencies, data_dummy):
    data_berpin = [{**data_dummy[0], "pin": "hashed_1234"}]
    mock_dependencies["cari"].return_value = data_berpin
    mock_dependencies["ubah"].return_value = False

    at = AppTest.from_file(APP_PATH).run()
    at.button(key="nav_Dashboard").click().run()

    at.text_input(key="pin_1").input("0000")
    at.selectbox(key="select_1").select("Sudah Ditemukan").run()
    at.button(key="btn_1").click().run()

    mock_dependencies["ubah"].assert_called_once_with(1, "Sudah Ditemukan", pin="0000")
    assert "PIN salah" in at.error[0].value


def test_lapor_barang_form_valid(mock_dependencies):
    at = AppTest.from_file(APP_PATH).run()
    at.button(key="nav_Lapor Barang").click().run()

    at.text_input[0].input("Kunci Motor Vario")
    at.text_input[1].input("Parkiran Gedung C")
    at.text_area[0].input("Gantungan warna merah")
    at.text_input[2].input("IG @budi")
    at.text_input[3].input("1234")

    submit_btn = next(
        b for b in at.button if b.label == "Ajukan Laporan Kehilangan"
    )
    submit_btn.click().run()

    mock_dependencies["tambah"].assert_called_once_with(
        nama_barang="Kunci Motor Vario",
        jenis_laporan="Kehilangan Barang",
        status="Belum Ditemukan",
        detail_lokasi="Parkiran Gedung C",
        detail_barang="Gantungan warna merah",
        kontak="IG @budi",
        path_foto="uploads/foto.jpg",
        pin="1234",
    )
    assert (
        at.success[0].value
        == "Laporan berhasil ditambahkan! Cek di halaman 'Cari Barang' atau 'Dashboard'."
    )


def test_lapor_barang_form_tidak_lengkap(mock_dependencies):
    at = AppTest.from_file(APP_PATH).run()
    at.button(key="nav_Lapor Barang").click().run()

    submit_btn = next(
        b for b in at.button if b.label == "Ajukan Laporan Kehilangan"
    )
    submit_btn.click().run()

    assert at.error[0].value == "Semua kolom bertanda bintang (*) wajib diisi!"
    mock_dependencies["tambah"].assert_not_called()


def test_lapor_barang_prefill_temuan(mock_dependencies):
    at = AppTest.from_file(APP_PATH).run()
    at.button(key="hero_temuan").click().run()

    assert at.radio(key="lapor_jenis_radio").value == "Menemukan Barang"
    assert any(b.label == "Tambahkan Barang Temuan" for b in at.button)
