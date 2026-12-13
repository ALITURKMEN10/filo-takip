"""Paneller arasında ortak görünüm ayarları. İş mantığı içermez."""

import streamlit as st

CSS = """
<style>
.block-container {padding-top: 2.2rem; padding-bottom: 3rem; max-width: 1180px;}
h1 {font-weight: 700; letter-spacing: -0.02em;}
h2, h3 {font-weight: 600; letter-spacing: -0.01em;}
div[data-testid="stMetric"] {
    background: rgba(255, 255, 255, 0.03);
    border: 1px solid rgba(255, 255, 255, 0.08);
    border-radius: 12px;
    padding: 14px 18px;
}
div[data-testid="stMetricLabel"] p {font-size: 0.85rem; opacity: 0.7;}
div[data-testid="stMetricValue"] {font-size: 1.7rem; font-weight: 600;}
div[data-testid="stDataFrame"] {border-radius: 10px; overflow: hidden;}
</style>
"""


def sayfa_kur(baslik: str, ikon: str) -> None:
    # Bu fonksiyon her panelde ilk Streamlit çağrısı olmalı
    st.set_page_config(page_title=baslik, page_icon=ikon, layout="wide")
    st.markdown(CSS, unsafe_allow_html=True)


def tl(deger: float) -> str:
    """Türkçe binlik ayraçla para gösterimi: 1.234.567 TL"""
    return f"{deger:,.0f} TL".replace(",", ".")
