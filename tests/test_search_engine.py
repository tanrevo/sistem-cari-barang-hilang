
import pytest
import search_engine as src


# ==========================================
# FIXTURE: MOCK DATABASE
# ==========================================

@pytest.fixture
def mock_data(monkeypatch):
    data = [
        {
            "id": 1,
            "nama_barang": "Dompet",
            "detail_lokasi": "Perpustakaan",
            "detail_barang": "Warna hitam",
            "status": "Belum Ditemukan",
            "jenis_laporan": "Kehilangan",
        },
        {
            "id": 2,
            "nama_barang": "Laptop",
            "detail_lokasi": "Fasilkom",
            "detail_barang": "MacBook warna silver",
            "status": "Sudah Ditemukan",
            "jenis_laporan": "Kehilangan",
        },
        {
            "id": 3,
            "nama_barang": "Kunci Motor",
            "detail_lokasi": "Parkiran",
            "detail_barang": "Gantungan warna merah",
            "status": "Belum Ditemukan",
            "jenis_laporan": "Penemuan",
        },
        {
            "id": 4,
            "nama_barang": "Payung",
            "detail_lokasi": "Kantin",
            "detail_barang": "Warna biru",
            "status": "Sudah Ditemukan",
            "jenis_laporan": "Penemuan",
        },
    ]

    monkeypatch.setattr(src.db, "muat_data", lambda: data)

    return data


# ==========================================
# TEST PENCARIAN KEYWORD
# ==========================================

def test_pencarian_tanpa_filter(mock_data):
    hasil = src.proses_pencarian()

    assert len(hasil) == 4
    assert hasil == mock_data[::-1]


def test_pencarian_nama_barang(mock_data):
    hasil = src.proses_pencarian(keyword="dompet")

    assert len(hasil) == 1
    assert hasil[0]["nama_barang"] == "Dompet"


def test_pencarian_lokasi(mock_data):
    hasil = src.proses_pencarian(keyword="fasilkom")

    assert len(hasil) == 1
    assert hasil[0]["nama_barang"] == "Laptop"


def test_pencarian_ciri_barang(mock_data):
    hasil = src.proses_pencarian(keyword="merah")

    assert len(hasil) == 1
    assert hasil[0]["nama_barang"] == "Kunci Motor"


def test_pencarian_case_insensitive(mock_data):
    hasil = src.proses_pencarian(keyword="DOMPET")

    assert len(hasil) == 1
    assert hasil[0]["nama_barang"] == "Dompet"


def test_pencarian_dengan_spasi(mock_data):
    hasil = src.proses_pencarian(keyword="  laptop  ")

    assert len(hasil) == 1
    assert hasil[0]["nama_barang"] == "Laptop"


def test_keyword_tidak_ditemukan(mock_data):
    hasil = src.proses_pencarian(keyword="sepatu")