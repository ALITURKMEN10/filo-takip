from __future__ import annotations

from datetime import date
from typing import List, Tuple

import pandas as pd

from .durum import Belge

GEREKLI_SUTUNLAR = ["plaka", "belge", "bitis"]


class VeriHatasi(Exception):
    pass


def _tarih_cevir(ham) -> date:
    if pd.isna(ham):
        raise ValueError("boş tarih")
    return pd.to_datetime(ham, dayfirst=True).date()


def belgeleri_oku(kaynak) -> Tuple[List[Belge], List[str]]:
    """Belgeleri ve satır bazlı hata listesini döndürür.

    Sütun eksikse VeriHatasi fırlatır. Tek bir satırdaki bozuk tarih
    tüm listeyi durdurmaz, hata listesine eklenir.
    """
    df = pd.read_excel(kaynak)
    eksik = [c for c in GEREKLI_SUTUNLAR if c not in df.columns]
    if eksik:
        raise VeriHatasi(
            f"Dosyada şu sütunlar eksik: {', '.join(eksik)}. "
            f"Bulunan sütunlar: {', '.join(map(str, df.columns))}"
        )

    belgeler: List[Belge] = []
    hatalar: List[str] = []
    for idx, satir in df.iterrows():
        excel_satiri = idx + 2  # başlık satırı + 1 tabanı
        try:
            tarih = _tarih_cevir(satir["bitis"])
        except (ValueError, TypeError):
            hatalar.append(f"Satır {excel_satiri}: geçersiz tarih ({satir['bitis']})")
            continue
        belgeler.append(
            Belge(
                plaka=str(satir["plaka"]).strip(),
                belge_turu=str(satir["belge"]).strip(),
                bitis=tarih,
            )
        )
    return belgeler, hatalar
