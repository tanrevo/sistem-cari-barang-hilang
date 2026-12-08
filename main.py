import html
import os

import database as db
import search_engine as se
import streamlit as st

st.set_page_config(
    page_title="TemuBarang — Sistem Cari Barang Hilang",
    page_icon="🔍",
    layout="wide",
    initial_sidebar_state="collapsed",
)

HALAMAN_DAFTAR = ["Beranda", "Cari Barang", "Dashboard", "Lapor Barang"]


def inject_custom_css():
    """Menyuntikkan CSS adaptasi dari static/css/style.css ke Streamlit."""
    st.markdown(
        """
        <style>
        .stApp {
            background: linear-gradient(180deg, #dbeafe 0%, #eaf2ff 45%, #f3f7ff 100%);
            color: #0f172a;
        }
        .stApp header[data-testid="stHeader"] {
            background: transparent;
            height: 2.5rem;
        }
        .block-container {
            max-width: 1180px;
            padding-top: 3.5rem;
            padding-bottom: 3rem;
        }
        /* Pastikan teks utama tetap terbaca jelas tanpa menimpa teks tombol & alert */
        .stApp h1, .stApp h2, .stApp h3,
        .stApp [data-testid="stHeadingWithActionElements"] *,
        .stApp [data-testid="stWidgetLabel"] p,
        .stApp [data-testid="stMetricLabel"],
        .stApp [data-testid="stMetricValue"] {
            color: #0f172a;
        }
        .stApp [data-testid="stCaptionContainer"] p {
            color: #64748b;
        }

        /* Kartu / container berborder tetap putih bersih di atas background kebiruan */
        .stApp [data-testid="stVerticalBlockBorderWrapper"] {
            background-color: #ffffff;
            border-color: #cbd5e1;
            border-radius: 12px;
            box-shadow: 0 2px 8px rgba(15, 23, 42, 0.05);
        }

        /* Tombol Streamlit: kontras jelas di atas background kebiruan */
        .stApp button[kind="secondary"],
        .stApp button[data-testid="stBaseButton-secondary"],
        .stApp button[data-testid="stBaseButton-secondaryFormSubmit"] {
            background-color: #ffffff;
            color: #0f172a;
            border: 1px solid #93c5fd;
            border-radius: 8px;
            font-weight: 600;
            box-shadow: 0 2px 5px rgba(30, 64, 175, 0.08);
        }
        .stApp button[kind="secondary"] p,
        .stApp button[data-testid="stBaseButton-secondary"] p,
        .stApp button[data-testid="stBaseButton-secondaryFormSubmit"] p {
            color: #0f172a !important;
        }
        .stApp button[kind="secondary"]:hover,
        .stApp button[data-testid="stBaseButton-secondary"]:hover,
        .stApp button[data-testid="stBaseButton-secondaryFormSubmit"]:hover {
            background-color: #eff6ff;
            border-color: #2563eb;
            color: #1d4ed8;
        }
        .stApp button[kind="secondary"]:hover p,
        .stApp button[data-testid="stBaseButton-secondary"]:hover p,
        .stApp button[data-testid="stBaseButton-secondaryFormSubmit"]:hover p {
            color: #1d4ed8 !important;
        }

        .stApp button[kind="primary"],
        .stApp button[data-testid="stBaseButton-primary"],
        .stApp button[data-testid="stBaseButton-primaryFormSubmit"] {
            background-color: #2563eb;
            color: #ffffff;
            border: 1px solid #1d4ed8;
            border-radius: 8px;
            font-weight: 600;
            box-shadow: 0 2px 6px rgba(37, 99, 235, 0.25);
        }
        .stApp button[kind="primary"] p,
        .stApp button[data-testid="stBaseButton-primary"] p,
        .stApp button[data-testid="stBaseButton-primaryFormSubmit"] p {
            color: #ffffff !important;
        }
        .stApp button[kind="primary"]:hover,
        .stApp button[data-testid="stBaseButton-primary"]:hover,
        .stApp button[data-testid="stBaseButton-primaryFormSubmit"]:hover {
            background-color: #1d4ed8;
            border-color: #1d4ed8;
        }

        /* Alert box (st.info / st.success / st.error) tetap terbaca */
        .stApp [data-testid="stAlert"] p {
            color: inherit;
        }

        /* Navbar */
        .tb-brand {
            display: flex;
            align-items: center;
            gap: 10px;
            font-weight: 700;
            font-size: 1.2rem;
            color: #0f172a;
            padding: 4px 0;
        }
        .tb-brand-icon {
            width: 38px;
            height: 38px;
            border-radius: 10px;
            background: linear-gradient(135deg, #2563eb, #1e40af);
            color: #ffffff;
            display: inline-flex;
            align-items: center;
            justify-content: center;
            font-size: 1.1rem;
        }

        /* Hero Banner */
        .tb-hero {
            background: linear-gradient(135deg, #1e3a8a 0%, #2563eb 55%, #0284c7 100%);
            color: #ffffff !important;
            border-radius: 16px;
            padding: 36px 32px;
            margin-bottom: 18px;
            display: grid;
            grid-template-columns: 1.35fr 0.9fr;
            gap: 28px;
            align-items: center;
            box-shadow: 0 8px 24px rgba(15, 23, 42, 0.08);
        }
        .tb-hero h1, .tb-hero h3, .tb-hero p, .tb-hero span, .tb-hero strong {
            color: #ffffff !important;
        }
        .tb-hero-tag {
            display: inline-block;
            background-color: rgba(255, 255, 255, 0.18);
            padding: 5px 12px;
            border-radius: 999px;
            font-size: 0.82rem;
            font-weight: 600;
            margin-bottom: 12px;
        }
        .tb-hero h1 {
            font-size: 2rem;
            line-height: 1.22;
            margin: 0 0 12px 0;
        }
        .tb-hero p {
            color: rgba(255, 255, 255, 0.92) !important;
            font-size: 1rem;
            margin: 0;
            line-height: 1.55;
        }
        .tb-hero-summary {
            background-color: rgba(255, 255, 255, 0.12);
            border: 1px solid rgba(255, 255, 255, 0.22);
            border-radius: 12px;
            padding: 18px;
        }
        .tb-hero-summary h3 {
            font-size: 0.98rem;
            margin: 0 0 12px 0;
            font-weight: 600;
        }
        .tb-mini-stats {
            display: grid;
            grid-template-columns: repeat(2, 1fr);
            gap: 10px;
        }
        .tb-mini-box {
            background-color: rgba(15, 23, 42, 0.24);
            border-radius: 8px;
            padding: 10px 12px;
        }
        .tb-mini-box strong {
            display: block;
            font-size: 1.4rem;
            line-height: 1.2;
        }
        .tb-mini-box span {
            font-size: 0.78rem;
            opacity: 0.9;
        }

        /* Feature Cards */
        .tb-card {
            background-color: #ffffff;
            border: 1px solid #e2e8f0;
            border-radius: 12px;
            padding: 20px;
            box-shadow: 0 1px 3px rgba(15, 23, 42, 0.06);
            margin-bottom: 10px;
        }
        .tb-feature-icon {
            width: 42px;
            height: 42px;
            border-radius: 10px;
            display: inline-flex;
            align-items: center;
            justify-content: center;
            font-size: 1.25rem;
            background-color: #eff6ff;
            margin-bottom: 10px;
        }
        .tb-card h3 {
            font-size: 1.05rem;
            margin: 0 0 6px 0;
            color: #0f172a;
        }
        .tb-card p {
            font-size: 0.9rem;
            color: #475569;
            margin: 0;
            line-height: 1.5;
        }

        /* Badges */
        .tb-badge-row {
            display: flex;
            flex-wrap: wrap;
            gap: 6px;
            margin-bottom: 8px;
        }
        .tb-badge {
            display: inline-block;
            padding: 3px 10px;
            border-radius: 999px;
            font-size: 0.76rem;
            font-weight: 600;
        }
        .tb-badge-belum {
            background-color: #fee2e2;
            color: #991b1b !important;
        }
        .tb-badge-sudah {
            background-color: #d1fae5;
            color: #065f46 !important;
        }
        .tb-badge-jenis {
            background-color: #eef2f7;
            color: #475569 !important;
        }
        .tb-badge-pin {
            background-color: #fef3c7;
            color: #92400e !important;
        }

        .tb-no-photo {
            height: 165px;
            background-color: #eef2f7;
            border-radius: 8px;
            display: flex;
            align-items: center;
            justify-content: center;
            color: #64748b;
            font-size: 0.9rem;
            margin-bottom: 10px;
        }

        /* Stat Cards (Dashboard) */
        .tb-stat-card {
            background-color: #ffffff;
            border: 1px solid #e2e8f0;
            border-radius: 12px;
            padding: 16px 18px;
            box-shadow: 0 1px 3px rgba(15, 23, 42, 0.06);
            display: flex;
            align-items: center;
            justify-content: space-between;
            gap: 10px;
        }
        .tb-stat-label {
            font-size: 0.84rem;
            color: #475569;
            margin-bottom: 4px;
        }
        .tb-stat-value {
            font-size: 1.65rem;
            font-weight: 700;
            color: #0f172a;
            line-height: 1.1;
        }
        .tb-stat-icon {
            width: 42px;
            height: 42px;
            border-radius: 10px;
            display: inline-flex;
            align-items: center;
            justify-content: center;
            font-size: 1.2rem;
            flex-shrink: 0;
        }

        /* Tips List */
        .tb-tips-list {
            list-style: none;
            padding: 0;
            margin: 10px 0 0 0;
            display: flex;
            flex-direction: column;
            gap: 10px;
        }
        .tb-tips-list li {
            display: flex;
            gap: 8px;
            align-items: flex-start;
            font-size: 0.9rem;
            color: #475569;
            line-height: 1.45;
        }

        /* Footer */
        .tb-footer {
            margin-top: 36px;
            padding-top: 18px;
            border-top: 1px solid #e2e8f0;
            display: flex;
            flex-wrap: wrap;
            justify-content: space-between;
            gap: 10px;
            color: #64748b;
            font-size: 0.86rem;
        }

        @media (max-width: 900px) {
            .tb-hero {
                grid-template-columns: 1fr;
                padding: 26px 20px;
            }
        }
        </style>
        """,
        unsafe_allow_html=True,
    )


def pindah_halaman(halaman, prefill_jenis=None):
    """Mengubah halaman aktif dan opsional menyetel jenis laporan awal."""
    st.session_state["halaman"] = halaman
    if prefill_jenis is not None:
        st.session_state["prefill_jenis"] = prefill_jenis


def badge_html(item):
    """Menghasilkan HTML badge status, jenis laporan, dan indikator PIN."""
    status = item.get("status", "Belum Ditemukan")
    jenis = item.get("jenis_laporan", "-")
    status_cls = (
        "tb-badge-sudah" if status == "Sudah Ditemukan" else "tb-badge-belum"
    )
    pin_badge = (
        "<span class='tb-badge tb-badge-pin'>🔒 Pakai PIN</span>"
        if item.get("pin")
        else ""
    )
    return (
        "<div class='tb-badge-row'>"
        f"<span class='tb-badge {status_cls}'>{html.escape(status)}</span>"
        f"<span class='tb-badge tb-badge-jenis'>{html.escape(jenis)}</span>"
        f"{pin_badge}"
        "</div>"
    )


def _isi_detail_barang(item):
    """Merender isi detail lengkap satu barang."""
    path_foto = item.get("path_foto")
    if path_foto and os.path.exists(path_foto):
        st.image(path_foto, use_container_width=True)

    st.markdown(badge_html(item), unsafe_allow_html=True)
    st.markdown(f"**Nama Barang:** {item.get('nama_barang', '-')}")
    st.markdown(f"**Kategori Laporan:** {item.get('jenis_laporan', '-')}")
    st.markdown(f"**Status:** {item.get('status', '-')}")
    st.markdown(f"**Detail Lokasi:** {item.get('detail_lokasi', '-')}")
    st.markdown(
        f"**Detail / Ciri-ciri:** {item.get('detail_barang') or '-'}"
    )
    st.markdown(f"**Kontak Pelapor/Penemu:** `{item.get('kontak', '-')}`")
    st.caption(f"Dilaporkan pada: {item.get('waktu', '-')}")


if hasattr(st, "dialog"):

    @st.dialog("Detail Barang")
    def tampilkan_modal_detail(item):
        _isi_detail_barang(item)

else:

    def tampilkan_modal_detail(item):
        with st.container(border=True):
            st.subheader(f"Detail: {item.get('nama_barang', '-')}")
            _isi_detail_barang(item)


def render_kartu_barang(item, key_prefix):
    """Merender satu kartu barang bergaya UI templates dengan data database.py."""
    with st.container(border=True):
        path_foto = item.get("path_foto")
        if path_foto and os.path.exists(path_foto):
            st.image(path_foto, use_container_width=True)
        else:
            st.markdown(
                "<div class='tb-no-photo'>Tidak ada foto</div>",
                unsafe_allow_html=True,
            )

        st.markdown(badge_html(item), unsafe_allow_html=True)
        st.subheader(item.get("nama_barang", "-"))
        st.write(f"📍 **Lokasi:** {item.get('detail_lokasi', '-')}")
        st.write(f"📞 **Kontak:** `{item.get('kontak', '-')}`")

        ciri = item.get("detail_barang") or "Tidak ada keterangan tambahan."
        ringkas = ciri if len(ciri) <= 90 else f"{ciri[:87]}..."
        st.caption(ringkas)
        st.caption(f"🕒 {item.get('waktu', '-')}")

        if st.button(
            "Lihat Detail",
            key=f"{key_prefix}_detail_{item['id']}",
            use_container_width=True,
        ):
            tampilkan_modal_detail(item)


def render_grid_kartu(items, key_prefix):
    """Menampilkan daftar barang dalam grid responsif 3 kolom."""
    for start in range(0, len(items), 3):
        cols = st.columns(3)
        for col, item in zip(cols, items[start : start + 3]):
            with col:
                render_kartu_barang(item, key_prefix=key_prefix)


def render_navbar(halaman_aktif):
    """Merender header navigasi atas bergaya TemuBarang."""
    col_brand, col_nav1, col_nav2, col_nav3, col_nav4 = st.columns(
        [2.4, 1, 1.1, 1.1, 1.2]
    )
    with col_brand:
        st.markdown(
            "<div class='tb-brand'>"
            "<span class='tb-brand-icon'>🔍</span>"
            "<span>TemuBarang</span>"
            "</div>",
            unsafe_allow_html=True,
        )

    nav_items = [
        (col_nav1, "Beranda", "Beranda"),
        (col_nav2, "Cari Barang", "Cari Barang"),
        (col_nav3, "Dashboard", "Dashboard"),
        (col_nav4, "+ Lapor Barang", "Lapor Barang"),
    ]
    for col, label, target in nav_items:
        with col:
            tipe = (
                "primary"
                if halaman_aktif == target or target == "Lapor Barang"
                else "secondary"
            )
            if st.button(
                label,
                key=f"nav_{target}",
                type=tipe,
                use_container_width=True,
            ):
                pindah_halaman(target)
                st.rerun()

    st.divider()


def render_beranda():
    """Halaman Beranda (adaptasi templates/index.html)."""
    stat = se.hitung_statistik()
    semua_data = se.proses_pencarian(urutan="Terbaru")
    jumlah_kehilangan = sum(
        1
        for item in semua_data
        if item.get("jenis_laporan") == "Kehilangan Barang"
    )

    st.markdown(
        f"""
        <section class="tb-hero">
            <div>
                <span class="tb-hero-tag">Portal Lost &amp; Found Kampus</span>
                <h1>Cari Barang Hilang atau Laporkan Barang Temuan dengan Mudah</h1>
                <p>
                    Kehilangan barang di sekitar area kampus, atau menemukan barang milik orang lain?
                    Laporkan di sini agar pemilik dan penemu bisa saling terhubung lebih cepat.
                </p>
            </div>
            <div class="tb-hero-summary">
                <h3>Ringkasan Laporan Saat Ini</h3>
                <div class="tb-mini-stats">
                    <div class="tb-mini-box">
                        <strong>{stat['total']}</strong>
                        <span>Total Laporan</span>
                    </div>
                    <div class="tb-mini-box">
                        <strong>{stat['belum']}</strong>
                        <span>Belum Ditemukan</span>
                    </div>
                    <div class="tb-mini-box">
                        <strong>{stat['sudah']}</strong>
                        <span>Sudah Ditemukan</span>
                    </div>
                    <div class="tb-mini-box">
                        <strong>{jumlah_kehilangan}</strong>
                        <span>Laporan Kehilangan</span>
                    </div>
                </div>
            </div>
        </section>
        """,
        unsafe_allow_html=True,
    )

    c1, c2, c3, _ = st.columns([1.3, 1.3, 1.4, 1.5])
    with c1:
        if st.button(
            "🔍 Cari Barang Sekarang",
            key="hero_cari",
            type="primary",
            use_container_width=True,
        ):
            pindah_halaman("Cari Barang")
            st.rerun()
    with c2:
        if st.button(
            "📢 Ajukan Kehilangan",
            key="hero_hilang",
            use_container_width=True,
        ):
            pindah_halaman("Lapor Barang", prefill_jenis="Kehilangan Barang")
            st.rerun()
    with c3:
        if st.button(
            "🤝 Tambah Barang Temuan",
            key="hero_temuan",
            use_container_width=True,
        ):
            pindah_halaman("Lapor Barang", prefill_jenis="Menemukan Barang")
            st.rerun()

    st.subheader("Apa yang Bisa Kamu Lakukan?")
    f1, f2, f3 = st.columns(3)
    fitur = [
        (
            f1,
            "🔎",
            "Cari Barang Hilang",
            "Telusuri daftar barang hilang maupun temuan berdasarkan nama barang, lokasi, atau ciri-ciri khususnya.",
            "Buka Pencarian →",
            "fitur_cari",
            "Cari Barang",
            None,
        ),
        (
            f2,
            "📢",
            "Ajukan Kehilangan Barang",
            "Umumkan barangmu yang hilang lengkap dengan lokasi terakhir dan kontak agar orang yang menemukannya bisa menghubungimu.",
            "Buat Laporan Hilang →",
            "fitur_hilang",
            "Lapor Barang",
            "Kehilangan Barang",
        ),
        (
            f3,
            "🤝",
            "Tambahkan Barang Ditemukan",
            "Menemukan dompet, kunci, tumbler, atau barang lain? Catat informasi penemuan supaya pemiliknya bisa segera mengklaim.",
            "Laporkan Penemuan →",
            "fitur_temuan",
            "Lapor Barang",
            "Menemukan Barang",
        ),
    ]
    for col, ikon, judul, deskripsi, cta, key, target, prefill in fitur:
        with col:
            st.markdown(
                f"""
                <div class="tb-card">
                    <div class="tb-feature-icon">{ikon}</div>
                    <h3>{judul}</h3>
                    <p>{deskripsi}</p>
                </div>
                """,
                unsafe_allow_html=True,
            )
            if st.button(cta, key=key, use_container_width=True):
                pindah_halaman(target, prefill_jenis=prefill)
                st.rerun()

    st.divider()
    col_title, col_all = st.columns([4, 1])
    with col_title:
        st.subheader("Laporan Terbaru")
    with col_all:
        if st.button("Lihat Semua", key="recent_all", use_container_width=True):
            pindah_halaman("Cari Barang")
            st.rerun()

    terbaru = semua_data[:3]
    if not terbaru:
        st.info("Belum ada data barang yang dilaporkan.")
    else:
        render_grid_kartu(terbaru, key_prefix="home")


def _reset_filter_cari():
    """Mengembalikan filter pencarian ke nilai awal sebelum widget dibuat ulang."""
    st.session_state["cari_keyword"] = ""
    st.session_state["cari_jenis"] = "Semua"
    st.session_state["cari_status"] = "Semua"
    st.session_state["cari_urutan"] = "Terbaru"


def render_cari_barang():
    """Halaman Cari Barang (adaptasi templates/caribarang.html)."""
    col_h, col_btn = st.columns([4, 1.3])
    with col_h:
        st.header("Cari Barang Hilang & Temuan")
        st.caption(
            "Gunakan kata kunci atau filter untuk menemukan barang yang kamu cari."
        )
    with col_btn:
        if st.button(
            "+ Buat Laporan Baru",
            key="cari_to_lapor",
            type="primary",
            use_container_width=True,
        ):
            pindah_halaman("Lapor Barang")
            st.rerun()

    st.session_state.setdefault("cari_keyword", "")
    st.session_state.setdefault("cari_jenis", "Semua")
    st.session_state.setdefault("cari_status", "Semua")
    st.session_state.setdefault("cari_urutan", "Terbaru")

    with st.container(border=True):
        col_cari, col_jenis, col_status, col_urut = st.columns(
            [2.1, 1.2, 1.2, 1.0]
        )
        with col_cari:
            keyword = st.text_input(
                "🔍 Cari Barang",
                placeholder="Ketik nama barang, ciri-ciri, atau lokasi...",
                key="cari_keyword",
            )
        with col_jenis:
            filter_jenis = st.selectbox(
                "Jenis Laporan",
                ["Semua", "Kehilangan Barang", "Menemukan Barang"],
                key="cari_jenis",
            )
        with col_status:
            filter_status = st.selectbox(
                "Status Barang",
                ["Semua", "Belum Ditemukan", "Sudah Ditemukan"],
                key="cari_status",
            )
        with col_urut:
            urutan = st.selectbox(
                "Urutkan",
                ["Terbaru", "Terlama"],
                key="cari_urutan",
            )

    daftar_barang = se.proses_pencarian(
        keyword=keyword,
        filter_status=filter_status,
        filter_jenis=filter_jenis,
        urutan=urutan,
    )

    col_meta, col_reset = st.columns([4, 1])
    with col_meta:
        st.caption(f"Menampilkan **{len(daftar_barang)}** hasil pencarian.")
    with col_reset:
        st.button(
            "Reset Filter",
            key="reset_filter",
            on_click=_reset_filter_cari,
            use_container_width=True,
        )

    if not daftar_barang:
        st.info("Belum ada data barang yang sesuai dengan pencarian.")
    else:
        render_grid_kartu(daftar_barang, key_prefix="cari")


def render_dashboard():
    """Halaman Dashboard (adaptasi templates/dashboard.html + PIN CRUD database.py)."""
    col_h, col_btn = st.columns([4, 1.3])
    with col_h:
        st.header("Dashboard Laporan")
        st.caption(
            "Pantau ringkasan statistik dan kelola status laporan barang hilang maupun temuan."
        )
    with col_btn:
        if st.button(
            "+ Tambah Laporan",
            key="dash_to_lapor",
            type="primary",
            use_container_width=True,
        ):
            pindah_halaman("Lapor Barang")
            st.rerun()

    stat = se.hitung_statistik()
    semua_data = se.proses_pencarian(urutan="Terbaru")
    jumlah_temuan = sum(
        1
        for item in semua_data
        if item.get("jenis_laporan") == "Menemukan Barang"
    )

    m1, m2, m3, m4 = st.columns(4)
    kartu_stat = [
        (m1, "Total Laporan", f"{stat['total']} Barang", "📋", "#eff6ff", "#2563eb"),
        (m2, "Belum Ditemukan", f"{stat['belum']} Barang", "🔍", "#fee2e2", "#991b1b"),
        (m3, "Sudah Ditemukan", f"{stat['sudah']} Barang", "✅", "#d1fae5", "#065f46"),
        (m4, "Barang Temuan", f"{jumlah_temuan} Barang", "📦", "#e0f2fe", "#075985"),
    ]
    for col, label, nilai, ikon, bg, fg in kartu_stat:
        with col:
            st.markdown(
                f"""
                <div class="tb-stat-card">
                    <div>
                        <div class="tb-stat-label">{label}</div>
                        <div class="tb-stat-value">{nilai}</div>
                    </div>
                    <div class="tb-stat-icon" style="background:{bg}; color:{fg};">{ikon}</div>
                </div>
                """,
                unsafe_allow_html=True,
            )

    st.divider()
    col_title, col_jenis, col_status = st.columns([2.2, 1.2, 1.2])
    with col_title:
        st.subheader("Daftar & Kelola Laporan")
    with col_jenis:
        filter_jenis = st.selectbox(
            "Filter Jenis",
            ["Semua", "Kehilangan Barang", "Menemukan Barang"],
            key="dash_filter_jenis",
        )
    with col_status:
        filter_status = st.selectbox(
            "Filter Status",
            ["Semua", "Belum Ditemukan", "Sudah Ditemukan"],
            key="dash_filter_status",
        )

    daftar_barang = se.proses_pencarian(
        filter_status=filter_status,
        filter_jenis=filter_jenis,
        urutan="Terbaru",
    )

    if not daftar_barang:
        st.info("Belum ada data laporan untuk filter ini.")
        return

    for item in daftar_barang:
        with st.container(border=True):
            col_foto, col_info, col_aksi = st.columns([1.0, 2.5, 1.5])

            with col_foto:
                path_foto = item.get("path_foto")
                if path_foto and os.path.exists(path_foto):
                    st.image(path_foto, use_container_width=True)
                else:
                    st.markdown(
                        "<div class='tb-no-photo' style='height:130px;'>Tidak ada foto</div>",
                        unsafe_allow_html=True,
                    )

            with col_info:
                st.markdown(badge_html(item), unsafe_allow_html=True)
                st.subheader(item.get("nama_barang", "-"))
                st.write(f"📍 **Detail Lokasi:** {item.get('detail_lokasi', '-')}")
                st.write(f"📝 **Detail Barang:** {item.get('detail_barang', '-')}")
                st.write(f"📞 **Kontak Pelapor/Penemu:** `{item.get('kontak', '-')}`")
                st.caption(f"Dilaporkan pada: {item.get('waktu', '-')}")

            with col_aksi:
                st.write("**Kelola Laporan:**")
                status_sekarang = item.get("status", "Belum Ditemukan")
                index_default = (
                    db.STATUS_VALID.index(status_sekarang)
                    if status_sekarang in db.STATUS_VALID
                    else 0
                )
                status_baru = st.selectbox(
                    "Ubah status",
                    db.STATUS_VALID,
                    index=index_default,
                    key=f"select_{item['id']}",
                    label_visibility="collapsed",
                )

                pin_input = None
                if item.get("pin"):
                    pin_input = st.text_input(
                        "PIN Verifikasi",
                        type="password",
                        placeholder="Masukkan PIN laporan",
                        key=f"pin_{item['id']}",
                    )

                col_simpan, col_hapus = st.columns(2)
                with col_simpan:
                    if st.button(
                        "Simpan Status",
                        key=f"btn_{item['id']}",
                        use_container_width=True,
                    ):
                        pin_kirim = (
                            pin_input.strip()
                            if isinstance(pin_input, str) and pin_input.strip()
                            else None
                        )
                        if db.ubah_status(item["id"], status_baru, pin=pin_kirim):
                            st.success("Status diperbarui!")
                            st.rerun()
                        else:
                            st.error("Gagal memperbarui: PIN salah atau laporan tidak ditemukan.")

                with col_hapus:
                    if st.button(
                        "Hapus",
                        key=f"hapus_{item['id']}",
                        use_container_width=True,
                    ):
                        pin_kirim = (
                            pin_input.strip()
                            if isinstance(pin_input, str) and pin_input.strip()
                            else None
                        )
                        if db.hapus_barang(item["id"], pin=pin_kirim):
                            st.success("Laporan berhasil dihapus!")
                            st.rerun()
                        else:
                            st.error("Gagal menghapus: PIN salah atau laporan tidak ditemukan.")


def render_lapor_barang():
    """Halaman Form Lapor Barang (adaptasi templates/laporbarang.html)."""
    col_h, col_btn = st.columns([4, 1.4])
    with col_h:
        st.header("Form Laporan Barang")
        st.caption(
            "Pilih jenis laporan untuk mengajukan kehilangan barang atau menambahkan barang yang kamu temukan."
        )
    with col_btn:
        if st.button(
            "Lihat Daftar Barang",
            key="lapor_to_cari",
            use_container_width=True,
        ):
            pindah_halaman("Cari Barang")
            st.rerun()

    pilihan_jenis = ["Kehilangan Barang", "Menemukan Barang"]
    prefill = st.session_state.pop("prefill_jenis", None)
    if prefill in pilihan_jenis:
        st.session_state["lapor_jenis_radio"] = prefill
    st.session_state.setdefault("lapor_jenis_radio", "Kehilangan Barang")

    col_form, col_tips = st.columns([1.55, 0.95], gap="large")

    with col_form:
        jenis_laporan = st.radio(
            "Jenis Laporan *",
            pilihan_jenis,
            horizontal=True,
            key="lapor_jenis_radio",
        )

        if jenis_laporan == "Kehilangan Barang":
            label_lokasi = "Lokasi Terakhir Terlihat *"
            placeholder_lokasi = "Contoh: Meja paling pojok Kantin Gedung A"
            label_submit = "Ajukan Laporan Kehilangan"
        else:
            label_lokasi = "Lokasi Barang Ditemukan *"
            placeholder_lokasi = "Contoh: Perpustakaan Lantai 2 / Ruang A.204"
            label_submit = "Tambahkan Barang Temuan"

        with st.form("form_laporan", clear_on_submit=True):
            col1, col2 = st.columns(2)
            with col1:
                nama_barang = st.text_input(
                    "Nama Barang *", placeholder="Contoh: Dompet Kulit Coklat"
                )
            with col2:
                status_awal = st.selectbox(
                    "Status Saat Ini *",
                    db.STATUS_VALID,
                )

            detail_lokasi = st.text_input(
                label_lokasi,
                placeholder=placeholder_lokasi,
            )
            detail_barang = st.text_area(
                "Detail / Ciri-ciri Barang *",
                placeholder="Contoh: Warna hitam, ada gantungan kunci huruf R, isi KTM",
            )
            kontak = st.text_input(
                "Kontak Penemu / Pelapor (WA / IG / ID Line) *",
                placeholder="Contoh: WA 08123456789",
            )

            col_foto, col_pin = st.columns(2)
            with col_foto:
                foto = st.file_uploader(
                    "Upload Foto Barang (Opsional)",
                    type=["jpg", "jpeg", "png"],
                )
            with col_pin:
                pin = st.text_input(
                    "PIN Keamanan (Opsional)",
                    type="password",
                    placeholder="Minimal 4 karakter",
                    help="Dipakai untuk verifikasi saat mengubah status atau menghapus laporan.",
                )

            submit = st.form_submit_button(label_submit, type="primary")

            if submit:
                pin_bersih = pin.strip() if pin else ""
                if (
                    not nama_barang.strip()
                    or not detail_lokasi.strip()
                    or not detail_barang.strip()
                    or not kontak.strip()
                ):
                    st.error("Semua kolom bertanda bintang (*) wajib diisi!")
                elif pin_bersih and len(pin_bersih) < 4:
                    st.error("PIN keamanan minimal terdiri dari 4 karakter.")
                else:
                    try:
                        path_foto = db.simpan_foto(foto)
                        db.tambah_barang(
                            nama_barang=nama_barang,
                            jenis_laporan=jenis_laporan,
                            status=status_awal,
                            detail_lokasi=detail_lokasi,
                            detail_barang=detail_barang,
                            kontak=kontak,
                            path_foto=path_foto,
                            pin=pin_bersih if pin_bersih else None,
                        )
                        st.success(
                            "Laporan berhasil ditambahkan! Cek di halaman 'Cari Barang' atau 'Dashboard'."
                        )
                    except ValueError as err:
                        st.error(str(err))

    with col_tips:
        st.markdown(
            """
            <div class="tb-card">
                <h3>Tips Membuat Laporan</h3>
                <ul class="tb-tips-list">
                    <li><span>✅</span><span>Tuliskan nama barang sejelas mungkin beserta merek atau warnanya.</span></li>
                    <li><span>📍</span><span>Sebutkan lokasi spesifik (misal lantai, ruang kelas, atau area parkir).</span></li>
                    <li><span>📷</span><span>Jika menemukan barang, unggah foto atau sebutkan ciri umum tanpa membocorkan detail rahasia isi barang untuk verifikasi pemilik.</span></li>
                    <li><span>📞</span><span>Pastikan kontak WA, IG, atau ID Line aktif agar mudah dihubungi.</span></li>
                    <li><span>🔒</span><span>Gunakan PIN keamanan (opsional) agar hanya kamu yang dapat mengubah status atau menghapus laporanmu.</span></li>
                </ul>
            </div>
            """,
            unsafe_allow_html=True,
        )


def render_footer():
    """Merender footer bergaya templates."""
    st.markdown(
        """
        <footer class="tb-footer">
            <span>Sistem Cari Barang Hilang &mdash; Tugas Akhir DDP 1</span>
            <span>Bantu sesama menemukan kembali barang berharganya.</span>
        </footer>
        """,
        unsafe_allow_html=True,
    )


def main():
    inject_custom_css()
    st.session_state.setdefault("halaman", "Beranda")
    halaman_aktif = st.session_state["halaman"]
    if halaman_aktif not in HALAMAN_DAFTAR:
        halaman_aktif = "Beranda"
        st.session_state["halaman"] = halaman_aktif

    render_navbar(halaman_aktif)

    if halaman_aktif == "Beranda":
        render_beranda()
    elif halaman_aktif == "Cari Barang":
        render_cari_barang()
    elif halaman_aktif == "Dashboard":
        render_dashboard()
    elif halaman_aktif == "Lapor Barang":
        render_lapor_barang()

    render_footer()


if __name__ == "__main__":
    main()
