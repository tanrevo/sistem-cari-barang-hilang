import hashlib
import os


def hapus_foto(path_foto):
    """Menghapus file foto dari folder uploads jika ada."""
    if path_foto and os.path.exists(path_foto):
        os.remove(path_foto)


def hash_pin(pin):
    """Mengubah PIN menjadi kode acak (hash) supaya PIN asli tidak tersimpan di file JSON."""
    return hashlib.sha256(str(pin).encode("utf-8")).hexdigest()