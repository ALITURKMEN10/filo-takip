import streamlit as st
from filo.arayuz import sayfa_kur, tl

from filo.sefer import SeferVeriHatasi, guzergah_ozeti, seferleri_oku

sayfa_kur("Sefer Kârlılık Raporu", "🚚")

st.title("Sefer kârlılık raporu")
st.caption("Gelir, gider ve güzergâh bazında kârlılık")

with st.sidebar:
    st.header("Veri")
    yuklenen = st.file_uploader("Sefer listesi (.xlsx)", type=["xlsx"])

if yuklenen is None:
    st.info("Kenar çubuğundan bir sefer listesi yükleyin. Örnek için: `python -m filo.ornek`")
    st.stop()

try:
    df = seferleri_oku(yuklenen)
except SeferVeriHatasi as e:
    st.error(str(e))
    st.stop()

gelir = df["ucret"].sum()
gider = df["toplam_gider"].sum()
kar = df["kar"].sum()
marj = (kar / gelir * 100) if gelir else 0

c1, c2, c3, c4 = st.columns(4)
c1.metric("Toplam gelir", tl(gelir))
c2.metric("Toplam gider", tl(gider))
c3.metric("Toplam kâr", tl(kar))
c4.metric("Kâr marjı", f"%{marj:,.1f}".replace(",", "X").replace(".", ",").replace("X", "."))

tab_guzergah, tab_seferler = st.tabs(["Güzergâh özeti", "Tüm seferler"])

with tab_guzergah:
    ozet = guzergah_ozeti(df).reset_index()
    ozet.columns = ["Güzergâh", "Gelir", "Gider", "Kâr"]
    st.dataframe(
        ozet,
        hide_index=True,
        column_config={
            "Güzergâh": st.column_config.TextColumn("Güzergâh", width="medium"),
            "Gelir": st.column_config.NumberColumn("Gelir", format="%d TL"),
            "Gider": st.column_config.NumberColumn("Gider", format="%d TL"),
            "Kâr": st.column_config.NumberColumn("Kâr", format="%d TL"),
        },
    )
    st.subheader("Güzergâhlara göre kâr")
    st.bar_chart(ozet.set_index("Güzergâh")["Kâr"], color="#60a5fa")

with tab_seferler:
    tum = df.rename(
        columns={
            "tarih": "Tarih",
            "plaka": "Plaka",
            "guzergah": "Güzergâh",
            "ucret": "Ücret",
            "yakit_gideri": "Yakıt",
            "diger_gider": "Diğer gider",
            "toplam_gider": "Toplam gider",
            "kar": "Kâr",
        }
    )[["Tarih", "Plaka", "Güzergâh", "Ücret", "Yakıt", "Diğer gider", "Toplam gider", "Kâr"]]
    st.dataframe(
        tum,
        hide_index=True,
        column_config={
            "Tarih": st.column_config.DateColumn("Tarih", format="DD.MM.YYYY"),
            "Ücret": st.column_config.NumberColumn(format="%d TL"),
            "Yakıt": st.column_config.NumberColumn(format="%d TL"),
            "Diğer gider": st.column_config.NumberColumn(format="%d TL"),
            "Toplam gider": st.column_config.NumberColumn(format="%d TL"),
            "Kâr": st.column_config.NumberColumn(format="%d TL"),
        },
    )
