import streamlit as st
import pandas as pd
import gspread
from datetime import datetime

st.set_page_config(page_title="MyMoney Tracker", page_icon="💜", layout="centered")

# --- TEMA 3-TONE: BEIGE (LATAR) + PURPLE (UTAMA) + BLUE (SEKUNDER) ---
st.markdown("""
<style>
    /* 1. TONE LATAR BELAKANG: Warm Soft Beige */
    .stApp {
        background-color: #F7F3EB;
        color: #1E1B4B;
    }

    /* Sembunyikan bar atas Streamlit supaya nampak seperti aplikasi sebenar */
    header[data-testid="stHeader"] {
        background-color: #F7F3EB;
    }

    /* Tajuk Utama: Gradien Purple ke Blue */
    h1 {
        background: linear-gradient(90deg, #6D28D9 0%, #2563EB 100%);
        -webkit-background-clip: text;
        -webkit-text-fill-color: transparent;
        font-weight: 800 !important;
        text-align: center;
        padding-bottom: 5px;
    }
    h2, h3 {
        color: #4C1D95 !important;
        font-weight: 700 !important;
    }

    /* Paksa semua label input kekal gelap & jelas walaupun telefon/laptop guna Dark Mode */
    label, .stRadio label, .stSelectbox label, .stTextInput label, .stNumberInput label, .stDateInput label, p {
        color: #2E1065 !important;
        font-weight: 600 !important;
    }

    /* Paksa semua kotak input berwarna Putih Krim & Berbingkai Biru Lembut */
    input, select, textarea, [data-baseweb="select"] > div, [data-baseweb="input"] > div {
        background-color: #FFFDF9 !important;
        color: #1E1B4B !important;
        border-color: #BFDBFE !important;
        border-radius: 10px !important;
    }

    /* Kad Ringkasan (Metrics): Gabungan Purple & Blue */
    [data-testid="stMetric"] {
        background-color: #FFFDF9;
        border: 1px solid #DDD6FE;
        border-top: 4px solid #3B82F6;
        border-left: 5px solid #7C3AED;
        padding: 15px;
        border-radius: 14px;
        box-shadow: 0 4px 10px rgba(109, 40, 217, 0.07);
    }
    [data-testid="stMetricLabel"] p {
        color: #475569 !important;
        font-size: 13px !important;
    }
    [data-testid="stMetricValue"] {
        color: #3B0764 !important;
        font-size: 20px !important;
        font-weight: 800 !important;
    }

    /* Butang Utama: Gradien Purple -> Blue */
    .stButton > button, [data-testid="stFormSubmitButton"] > button {
        background: linear-gradient(135deg, #7C3AED 0%, #3B82F6 100%) !important;
        color: #FFFFFF !important;
        border: none !important;
        border-radius: 12px !important;
        padding: 12px 24px !important;
        font-weight: 700 !important;
        font-size: 16px !important;
        box-shadow: 0 4px 14px rgba(59, 130, 246, 0.3) !important;
        transition: all 0.2s ease-in-out;
    }
    .stButton > button p, [data-testid="stFormSubmitButton"] > button p {
        color: #FFFFFF !important;
    }
    .stButton > button:hover, [data-testid="stFormSubmitButton"] > button:hover {
        transform: translateY(-2px);
        box-shadow: 0 6px 18px rgba(124, 58, 237, 0.4) !important;
    }

    /* Tab Navigasi: Latar Beige Gelap, Tab Aktif Gradien Purple-Blue */
    .stTabs [data-baseweb="tab-list"] {
        gap: 8px;
        background-color: #EBE4D5;
        padding: 6px;
        border-radius: 14px;
        border: 1px solid #DFD5C2;
    }
    .stTabs [data-baseweb="tab"] {
        border-radius: 10px;
        color: #4C1D95 !important;
        font-weight: 600;
        padding: 8px 16px;
        flex: 1;
    }
    .stTabs [data-baseweb="tab"] p {
        color: #4C1D95 !important;
    }
    .stTabs [aria-selected="true"] {
        background: linear-gradient(135deg, #7C3AED 0%, #3B82F6 100%) !important;
        color: white !important;
    }
    .stTabs [aria-selected="true"] p {
        color: white !important;
    }

    /* Kotak Borang & Expander */
    [data-testid="stForm"], [data-testid="stExpander"] {
        background-color: #FFFDF9;
        border: 1px solid #DDD6FE;
        border-radius: 16px;
        padding: 16px;
        box-shadow: 0 4px 12px rgba(37, 99, 235, 0.06);
    }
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
        nota_papar = f" • {row['Nota']}" if row['Nota'] and row['Nota'] != "nan" else ""
        
        lencana_tarikh = ""
        if tunjuk_tarikh:
            tarikh_cantik = row["Tarikh"].strftime("%d %b %Y")
            lencana_tarikh = f'<span style="font-size: 11px; background: #DBEAFE; color: #1D4ED8; padding: 2px 8px; border-radius: 6px; font-weight: 700; margin-right: 6px;">{tarikh_cantik}</span>'
        
        st.markdown(f"""
        <div style="background: #FFFDF9; padding: 12px 16px; border-radius: 12px; margin-bottom: 8px; border: 1px solid #E2E8F0; border-left: 4px solid #8B5CF6; display: flex; justify-content: space-between; align-items: center; box-shadow: 0 2px 5px rgba(0,0,0,0.03);">
            <div>
                <div>{lencana_tarikh}<span style="font-weight: 700; color: #1E1B4B;">{row['Kategori']}</span></div>
                <div style="font-size: 13px; color: #64748B; margin-top: 3px;">{row['Jenis']}{nota_papar}</div>
            </div>
            <div style="font-weight: 800; font-size: 16px; color: {warna_teks}; white-space: nowrap; margin-left: 10px;">
                {tanda} RM {row['Jumlah']:.2f}
            </div>
        </div>
        """, unsafe_allow_html=True)

st.title("💜 MyMoney Tracker 💙")

tab1, tab2, tab3 = st.tabs(["➕ Rekod", "📅 Hari Ini", "🔍 Sejarah & Filter"])

with tab1:
    st.subheader("Catat Duit Masuk / Keluar")
    with st.form("borang_duit", clear_on_submit=True):
        jenis = st.radio("Jenis Transaksi", ["💸 Duit Keluar", "💰 Duit Masuk"], horizontal=True)
        
        col_a, col_b = st.columns(2)
        with col_a:
            tarikh = st.date_input("Tarikh", datetime.today())
        with col_b:
            jumlah = st.number_input("Jumlah (RM)", min_value=0.10, format="%.2f", step=1.00)
            
        kategori = st.selectbox("Kategori", [
            "🍔 Makan & Minum", 
            "🧾 Bil & Utiliti", 
            "⛽ Pengangkutan", 
            "🛍️ Belanja Harian", 
            "🎓 Kolej / Belajar",
            "💵 Gaji / Elaun", 
            "✨ Lain-lain"
        ])
        nota = st.text_input("Nota Ringkas", placeholder="Contoh: Nasi Ayam / Bayar Unifi")
        
        simpan = st.form_submit_button("Simpan Rekod ✨", use_container_width=True)
        
        if simpan:
            jenis_bersih = "Duit Keluar" if "Keluar" in jenis else "Duit Masuk"
            baris_baru = [str(tarikh), jenis_bersih, kategori, float(jumlah), nota]
            sheet.append_row(baris_baru)
            st.toast("✅ Rekod berjaya disimpan!", icon="💜")
            st.success("Berjaya disimpan ke MyMoney!")
            st.rerun()

df = load_data()

with tab2:
    hari_ini = datetime.today().date()
    st.subheader(f"Rekod Hari Ini ({hari_ini.strftime('%d %b %Y')})")
    
    if not df.empty:
        df_hari_ini = df[df["Tarikh"] == hari_ini]
        
        if not df_hari_ini.empty:
            keluar_harini = df_hari_ini[df_hari_ini["Jenis"] == "Duit Keluar"]["Jumlah"].sum()
            masuk_harini = df_hari_ini[df_hari_ini["Jenis"] == "Duit Masuk"]["Jumlah"].sum()
            
            col1, col2 = st.columns(2)
            col1.metric("💰 Masuk Hari Ini", f"RM {masuk_harini:.2f}")
            col2.metric("💸 Keluar Hari Ini", f"RM {keluar_harini:.2f}")
            
            st.write("")
            st.write("**Senarai Transaksi Hari Ini:**")
            papar_kad_transaksi(df_hari_ini.iloc[::-1], tunjuk_tarikh=False)
        else:
            st.info("Belum ada rekod transaksi untuk hari ini. Jom catat di tab Rekod!")
    else:
        st.info("Pangkalan data masih kosong.")

with tab3:
    st.subheader("Sejarah & Carian Rekod")
    
    if not df.empty:
        with st.expander("🎛️ Tapis Rekod (Tarikh, Kategori, Jenis)", expanded=True):
            mod_tarikh = st.radio(
                "Tapis Mengikut Tempoh:", 
                ["Ikut Bulan", "Julat Tarikh Tertentu", "Semua Masa"], 
                horizontal=True
            )
            
            df_tapis = df.copy()
            
            if mod_tarikh == "Ikut Bulan":
                df_tapis["Tahun_Bulan"] = pd.to_datetime(df_tapis["Tarikh"]).dt.strftime("%Y-%m")
                senarai_bulan = sorted(df_tapis["Tahun_Bulan"].unique(), reverse=True)
                bulan_dipilih = st.selectbox("📅 Pilih Bulan (Tahun-Bulan):", senarai_bulan)
                df_tapis = df_tapis[df_tapis["Tahun_Bulan"] == bulan_dipilih]
                
            elif mod_tarikh == "Julat Tarikh Tertentu":
                c_t1, c_t2 = st.columns(2)
                tarikh_min = df["Tarikh"].min()
                tarikh_max = df["Tarikh"].max()
                with c_t1:
                    tarikh_mula = st.date_input("Dari Tarikh", value=tarikh_min, min_value=tarikh_min, max_value=tarikh_max)
                with c_t2:
                    tarikh_akhir = st.date_input("Hingga Tarikh", value=tarikh_max, min_value=tarikh_min, max_value=tarikh_max)
