import streamlit as st
import pandas as pd
import gspread
import altair as alt
from datetime import datetime, date
import html

# =========================================================
# 1. PAGE CONFIGURATION
# =========================================================
st.set_page_config(
    page_title="MyMoney Wallet",
    page_icon="💜",
    layout="centered",
    initial_sidebar_state="collapsed"
)

if "page" not in st.session_state:
    st.session_state.page = "Home"

# =========================================================
# 2. THEME & UI DESIGN
# =========================================================
st.markdown("""
<style>
    :root {
        --background: #F7F5F2;
        --surface: #FFFFFF;
        --primary: #75618F;
        --primary-dark: #514064;
        --primary-soft: #EEE8F4;
        --text: #342D3D;
        --muted: #817987;
        --border: #E9E3EC;
        --green: #39866B;
        --red: #C46D72;
    }

    .stApp {
        background: var(--background);
        color: var(--text);
        padding-bottom: 100px;
    }

    [data-testid="stHeader"] {
        background: rgba(247, 245, 242, 0.92);
    }

    
        /* Hide Streamlit viewer badge and interface elements */
    .viewerBadge_container__1QSob,
    .viewerBadge_link__1S137,
    .viewerBadge_text__1JaDK,
    .styles_viewerBadge__1yB5_,
    [class*="viewerBadge"],
    [data-testid="stStatusWidget"],
    [data-testid="stToolbar"],
    [data-testid="stDecoration"],
    [data-testid="stDeployButton"],
    [data-testid="stAppDeployButton"],
    footer,
    #MainMenu {
        display: none !important;
        visibility: hidden !important;
        opacity: 0 !important;
        pointer-events: none !important;
    }

    /* Keep the top area clean without removing the app content. */
    [data-testid="stHeader"] {
        background: transparent !important;
    }

    .block-container {
        max-width: 760px;
        padding-top: 1.5rem;
        padding-bottom: 7rem;
    }

    h1, h2, h3, h4 {
        color: var(--primary-dark) !important;
        letter-spacing: -0.3px;
        font-weight: 750 !important;
    }

    p, label, [data-testid="stMarkdownContainer"] {
        color: var(--text);
    }

    .app-heading {
        color: var(--primary-dark);
        font-size: 25px;
        font-weight: 800;
        margin-bottom: 2px;
    }

    .app-subheading {
        color: var(--muted);
        font-size: 13px;
        margin-bottom: 18px;
    }

    .section-heading {
        color: var(--primary-dark);
        font-size: 17px;
        font-weight: 750;
        margin: 22px 0 10px 0;
    }

    /* Balance card */
    .bank-card {
        background: linear-gradient(135deg, #75618F 0%, #625078 58%, #514064 100%);
        border-radius: 22px;
        padding: 23px;
        color: #FFFFFF !important;
        box-shadow: 0 10px 24px rgba(81, 64, 100, 0.16);
        margin: 12px 0 18px 0;
    }

    .bank-card p, .bank-card div, .bank-card span {
        color: #FFFFFF !important;
    }

    .balance-label {
        font-size: 13px;
        opacity: 0.88;
        letter-spacing: 0.3px;
    }

    .balance-amount {
        font-size: 32px;
        line-height: 1.25;
        font-weight: 800;
        margin: 8px 0 15px 0;
    }

    .balance-summary {
        font-size: 13px;
        opacity: 0.96;
        line-height: 1.7;
    }

    /* Metric cards */
    [data-testid="stMetric"] {
        background: var(--surface);
        border: 1px solid var(--border);
        border-radius: 16px;
        padding: 13px 14px;
        box-shadow: 0 3px 12px rgba(52, 45, 61, 0.035);
    }

    [data-testid="stMetricLabel"] {
        color: var(--muted) !important;
    }

    [data-testid="stMetricValue"] {
        color: var(--primary-dark) !important;
        font-weight: 750 !important;
    }

    /* Forms, expanders and input fields */
    [data-testid="stForm"], [data-testid="stExpander"] {
        background: var(--surface);
        border: 1px solid var(--border);
        border-radius: 18px;
        padding: 14px;
    }

    input, textarea, [data-baseweb="select"] > div,
    [data-baseweb="input"] > div {
        background: #FFFEFD !important;
        color: var(--text) !important;
        border: 1px solid #DED6E5 !important;
        border-radius: 11px !important;
    }

    [data-testid="stDateInput"] input,
    [data-testid="stNumberInput"] input {
        background: #FFFEFD !important;
    }

    div[role="radiogroup"] {
        gap: 10px;
    }

    /* Buttons */
    .stButton > button, [data-testid="stFormSubmitButton"] > button,
    [data-testid="stDownloadButton"] > button {
        border-radius: 12px !important;
        font-weight: 700 !important;
        min-height: 42px;
        transition: all 0.2s ease;
    }

    [data-testid="stFormSubmitButton"] > button,
    .stButton > button[kind="primary"] {
        background: var(--primary) !important;
        color: #FFFFFF !important;
        border: 1px solid var(--primary) !important;
    }

    [data-testid="stFormSubmitButton"] > button p,
    .stButton > button[kind="primary"] p {
        color: #FFFFFF !important;
    }

    .stButton > button[kind="secondary"],
    [data-testid="stDownloadButton"] > button {
        background: #FFFFFF !important;
        color: var(--primary-dark) !important;
        border: 1px solid var(--border) !important;
    }

    .stButton > button:hover,
    [data-testid="stFormSubmitButton"] > button:hover {
        border-color: var(--primary) !important;
        filter: brightness(0.98);
    }

    /* Transaction cards */
    .transaction-card {
        background: #FFFFFF;
        border: 1px solid var(--border);
        border-radius: 15px;
        padding: 13px 15px;
        margin: 8px 0;
        box-shadow: 0 3px 10px rgba(52, 45, 61, 0.025);
    }

    .transaction-top {
        display: flex;
        justify-content: space-between;
        align-items: flex-start;
        gap: 10px;
    }

    .transaction-category {
        color: var(--primary-dark);
        font-weight: 750;
        font-size: 14px;
    }

    .transaction-note {
        color: var(--muted);
        font-size: 12px;
        margin-top: 4px;
    }

    .transaction-date {
        color: var(--muted);
        font-size: 11px;
        margin-top: 7px;
    }

    .amount-in {
        color: var(--green) !important;
        font-size: 15px;
        font-weight: 800;
        white-space: nowrap;
    }

    .amount-out {
        color: var(--red) !important;
        font-size: 15px;
        font-weight: 800;
        white-space: nowrap;
    }

    .empty-state {
        background: #FFFFFF;
        border: 1px dashed #D8CEDF;
        border-radius: 16px;
        padding: 22px 16px;
        text-align: center;
        color: var(--muted);
        margin: 10px 0;
    }

    /* Bottom navigation */
    div[data-testid="stHorizontalBlock"]:has(button[kind="secondary"]),
    div[data-testid="stHorizontalBlock"]:has(button[kind="primary"]) {
        gap: 4px;
    }

    div[data-testid="stHorizontalBlock"]:has(button[key="nav_home"]) {
        position: fixed !important;
    }

    .bottom-nav-spacer {
        height: 78px;
    }

    /* Keep chart backgrounds clean */
    [data-testid="stVegaLiteChart"] {
        background: #FFFFFF;
        border: 1px solid var(--border);
        border-radius: 16px;
        padding: 8px;
    }

    [data-testid="stDataFrame"] {
        border: 1px solid var(--border);
        border-radius: 12px;
        overflow: hidden;
    }

    @media (max-width: 600px) {
        .block-container {
            padding-left: 1rem;
            padding-right: 1rem;
            padding-top: 1rem;
        }
        .balance-amount {
            font-size: 29px;
        }
    }
</style>
""", unsafe_allow_html=True)

# =========================================================
# 3. GOOGLE SHEETS CONNECTION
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
except Exception as e:
    st.error("Tidak dapat menyambung ke Google Sheets.")
    st.caption(
        "Sila semak fail kunci.json atau tetapan Streamlit Secrets, "
        "nama spreadsheet dan kebenaran akses Google Sheets."
    )
    st.stop()


# =========================================================
# 4. DATA FUNCTIONS
# =========================================================
def load_data():
    data = sheet.get_all_records()

    if not data:
        return pd.DataFrame(
            columns=["Tarikh", "Jenis", "Kategori", "Jumlah", "Nota"]
        )

    df = pd.DataFrame(data)

    # Pastikan semua column yang diperlukan tersedia.
    for column in ["Tarikh", "Jenis", "Kategori", "Jumlah", "Nota"]:
        if column not in df.columns:
            df[column] = ""

    df["Tarikh"] = pd.to_datetime(
        df["Tarikh"], errors="coerce"
    ).dt.date

    df["Jumlah"] = pd.to_numeric(
        df["Jumlah"], errors="coerce"
    ).fillna(0)

    df["Nota"] = df["Nota"].fillna("").astype(str)
    df["Jenis"] = df["Jenis"].fillna("").astype(str)
    df["Kategori"] = df["Kategori"].fillna("Lain-lain").astype(str)

    df = df.dropna(subset=["Tarikh"])
    return df


def papar_kad(dataframe, tunjuk_tarikh=True):
    """Papar transaksi dalam bentuk kad yang lebih mudah dibaca."""
    for _, row in dataframe.iterrows():
        is_income = row["Jenis"] == "Duit Masuk"
        tanda = "+" if is_income else "−"
        amount_class = "amount-in" if is_income else "amount-out"

        kategori = html.escape(str(row["Kategori"]))
        nota = str(row["Nota"]).strip()
        nota_html = (
            f'<div class="transaction-note">{html.escape(nota)}</div>'
            if nota and nota.lower() != "nan"
            else ""
        )

        tarikh_html = ""
        if tunjuk_tarikh and pd.notna(row["Tarikh"]):
            tarikh_html = (
                f'<div class="transaction-date">'
                f'{row["Tarikh"].strftime("%d %b %Y")}</div>'
            )

        st.markdown(
            f"""
            <div class="transaction-card">
                <div class="transaction-top">
                    <div>
                        <div class="transaction-category">{kategori}</div>
                        {nota_html}
                    </div>
                    <div class="{amount_class}">
                        {tanda} RM {row["Jumlah"]:,.2f}
                    </div>
                </div>
                {tarikh_html}
            </div>
            """,
            unsafe_allow_html=True
        )


def papar_empty_state(message):
    st.markdown(
        f'<div class="empty-state">✨<br>{html.escape(message)}</div>',
        unsafe_allow_html=True
    )


# =========================================================
# 5. LOAD DATA & COMMON HEADER
# =========================================================
try:
    df = load_data()
except Exception as e:
    st.error("Data tidak dapat dimuatkan daripada Google Sheets.")
    st.caption("Sila semak sambungan internet dan struktur Google Sheets.")
    st.stop()

hari_ini = datetime.today().date()

st.markdown(
    f"""
    <div class="app-heading">💜 MyMoney Wallet</div>
    <div class="app-subheading">
        Urus kewangan harian anda dengan lebih mudah ·
        {hari_ini.strftime("%d %B %Y")}
    </div>
    """,
    unsafe_allow_html=True
)


# =========================================================
# 6. HOME / DASHBOARD
# =========================================================
if st.session_state.page == "Home":

    masuk_all = (
        df[df["Jenis"] == "Duit Masuk"]["Jumlah"].sum()
        if not df.empty else 0.0
    )
    keluar_all = (
        df[df["Jenis"] == "Duit Keluar"]["Jumlah"].sum()
        if not df.empty else 0.0
    )
    baki = masuk_all - keluar_all

    st.markdown(
        f"""
        <div class="bank-card">
            <div class="balance-label">BAKI KESELURUHAN · MYR</div>
            <div class="balance-amount">RM {baki:,.2f}</div>
            <div class="balance-summary">
                💰 Duit Masuk &nbsp; RM {masuk_all:,.2f}<br>
                💸 Duit Keluar &nbsp; RM {keluar_all:,.2f}
            </div>
        </div>
        """,
        unsafe_allow_html=True
    )

    st.markdown('<div class="section-heading">Ringkasan Kewangan</div>',
                unsafe_allow_html=True)

    col1, col2 = st.columns(2)
    col1.metric("💰 Jumlah Masuk", f"RM {masuk_all:,.2f}")
    col2.metric("💸 Jumlah Keluar", f"RM {keluar_all:,.2f}")

    if not df.empty and not df[df["Jenis"] == "Duit Keluar"].empty:
        st.markdown(
            '<div class="section-heading">🍩 Ringkasan Perbelanjaan</div>',
            unsafe_allow_html=True
        )

        kat_sum = (
            df[df["Jenis"] == "Duit Keluar"]
            .groupby("Kategori", as_index=False)["Jumlah"]
            .sum()
        )

        palet = [
            "#75618F", "#A994BC", "#D0C2DC", "#8E9AAB",
            "#C49A9A", "#9CB8A8", "#D5B98C"
        ]

        donut = (
            alt.Chart(kat_sum)
            .mark_arc(innerRadius=58, outerRadius=100, cornerRadius=5)
            .encode(
                theta=alt.Theta(field="Jumlah", type="quantitative"),
                color=alt.Color(
                    field="Kategori",
                    type="nominal",
                    scale=alt.Scale(range=palet),
                    legend=alt.Legend(
                        orient="bottom",
                        columns=2,
                        title=None
                    )
                ),
                tooltip=[
                    "Kategori",
                    alt.Tooltip("Jumlah", format=",.2f")
                ]
            )
            .properties(height=260)
            .configure_view(strokeWidth=0)
            .configure(background="#FFFFFF")
        )

        st.altair_chart(donut, use_container_width=True)
    else:
        st.markdown(
            '<div class="section-heading">🍩 Ringkasan Perbelanjaan</div>',
            unsafe_allow_html=True
        )
        papar_empty_state("Belum ada rekod perbelanjaan untuk dipaparkan.")

    st.markdown(
        '<div class="section-heading">📅 Transaksi Hari Ini</div>',
        unsafe_allow_html=True
    )

    df_hari_ini = (
        df[df["Tarikh"] == hari_ini]
        if not df.empty else pd.DataFrame()
    )

    if not df_hari_ini.empty:
        papar_kad(df_hari_ini.iloc[::-1], tunjuk_tarikh=False)
    else:
        papar_empty_state(
            "Tiada transaksi direkodkan hari ini. "
            "Tekan Rekod untuk menambah transaksi baharu."
        )


# =========================================================
# 7. ADD TRANSACTION
# =========================================================
elif st.session_state.page == "Rekod":

    st.markdown("### ➕ Catat Transaksi")
    st.caption("Masukkan maklumat duit masuk atau duit keluar anda.")

    senarai_kat = [
        "🍔 Makan & Minum",
        "🧾 Bil & Utiliti",
        "⛽ Pengangkutan",
        "🛍️ Belanja Harian",
        "🎓 Kolej / Belajar",
        "💵 Gaji / Elaun",
        "✨ Lain-lain"
    ]

    with st.form("borang_duit", clear_on_submit=True):
        jenis = st.radio(
            "Jenis Transaksi",
            ["💸 Duit Keluar", "💰 Duit Masuk"],
            horizontal=True
        )

        c1, c2 = st.columns(2)
        tarikh = c1.date_input("Tarikh", hari_ini)
        jumlah = c2.number_input(
            "Jumlah (RM)",
            min_value=0.10,
            format="%.2f",
            step=1.00
        )

        kategori = st.selectbox("Kategori", senarai_kat)
        nota = st.text_input(
            "Nota (Pilihan)",
            placeholder="Contoh: Nasi ayam, bil internet..."
        )

        submitted = st.form_submit_button(
            "Simpan Transaksi",
            use_container_width=True
        )

        if submitted:
            jenis_bersih = (
                "Duit Keluar" if "Keluar" in jenis else "Duit Masuk"
            )

            try:
                sheet.append_row(
                    [
                        str(tarikh),
                        jenis_bersih,
                        kategori,
                        float(jumlah),
                        nota.strip()
                    ],
                    value_input_option="USER_ENTERED"
                )
                st.toast("Transaksi berjaya disimpan!", icon="💜")
                st.success("Rekod anda telah berjaya dimasukkan.")
                st.rerun()
            except Exception:
                st.error(
                    "Transaksi tidak berjaya disimpan. "
                    "Sila semak sambungan Google Sheets dan cuba lagi."
                )


# =========================================================
# 8. MONTHLY ANALYTICS
# =========================================================
elif st.session_state.page == "Analitik":

    st.markdown("### 📊 Analitik Kewangan")
    st.caption("Lihat ringkasan duit masuk dan keluar mengikut bulan.")

    if not df.empty:
        df_analitik = df.copy()
        df_analitik["Bulan"] = pd.to_datetime(
            df_analitik["Tarikh"]
        ).dt.strftime("%Y-%m")

        bulan_list = sorted(
            df_analitik["Bulan"].unique(),
            reverse=True
        )

        bulan_dipilih = st.selectbox(
            "📅 Pilih Bulan",
            bulan_list
        )

        df_bln = df_analitik[
            df_analitik["Bulan"] == bulan_dipilih
        ]

        jumlah_keluar = df_bln[
            df_bln["Jenis"] == "Duit Keluar"
        ]["Jumlah"].sum()

        jumlah_masuk = df_bln[
            df_bln["Jenis"] == "Duit Masuk"
        ]["Jumlah"].sum()

        baki_bulan = jumlah_masuk - jumlah_keluar

        c1, c2 = st.columns(2)
        c1.metric("💸 Duit Keluar", f"RM {jumlah_keluar:,.2f}")
        c2.metric("💰 Duit Masuk", f"RM {jumlah_masuk:,.2f}")

        st.metric("✨ Baki Bulan Ini", f"RM {baki_bulan:,.2f}")

        df_kel = df_bln[
            df_bln["Jenis"] == "Duit Keluar"
        ].copy()

        if not df_kel.empty:
            st.markdown(
                '<div class="section-heading">📈 Trend Perbelanjaan Harian</div>',
                unsafe_allow_html=True
            )

            trend = (
                df_kel.groupby("Tarikh", as_index=False)["Jumlah"]
                .sum()
                .sort_values("Tarikh")
            )
            trend["Hari"] = pd.to_datetime(
                trend["Tarikh"]
            ).dt.strftime("%d %b")

            bar = (
                alt.Chart(trend)
                .mark_bar(
                    cornerRadiusTopLeft=7,
                    cornerRadiusTopRight=7,
                    color="#8D79A5",
                    size=25
                )
                .encode(
                    x=alt.X(
                        "Hari:N",
                        title=None,
                        sort=None,
                        axis=alt.Axis(labelAngle=0)
                    ),
                    y=alt.Y("Jumlah:Q", title="Jumlah (RM)"),
                    tooltip=[
                        "Hari",
                        alt.Tooltip("Jumlah", format=",.2f")
                    ]
                )
                .properties(height=220)
                .configure_view(strokeWidth=0)
                .configure(background="#FFFFFF")
            )

            st.altair_chart(bar, use_container_width=True)

            st.markdown(
                '<div class="section-heading">🏷️ Pecahan Mengikut Kategori</div>',
                unsafe_allow_html=True
            )

            kat_bln = (
                df_kel.groupby("Kategori", as_index=False)["Jumlah"]
                .sum()
                .sort_values(by="Jumlah", ascending=False)
            )

            for _, row in kat_bln.iterrows():
                st.metric(
                    str(row["Kategori"]),
                    f"RM {row['Jumlah']:,.2f}"
                )
        else:
            papar_empty_state(
                "Tiada rekod duit keluar untuk bulan yang dipilih."
            )
    else:
        papar_empty_state(
            "Belum ada data untuk dianalisis. "
            "Mulakan dengan merekod transaksi pertama anda."
        )


# =========================================================
# 9. TRANSACTION HISTORY & SEARCH
# =========================================================
elif st.session_state.page == "Sejarah":

    st.markdown("### 🔍 Sejarah Transaksi")
    st.caption("Cari, tapis dan semak semua rekod kewangan anda.")

    if not df.empty:

        with st.expander("🎛️ Tapis Rekod", expanded=True):

            mod = st.radio(
                "Tempoh Rekod",
                ["Ikut Bulan", "Julat Tarikh", "Semua"],
                horizontal=True
            )

            df_tapis = df.copy()

            if mod == "Ikut Bulan":
                df_tapis["Bulan"] = pd.to_datetime(
                    df_tapis["Tarikh"]
                ).dt.strftime("%Y-%m")

                bln = st.selectbox(
                    "Pilih Bulan",
                    sorted(
                        df_tapis["Bulan"].unique(),
                        reverse=True
                    )
                )

                df_tapis = df_tapis[df_tapis["Bulan"] == bln]

            elif mod == "Julat Tarikh":
                tarikh_min = min(df_tapis["Tarikh"])
                tarikh_max = max(df_tapis["Tarikh"])

                pilihan_tarikh = st.date_input(
                    "Pilih Julat Tarikh",
                    value=(tarikh_min, tarikh_max),
                    min_value=tarikh_min,
                    max_value=tarikh_max
                )

                if isinstance(pilihan_tarikh, tuple) and len(pilihan_tarikh) == 2:
                    mula, akhir = pilihan_tarikh
                    df_tapis = df_tapis[
                        (df_tapis["Tarikh"] >= mula)
                        & (df_tapis["Tarikh"] <= akhir)
                    ]
                else:
                    st.info("Sila pilih tarikh mula dan tarikh akhir.")

            jenis_filter = st.selectbox(
                "Jenis Transaksi",
                ["Semua Jenis", "Duit Masuk", "Duit Keluar"]
            )

            if jenis_filter != "Semua Jenis":
                df_tapis = df_tapis[
                    df_tapis["Jenis"] == jenis_filter
                ]

        kata_kunci = st.text_input(
            "🔎 Cari transaksi",
            placeholder="Cari kategori atau nota..."
        )

        if kata_kunci.strip():
            carian = kata_kunci.strip().lower()
            df_tapis = df_tapis[
                df_tapis["Kategori"].str.lower().str.contains(
                    carian, na=False
                )
                | df_tapis["Nota"].str.lower().str.contains(
                    carian, na=False
                )
            ]

        df_tapis = df_tapis.sort_values(
            by="Tarikh",
            ascending=False
        )

        st.caption(f"{len(df_tapis)} rekod ditemui")

        if not df_tapis.empty:
            masuk_tapis = df_tapis[
                df_tapis["Jenis"] == "Duit Masuk"
            ]["Jumlah"].sum()

            keluar_tapis = df_tapis[
                df_tapis["Jenis"] == "Duit Keluar"
            ]["Jumlah"].sum()

            c1, c2 = st.columns(2)
            c1.metric("Jumlah Masuk", f"RM {masuk_tapis:,.2f}")
            c2.metric("Jumlah Keluar", f"RM {keluar_tapis:,.2f}")

            st.markdown(
                '<div class="section-heading">Senarai Rekod</div>',
                unsafe_allow_html=True
            )

            papar_kad(df_tapis, tunjuk_tarikh=True)

            # Download filtered records as CSV.
            csv_data = df_tapis[
                ["Tarikh", "Jenis", "Kategori", "Jumlah", "Nota"]
            ].to_csv(index=False).encode("utf-8-sig")

            st.download_button(
                label="⬇️ Muat Turun Rekod (CSV)",
                data=csv_data,
                file_name="MyMoney_Sejarah_Transaksi.csv",
                mime="text/csv",
                use_container_width=True
            )
        else:
            papar_empty_state(
                "Tiada rekod yang sepadan dengan carian atau tapisan anda."
            )

    else:
        papar_empty_state(
            "Belum ada transaksi. Rekod yang disimpan akan dipaparkan di sini."
        )


# =========================================================
# 10. BOTTOM NAVIGATION
# =========================================================
st.markdown('<div class="bottom-nav-spacer"></div>', unsafe_allow_html=True)

st.markdown("""
<style>
    /* Fixed navigation bar */
    .st-key-bottom_navigation {
        position: fixed !important;
        bottom: 0 !important;
        left: 50% !important;
        transform: translateX(-50%) !important;
        width: 100vw !important;
        max-width: 760px !important;
        z-index: 99999 !important;
        background: rgba(255, 255, 255, 0.98) !important;
        border: 1px solid #E9E3EC !important;
        border-bottom: none !important;
        border-radius: 19px 19px 0 0 !important;
        padding: 8px 7px 10px 7px !important;
        box-shadow: 0 -5px 22px rgba(52, 45, 61, 0.08) !important;
        box-sizing: border-box !important;
    }

    /* Use CSS Grid so Streamlit cannot stack the navigation columns on phones. */
    .st-key-bottom_navigation [data-testid="stHorizontalBlock"] {
        display: grid !important;
        grid-template-columns: repeat(4, minmax(0, 1fr)) !important;
        grid-auto-flow: column !important;
        align-items: stretch !important;
        gap: 4px !important;
        width: 100% !important;
        min-width: 0 !important;
    }

    .st-key-bottom_navigation [data-testid="column"] {
        display: block !important;
        width: auto !important;
        min-width: 0 !important;
        max-width: none !important;
        flex: none !important;
        padding: 0 !important;
    }

    .st-key-bottom_navigation [data-testid="column"] > div,
    .st-key-bottom_navigation [data-testid="column"] [data-testid="stButton"] {
        width: 100% !important;
        min-width: 0 !important;
    }

    .st-key-bottom_navigation button {
        display: flex !important;
        justify-content: center !important;
        align-items: center !important;
        width: 100% !important;
        min-width: 0 !important;
        min-height: 49px !important;
        padding: 5px 1px !important;
        margin: 0 !important;
        border-radius: 12px !important;
        font-size: clamp(9px, 2.7vw, 12px) !important;
        line-height: 1.2 !important;
        font-weight: 700 !important;
        white-space: pre-line !important;
        overflow: hidden !important;
    }

    .st-key-bottom_navigation button p {
        width: 100% !important;
        font-size: inherit !important;
        line-height: inherit !important;
        margin: 0 !important;
        white-space: pre-line !important;
        text-align: center !important;
    }

    @media (max-width: 600px) {
        .st-key-bottom_navigation {
            left: 0 !important;
            transform: none !important;
            width: 100% !important;
            max-width: 100% !important;
            border-radius: 16px 16px 0 0 !important;
            padding: 7px 5px calc(8px + env(safe-area-inset-bottom)) 5px !important;
        }

        .st-key-bottom_navigation [data-testid="stHorizontalBlock"] {
            display: grid !important;
            grid-template-columns: repeat(4, minmax(0, 1fr)) !important;
            grid-auto-flow: column !important;
            gap: 2px !important;
        }

        .st-key-bottom_navigation [data-testid="column"] {
            min-width: 0 !important;
            width: auto !important;
            max-width: none !important;
        }

        .st-key-bottom_navigation button {
            min-height: 47px !important;
            font-size: 10px !important;
            padding: 4px 0 !important;
        }
    }

    .st-key-bottom_navigation button[kind="secondary"] {
        background: transparent !important;
        color: #827A89 !important;
        border: 1px solid transparent !important;
    }

    .st-key-bottom_navigation button[kind="primary"] {
        background: #EEE8F4 !important;
        color: #514064 !important;
        border: 1px solid #E2D8EA !important;
    }
</style>
""", unsafe_allow_html=True)

with st.container(key="bottom_navigation"):
    nav_cols = st.columns(4)

    nav_items = [
        ("Home", "🏠\nHome"),
        ("Rekod", "➕\nRekod"),
        ("Analitik", "📊\nAnalitik"),
        ("Sejarah", "🕘\nSejarah")
    ]

    for col, (page_name, label) in zip(nav_cols, nav_items):
        with col:
            button_type = (
                "primary"
                if st.session_state.page == page_name
                else "secondary"
            )

            if st.button(
                label,
                key=f"nav_{page_name.lower()}",
                type=button_type,
                use_container_width=True
            ):
                st.session_state.page = page_name
                st.rerun()

