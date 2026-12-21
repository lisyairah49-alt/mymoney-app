import streamlit as st
import pandas as pd
import gspread
import altair as alt
from datetime import datetime

st.set_page_config(page_title="MyMoney", page_icon="💜", layout="centered")

if "page" not in st.session_state:
    st.session_state.page = "Home"

st.markdown("""
<style>
    .stApp { background-color: #F7F3EB; color: #1E1B4B; padding-bottom: 90px; }
    header[data-testid="stHeader"] { background-color: #F7F3EB; }
    h1, h2, h3, h4 { color: #2E1065 !important; font-weight: 800 !important; }
    label, p { color: #2E1065 !important; }
    input, select, textarea, [data-baseweb="select"] > div, [data-baseweb="input"] > div {
        background-color: #FFFDF9 !important; color: #1E1B4B !important;
        border: 1.5px solid #DDD6FE !important; border-radius: 12px !important;
    }
    .bank-card {
        background: linear-gradient(135deg, #6D28D9 0%, #4F46E5 55%, #2563EB 100%);
        border-radius: 22px; padding: 22px; color: white !important;
        box-shadow: 0 12px 24px rgba(109, 40, 217, 0.25); margin-bottom: 18px;
    }
    .bank-card p, .bank-card div, .bank-card span { color: white !important; }
    [data-testid="stMetric"] {
        background-color: #FFFDF9; border: 1px solid #DDD6FE;
        border-left: 5px solid #6D28D9; padding: 14px; border-radius: 16px;
    }
    [data-testid="stForm"], [data-testid="stExpander"] {
        background-color: #FFFDF9; border: 1px solid #E9D5FF;
        border-radius: 20px; padding: 16px;
    }
    [data-testid="stFormSubmitButton"] > button {
        background: linear-gradient(135deg, #6D28D9 0%, #2563EB 100%) !important;
        color: #FFFFFF !important; border: none !important;
        border-radius: 14px !important; padding: 14px 24px !important; font-weight: 700 !important;
    }
    [data-testid="stFormSubmitButton"] > button p { color: #FFFFFF !important; }
    div[data-testid="stHorizontalBlock"]:has(button[kind="secondary"]) {
        position: fixed; bottom: 0; left: 0; right: 0;
        background-color: #FFFDF9; padding: 8px 10px 10px 10px;
        border-top: 1px solid #E5DECE; box-shadow: 0 -4px 16px rgba(30, 27, 75, 0.08);
        z-index: 9999; max-width: 730px; margin: 0 auto; border-radius: 20px 20px 0 0;
    }
    button[kind="secondary"] {
        background: transparent !important; border: none !important; box-shadow: none !important;
        padding: 4px 2px !important; width: 100% !important; display: flex !important;
        flex-direction: column !important; align-items: center !important; border-radius: 12px !important;
    }
    button[kind="secondary"] p {
        font-size: 12px !important; font-weight: 600 !important; line-height: 1.3 !important;
        text-align: center !important; white-space: pre-line !important; color: #64748B !important;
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

def papar_kad(dataframe, tunjuk_tarikh=True):
    for _, row in dataframe.iterrows():
        tanda = "🔴 -" if row["Jenis"] == "Duit Keluar" else "🟢 +"
        nota_txt = f" ({row['Nota']})" if row['Nota'] and row['Nota'] != "nan" else ""
        tkh = f" • {row['Tarikh'].strftime('%d %b')}" if tunjuk_tarikh else ""
        st.info(f"**{row['Kategori']}**{nota_txt}{tkh}  \n**{tanda}RM {row['Jumlah']:.2f}**")

df = load_data()
hari_ini = datetime.today().date()
st.markdown(f"### 👋 MyMoney Wallet • `{hari_ini.strftime('%d %b %Y')}`")

if st.session_state.page == "Home":
    masuk_all = df[df["Jenis"] == "Duit Masuk"]["Jumlah"].sum() if not df.empty else 0.0
    keluar_all = df[df["Jenis"] == "Duit Keluar"]["Jumlah"].sum() if not df.empty else 0.0
    baki_semasa = masuk_all - keluar_all
    st.markdown(f'<div class="bank-card"><div style="font-size:13px;opacity:0.9;">Baki Keseluruhan • MYR</div><div style="font-size:32px;font-weight:800;margin:8px 0;">RM {baki_semasa:,.2f}</div><div style="font-size:13px;">💰 Masuk: <b>RM {masuk_all:,.2f}</b> &nbsp;|&nbsp; 💸 Keluar: <b>RM {keluar_all:,.2f}</b></div></div>', unsafe_allow_html=True)

    if not df.empty and not df[df["Jenis"] == "Duit Keluar"].empty:
        st.markdown("#### 🍩 Ringkasan Perbelanjaan")
        kat_sum = df[df["Jenis"] == "Duit Keluar"].groupby("Kategori", as_index=False)["Jumlah"].sum()
        palet = ["#6D28D9", "#3B82F6", "#8B5CF6", "#60A5FA", "#4F46E5", "#A78BFA", "#93C5FD"]
        donut = alt.Chart(kat_sum).mark_arc(innerRadius=55, outerRadius=95, cornerRadius=6).encode(
            theta=alt.Theta(field="Jumlah", type="quantitative"),
            color=alt.Color(field="Kategori", type="nominal", scale=alt.Scale(range=palet), legend=alt.Legend(orient="right", title=None)),
            tooltip=["Kategori", alt.Tooltip("Jumlah", format=",.2f")]
        ).properties(height=220).configure_view(strokeWidth=0).configure(background="#FFFDF9")
        st.altair_chart(donut, use_container_width=True)

    st.markdown("#### 📅 Transaksi Hari Ini")
    df_hari_ini = df[df["Tarikh"] == hari_ini] if not df.empty else pd.DataFrame()
    if not df_hari_ini.empty:
        papar_kad(df_hari_ini.iloc[::-1], tunjuk_tarikh=False)
    else:
        st.warning("Tiada rekod transaksi hari ini. Tekan '+ Rekod' di bawah.")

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
        if st.form_submit_button("Simpan Transaksi 💜", use_container_width=True):
            jenis_bersih = "Duit Keluar" if "Keluar" in jenis else "Duit Masuk"
            sheet.append_row([str(tarikh), jenis_bersih, kategori, float(jumlah), nota])
            st.toast("✅ Berjaya disimpan!", icon="💜")
            st.success("Rekod berjaya dimasukkan ke MyMoney!")
            st.rerun()

elif st.session_state.page == "Analitik":
    st.markdown("### 📊 Analitik Kewangan")
    if not df.empty:
        df["Tahun_Bulan"] = pd.to_datetime(df["Tarikh"]).dt.strftime("%Y-%m")
        bulan_dipilih = st.selectbox("📅 Pilih Bulan:", sorted(df["Tahun_Bulan"].unique(), reverse=True))
        df_bulan = df[df["Tahun_Bulan"] == bulan_dipilih]
        c_a, c_b = st.columns(2)
        c_a.metric("💸 Total Spending", f"RM {df_bulan[df_bulan['Jenis']=='Duit Keluar']['Jumlah'].sum():,.2f}")
        c_b.metric("💰 Total Masuk", f"RM {df_bulan[df_bulan['Jenis']=='Duit Masuk']['Jumlah'].sum():,.2f}")

        df_keluar = df_bulan[df_bulan["Jenis"] == "Duit Keluar"].copy()
        if not df_keluar.empty:
            st.markdown("#### 📈 Trend Perbelanjaan Harian")
            df_keluar["Hari"] = pd.to_datetime(df_keluar["Tarikh"]).dt.strftime("%d %b")
            trend_harian = df_keluar.groupby("Hari", as_index=False)["Jumlah"].sum()
            bar_harian = alt.Chart(trend_harian).mark_bar(cornerRadiusTopLeft=8, cornerRadiusTopRight=8, color="#7C3AED", size=24).encode(
                x=alt.X("Hari:N", title=None, axis=alt.Axis(labelAngle=0)),
                y=alt.Y("Jumlah:Q", title="RM"),
                tooltip=["Hari", alt.Tooltip("Jumlah", format=",.2f")]
            ).properties(height=210).configure_view(strokeWidth=0).configure(background="#FFFDF9")
            st.altair_chart(bar_harian, use_container_width=True)

            st.markdown("#### 🏷️ Pecahan Kategori")
            kat_bulan = df_keluar.groupby("Kategori", as_index=False)["Jumlah"].sum().sort_values(by="Jumlah", ascending=False).reset_index(drop=True)
            cols_kat = st.columns(3)
            for idx, row in kat_bulan.iterrows():
                with cols_kat[idx % 3]:
                    st.metric(row["Kategori"], f"RM {row['Jumlah']:.0f}")
        else:
            st.info("Tiada rekod duit keluar pada bulan ini.")
    else:
        st.info("Belum ada data untuk dianalisis.")

elif st.session_state.page == "Sejarah":
    st.markdown("### 🔍 Sejarah & Carian")
    if not df.empty:
        with st.expander("🎛️ Tapis Ikut Tarikh, Jenis & Kategori", expanded=True):
            mod_tarikh = st.radio("Tempoh:", ["Ikut Bulan", "Julat Tarikh", "Semua"], horizontal=True)
            df_tapis = df.copy()
            if mod_tarikh == "Ikut Bulan":
                df_tapis["Tahun_Bulan"] = pd.to_datetime(df_tapis["Tarikh"]).dt.strftime("%Y-%m")
                bulan_dipilih = st.selectbox("Bulan:", sorted(df_tapis["Tahun_Bulan"].unique(), reverse=True))
                df_tapis = df_tapis[df_tapis["Tahun_Bulan"] == bulan_dipilih]
            elif mod_tarikh == "Julat Tarikh":
                c1, c2 = st.columns(2)
                t_mula = c1.date_input("Dari", value=df["Tarikh"].min())
                t_akhir = c2.date_input("Hingga", value=df["Tarikh"].max())
                df_tapis = df_tapis[(df_tapis["Tarikh"] >= t_mula) & (df_tapis["Tarikh"] <= t_akhir)]

            f1, f2 = st.columns(2)
            p_jenis = f1.selectbox("Jenis:", ["Semua", "Duit Keluar", "Duit Masuk"])
            p_kat = f2.selectbox("Kategori:", ["Semua"] + sorted(df["Kategori"].unique().tolist()))
            if p_jenis != "Semua":
                df_tapis = df_tapis[df_tapis["Jenis"] == p_jenis]
            if p_kat != "Semua":
                df_tapis = df_tapis[df_tapis["Kategori"] == p_kat]

            cari = st.text_input("🔎 Cari Nota:", placeholder="Unifi, Nasi, Grab...")
            if cari:
                df_tapis = df_tapis[df_tapis["Nota"].str.contains(cari, case=False, na=False)]

        if not df_tapis.empty:
            st.write(f"**Dijumpai {len(df_tapis)} rekod:**")
            papar_kad(df_tapis.sort_values(by="Tarikh", ascending=False), tunjuk_tarikh=True)
        else:
            st.warning("Tiada rekod sepadan.")
    else:
        st.info("Belum ada sejarah rekod.")

nav1, nav2, nav3, nav4 = st.columns(4)
if nav1.button("🏠\nHome", key="nav_home"):
    st.session_state.page = "Home"
    st.rerun()
if nav2.button("➕\nRekod", key="nav_rekod"):
    st.session_state.page = "Rekod"
    st.rerun()
if nav3.button("📊\nAnalitik", key="nav_analitik"):
    st.session_state.page = "Analitik"
    st.rerun()
if nav4.button("🕒\nSejarah", key="nav_sejarah"):
    st.session_state.page = "Sejarah"
    st.rerun()
