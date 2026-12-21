import streamlit as st
import pandas as pd
import gspread
from oauth2client.service_account import ServiceAccountCredentials
from datetime import datetime

st.set_page_config(page_title="MyMoney Tracker", page_icon="💜", layout="centered")

st.markdown("""
<style>
    .stApp {
        background-color: #FAF7FF;
    }
    h1 {
        color: #5B21B6 !important;
        font-weight: 800 !important;
        text-align: center;
        padding-bottom: 10px;
    }
    h2, h3 {
        color: #6D28D9 !important;
        font-weight: 700 !important;
    }
    [data-testid="stMetric"] {
        background-color: #FFFFFF;
        border: 1px solid #E9D5FF;
        border-left: 5px solid #7C3AED;
        padding: 15px;
        border-radius: 12px;
        box-shadow: 0 4px 6px rgba(124, 58, 237, 0.08);
    }
    [data-testid="stMetricLabel"] {
        color: #6B7280 !important;
        font-size: 14px !important;
    }
    [data-testid="stMetricValue"] {
        color: #4C1D95 !important;
        font-size: 20px !important;
        font-weight: 700 !important;
    }
    .stButton > button, [data-testid="stFormSubmitButton"] > button {
        background: linear-gradient(135deg, #7C3AED 0%, #5B21B6 100%) !important;
        color: white !important;
        border: none !important;
        border-radius: 12px !important;
        padding: 12px 24px !important;
        font-weight: 600 !important;
        font-size: 16px !important;
        box-shadow: 0 4px 12px rgba(124, 58, 237, 0.25) !important;
        transition: all 0.2s ease-in-out;
    }
    .stButton > button:hover, [data-testid="stFormSubmitButton"] > button:hover {
        transform: translateY(-2px);
        box-shadow: 0 6px 16px rgba(124, 58, 237, 0.35) !important;
    }
    .stTabs [data-baseweb="tab-list"] {
        gap: 8px;
        background-color: #EDE9FE;
        padding: 6px;
        border-radius: 14px;
    }
    .stTabs [data-baseweb="tab"] {
        border-radius: 10px;
        color: #5B21B6;
        font-weight: 600;
        padding: 8px 16px;
        flex: 1;
    }
    .stTabs [aria-selected="true"] {
        background-color: #7C3AED !important;
        color: white !important;
    }
    [data-testid="stForm"], [data-testid="stExpander"] {
        background-color: #FFFFFF;
        border: 1px solid #DDD6FE;
        border-radius: 16px;
        padding: 10px;
        box-shadow: 0 4px 12px rgba(109, 40, 217, 0.06);
    }
</style>
""", unsafe_allow_html=True)

@st.cache_resource
def init_connection():
    scope = [
        "https://google.com",
        "https://googleapis.com"
    ]
    if "gcp_service_account" in st.secrets:
        creds = ServiceAccountCredentials.from_json_keyfile_dict(st.secrets["gcp_service_account"], scope)
    else:
        creds = ServiceAccountCredentials.from_json_keyfile_name("kunci.json", scope)
    client = gspread.authorize(creds)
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
        warna_teks = "#DC2626" if row["Jenis"] == "Duit Keluar" else "#16A34A"
        tanda = "-" if row["Jenis"] == "Duit Keluar" else "+"
        nota_papar = f" • {row['Nota']}" if row['Nota'] and row['Nota'] != "nan" else ""
        
        lencana_tarikh = ""
        if tunjuk_tarikh:
            tarikh_cantik = row["Tarikh"].strftime("%d %b %Y")
            lencana_tarikh = f'<span style="font-size: 11px; background: #F3E8FF; color: #6D28D9; padding: 2px 8px; border-radius: 6px; font-weight: 600; margin-right: 6px;">{tarikh_cantik}</span>'
        
        st.markdown(f"""
        <div style="background: white; padding: 12px 16px; border-radius: 12px; margin-bottom: 8px; border: 1px solid #EDE9FE; display: flex; justify-content: space-between; align-items: center;">
            <div>
                <div>{lencana_tarikh}<span style="font-weight: 600; color: #1F2937;">{row['Kategori']}</span></div>
                <div style="font-size: 13px; color: #6B7280; margin-top: 3px;">{row['Jenis']}{nota_papar}</div>
            </div>
            <div style="font-weight: 700; font-size: 16px; color: {warna_teks}; white-space: nowrap; margin-left: 10px;">
                {tanda} RM {row['Jumlah']:.2f}
            </div>
        </div>
        """, unsafe_allow_html=True)

st.title("💜 MyMoney Tracker")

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
        
        simpan = st.form_submit_button("Simpan Rekod 💜", use_container_width=True)
        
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
                df_tapis = df_tapis[(df_tapis["Tarikh"] >= tarikh_mula) & (df_tapis["Tarikh"] <= tarikh_akhir)]

            col_f1, col_f2 = st.columns(2)
            with col_f1:
                pilihan_jenis = st.selectbox("🔄 Jenis Transaksi:", ["Semua", "Duit Keluar", "Duit Masuk"])
            with col_f2:
                senarai_kategori = ["Semua"] + sorted(df["Kategori"].unique().tolist())
                pilihan_kategori = st.selectbox("🏷️ Kategori:", senarai_kategori)
                
            if pilihan_jenis != "Semua":
                df_tapis = df_tapis[df_tapis["Jenis"] == pilihan_jenis]
            if pilihan_kategori != "Semua":
                df_tapis = df_tapis[df_tapis["Kategori"] == pilihan_kategori]
                
            carian_nota = st.text_input("🔎 Cari dalam Nota (Pilihan):", placeholder="Taip cth: Unifi, Nasi, Grab...")
            if carian_nota:
                df_tapis = df_tapis[df_tapis["Nota"].str.contains(carian_nota, case=False, na=False)]

        jumlah_masuk = df_tapis[df_tapis["Jenis"] == "Duit Masuk"]["Jumlah"].sum()
        jumlah_keluar = df_tapis[df_tapis["Jenis"] == "Duit Keluar"]["Jumlah"].sum()
        baki_bersih = jumlah_masuk - jumlah_keluar
        
        c1, c2, c3 = st.columns(3)
        c1.metric("💰 Masuk", f"RM {jumlah_masuk:.2f}")
        c2.metric("💸 Keluar", f"RM {jumlah_keluar:.2f}")
        c3.metric("💜 Baki", f"RM {baki_bersih:.2f}")
        
        st.write("")
        
        if not df_tapis.empty:
            df_keluar = df_tapis[df_tapis["Jenis"] == "Duit Keluar"]
            if not df_keluar.empty and pilihan_kategori == "Semua":
                st.write("**📊 Pecahan Perbelanjaan (Hasil Tapisan)**")
                carta_data = df_keluar.groupby("Kategori")["Jumlah"].sum()
                st.bar_chart(carta_data, color="#7C3AED")
            
            st.write(f"**📜 Senarai Rekod Dijumpai ({len(df_tapis)} transaksi)**")
            df_papar = df_tapis.sort_values(by="Tarikh", ascending=False)
            papar_kad_transaksi(df_papar, tunjuk_tarikh=True)
        else:
            st.warning("Tiada rekod yang sepadan dengan pilihan tapisan anda.")
    else:
        st.info("Belum ada sejarah rekod untuk dipaparkan.")
