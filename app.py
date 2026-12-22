import streamlit as st
import pandas as pd
import gspread
from datetime import datetime
import html
import textwrap

# =========================================================
# 1. PAGE CONFIGURATION
# =========================================================
st.set_page_config(
    page_title="MyMoney",
    page_icon="💸",
    layout="centered",
    initial_sidebar_state="collapsed"
)

# Halaman pertama yang dibuka ialah halaman untuk memasukkan data.
if "page" not in st.session_state:
    st.session_state.page = "Rekod"

# =========================================================
# 2. THEME: DARK BEIGE + NEON BLUE + GREEN
# =========================================================
st.markdown("""
<style>
    :root {
        --bg: #E9E0D2;
        --surface: #F8F4EC;
        --surface-2: #EFE8DC;
        --dark: #292B2D;
        --dark-2: #3B3E40;
        --muted: #77766F;
        --blue: #35B8F2;
        --blue-soft: #DDF4FF;
        --green: #39D98A;
        --green-dark: #168A5A;
        --border: #D8CEBF;
        --red: #E47775;
    }

    .stApp {
        background: var(--bg);
        color: var(--dark);
        padding-bottom: 5rem;
    }

    #MainMenu, footer, [data-testid="stStatusWidget"],
    [data-testid="manage-app-button"], [data-testid="stToolbar"],
    [data-testid="stDecoration"], [data-testid="stAppDeployButton"],
    .stDeployButton, .viewerBadge_container__1QSob,
    [class^="viewerBadge"] {
        display: none !important;
        visibility: hidden !important;
    }

    [data-testid="stHeader"] {
        background: transparent !important;
    }

    .block-container {
        max-width: 720px;
        padding-top: 1.4rem;
        padding-bottom: 5rem;
    }

    h1, h2, h3, h4 {
        color: var(--dark) !important;
        letter-spacing: -0.4px;
        font-weight: 800 !important;
    }

    p, label, [data-testid="stMarkdownContainer"] {
        color: var(--dark);
    }

    .brand-row {
        display: flex;
        align-items: center;
        gap: 11px;
        margin: 0 0 4px 0;
    }

    .brand-icon {
        width: 43px;
        height: 43px;
        display: flex;
        align-items: center;
        justify-content: center;
        border-radius: 15px;
        background: var(--dark);
        color: var(--green);
        font-size: 22px;
        box-shadow: 0 5px 15px rgba(41,43,45,.14);
    }

    .brand-name {
        color: var(--dark);
        font-size: 25px;
        font-weight: 850;
        line-height: 1.1;
    }

    .brand-subtitle {
        color: var(--muted);
        font-size: 12px;
        margin: 3px 0 19px 54px;
    }

    .page-title {
        color: var(--dark);
        font-size: 23px;
        font-weight: 850;
        margin: 14px 0 3px 0;
    }

    .page-hint {
        color: var(--muted);
        font-size: 13px;
        margin-bottom: 18px;
    }

    .section-title {
        color: var(--dark);
        font-size: 16px;
        font-weight: 800;
        margin: 18px 0 9px 0;
    }

    .balance-card {
        background: linear-gradient(135deg, #292B2D 0%, #3D4143 100%);
        border: 1px solid rgba(57,217,138,.45);
        border-radius: 24px;
        padding: 21px 22px;
        color: #F8F4EC !important;
        box-shadow: 0 12px 25px rgba(41,43,45,.13);
        margin: 12px 0 19px 0;
    }

    .balance-card * { color: #F8F4EC !important; }
    .balance-label {
        color: #C9C5BC !important;
        font-size: 11px;
        letter-spacing: 1.1px;
        font-weight: 700;
    }
    .balance-value {
        font-size: 31px;
        line-height: 1.25;
        font-weight: 850;
        margin: 7px 0 15px 0;
    }
    .balance-bottom {
        display: flex;
        gap: 20px;
        flex-wrap: wrap;
        font-size: 12px;
        color: #D9D5CC !important;
    }
    .balance-in { color: var(--green) !important; font-weight: 800; }
    .balance-out { color: var(--blue) !important; font-weight: 800; }

    [data-testid="stForm"], [data-testid="stExpander"] {
        background: var(--surface);
        border: 1px solid var(--border);
        border-radius: 22px;
        padding: 16px;
        box-shadow: 0 5px 16px rgba(41,43,45,.045);
    }

    input, textarea, [data-baseweb="select"] > div,
    [data-baseweb="input"] > div {
        background: #FFFCF6 !important;
        color: var(--dark) !important;
        border: 1px solid #D8CEBF !important;
        border-radius: 13px !important;
    }

    [data-testid="stNumberInput"] input,
    [data-testid="stTextInput"] input {
        background: #FFFCF6 !important;
    }

    /* Bank-style amount field */
    .amount-entry-label {
        color: var(--muted);
        font-size: 11px;
        font-weight: 850;
        letter-spacing: 1px;
        margin: 14px 0 7px 2px;
    }

    /* Amount field: paparan seperti input bank, tanpa butang + / - */
    [data-testid="stTextInput"]:has(input[aria-label="Jumlah (RM)"]) {
        background: linear-gradient(135deg, #292B2D 0%, #3B3E40 100%);
        border: 1px solid rgba(57,217,138,.55);
        border-radius: 19px;
        padding: 13px 15px;
        box-shadow: 0 7px 17px rgba(41,43,45,.10);
    }

    [data-testid="stTextInput"]:has(input[aria-label="Jumlah (RM)"]) input {
        background: transparent !important;
        color: #39D98A !important;
        border: none !important;
        border-radius: 0 !important;
        font-size: 29px !important;
        font-weight: 850 !important;
        letter-spacing: .3px;
        padding: 5px 2px !important;
        min-height: 48px;
    }

    div[role="radiogroup"] {
        gap: 10px;
    }

    div[role="radiogroup"] label {
        background: var(--surface-2);
        border: 1px solid var(--border);
        border-radius: 13px;
        padding: 10px 13px;
    }

    .stButton > button, [data-testid="stFormSubmitButton"] > button,
    [data-testid="stDownloadButton"] > button {
        border-radius: 14px !important;
        min-height: 45px;
        font-weight: 800 !important;
        transition: .2s ease;
    }

    [data-testid="stFormSubmitButton"] > button,
    .stButton > button[kind="primary"] {
        background: var(--green) !important;
        color: #17251E !important;
        border: 1px solid var(--green) !important;
    }

    [data-testid="stFormSubmitButton"] > button p,
    .stButton > button[kind="primary"] p {
        color: #17251E !important;
        font-weight: 850 !important;
    }

    .stButton > button[kind="secondary"],
    [data-testid="stDownloadButton"] > button {
        background: var(--surface) !important;
        color: var(--dark) !important;
        border: 1px solid var(--border) !important;
    }

    .stButton > button:hover,
    [data-testid="stFormSubmitButton"] > button:hover {
        filter: brightness(.97);
        border-color: var(--blue) !important;
    }

    .transaction-card {
        background: var(--surface);
        border: 1px solid var(--border);
        border-radius: 18px;
        padding: 14px 16px;
        margin: 9px 0;
        box-shadow: 0 4px 13px rgba(41,43,45,.04);
    }

    .transaction-top {
        display: flex;
        justify-content: space-between;
        align-items: flex-start;
        gap: 12px;
    }

    .transaction-type {
        color: var(--dark);
        font-size: 14px;
        font-weight: 850;
    }

    .transaction-note {
        color: var(--muted);
        font-size: 12px;
        margin-top: 5px;
        overflow-wrap: anywhere;
    }

    .transaction-date {
        color: var(--muted);
        font-size: 11px;
        margin-top: 9px;
    }

    .amount-in {
        color: var(--green-dark) !important;
        font-size: 15px;
        font-weight: 900;
        white-space: nowrap;
    }

    .amount-out {
        color: #168AC1 !important;
        font-size: 15px;
        font-weight: 900;
        white-space: nowrap;
    }

    .type-pill {
        display: inline-block;
        border-radius: 999px;
        padding: 4px 9px;
        font-size: 10px;
        font-weight: 850;
        margin-bottom: 7px;
    }
    .pill-in { background: #DDF8E9; color: #168A5A; }
    .pill-out { background: #DDF4FF; color: #167EAD; }

    .empty-state {
        background: var(--surface);
        border: 1px dashed #C9BEAE;
        border-radius: 18px;
        padding: 25px 16px;
        text-align: center;
        color: var(--muted);
        margin: 12px 0;
    }

    [data-testid="stMetric"] {
        background: var(--surface);
        border: 1px solid var(--border);
        border-radius: 17px;
        padding: 13px 14px;
    }
    [data-testid="stMetricLabel"] { color: var(--muted) !important; }
    [data-testid="stMetricValue"] { color: var(--dark) !important; font-weight: 850 !important; }

    .nav-caption {
        color: var(--muted);
        font-size: 11px;
        font-weight: 800;
        letter-spacing: .8px;
        margin: 10px 0 7px 0;
    }

    @media (max-width: 600px) {
        .block-container {
            padding-left: 1rem;
            padding-right: 1rem;
            padding-top: .9rem;
        }
        .brand-name { font-size: 23px; }
        .balance-value { font-size: 28px; }
        [data-testid="stForm"] { padding: 12px; }
    }
</style>
""", unsafe_allow_html=True)

# =========================================================
# 3. GOOGLE SHEETS CONNECTION (KEKAL)
# =========================================================
@st.cache_resource
def init_connection():
    if "gcp_service_account" in st.secrets:
        client = gspread.service_account_from_dict(
            dict(st.secrets["gcp_service_account"])
        )
    else:
        client = gspread.service_account(filename="kunci.json")

    return client.open("MyMoney").sheet1


try:
    sheet = init_connection()
except Exception:
    st.error("Tidak dapat menyambung ke Google Sheets.")
    st.caption(
        "Semak fail kunci.json atau Streamlit Secrets, nama spreadsheet "
        "MyMoney dan kebenaran akses Google Sheets."
    )
    st.stop()


# =========================================================
# 4. DATA FUNCTIONS
# =========================================================
def load_data():
    data = sheet.get_all_records()
    columns = ["Tarikh", "Jenis", "Kategori", "Jumlah", "Nota"]

    if not data:
        return pd.DataFrame(columns=columns)

    df = pd.DataFrame(data)

    for column in columns:
        if column not in df.columns:
            df[column] = ""

    df["Tarikh"] = pd.to_datetime(
        df["Tarikh"], errors="coerce"
    ).dt.date
    df["Jumlah"] = pd.to_numeric(
        df["Jumlah"], errors="coerce"
    ).fillna(0)
    df["Jenis"] = df["Jenis"].fillna("").astype(str)
    df["Kategori"] = df["Kategori"].fillna("").astype(str)
    df["Nota"] = df["Nota"].fillna("").astype(str)

    return df.dropna(subset=["Tarikh"])


def papar_kad(dataframe):
    """Papar setiap transaksi dalam kad ringkas."""
    for _, row in dataframe.iterrows():
        is_income = row["Jenis"] == "Duit Masuk"
        sign = "+" if is_income else "−"
        amount_class = "amount-in" if is_income else "amount-out"
        pill_class = "pill-in" if is_income else "pill-out"
        type_label = "DUIT MASUK" if is_income else "DUIT KELUAR"

        category = str(row["Kategori"]).strip()
        if not category or category.lower() == "nan":
            category = "Duit Masuk"

        note = str(row["Nota"]).strip()
        note_html = (
            f'<div class="transaction-note">{html.escape(note)}</div>'
            if note and note.lower() != "nan" else ""
        )

        date_value = row["Tarikh"]
        date_html = (
            f'<div class="transaction-date">📅 {date_value.strftime("%d %b %Y")}</div>'
            if pd.notna(date_value) else ""
        )

        card_html = textwrap.dedent(f"""
            <div class="transaction-card">
                <div class="transaction-top">
                    <div>
                        <span class="type-pill {pill_class}">{type_label}</span>
                        <div class="transaction-type">{html.escape(category)}</div>
                        {note_html}
                    </div>
                    <div class="{amount_class}">
                        {sign} RM {float(row["Jumlah"]):,.2f}
                    </div>
                </div>
                {date_html}
            </div>
        """).strip()

        st.markdown(card_html, unsafe_allow_html=True)


def papar_empty_state(message):
    st.markdown(
        f'<div class="empty-state">✨<br>{html.escape(message)}</div>',
        unsafe_allow_html=True
    )


# =========================================================
# 5. LOAD DATA + HEADER
# =========================================================
try:
    df = load_data()
except Exception:
    st.error("Data tidak dapat dimuatkan daripada Google Sheets.")
    st.caption("Semak sambungan internet dan susunan lajur Google Sheets.")
    st.stop()

hari_ini = datetime.now().date()

st.markdown(
    """
    <div class="brand-row">
        <div class="brand-icon">↗</div>
        <div class="brand-name">LisyaMoney - NyxCielo</div>
    </div>
    <div class="brand-subtitle">Rising softly alisya. I know u can do it :)</div>
    """,
    unsafe_allow_html=True
)

# =========================================================
# 6. SIMPLE TWO-PAGE NAVIGATION
# =========================================================
st.markdown('<div class="nav-caption">MENU UTAMA</div>', unsafe_allow_html=True)
nav1, nav2 = st.columns(2)

with nav1:
    if st.button(
        "＋  Masukkan Data",
        type="primary" if st.session_state.page == "Rekod" else "secondary",
        use_container_width=True
    ):
        st.session_state.page = "Rekod"
        st.rerun()

with nav2:
    if st.button(
        "▤  Sejarah Transaksi",
        type="primary" if st.session_state.page == "Sejarah" else "secondary",
        use_container_width=True
    ):
        st.session_state.page = "Sejarah"
        st.rerun()


# =========================================================
# 7. PAGE 1: INSERT DATA (DEFAULT LANDING PAGE)
# =========================================================
if st.session_state.page == "Rekod":

    st.markdown('<div class="page-title">Catat transaksi</div>', unsafe_allow_html=True)

    # Ringkasan pada halaman utama hanya mengira transaksi bulan semasa.
    df_bulan_ini = df[
        pd.to_datetime(df["Tarikh"], errors="coerce").dt.strftime("%Y-%m")
        == hari_ini.strftime("%Y-%m")
    ] if not df.empty else df.copy()

    jumlah_masuk = df_bulan_ini.loc[
        df_bulan_ini["Jenis"] == "Duit Masuk", "Jumlah"
    ].sum()
    jumlah_keluar = df_bulan_ini.loc[
        df_bulan_ini["Jenis"] == "Duit Keluar", "Jumlah"
    ].sum()
    baki = jumlah_masuk - jumlah_keluar

    nama_bulan_ini = hari_ini.strftime("%B %Y")
    st.markdown(
        f"""
        <div class="balance-card">
            <div class="balance-label">BAKI BULAN SEMASA · {nama_bulan_ini.upper()} · MYR</div>
            <div class="balance-value">RM {baki:,.2f}</div>
            <div class="balance-bottom">
                <span>Masuk: <b class="balance-in">RM {jumlah_masuk:,.2f}</b></span>
                <span>Keluar: <b class="balance-out">RM {jumlah_keluar:,.2f}</b></span>
            </div>
        </div>
        """,
        unsafe_allow_html=True
    )

    senarai_kategori = [
        "Makan & Minum",
        "Bil Utiliti",
        "Pengangkutan / Transport",
        "Barang Dapur",
        "Sewa Rumah / Bilik",
        "Belanja Harian",
        "Kesihatan",
        "Pendidikan / Kolej",
        "Telefon & Internet",
        "Hiburan",
        "Shopping",
        "Komitmen / Hutang",
        "Lain-lain"
    ]

    # Pilihan jenis/kategori berada di luar form supaya kategori terus muncul
    # apabila pengguna memilih Duit Keluar.
    jenis = st.radio(
        "Pilih jenis transaksi",
        ["Duit Masuk", "Duit Keluar"],
        horizontal=True,
        key="jenis_transaksi"
    )

    kategori = ""
    if jenis == "Duit Keluar":
        kategori = st.selectbox(
            "Kategori perbelanjaan",
            senarai_kategori,
            key="kategori_perbelanjaan"
        )
    else:
        st.caption("Haaaa Alhamdulillah duit masyuk, masyuk banyak-banyak lagi AAMIIN...")

    with st.form("borang_transaksi", clear_on_submit=True):
        st.markdown(
            '<div class="amount-entry-label">JUMLAH TRANSAKSI (RM)</div>',
            unsafe_allow_html=True
        )
        jumlah_text = st.text_input(
            "Jumlah (RM)",
            value="0.00",
            placeholder="0.00",
            label_visibility="collapsed",
            key="jumlah_transaksi"
        )

        nota = st.text_input(
            "Nota (pilihan)",
            placeholder="Contoh: Duit makan, gaji part-time..."
        )

        st.caption(f"Tarikh rekod akan ditetapkan secara automatik: {hari_ini.strftime('%d %B %Y')}")

        submitted = st.form_submit_button(
            "Simpan Transaksi",
            use_container_width=True
        )

        if submitted:
            try:
                jumlah = float(jumlah_text.strip().replace(",", ""))
                if jumlah <= 0:
                    raise ValueError
            except (ValueError, AttributeError):
                st.error("Sila masukkan jumlah yang sah. Contoh: 12.50")
                st.stop()

            tarikh_rekod = datetime.now().date()
            # Nota ialah pilihan. Jika kosong, jangan hantar nilai nota
            # kepada Google Sheets; sel di lajur Nota akan dibiarkan kosong.
            nota_simpan = str(nota).strip() if nota else ""

            baris_transaksi = [
                tarikh_rekod.strftime("%Y-%m-%d"),
                jenis,
                kategori if jenis == "Duit Keluar" else "",
                round(jumlah, 2)
            ]

            # Tambah lajur Nota hanya apabila pengguna benar-benar mengisinya.
            # Jika kosong, Google Sheets membiarkan sel Nota kosong (blank).
            if nota_simpan:
                baris_transaksi.append(nota_simpan)

            try:
                sheet.append_row(
                    baris_transaksi,
                    value_input_option="USER_ENTERED"
                )
                st.toast("Transaksi berjaya disimpan!", icon="✅")
                st.rerun()
            except Exception:
                st.error(
                    "Transaksi tidak berjaya disimpan. "
                    "Sila semak sambungan Google Sheets dan cuba lagi."
                )

    st.markdown('<div class="section-title">Transaksi terkini</div>', unsafe_allow_html=True)
    if not df.empty:
        papar_kad(df.sort_values("Tarikh", ascending=False).head(3))
    else:
        papar_empty_state("Belum ada rekod. Transaksi pertama anda akan dipaparkan di sini.")


# =========================================================
# 8. PAGE 2: TRANSACTION HISTORY
# =========================================================
elif st.session_state.page == "Sejarah":

    st.markdown('<div class="page-title">Sejarah transaksi</div>', unsafe_allow_html=True)
    st.markdown(
        '<div class="page-hint">Semak semula semua rekod duit masuk dan duit keluar anda.</div>',
        unsafe_allow_html=True
    )

    if not df.empty:
        st.markdown('<div class="section-title">Ringkasan bulanan</div>', unsafe_allow_html=True)

        bulan_values = sorted(
            pd.to_datetime(df["Tarikh"], errors="coerce").dt.strftime("%Y-%m").dropna().unique(),
            reverse=True
        )
        bulan_semasa = hari_ini.strftime("%Y-%m")
        pilihan_bulan = ["Semua bulan"] + bulan_values
        index_bulan = pilihan_bulan.index(bulan_semasa) if bulan_semasa in pilihan_bulan else 0

        bulan_filter = st.selectbox(
            "Pilih bulan untuk ringkasan dan rekod",
            pilihan_bulan,
            index=index_bulan,
            format_func=lambda value: (
                "Semua bulan" if value == "Semua bulan"
                else pd.to_datetime(value + "-01").strftime("%B %Y")
            ),
            key="pilih_bulan_ringkasan"
        )

        if bulan_filter == "Semua bulan":
            df_bulan = df.copy()
            label_ringkasan = "Keseluruhan rekod"
        else:
            df_bulan = df[
                pd.to_datetime(df["Tarikh"], errors="coerce").dt.strftime("%Y-%m") == bulan_filter
            ].copy()
            label_ringkasan = pd.to_datetime(bulan_filter + "-01").strftime("%B %Y")

        total_masuk = df_bulan.loc[df_bulan["Jenis"] == "Duit Masuk", "Jumlah"].sum()
        total_keluar = df_bulan.loc[df_bulan["Jenis"] == "Duit Keluar", "Jumlah"].sum()
        baki_bulan = total_masuk - total_keluar

        st.caption(f"Ringkasan untuk: {label_ringkasan}")
        c1, c2, c3 = st.columns(3)
        c1.metric("↑ Duit masuk", f"RM {total_masuk:,.2f}")
        c2.metric("↓ Duit keluar", f"RM {total_keluar:,.2f}")
        c3.metric("Baki", f"RM {baki_bulan:,.2f}")

        st.markdown('<div class="section-title">Senarai transaksi</div>', unsafe_allow_html=True)

        jenis_filter = st.selectbox(
            "Jenis transaksi",
            ["Semua", "Duit Masuk", "Duit Keluar"]
        )

        carian = st.text_input(
            "Cari kategori atau nota",
            placeholder="Taip untuk mencari..."
        )

        df_tapis = df_bulan.copy()

        if jenis_filter != "Semua":
            df_tapis = df_tapis[df_tapis["Jenis"] == jenis_filter]

        if carian.strip():
            keyword = carian.strip().lower()
            df_tapis = df_tapis[
                df_tapis["Kategori"].str.lower().str.contains(keyword, na=False)
                | df_tapis["Nota"].str.lower().str.contains(keyword, na=False)
            ]

        df_tapis = df_tapis.sort_values("Tarikh", ascending=False)

        st.caption(f"{len(df_tapis)} rekod ditemui")

        if not df_tapis.empty:
            papar_kad(df_tapis)

            csv_data = df_tapis[
                ["Tarikh", "Jenis", "Kategori", "Jumlah", "Nota"]
            ].to_csv(index=False).encode("utf-8-sig")

            nama_fail = "MyMoney_Sejarah_Transaksi"
            if bulan_filter != "Semua bulan":
                nama_fail += "_" + bulan_filter

            st.download_button(
                label="Muat turun rekod (CSV)",
                data=csv_data,
                file_name=nama_fail + ".csv",
                mime="text/csv",
                use_container_width=True
            )
        else:
            papar_empty_state("Tiada rekod yang sepadan dengan tapisan anda.")
    else:
        papar_empty_state("Belum ada transaksi. Rekod yang disimpan akan muncul di sini.")

