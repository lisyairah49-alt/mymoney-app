import streamlit as st
import pandas as pd
import gspread
import altair as alt
from datetime import datetime

st.set_page_config(page_title="MyMoney", page_icon="💜", layout="centered")

if "page" not in st.session_state:
    st.session_state.page = "Hari Ini"

st.markdown("""
<style>
    .stApp { background-color: #F7F3EB; color: #1E1B4B; padding-bottom: 90px; }
    header[data-testid="stHeader"] { background-color: #F7F3EB; }
    h1, h2, h3, h4 { color: #2E1065 !important; font-weight: 800 !important; }
    label, p { color: #2E1065 !important; }
    input, select, textarea, [data-baseweb="select"] > div, [data-baseweb="input"] > div {
        background-color: #FFFDF9 !important;
        color: #1E1B4B !important;
        border: 1.5px solid #DDD6FE !important;
        border-radius: 12px !important;
    }
    .bank-card {
        background: linear-gradient(135deg, #6D28D9 0%, #4F46E5 55%, #2563EB 100%);
        border-radius: 22px;
        padding: 22px;
        color: white !important;
        box-shadow: 0 12px 24px rgba(109, 40, 217, 0.25);
        margin-bottom: 18px;
    }
    .bank-card p, .bank-card div, .bank-card span { color: white !important; }
    [data-testid="stForm"], [data-testid="stExpander"] {
        background-color: #FFFDF9;
        border: 1px solid #E9D5FF;
        border-radius: 20px;
        padding: 16px;
        box-shadow: 0 4px 14px rgba(109, 40, 217, 0.05);
    }
    [data-testid="stFormSubmitButton"] > button {
        background: linear-gradient(135deg, #6D28D9 0%, #2563EB 100%) !important;
        color: #FFFFFF !important;
        border: none !important;
        border-radius: 14px !important;
        padding: 14px 24px !important;
        font-weight: 700 !important;
        font-size: 16px !important;
    }
    [data-testid="stFormSubmitButton"] > button p { color: #FFFFFF !important; }
    div[data-testid="stHorizontalBlock"]:has(button[kind="secondary"]) {
        position: fixed;
        bottom: 0; left: 0; right: 0;
        background-color: #FFFDF9;
        padding: 8px 10px 10px 10px;
        border-top: 1px solid #E5DECE;
        box-shadow: 0 -4px 16px rgba(30, 27, 75, 0.08);
        z-index: 9999;
        max-width: 730px;
        margin: 0 auto;
        border-radius: 20px 20px 0 0;
    }
    button[kind="secondary"] {
        background: transparent !important;
        border: none !important;
        box-shadow: none !important;
        padding: 4px 2px !important;
        width: 100% !important;
        display: flex !important;
        flex-direction: column !important;
        align-items: center !important;
        border-radius: 12px !important;
    }
    button[kind="secondary"] p {
        font-size: 12px !important;
        font-weight: 600 !important;
        line-height: 1.3 !important;
        text-align: center !important;
        white-space: pre-line !important;
        color: #64748B !important;
    }
    button[kind="secondary"]:hover { background-color: #F3E8FF !important; }
    button[kind="secondary"]:hover p { color: #6D28D9 !important; }
</style>
""", unsafe_allow_html=True)

@st.cache_resource
def init_connection():
    if "gcp_service_account" in st.secrets:
        client = gspread.service_account_from_dict(dict(st.secrets["gcp_service_account"]))
    else:
        client = gspread.service_account(filename="kunci.json")
    return client.open("MyMoney").sheet1

sheet = init_connection()

def load_data():
    data = sheet.get_all_records()
    if not data:
        return pd.DataFrame(columns=["Tarikh", "Jenis", "Kategori", "Jumlah", "Nota"])
    df = pd.DataFrame(data)
    df["Tarikh"] = pd.to_datetime(df["Tarikh"]).dt.date
    df["Jumlah"] = pd.to_numeric(df["Jumlah"])
    df["Nota"] = df["Nota"].astype(str)
    return df

def papar_kad_transaksi(dataframe, tunjuk_tarikh=True):
    for _, row in dataframe.iterrows():
        warna_teks = "#DC2626" if row["Jenis"] == "Duit Keluar" else "#059669"
        tanda = "-" if row["Jenis"] == "Duit Keluar" else "+"
        nota_papar = row['Nota'] if row['Nota'] and row['Nota'] != "nan" else row['Jenis']
        tarikh_cantik = row["Tarikh"].strftime("%d %b") if tunjuk_tarikh else "Hari Ini"
        ikon = row['Kategori'].split(" ")[0]
        nama_kat = " ".join(row['Kategori'].split(" ")[1:])
        st.markdown(f"""
        <div style="background: #FFFDF9; padding: 12px 14px; border-radius: 16px; margin-bottom: 10px; border: 1px solid #EDE9FE; display: flex; justify-content: space-between; align-items: center;">
            <div style="display: flex; align-items: center; gap: 12px;">
                <div style="width: 42px; height: 42px; background: #EDE9FE; border-radius: 12px; display: flex; align-items: center; justify-content: center; font-size: 20px;">{ikon}</div>
                <div>
                    <div style="font-weight: 700; font-size: 15px; color: #1E1B4B;">{nama_kat}</div>
                    <div style="font-size: 12px; color: #64748B;">{nota_papar}</div>
                </div>
            </div>
            <div style="text-align: right;">
                <div style="font-weight: 800; font-size: 15px; color: {warna_teks};">{tanda}RM {row['Jumlah']:.2f}</div>
                <div style="font-size: 11px; color: #3B82F6; font-weight: 600;">{tarikh_cantik}</div>
            </div>
        </div>
        """, unsafe_allow_html=True)

df = load_data()
hari_ini = datetime.today().date()

st.markdown(f"""
<div style="display: flex; justify-content: space-between; align-items: center; margin-bottom: 14px;">
    <div>
        <div style="font-size: 13px; color: #64748B; font-weight: 600;">Selamat Kembali 👋</div>
        <div style="font-size: 22px; font-weight: 800; color: #2E1065;">MyMoney Wallet</div>
    </div>
    <div style="background: #DBEAFE; color: #1D4ED8; padding: 6px 12px; border-radius: 20px; font-size: 12px; font-weight: 700;">
        📅 {hari_ini.strftime('%d %b %Y')}
    </div>
</div>
""", unsafe_allow_html=True)

if st.session_state.page == "Hari Ini":
    masuk_all = df[df["Jenis"] == "Duit Masuk"]["Jumlah"].sum() if not df.empty else 0.0
    keluar_all = df[df["Jenis"] == "Duit Keluar"]["Jumlah"].sum() if not df.empty else 0.0
    baki_semasa = masuk_all - keluar_all
    st.markdown(f"""
    <div class="bank-card">
        <div style="display: flex; justify-content: space-between; font-size: 13px; opacity: 0.9;">
            <span>Baki Keseluruhan</span><span>MYR ••••••••</span>
        </div>
        <div style="font-size: 32px; font-weight: 800; margin: 8px 0;">RM {baki_semasa:,.2f}</div>
        <div style="display: flex; justify-content: space-between; font-size: 13px; background: rgba(255,255,255,0.16); padding: 10px 14px; border-radius: 12px; margin-top: 10px;">
            <div>💰 Masuk: <b>RM {masuk_all:,.2f}</b></div>
            <div>💸 Keluar: <b>RM {keluar_all:,.2f}</b></div>
        </div>
    </div>
    """, unsafe_allow_html=True)

    if not df.empty:
        df_keluar_all = df[df["Jenis"] == "Duit Keluar"]
        if not df_keluar_all.empty:
            st.markdown("#### 🍩 Ringkasan Perbelanjaan")
            kat_sum = df_keluar_all.groupby("Kategori", as_index=False)["Jumlah"].sum()
            palet = ["#6D28D9", "#3B82F6", "#8B5CF6", "#60A5FA", "#4F46E5", "#A78BFA", "#93C5FD"]
            donut = alt.Chart(kat_sum).mark_arc(innerRadius=55, outerRadius=95, cornerRadius=6).encode(
                theta=alt.Theta(field="Jumlah", type="quantitative"),
                color=alt.Color(field="Kategori", type="nominal", scale=alt.Scale(range=palet), legend=alt.Legend(orient="right", title=None)),
                tooltip=["Kategori", alt.Tooltip("Jumlah", format=",.2f")]
            ).properties(height=220).configure_view(strokeWidth=0).configure(background="#FFFDF9")
            st.altair_chart(donut, use_container_width=True)

    st.markdown("#### 📅 Transaksi Hari Ini")
    if not df.empty:
        df_hari_ini = df[df["Tarikh"] == hari_ini]
        if not df_hari_ini.empty:
            papar_kad_transaksi(df_hari_ini.iloc[::-1], tunjuk_tarikh=False)
        else:
            st.info("Tiada rekod transaksi hari ini. Tekan '+ Rekod' di bawah.")
    else:
        st.info("Belum ada rekod dalam sistem.")

elif st.session_state.page == "Rekod":
    st.markdown("### ➕ Catat Transaksi Baharu")
    senarai_kat = ["🍔 Makan & Minum", "🧾 Bil & Utiliti", "⛽ Pengangkutan", "🛍️ Belanja Harian", "🎓 Kolej / Belajar", "💵 Gaji / Elaun", "✨ Lain-lain"]
    with st.form("borang_duit", clear_on_submit=True):
        jenis = st.radio("Jenis Transaksi", ["💸 Duit Keluar", "💰 Duit Masuk"], horizontal=True)
        col_a, col_b = st.columns(2)
        with col_a:
            tarikh = st.date_input("Tarikh", hari_ini)
        with col_b:
            jumlah = st.number_input("Jumlah (RM)", min_value=0.10, format="%.2f", step=1.00)
        kategori = st.selectbox("Kategori", senarai_kat)
        nota = st.text_input("Nota Ringkas", placeholder="Contoh: Nasi Ayam / Bayar Unifi")
        simpan = st.form_submit_button("Simpan Transaksi 💜", use_container_width=True)
        if simpan:
            jenis_bersih = "Duit Keluar" if "Keluar" in jenis else "Duit Masuk"
            sheet.append_row([str(tarikh), jenis_bersih, kategori, float(jumlah), nota])
            st.toast("✅ Berjaya disimpan!", icon="💜")
            st.success("Rekod berjaya dimasukkan ke MyMoney!")
            st.rerun()

elif st.session_state.page == "Analitik":
    st.markdown("### 📊 Analitik Kewangan")
    if not df.empty:
        df["Tahun_Bulan"] = pd.to_datetime(df["Tarikh"]).dt.strftime("%Y-%m")
        senarai_bulan = sorted(df["Tahun_Bulan"].unique(), reverse=True)
        bulan_dipilih = st.selectbox("📅 Pilih Bulan:", senarai_bulan)
        df_bulan = df[df["Tahun_Bulan"] == bulan_dipilih]
        keluar_bln = df_bulan[df_bulan["Jenis"] == "Duit Keluar"]["Jumlah"].sum()
        masuk_bln = df_bulan[df_bulan["Jenis"] == "Duit Masuk"]["Jumlah"].sum()

        st.markdown(f"""
