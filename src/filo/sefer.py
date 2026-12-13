from __future__ import annotations

import pandas as pd

GEREKLI_SUTUNLAR = ["tarih", "plaka", "guzergah", "ucret", "yakit_gideri", "diger_gider"]


class SeferVeriHatasi(Exception):
    pass


def seferleri_oku(kaynak) -> pd.DataFrame:
    df = pd.read_excel(kaynak)
    eksik = [c for c in GEREKLI_SUTUNLAR if c not in df.columns]
    if eksik:
        raise SeferVeriHatasi(f"Dosyada şu sütunlar eksik: {', '.join(eksik)}")

    for sutun in ["ucret", "yakit_gideri", "diger_gider"]:
        df[sutun] = pd.to_numeric(df[sutun], errors="coerce").fillna(0)
    df["tarih"] = pd.to_datetime(df["tarih"], dayfirst=True, errors="coerce")

    df["toplam_gider"] = df["yakit_gideri"] + df["diger_gider"]
    df["kar"] = df["ucret"] - df["toplam_gider"]
    return df


def guzergah_ozeti(df: pd.DataFrame) -> pd.DataFrame:
    return (
        df.groupby("guzergah")[["ucret", "toplam_gider", "kar"]]
        .sum()
        .sort_values("kar", ascending=False)
    )
