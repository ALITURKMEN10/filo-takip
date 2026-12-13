from pathlib import Path

import pandas as pd
import streamlit as st
from filo.arayuz import sayfa_kur

from filo.durum import Durum, durum_hesapla
from filo.kaynak import VeriHatasi, belgeleri_oku

sayfa_kur("Belge Süre Takibi", "🗂️")

VARSAYILAN = Path("data/belgeler.xlsx")
ETIKET = {
    Durum.SURESI_DOLDU: "🔴 Süresi doldu",
    Durum.YAKLASIYOR: "🟠 Yaklaşıyor",
    Durum.GECERLI: "🟢 Geçerli",
}

st.title("Belge süre takibi")
st.caption("Muayene, sigorta, ehliyet, SRC ve takograf belgelerinin bitiş durumu")

with st.sidebar:
    st.header("Ayarlar")
    esik = st.slider("Uyarı eşiği (gün)", min_value=1, max_value=90, value=30)
    yuklenen = st.file_uploader("Belge listesi (.xlsx)", type=["xlsx"])

if yuklenen is not None:
    kaynak = yuklenen
elif VARSAYILAN.exists():
    kaynak = VARSAYILAN
    st.sidebar.caption(f"Kaynak: {VARSAYILAN}")
else:
    st.info("Kenar çubuğundan bir belge listesi yükleyin. Örnek için: `python -m filo.ornek`")
    st.stop()

try:
    belgeler, hatalar = belgeleri_oku(kaynak)
except VeriHatasi as e:
    st.error(str(e))
    st.stop()

for h in hatalar:
    st.warning(h)

if not belgeler:
    st.info("Listede geçerli belge yok.")
    st.stop()

bugun = pd.Timestamp.today().date()
plakalar = sorted({b.plaka for b in belgeler})
secilen_plaka = st.selectbox("Plaka", ["Tümü"] + plakalar)
if secilen_plaka != "Tümü":
    belgeler = [b for b in belgeler if b.plaka == secilen_plaka]

satirlar = []
for b in belgeler:
    d = durum_hesapla(b, bugun, esik)
    satirlar.append(
        {
            "Plaka": b.plaka,
            "Belge": b.belge_turu,
            "Bitiş": b.bitis,
            "Kalan gün": b.kalan_gun(bugun),
            "Durum": ETIKET[d],
            "_durum": d,
        }
    )
df = pd.DataFrame(satirlar).sort_values("Kalan gün")

dolan = int((df["_durum"] == Durum.SURESI_DOLDU).sum())
yaklasan = int((df["_durum"] == Durum.YAKLASIYOR).sum())
gecerli = int((df["_durum"] == Durum.GECERLI).sum())

c1, c2, c3 = st.columns(3)
c1.metric("Süresi dolan", dolan)
c2.metric(f"{esik} gün içinde", yaklasan)
c3.metric("Geçerli", gecerli)

if dolan:
    st.error(f"{dolan} belgenin süresi dolmuş. Önce bunlara bakın.")
elif yaklasan:
    st.warning(f"{yaklasan} belge {esik} gün içinde dolacak.")
else:
    st.success("Eşik içinde süresi dolacak belge yok.")

st.subheader("Belge listesi")
st.dataframe(
    df.drop(columns=["_durum"]),
    hide_index=True,
    column_config={
        "Plaka": st.column_config.TextColumn("Plaka", width="small"),
        "Belge": st.column_config.TextColumn("Belge", width="medium"),
        "Bitiş": st.column_config.DateColumn("Bitiş", format="DD.MM.YYYY"),
        "Kalan gün": st.column_config.NumberColumn("Kalan gün", format="%d gün"),
        "Durum": st.column_config.TextColumn("Durum", width="medium"),
    },
)
