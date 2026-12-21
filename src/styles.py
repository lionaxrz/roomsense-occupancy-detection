"""Pengaturan gaya visual (CSS) dan komponen antarmuka global ROOMSENSE."""

from __future__ import annotations

import streamlit as st

# Palet warna utama aplikasi (navy malam dengan aksen emas hangat)
PALET_WARNA = {
    "midnight": "#101D30",
    "midnight_deep": "#0A1320",
    "deep_blue": "#233B55",
    "card_bg": "#15253B",
    "gold": "#C6A77B",
    "gold_soft": "rgba(198, 167, 123, 0.28)",
    "gold_glow": "rgba(198, 167, 123, 0.16)",
    "paper": "#E5D9C5",
    "paper_muted": "#B5AA97",
    "occupied": "#7EB693",
    "unoccupied": "#C48272",
}


def terapkan_css_global(sembunyikan_sidebar: bool = False) -> None:
    """Menyuntikkan CSS global untuk tipografi, kartu, tombol, dan bingkai gambar."""
    aturan_sidebar = (
        """
        section[data-testid="stSidebar"] { display: none !important; }
        button[data-testid="collapsedControl"] { display: none !important; }
        """
        if sembunyikan_sidebar
        else ""
    )

    st.markdown(
        f"""
        <style>
        @import url('https://fonts.googleapis.com/css2?family=Cinzel:wght@500;600;700&family=Cormorant+Garamond:ital,wght@0,500;0,600;0,700;1,400;1,600&family=Inter:wght@400;500;600&family=JetBrains+Mono:wght@400;500&display=swap');

        :root {{
            --rs-midnight: #101D30;
            --rs-deep-blue: #233B55;
            --rs-card: #15243A;
            --rs-gold: #C6A77B;
            --rs-paper: #E5D9C5;
            --rs-muted: #B0A490;
        }}

        /* Latar belakang utama aplikasi */
        .stApp {{
            background-color: #101D30;
            background-image:
                radial-gradient(ellipse 75% 55% at 72% 18%, rgba(198, 167, 123, 0.09) 0%, transparent 62%),
                radial-gradient(ellipse 65% 60% at 15% 85%, rgba(35, 59, 85, 0.45) 0%, transparent 70%),
                linear-gradient(180deg, #0D1829 0%, #101D30 48%, #0E192A 100%);
            color: #E5D9C5;
            font-family: 'Inter', -apple-system, BlinkMacSystemFont, sans-serif;
        }}
        .block-container {{
            padding-top: 2.2rem !important;
            padding-bottom: 2rem !important;
        }}

        /* Pengaturan header dan elemen bawaan Streamlit */
        header[data-testid="stHeader"] {{
            background: rgba(16, 29, 48, 0.72) !important;
            backdrop-filter: blur(8px);
            border-bottom: 1px solid rgba(198, 167, 123, 0.14);
        }}
        #MainMenu, footer {{ visibility: hidden; }}

        {aturan_sidebar}

        /* Tampilan bilah navigasi samping (sidebar) */
        section[data-testid="stSidebar"] {{
            background: linear-gradient(180deg, #0C1626 0%, #111F34 55%, #0D1828 100%) !important;
            border-right: 1px solid rgba(198, 167, 123, 0.25) !important;
        }}
        section[data-testid="stSidebar"] * {{
            color: #E5D9C5;
        }}

        /* Tombol pilihan halaman pada sidebar */
        section[data-testid="stSidebar"] div[role="radiogroup"] > label {{
            background: transparent;
            border: 1px solid transparent;
            border-left: 2px solid transparent;
            border-radius: 6px;
            padding: 0.48rem 0.75rem;
            margin-bottom: 0.22rem;
            transition: all 0.25s ease;
        }}
        section[data-testid="stSidebar"] div[role="radiogroup"] > label:hover {{
            background: rgba(35, 59, 85, 0.42);
            border-color: rgba(198, 167, 123, 0.24);
        }}
        section[data-testid="stSidebar"] div[role="radiogroup"] > label:has(input:checked) {{
            background: linear-gradient(90deg, rgba(198, 167, 123, 0.16) 0%, rgba(35, 59, 85, 0.35) 100%);
            border: 1px solid rgba(198, 167, 123, 0.35);
            border-left: 3px solid #C6A77B;
            box-shadow: 0 0 18px rgba(198, 167, 123, 0.08);
        }}

        /* Pengaturan tipografi judul dan teks */
        h1, h2, h3, .rs-serif {{
            font-family: 'Cormorant Garamond', Georgia, serif !important;
            color: #E5D9C5 !important;
            letter-spacing: 0.02em;
        }}
        .rs-display {{
            font-family: 'Cinzel', 'Cormorant Garamond', serif !important;
            letter-spacing: 0.14em;
            color: #E5D9C5;
            text-shadow: 0 2px 24px rgba(198, 167, 123, 0.25);
        }}
        .rs-chapter-kicker {{
            font-family: 'Cinzel', serif;
            font-size: 0.74rem;
            letter-spacing: 0.22em;
            text-transform: uppercase;
            color: #C6A77B;
            margin-bottom: 0.3rem;
        }}
        .rs-page-title {{
            font-family: 'Cormorant Garamond', serif;
            font-size: clamp(2rem, 3.2vw, 2.75rem);
            font-weight: 600;
            color: #E5D9C5;
            line-height: 1.12;
            margin: 0 0 0.4rem 0;
        }}
        .rs-lead {{
            font-family: 'Cormorant Garamond', serif;
            font-style: italic;
            font-size: 1.2rem;
            color: #C6A77B;
            margin-bottom: 1.1rem;
        }}
        .rs-mono {{
            font-family: 'JetBrains Mono', monospace;
            font-variant-numeric: tabular-nums;
        }}

        /* Kartu ringkasan informasi (tinggi seragam) */
        .rs-folio-card {{
            position: relative;
            height: 100%;
            display: flex;
            flex-direction: column;
            justify-content: space-between;
            box-sizing: border-box;
            background: linear-gradient(155deg, rgba(24, 42, 67, 0.92) 0%, rgba(16, 29, 48, 0.96) 100%);
            border: 1px solid rgba(198, 167, 123, 0.30);
            border-radius: 10px;
            padding: 1.25rem 1.35rem;
            box-shadow:
                inset 0 1px 0 rgba(229, 217, 197, 0.08),
                0 12px 32px rgba(5, 10, 18, 0.42);
            transition: transform 0.28s ease, border-color 0.28s ease, box-shadow 0.28s ease;
        }}
        /* Grid responsif agar kartu otomatis turun baris di tablet & HP tanpa saling tindih */
        .rs-grid-4 {{
            display: grid;
            grid-template-columns: repeat(4, minmax(0, 1fr));
            gap: 1rem;
            align-items: stretch;
        }}
        .rs-grid-5 {{
            display: grid;
            grid-template-columns: repeat(5, minmax(0, 1fr));
            gap: 0.85rem;
            align-items: stretch;
        }}
        .rs-grid-3 {{
            display: grid;
            grid-template-columns: repeat(3, minmax(0, 1fr));
            gap: 1rem;
            align-items: stretch;
        }}
        /* Pastikan kolom bawaan Streamlit juga sejajar tinggi dan responsif di layar tablet */
        div[data-testid="stHorizontalBlock"] {{
            align-items: stretch !important;
        }}
        div[data-testid="stColumn"] > div {{
            height: 100%;
        }}
        @media (max-width: 1200px) {{
            .rs-grid-4 {{
                grid-template-columns: repeat(2, minmax(0, 1fr));
            }}
            .rs-grid-5 {{
                grid-template-columns: repeat(auto-fit, minmax(175px, 1fr));
            }}
            .rs-grid-3 {{
                grid-template-columns: repeat(auto-fit, minmax(200px, 1fr));
            }}
        }}
        @media (max-width: 992px) {{
            div[data-testid="stHorizontalBlock"] {{
                flex-wrap: wrap !important;
                gap: 0.9rem !important;
            }}
            div[data-testid="stHorizontalBlock"] > div[data-testid="stColumn"] {{
                flex: 1 1 calc(50% - 0.9rem) !important;
                min-width: min(260px, 100%) !important;
            }}
        }}
        @media (max-width: 640px) {{
            .rs-grid-4,
            .rs-grid-5,
            .rs-grid-3 {{
                grid-template-columns: 1fr;
            }}
            div[data-testid="stHorizontalBlock"] > div[data-testid="stColumn"] {{
                flex: 1 1 100% !important;
                min-width: 100% !important;
            }}
        }}
        .rs-folio-card:hover {{
            border-color: rgba(198, 167, 123, 0.55);
            box-shadow:
                inset 0 1px 0 rgba(229, 217, 197, 0.12),
                0 14px 36px rgba(5, 10, 18, 0.55),
                0 0 24px rgba(198, 167, 123, 0.10);
        }}
        .rs-folio-label {{
            font-family: 'Cinzel', serif;
            font-size: 0.72rem;
            letter-spacing: 0.15em;
            text-transform: uppercase;
            color: #C6A77B;
            margin-bottom: 0.45rem;
        }}
        .rs-folio-value {{
            font-family: 'Cormorant Garamond', serif;
            font-size: 2.05rem;
            font-weight: 700;
            color: #E5D9C5;
            line-height: 1.1;
            margin-bottom: 0.35rem;
        }}
        .rs-folio-sub {{
            font-size: 0.84rem;
            color: #B0A490;
            line-height: 1.45;
        }}

        /* Kotak catatan dan informasi penting */
        .rs-parchment-note {{
            background: linear-gradient(135deg, rgba(229, 217, 197, 0.07) 0%, rgba(35, 59, 85, 0.28) 100%);
            border: 1px solid rgba(198, 167, 123, 0.26);
            border-left: 3px solid #C6A77B;
            border-radius: 8px;
            padding: 1rem 1.25rem;
            color: #E5D9C5;
            line-height: 1.6;
        }}

        /* Garis pemisah dekoratif */
        .rs-divider {{
            display: flex;
            align-items: center;
            gap: 0.9rem;
            margin: 1.4rem 0 1.6rem 0;
        }}
        .rs-divider-line {{
            flex: 1;
            height: 1px;
            background: linear-gradient(90deg, transparent, rgba(198, 167, 123, 0.45), transparent);
        }}
        .rs-divider-sigil {{
            color: #C6A77B;
            font-family: 'Cormorant Garamond', serif;
            font-size: 1rem;
            letter-spacing: 0.25em;
        }}

        /* Label status kehadiran ruangan */
        .rs-badge {{
            display: inline-flex;
            align-items: center;
            gap: 0.45rem;
            padding: 0.32rem 0.78rem;
            border-radius: 999px;
            font-size: 0.78rem;
            font-weight: 600;
            letter-spacing: 0.08em;
            text-transform: uppercase;
            font-family: 'Cinzel', serif;
        }}
        .rs-badge-occupied {{
            background: rgba(126, 182, 147, 0.14);
            border: 1px solid rgba(126, 182, 147, 0.45);
            color: #A8DBBA;
            box-shadow: 0 0 16px rgba(126, 182, 147, 0.12);
        }}
        .rs-badge-unoccupied {{
            background: rgba(196, 130, 114, 0.14);
            border: 1px solid rgba(196, 130, 114, 0.45);
            color: #E7B2A5;
            box-shadow: 0 0 16px rgba(196, 130, 114, 0.10);
        }}

        /* Tombol aksi utama */
        div.stButton > button[kind="primary"],
        div.stFormSubmitButton > button {{
            background: linear-gradient(135deg, #C6A77B 0%, #A8875A 100%) !important;
            color: #101D30 !important;
            border: 1px solid #E5D9C5 !important;
            font-family: 'Cinzel', serif !important;
            font-weight: 700 !important;
            letter-spacing: 0.12em !important;
            text-transform: uppercase;
            padding: 0.62rem 1.45rem !important;
            border-radius: 6px !important;
            box-shadow: 0 6px 24px rgba(198, 167, 123, 0.28) !important;
            transition: all 0.28s ease !important;
        }}
        div.stButton > button[kind="primary"]:hover,
        div.stFormSubmitButton > button:hover {{
            background: linear-gradient(135deg, #D8BC92 0%, #B89668 100%) !important;
            transform: translateY(-1px);
            box-shadow: 0 8px 30px rgba(198, 167, 123, 0.42) !important;
        }}

        /* Tombol sekunder */
        div.stButton > button[kind="secondary"] {{
            background: rgba(35, 59, 85, 0.45) !important;
            color: #E5D9C5 !important;
            border: 1px solid rgba(198, 167, 123, 0.38) !important;
            font-family: 'Cinzel', serif !important;
            letter-spacing: 0.08em !important;
            border-radius: 6px !important;
            transition: all 0.25s ease !important;
        }}
        div.stButton > button[kind="secondary"]:hover {{
            background: rgba(198, 167, 123, 0.18) !important;
            border-color: #C6A77B !important;
        }}

        /* Tombol peringatan merah untuk aksi hapus permanen */
        .st-key-btn_hapus_riwayat button {{
            background: rgba(158, 52, 52, 0.85) !important;
            color: #FDECEC !important;
            border: 1px solid rgba(235, 130, 130, 0.65) !important;
            font-family: 'Cinzel', serif !important;
            font-weight: 600 !important;
            letter-spacing: 0.08em !important;
            border-radius: 6px !important;
            transition: all 0.25s ease !important;
        }}
        .st-key-btn_hapus_riwayat button:hover {{
            background: rgba(192, 57, 57, 0.96) !important;
            border-color: #FFB3B3 !important;
            box-shadow: 0 6px 20px rgba(192, 57, 57, 0.35) !important;
        }}

        /* Kotak input dan tabel data */
        div[data-baseweb="input"] > div,
        div[data-baseweb="select"] > div {{
            background-color: #132237 !important;
            border-color: rgba(198, 167, 123, 0.30) !important;
            color: #E5D9C5 !important;
        }}
        div[data-testid="stDataFrame"] {{
            border: 1px solid rgba(198, 167, 123, 0.25);
            border-radius: 8px;
            overflow: hidden;
        }}

        /* Animasi masuk halus */
        @keyframes rsFadeIn {{
            from {{ opacity: 0; transform: translateY(8px); }}
            to {{ opacity: 1; transform: translateY(0); }}
        }}
        .rs-animate {{
            animation: rsFadeIn 0.55s ease-out both;
        }}

        /* Bingkai ilustrasi hero pada halaman awal */
        .rs-cover-frame {{
            position: relative;
            border-radius: 14px;
            overflow: hidden;
            border: 1px solid rgba(198, 167, 123, 0.32);
            box-shadow:
                0 24px 60px rgba(4, 8, 16, 0.72),
                0 0 48px rgba(198, 167, 123, 0.12);
            background: #0B1524;
        }}
        .rs-cover-frame img {{
            display: block;
            width: 100%;
            height: auto;
            opacity: 0.96;
        }}
        .rs-cover-caption {{
            padding: 0.7rem 1rem;
            background: linear-gradient(180deg, rgba(16,29,48,0.85), rgba(11,21,36,0.98));
            border-top: 1px solid rgba(198, 167, 123, 0.22);
            font-family: 'Cormorant Garamond', serif;
            font-style: italic;
            font-size: 0.98rem;
            color: #C6A77B;
            text-align: center;
        }}
        </style>
        """,
        unsafe_allow_html=True,
    )


def render_html(markup: str) -> None:
    """Merender HTML multi-baris secara aman tanpa dianggap blok kode Markdown.

    Parser Markdown menganggap baris yang diawali >= 4 spasi sebagai code block,
    sehingga indentasi dan baris kosong dihilangkan sebelum dikirim ke Streamlit.
    """
    html_rapat = "".join(baris.strip() for baris in markup.splitlines() if baris.strip())
    st.markdown(html_rapat, unsafe_allow_html=True)


def tampilkan_header_halaman(bagian: str, judul: str, subjudul: str) -> None:
    """Menampilkan penanda bagian, judul utama, subjudul, dan garis pemisah."""
    st.markdown(
        f"""
        <div class="rs-animate">
            <div class="rs-chapter-kicker">{bagian}</div>
            <h1 class="rs-page-title">{judul}</h1>
            <div class="rs-lead">{subjudul}</div>
            <div class="rs-divider">
                <div class="rs-divider-line"></div>
                <div class="rs-divider-sigil">✦ ❖ ✦</div>
                <div class="rs-divider-line"></div>
            </div>
        </div>
        """,
        unsafe_allow_html=True,
    )


def tampilkan_pemisah_dekoratif(simbol: str = "✦") -> None:
    """Menampilkan garis pemisah horizontal dengan simbol aksen di tengah."""
    st.markdown(
        f"""
        <div class="rs-divider">
            <div class="rs-divider-line"></div>
            <div class="rs-divider-sigil">{simbol}</div>
            <div class="rs-divider-line"></div>
        </div>
        """,
        unsafe_allow_html=True,
    )
