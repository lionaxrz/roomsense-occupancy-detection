from __future__ import annotations

import streamlit as st

# Metadata SEO & Open Graph terpusat untuk aplikasi
META_APP = {
    "title": "Deteksi Kehadiran Penghuni Ruangan Berdasarkan Sensor Lingkungan",
    "description": (
        "Aplikasi web klasifikasi biner berbasis Machine Learning (Random Forest) untuk "
        "mendeteksi kehadiran penghuni ruangan dari 5 sensor lingkungan tanpa kamera, "
        "menggunakan dataset UCI Occupancy Detection (ID 357)."
    ),
    "url": "https://roomsense-nagoya7.streamlit.app/",
    "og_image": (
        "https://raw.githubusercontent.com/lionaxrz/roomsense-occupancy-detection/"
        "main/assets/hero_occupancy.jpg"
    ),
}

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
            scroll-padding-top: 5rem;
        }}
        /* Tekstur film grain halus di seluruh halaman tanpa menghalangi klik */
        .stApp::after {{
            content: "";
            position: fixed;
            inset: 0;
            pointer-events: none;
            z-index: 9998;
            opacity: 0.14;
            mix-blend-mode: overlay;
            background-image: url("data:image/svg+xml,%3Csvg viewBox='0 0 256 256' xmlns='http://www.w3.org/2000/svg'%3E%3Cfilter id='rsGrain'%3E%3CfeTurbulence type='fractalNoise' baseFrequency='0.82' numOctaves='3' stitchTiles='stitch'/%3E%3C/filter%3E%3Crect width='100%25' height='100%25' filter='url(%23rsGrain)'/%3E%3C/svg%3E");
            background-repeat: repeat;
            background-size: 200px 200px;
        }}
        .block-container {{
            padding-top: 4.85rem !important;
            padding-bottom: 2.2rem !important;
        }}

        /* Pengaturan header dan elemen bawaan Streamlit */
        header[data-testid="stHeader"] {{
            background: rgba(13, 24, 41, 0.90) !important;
            backdrop-filter: blur(10px);
            border-bottom: 1px solid rgba(198, 167, 123, 0.18);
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

        /* Kartu ringkasan informasi (tinggi seragam + hover lift + skeleton shimmer) */
        .rs-folio-card {{
            position: relative;
            overflow: hidden;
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
            transition: transform 0.32s cubic-bezier(0.22, 1, 0.36, 1),
                        border-color 0.28s ease,
                        box-shadow 0.32s ease;
        }}
        /* Kilau skeleton shimmer saat kartu pertama kali tampil */
        .rs-folio-card::before {{
            content: "";
            position: absolute;
            top: 0;
            left: -130%;
            width: 75%;
            height: 100%;
            background: linear-gradient(
                105deg,
                transparent 0%,
                rgba(229, 217, 197, 0.05) 35%,
                rgba(198, 167, 123, 0.16) 50%,
                rgba(229, 217, 197, 0.05) 65%,
                transparent 100%
            );
            transform: skewX(-18deg);
            pointer-events: none;
            animation: rsSkeletonSweep 1.35s cubic-bezier(0.22, 1, 0.36, 1) 1 forwards;
        }}
        .rs-folio-card:hover::before {{
            animation: rsSkeletonSweepHover 0.95s ease-out 1 forwards;
        }}
        .rs-skeleton {{
            position: relative;
            overflow: hidden;
            background: linear-gradient(
                90deg,
                rgba(24, 42, 67, 0.85) 25%,
                rgba(198, 167, 123, 0.18) 50%,
                rgba(24, 42, 67, 0.85) 75%
            );
            background-size: 200% 100%;
            border-radius: 8px;
            animation: rsSkeletonPulse 1.6s ease-in-out infinite;
        }}
        @keyframes rsSkeletonSweep {{
            0% {{ left: -130%; }}
            100% {{ left: 165%; }}
        }}
        @keyframes rsSkeletonSweepHover {{
            0% {{ left: -130%; }}
            100% {{ left: 165%; }}
        }}
        @keyframes rsSkeletonPulse {{
            0% {{ background-position: 200% 0; }}
            100% {{ background-position: -200% 0; }}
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
            transform: translateY(-4px);
            border-color: rgba(198, 167, 123, 0.65);
            box-shadow:
                inset 0 1px 0 rgba(229, 217, 197, 0.16),
                0 18px 40px rgba(5, 10, 18, 0.62),
                0 0 28px rgba(198, 167, 123, 0.15);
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

        /* Tombol aksi utama (+ animasi tekan / press feedback) */
        div.stButton > button,
        div.stFormSubmitButton > button,
        div.stDownloadButton > button {{
            position: relative;
            overflow: hidden;
            transition: transform 0.16s cubic-bezier(0.22, 1, 0.36, 1),
                        box-shadow 0.24s ease,
                        background 0.24s ease,
                        border-color 0.24s ease !important;
            will-change: transform;
        }}
        div.stButton > button:active,
        div.stFormSubmitButton > button:active,
        div.stDownloadButton > button:active {{
            transform: translateY(1.5px) scale(0.96) !important;
            box-shadow:
                inset 0 2px 8px rgba(5, 10, 18, 0.38),
                0 2px 10px rgba(198, 167, 123, 0.22) !important;
        }}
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
        }}
        div.stButton > button[kind="primary"]:hover,
        div.stFormSubmitButton > button:hover {{
            background: linear-gradient(135deg, #D8BC92 0%, #B89668 100%) !important;
            transform: translateY(-2px);
            box-shadow: 0 10px 30px rgba(198, 167, 123, 0.44) !important;
        }}

        /* Tombol sekunder */
        div.stButton > button[kind="secondary"] {{
            background: rgba(35, 59, 85, 0.45) !important;
            color: #E5D9C5 !important;
            border: 1px solid rgba(198, 167, 123, 0.38) !important;
            font-family: 'Cinzel', serif !important;
            letter-spacing: 0.08em !important;
            border-radius: 6px !important;
        }}
        div.stButton > button[kind="secondary"]:hover {{
            background: rgba(198, 167, 123, 0.18) !important;
            border-color: #C6A77B !important;
            transform: translateY(-1.5px);
        }}
        div.stButton > button[kind="secondary"]:active {{
            transform: translateY(1.5px) scale(0.96) !important;
            background: rgba(198, 167, 123, 0.26) !important;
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
        }}
        .st-key-btn_hapus_riwayat button:hover {{
            background: rgba(192, 57, 57, 0.96) !important;
            border-color: #FFB3B3 !important;
            transform: translateY(-1.5px);
            box-shadow: 0 6px 20px rgba(192, 57, 57, 0.35) !important;
        }}
        .st-key-btn_hapus_riwayat button:active {{
            transform: translateY(1.5px) scale(0.95) !important;
            background: rgba(145, 36, 36, 1) !important;
            box-shadow: inset 0 2px 8px rgba(0, 0, 0, 0.45) !important;
        }}

        /* Efek tekan untuk tombol unduh CSV */
        div.stDownloadButton > button {{
            background: rgba(35, 59, 85, 0.55) !important;
            color: #E5D9C5 !important;
            border: 1px solid rgba(198, 167, 123, 0.42) !important;
            font-family: 'Cinzel', serif !important;
            letter-spacing: 0.08em !important;
            border-radius: 6px !important;
        }}
        div.stDownloadButton > button:hover {{
            background: rgba(198, 167, 123, 0.20) !important;
            border-color: #C6A77B !important;
            transform: translateY(-1.5px);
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
            overflow: visible !important;
        }}
        /* Tampilkan toolbar tabel & grafik secara halus agar tombol Show/hide columns dan Show chart selalu terlihat */
        div[data-testid="stElementToolbar"] {{
            opacity: 0.88 !important;
            visibility: visible !important;
            pointer-events: auto !important;
            background: rgba(13, 24, 41, 0.90) !important;
            border: 1px solid rgba(198, 167, 123, 0.38) !important;
            border-radius: 8px !important;
            padding: 2px 4px !important;
            backdrop-filter: blur(6px) !important;
            top: 4px !important;
            right: 6px !important;
            z-index: 20 !important;
            transition: opacity 0.2s ease, border-color 0.2s ease !important;
        }}
        div[data-testid="stElementToolbar"]:hover {{
            opacity: 1 !important;
            border-color: rgba(198, 167, 123, 0.78) !important;
        }}
        div[data-testid="stElementToolbar"] button {{
            color: #E5D9C5 !important;
        }}

        /* Animasi masuk halus */
        @keyframes rsFadeIn {{
            from {{ opacity: 0; transform: translateY(8px); }}
            to {{ opacity: 1; transform: translateY(0); }}
        }}
        .rs-animate {{
            animation: rsFadeIn 0.55s ease-out both;
        }}

        /* Animasi judul hero: muncul huruf demi huruf dari bawah (sekali saja) */
        .rs-hero-char-mask {{
            display: inline-block;
            overflow: hidden;
            vertical-align: bottom;
            line-height: 1.08;
        }}
        .rs-hero-char {{
            display: inline-block;
            opacity: 0;
            transform: translateY(115%);
            animation: rsLetterRise 0.68s cubic-bezier(0.22, 1, 0.36, 1) forwards;
            will-change: transform, opacity;
        }}
        @keyframes rsLetterRise {{
            0% {{ opacity: 0; transform: translateY(115%); }}
            100% {{ opacity: 1; transform: translateY(0); }}
        }}

        /* Satu baris teks berjalan (marquee) tanpa putus, kecepatan pelan */
        .rs-marquee-wrap {{
            position: relative;
            width: 100%;
            overflow: hidden;
            margin-top: 1.05rem;
            padding: 0.48rem 0;
            border-top: 1px solid rgba(198, 167, 123, 0.24);
            border-bottom: 1px solid rgba(198, 167, 123, 0.24);
            background: linear-gradient(90deg, rgba(16, 29, 48, 0.92), rgba(24, 42, 67, 0.55), rgba(16, 29, 48, 0.92));
            -webkit-mask-image: linear-gradient(90deg, transparent 0%, #000 7%, #000 93%, transparent 100%);
            mask-image: linear-gradient(90deg, transparent 0%, #000 7%, #000 93%, transparent 100%);
        }}
        .rs-marquee-track {{
            display: flex;
            align-items: center;
            width: max-content;
            animation: rsMarquee 42s linear infinite;
            will-change: transform;
        }}
        .rs-marquee-wrap:hover .rs-marquee-track {{
            animation-play-state: paused;
        }}
        .rs-marquee-item {{
            display: inline-block;
            white-space: nowrap;
            font-family: 'Cinzel', serif;
            font-size: 0.74rem;
            letter-spacing: 0.2em;
            color: #C6A77B;
            padding-right: 2.2rem;
        }}
        @keyframes rsMarquee {{
            0% {{ transform: translateX(0); }}
            100% {{ transform: translateX(-50%); }}
        }}

        /* Hilangkan celah vertikal dari iframe skrip runtime tersembunyi */
        iframe[title="rs-runtime-meta"],
        iframe[height="0"] {{
            display: block !important;
            height: 0 !important;
            width: 0 !important;
            border: 0 !important;
            margin: 0 !important;
            padding: 0 !important;
            position: absolute !important;
            pointer-events: none !important;
        }}
        div[data-testid="stElementContainer"]:has(iframe[title="rs-runtime-meta"]),
        div[data-testid="stElementContainer"]:has(iframe[height="0"]) {{
            display: none !important;
            height: 0 !important;
            margin: 0 !important;
            padding: 0 !important;
        }}

        /* Hormati preferensi pengguna yang mengurangi animasi */
        @media (prefers-reduced-motion: reduce) {{
            .rs-hero-char,
            .rs-folio-card::before,
            .rs-marquee-track,
            .rs-animate,
            .rs-skeleton {{
                animation: none !important;
                opacity: 1 !important;
                transform: none !important;
            }}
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
    html_rapat = " ".join(baris.strip() for baris in markup.splitlines() if baris.strip())
    st.markdown(html_rapat, unsafe_allow_html=True)


def tampilkan_header_halaman(bagian: str, judul: str, subjudul: str) -> None:
    """Menampilkan penanda bagian, judul utama (dengan kelas scramble), dan garis pemisah."""
    render_html(
        f"""
        <div class="rs-animate">
            <div class="rs-chapter-kicker">{bagian}</div>
            <h1 class="rs-page-title rs-scramble" data-text="{judul}">{judul}</h1>
            <div class="rs-lead">{subjudul}</div>
            <div class="rs-divider">
                <div class="rs-divider-line"></div>
                <div class="rs-divider-sigil">✦ ❖ ✦</div>
                <div class="rs-divider-line"></div>
            </div>
        </div>
        """
    )


def suntikkan_meta_dan_skrip() -> None:
    """Menyuntikkan metadata SEO/Open Graph dan efek scramble judul section saat terlihat.

    Catatan teknis:
    - Tag `<meta>` disuntikkan ke `<head>` dokumen induk lewat JS (aktif di browser
      yang menjalankan JavaScript). Crawler sosial media yang tidak menjalankan JS
      tetap membaca HTML statis bawaan server Streamlit Community Cloud.
    - Efek scramble menggunakan `IntersectionObserver` + `MutationObserver` aman
      dan selalu menyelesaikan teks ke nilai asli `data-text` / teks semula.
    """
    title_js = META_APP["title"].replace('"', '\\"')
    desc_js = META_APP["description"].replace('"', '\\"')
    url_js = META_APP["url"].replace('"', '\\"')
    img_js = META_APP["og_image"].replace('"', '\\"')

    skrip_html = f"""
    <script>
    (function () {{
        try {{
            const doc = window.parent.document;
            if (!doc || !doc.head) return;

            // 1. Perbarui <title> dan tag <meta> SEO / Open Graph pada <head>
            doc.title = "{title_js}";

            function setMeta(attrName, attrVal, content) {{
                let el = doc.head.querySelector('meta[' + attrName + '="' + attrVal + '"]');
                if (!el) {{
                    el = doc.createElement("meta");
                    el.setAttribute(attrName, attrVal);
                    doc.head.appendChild(el);
                }}
                el.setAttribute("content", content);
            }}

            setMeta("name", "description", "{desc_js}");
            setMeta("property", "og:title", "{title_js}");
            setMeta("property", "og:description", "{desc_js}");
            setMeta("property", "og:image", "{img_js}");
            setMeta("property", "og:url", "{url_js}");
            setMeta("property", "og:type", "website");
            setMeta("name", "twitter:card", "summary_large_image");
            setMeta("name", "twitter:title", "{title_js}");
            setMeta("name", "twitter:description", "{desc_js}");
            setMeta("name", "twitter:image", "{img_js}");

            // Hormati preferensi pengurangan gerak (reduced motion)
            const prefersReduced =
                window.parent.matchMedia &&
                window.parent.matchMedia("(prefers-reduced-motion: reduce)").matches;
            if (prefersReduced) return;

            // 2. Efek acak huruf (scramble) sebentar lalu susun ke teks asli saat terlihat
            const CHARS = "ABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789#*";

            function jalankanScramble(el) {{
                if (el.dataset.rsScrambleState === "running" || el.dataset.rsScrambleState === "done") return;
                const teksAsli = (el.dataset.text || el.textContent || "").trim();
                if (!teksAsli || teksAsli.length < 3) return;

                el.dataset.rsScrambleState = "running";
                const durasi = 650;
                const mulai = performance.now();

                function frame(sekarang) {{
                    const progres = Math.min((sekarang - mulai) / durasi, 1);
                    const batasSelesai = Math.floor(progres * teksAsli.length);
                    let hasil = "";
                    for (let i = 0; i < teksAsli.length; i++) {{
                        const ch = teksAsli[i];
                        if (i < batasSelesai || /[\\s·•.,:;!?()—\\-–/&]/.test(ch)) {{
                            hasil += ch;
                        }} else {{
                            hasil += CHARS[Math.floor(Math.random() * CHARS.length)];
                        }}
                    }}
                    el.textContent = hasil;
                    if (progres < 1) {{
                        window.parent.requestAnimationFrame(frame);
                    }} else {{
                        el.textContent = teksAsli;
                        el.dataset.rsScrambleState = "done";
                    }}
                }}
                window.parent.requestAnimationFrame(frame);
            }}

            // Hindari mendaftarkan observer ganda saat Streamlit me-rerun skrip
            if (window.parent.__rsScrambleObserverInit) {{
                if (typeof window.parent.__rsScanScramble === "function") {{
                    window.parent.__rsScanScramble();
                }}
                return;
            }}
            window.parent.__rsScrambleObserverInit = true;

            const io = new IntersectionObserver(
                function (entries) {{
                    entries.forEach(function (entry) {{
                        if (entry.isIntersecting) {{
                            jalankanScramble(entry.target);
                            io.unobserve(entry.target);
                        }}
                    }});
                }},
                {{ threshold: 0.2 }}
            );

            function pindaiJudulSection() {{
                const daftar = doc.querySelectorAll(
                    ".rs-scramble, .rs-page-title, div[data-testid='stMarkdownContainer'] h3, div[data-testid='stMarkdownContainer'] h4"
                );
                daftar.forEach(function (el) {{
                    if (el.dataset.rsScrambleObserved) return;
                    el.dataset.rsScrambleObserved = "1";
                    if (!el.dataset.text) {{
                        el.dataset.text = (el.textContent || "").trim();
                    }}
                    io.observe(el);
                }});
            }}

            window.parent.__rsScanScramble = pindaiJudulSection;
            pindaiJudulSection();

            let timer = null;
            const mo = new MutationObserver(function () {{
                if (timer) return;
                timer = setTimeout(function () {{
                    timer = null;
                    pindaiJudulSection();
                }}, 120);
            }});
            mo.observe(doc.body, {{ childList: true, subtree: true }});
        }} catch (err) {{
            // Jika iframe dibatasi browser, teks asli dan tampilan tetap berjalan normal
        }}
    }})();
    </script>
    """
    # Gunakan st.iframe (pengganti st.components.v1.html di Streamlit 1.68+)
    # agar bebas peringatan deprecation dan punya akses same-origin ke dokumen induk.
    st.iframe(skrip_html, height=1, width=1, alt="rs-runtime-meta")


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
