/* ==========================================================================
   Sistem Cari Barang Hilang - Client-Side UI Script
   Menangani interaksi navbar, simulasi data lokal (localStorage),
   pencarian & filter barang, form laporan, dan dashboard.
   ========================================================================== */

const STORAGE_KEY = "sistem_cari_barang_hilang_data_v1";

const DATA_AWAL = [
    {
        id: 1,
        nama_barang: "Kunci Motor Honda",
        kategori: "Kunci",
        lokasi: "Parkiran Gedung B",
        status: "Ditemukan",
        nama_pelapor: "Raka",
        kontak_pelapor: "WA 08123456789",
        keterangan: "Ada gantungan kunci boneka kecil warna biru, ditemukan di dekat pos satpam.",
        foto: "",
        pin: "1234",
        tanggal_lapor: "2026-12-04 09:15"
    },
    {
        id: 2,
        nama_barang: "Tumbler Corkcicle Hitam",
        kategori: "Botol Minum",
        lokasi: "Kantin Utama Meja Pojok",
        status: "Hilang",
        nama_pelapor: "Ani",
        kontak_pelapor: "WA 08987654321",
        keterangan: "Warna hitam doff, ada stiker kucing di bagian bawah botol.",
        foto: "",
        pin: "5678",
        tanggal_lapor: "2026-12-04 13:40"
    },
    {
        id: 3,
        nama_barang: "Dompet Kulit Coklat",
        kategori: "Dompet & Kartu",
        lokasi: "Perpustakaan Lantai 2",
        status: "Ditemukan",
        nama_pelapor: "Dina",
        kontak_pelapor: "IG @dina.pratama",
        keterangan: "Berisi KTM dan beberapa kartu ATM, diamankan di meja resepsionis perpustakaan.",
        foto: "",
        pin: "4321",
        tanggal_lapor: "2026-12-05 10:20"
    },
    {
        id: 4,
        nama_barang: "Earphone TWS Putih",
        kategori: "Elektronik",
        lokasi: "Ruang Kelas A.204",
        status: "Sudah Dikembalikan",
        nama_pelapor: "Bima",
        kontak_pelapor: "Line: bima_k",
        keterangan: "Casing putih dengan goresan halus di tutupnya. Sudah diambil pemiliknya.",
        foto: "",
        pin: "1111",
        tanggal_lapor: "2026-12-03 16:05"
    }
];

function escapeHtml(str) {
    return String(str ?? "")
        .replace(/&/g, "&amp;")
        .replace(/</g, "&lt;")
        .replace(/>/g, "&gt;")
        .replace(/"/g, "&quot;")
        .replace(/'/g, "&#39;");
}

function muatData() {
    try {
        const raw = localStorage.getItem(STORAGE_KEY);
        if (!raw) {
            simpanData(DATA_AWAL);
            return [...DATA_AWAL];
        }
        const parsed = JSON.parse(raw);
        return Array.isArray(parsed) ? parsed : [...DATA_AWAL];
    } catch (err) {
        return [...DATA_AWAL];
    }
}

function simpanData(data) {
    try {
        localStorage.setItem(STORAGE_KEY, JSON.stringify(data));
    } catch (err) {
        // Abaikan jika storage penuh (misal foto berukuran besar)
    }
}

function formatWaktuSekarang() {
    const now = new Date();
    const pad = (n) => String(n).padStart(2, "0");
    return `${now.getFullYear()}-${pad(now.getMonth() + 1)}-${pad(now.getDate())} ${pad(now.getHours())}:${pad(now.getMinutes())}`;
}

function badgeStatusHtml(status) {
    if (status === "Hilang") {
        return `<span class="badge badge-hilang">Hilang</span>`;
    }
    if (status === "Ditemukan") {
        return `<span class="badge badge-ditemukan">Ditemukan</span>`;
    }
    return `<span class="badge badge-kembali">Sudah Dikembalikan</span>`;
}

function hitungStatistik(data) {
    return {
        total: data.length,
        hilang: data.filter((item) => item.status === "Hilang").length,
        ditemukan: data.filter((item) => item.status === "Ditemukan").length,
        kembali: data.filter((item) => item.status === "Sudah Dikembalikan").length
    };
}

function isiStatistikKeDom(data) {
    const stat = hitungStatistik(data);
    const map = {
        "stat-total": stat.total,
        "stat-hilang": stat.hilang,
        "stat-ditemukan": stat.ditemukan,
        "stat-kembali": stat.kembali
    };
    Object.entries(map).forEach(([id, val]) => {
        const el = document.getElementById(id);
        if (el) el.textContent = val;
    });
}

function buatKartuBarangHtml(item) {
    const thumbContent = item.foto
        ? `<img src="${escapeHtml(item.foto)}" alt="${escapeHtml(item.nama_barang)}">`
        : `<span>Tidak ada foto</span>`;

    return `
        <article class="card item-card">
            <div class="item-thumb">
                ${thumbContent}
                <div class="item-thumb-badge">${badgeStatusHtml(item.status)}</div>
            </div>
            <div class="item-body">
                <div>
                    <span class="badge badge-kategori">${escapeHtml(item.kategori)}</span>
                </div>
                <h3 class="item-title">${escapeHtml(item.nama_barang)}</h3>
                <ul class="item-meta-list">
                    <li><strong>Lokasi:</strong> ${escapeHtml(item.lokasi)}</li>
                    <li><strong>Kontak:</strong> ${escapeHtml(item.kontak_pelapor)}</li>
                </ul>
                <p class="item-desc">${escapeHtml(item.keterangan || "Tidak ada keterangan tambahan.")}</p>
                <div class="item-footer">
                    <span>${escapeHtml(item.tanggal_lapor)}</span>
                    <button type="button" class="btn btn-outline btn-sm btn-detail" data-id="${item.id}">
                        Lihat Detail
                    </button>
                </div>
            </div>
        </article>
    `;
}

/* ==========================================================================
   Modal Detail Barang (dipakai di index & caribarang)
   ========================================================================== */
function setupModalDetail() {
    const modal = document.getElementById("detail-modal");
    if (!modal) return;

    const tutupModal = () => modal.classList.remove("open");

    modal.addEventListener("click", (e) => {
        if (e.target === modal || e.target.closest("[data-close-modal]")) {
            tutupModal();
        }
    });

    document.addEventListener("keydown", (e) => {
        if (e.key === "Escape" && modal.classList.contains("open")) {
            tutupModal();
        }
    });

    document.addEventListener("click", (e) => {
        const btn = e.target.closest(".btn-detail");
        if (!btn) return;

        const id = Number(btn.dataset.id);
        const item = muatData().find((x) => x.id === id);
        if (!item) return;

        const body = document.getElementById("detail-modal-body");
        const title = document.getElementById("detail-modal-title");
        if (!body || !title) return;

        title.textContent = item.nama_barang;
        const fotoHtml = item.foto
            ? `<img class="modal-photo" src="${escapeHtml(item.foto)}" alt="${escapeHtml(item.nama_barang)}">`
            : "";

        body.innerHTML = `
            ${fotoHtml}
            <ul class="detail-list">
                <li><strong>Status:</strong> ${badgeStatusHtml(item.status)}</li>
                <li><strong>Kategori:</strong> ${escapeHtml(item.kategori)}</li>
                <li><strong>Lokasi:</strong> ${escapeHtml(item.lokasi)}</li>
                <li><strong>Keterangan / Ciri-ciri:</strong> ${escapeHtml(item.keterangan || "-")}</li>
                <li><strong>Pelapor / Penemu:</strong> ${escapeHtml(item.nama_pelapor || "Anonim")}</li>
                <li><strong>Kontak:</strong> ${escapeHtml(item.kontak_pelapor)}</li>
                <li><strong>Tanggal Lapor:</strong> ${escapeHtml(item.tanggal_lapor)}</li>
            </ul>
        `;
        modal.classList.add("open");
    });
}

/* ==========================================================================
   Inisialisasi per Halaman
   ========================================================================== */
function initNavbar() {
    const toggle = document.getElementById("nav-toggle");
    const links = document.getElementById("nav-links");
    if (!toggle || !links) return;

    toggle.addEventListener("click", () => {
        const isOpen = links.classList.toggle("open");
        toggle.setAttribute("aria-expanded", String(isOpen));
    });
}

function initIndexPage() {
    const grid = document.getElementById("recent-items-grid");
    if (!grid) return;

    const data = muatData();
    isiStatistikKeDom(data);

    const terbaru = [...data].sort((a, b) => b.id - a.id).slice(0, 3);
    if (terbaru.length === 0) {
        grid.innerHTML = `<div class="empty-state" style="grid-column: 1 / -1;"><h3>Belum ada laporan</h3><p>Jadilah yang pertama melaporkan barang hilang atau temuan.</p></div>`;
        return;
    }
    grid.innerHTML = terbaru.map(buatKartuBarangHtml).join("");
}

function initCariBarangPage() {
    const grid = document.getElementById("items-grid");
    if (!grid) return;

    const inputKeyword = document.getElementById("search-keyword");
    const selectStatus = document.getElementById("filter-status");
    const selectKategori = document.getElementById("filter-kategori");
    const selectUrutan = document.getElementById("sort-order");
    const resultCount = document.getElementById("result-count");
    const btnResetFilter = document.getElementById("reset-filter-btn");

    // Cek parameter URL (misal ?status=Hilang)
    const params = new URLSearchParams(window.location.search);
    const statusParam = params.get("status");
    if (statusParam && selectStatus) {
        selectStatus.value = statusParam;
    }

    function render() {
        const semuaData = muatData();
        const keyword = (inputKeyword?.value || "").toLowerCase().trim();
        const statusFilter = selectStatus?.value || "Semua";
        const kategoriFilter = selectKategori?.value || "Semua";
        const urutan = selectUrutan?.value || "terbaru";

        let hasil = semuaData.filter((item) => {
            const cocokStatus = statusFilter === "Semua" || item.status === statusFilter;
            const cocokKategori = kategoriFilter === "Semua" || item.kategori === kategoriFilter;
            const cocokKeyword =
                keyword === "" ||
                item.nama_barang.toLowerCase().includes(keyword) ||
                item.lokasi.toLowerCase().includes(keyword) ||
                item.kategori.toLowerCase().includes(keyword) ||
                (item.keterangan || "").toLowerCase().includes(keyword);

            return cocokStatus && cocokKategori && cocokKeyword;
        });

        hasil.sort((a, b) => (urutan === "terbaru" ? b.id - a.id : a.id - b.id));

        if (resultCount) {
            resultCount.textContent = `Menampilkan ${hasil.length} dari ${semuaData.length} laporan`;
        }

        if (hasil.length === 0) {
            grid.innerHTML = `
                <div class="empty-state" style="grid-column: 1 / -1;">
                    <h3>Barang tidak ditemukan</h3>
                    <p>Coba ubah kata kunci pencarian atau filter status/kategori.</p>
                </div>
            `;
            return;
        }

        grid.innerHTML = hasil.map(buatKartuBarangHtml).join("");
    }

    [inputKeyword, selectStatus, selectKategori, selectUrutan].forEach((el) => {
        if (!el) return;
        const eventName = el.tagName === "INPUT" ? "input" : "change";
        el.addEventListener(eventName, render);
    });

    if (btnResetFilter) {
        btnResetFilter.addEventListener("click", () => {
            if (inputKeyword) inputKeyword.value = "";
            if (selectStatus) selectStatus.value = "Semua";
            if (selectKategori) selectKategori.value = "Semua";
            if (selectUrutan) selectUrutan.value = "terbaru";
            render();
        });
    }

    render();
}

function initLaporBarangPage() {
    const form = document.getElementById("form-lapor-barang");
    if (!form) return;

    const radios = form.querySelectorAll('input[name="status"]');
    const labelLokasi = document.getElementById("label-lokasi");
    const inputLokasi = document.getElementById("lokasi");
    const btnSubmit = document.getElementById("btn-submit-laporan");
    const inputFoto = document.getElementById("foto");
    const previewBox = document.getElementById("photo-preview");
    const previewImg = document.getElementById("photo-preview-img");
    const alertBox = document.getElementById("form-alert");

    let fotoDataUrl = "";

    function sinkronLabelJenis() {
        const terpilih = form.querySelector('input[name="status"]:checked')?.value || "Hilang";
        if (terpilih === "Hilang") {
            if (labelLokasi) labelLokasi.innerHTML = 'Lokasi Terakhir Terlihat <span class="required">*</span>';
            if (inputLokasi) inputLokasi.placeholder = "Contoh: Kantin Utama / Parkiran Gedung B";
            if (btnSubmit) btnSubmit.textContent = "Ajukan Laporan Kehilangan";
        } else {
            if (labelLokasi) labelLokasi.innerHTML = 'Lokasi Barang Ditemukan <span class="required">*</span>';
            if (inputLokasi) inputLokasi.placeholder = "Contoh: Perpustakaan Lantai 2 / Ruang A.204";
            if (btnSubmit) btnSubmit.textContent = "Tambahkan Barang Temuan";
        }
    }

    // Cek parameter URL (?jenis=Hilang atau ?jenis=Ditemukan)
    const params = new URLSearchParams(window.location.search);
    const jenisParam = params.get("jenis");
    if (jenisParam === "Hilang" || jenisParam === "Ditemukan") {
        const targetRadio = form.querySelector(`input[name="status"][value="${jenisParam}"]`);
        if (targetRadio) targetRadio.checked = true;
    }

    radios.forEach((r) => r.addEventListener("change", sinkronLabelJenis));
    sinkronLabelJenis();

    if (inputFoto && previewBox && previewImg) {
        inputFoto.addEventListener("change", () => {
            const file = inputFoto.files?.[0];
            if (!file) {
                fotoDataUrl = "";
                previewBox.style.display = "none";
                return;
            }
            const reader = new FileReader();
            reader.onload = (ev) => {
                fotoDataUrl = String(ev.target?.result || "");
                previewImg.src = fotoDataUrl;
                previewBox.style.display = "block";
            };
            reader.readAsDataURL(file);
        });
    }

    function tampilkanAlert(tipe, pesanHtml) {
        if (!alertBox) return;
        alertBox.className = `alert show ${tipe === "success" ? "alert-success" : "alert-error"}`;
        alertBox.innerHTML = pesanHtml;
        alertBox.scrollIntoView({ behavior: "smooth", block: "nearest" });
    }

    form.addEventListener("submit", (e) => {
        e.preventDefault();

        const status = form.querySelector('input[name="status"]:checked')?.value || "Hilang";
        const namaBarang = document.getElementById("nama_barang")?.value.trim() || "";
        const kategori = document.getElementById("kategori")?.value || "Lainnya";
        const lokasi = inputLokasi?.value.trim() || "";
        const namaPelapor = document.getElementById("nama_pelapor")?.value.trim() || "";
        const kontakPelapor = document.getElementById("kontak_pelapor")?.value.trim() || "";
        const keterangan = document.getElementById("keterangan")?.value.trim() || "";
        const pin = document.getElementById("pin")?.value.trim() || "";

        if (!namaBarang || !lokasi || !kontakPelapor) {
            tampilkanAlert("error", "Harap isi Nama Barang, Lokasi, dan Kontak Pelapor.");
            return;
        }

        if (pin && pin.length < 4) {
            tampilkanAlert("error", "PIN keamanan minimal terdiri dari 4 karakter.");
            return;
        }

        const data = muatData();
        const idBaru = data.length === 0 ? 1 : Math.max(...data.map((d) => d.id)) + 1;

        data.push({
            id: idBaru,
            nama_barang: namaBarang,
            kategori,
            lokasi,
            status,
            nama_pelapor: namaPelapor,
            kontak_pelapor: kontakPelapor,
            keterangan,
            foto: fotoDataUrl,
            pin,
            tanggal_lapor: formatWaktuSekarang()
        });

        simpanData(data);
        form.reset();
        fotoDataUrl = "";
        if (previewBox) previewBox.style.display = "none";
        sinkronLabelJenis();

        tampilkanAlert(
            "success",
            `Laporan <strong>${escapeHtml(namaBarang)}</strong> (${escapeHtml(status)}) berhasil disimpan! ` +
            `<a href="caribarang.html" style="text-decoration:underline; font-weight:700;">Lihat di Daftar Barang</a> atau ` +
            `<a href="dashboard.html" style="text-decoration:underline; font-weight:700;">buka Dashboard</a>.`
        );
    });
}

function initDashboardPage() {
    const tbody = document.getElementById("dashboard-table-body");
    if (!tbody) return;

    const filterStatus = document.getElementById("dashboard-filter-status");
    const btnResetDemo = document.getElementById("reset-demo-btn");

    function render() {
        const semuaData = muatData();
        isiStatistikKeDom(semuaData);

        const statusDipilih = filterStatus?.value || "Semua";
        const tampil = [...semuaData]
            .filter((item) => statusDipilih === "Semua" || item.status === statusDipilih)
            .sort((a, b) => b.id - a.id);

        if (tampil.length === 0) {
            tbody.innerHTML = `
                <tr>
                    <td colspan="6" style="text-align:center; padding: 32px; color: var(--text-muted);">
                        Belum ada data laporan untuk filter ini.
                    </td>
                </tr>
            `;
            return;
        }

        tbody.innerHTML = tampil
            .map((item) => {
                const opsiStatus = ["Hilang", "Ditemukan", "Sudah Dikembalikan"]
                    .map(
                        (s) =>
                            `<option value="${s}" ${item.status === s ? "selected" : ""}>${s}</option>`
                    )
                    .join("");

                return `
                    <tr>
                        <td>
                            <strong>${escapeHtml(item.nama_barang)}</strong><br>
                            <small style="color: var(--text-muted);">${escapeHtml(item.kategori)}</small>
                        </td>
                        <td>${escapeHtml(item.lokasi)}</td>
                        <td>${badgeStatusHtml(item.status)}</td>
                        <td>${escapeHtml(item.kontak_pelapor)}</td>
                        <td><small>${escapeHtml(item.tanggal_lapor)}</small></td>
                        <td>
                            <div class="action-group">
                                <select class="form-control select-status-row" data-id="${item.id}" style="width:auto; padding:5px 8px; font-size:0.84rem;" aria-label="Ubah status ${escapeHtml(item.nama_barang)}">
                                    ${opsiStatus}
                                </select>
                                <button type="button" class="btn btn-danger btn-sm btn-hapus-row" data-id="${item.id}">
                                    Hapus
                                </button>
                            </div>
                        </td>
                    </tr>
                `;
            })
            .join("");
    }

    tbody.addEventListener("change", (e) => {
        const select = e.target.closest(".select-status-row");
        if (!select) return;

        const id = Number(select.dataset.id);
        const statusBaru = select.value;
        const data = muatData();
        const target = data.find((x) => x.id === id);
        if (!target) return;

        target.status = statusBaru;
        simpanData(data);
        render();
    });

    tbody.addEventListener("click", (e) => {
        const btnHapus = e.target.closest(".btn-hapus-row");
        if (!btnHapus) return;

        const id = Number(btnHapus.dataset.id);
        const data = muatData();
        const target = data.find((x) => x.id === id);
        if (!target) return;

        if (!confirm(`Hapus laporan "${target.nama_barang}"?`)) return;

        simpanData(data.filter((x) => x.id !== id));
        render();
    });

    if (filterStatus) {
        filterStatus.addEventListener("change", render);
    }

    if (btnResetDemo) {
        btnResetDemo.addEventListener("click", () => {
            if (!confirm("Kembalikan daftar laporan ke data contoh awal?")) return;
            simpanData(DATA_AWAL);
            render();
        });
    }

    render();
}

document.addEventListener("DOMContentLoaded", () => {
    initNavbar();
    setupModalDetail();
    initIndexPage();
    initCariBarangPage();
    initLaporBarangPage();
    initDashboardPage();
});
