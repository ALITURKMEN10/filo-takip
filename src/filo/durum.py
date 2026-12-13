from __future__ import annotations

from dataclasses import dataclass
from datetime import date
from enum import Enum


class Durum(Enum):
    SURESI_DOLDU = "SÜRESİ DOLDU"
    YAKLASIYOR = "YAKLAŞIYOR"
    GECERLI = "GEÇERLİ"


@dataclass(frozen=True)
class Belge:
    plaka: str
    belge_turu: str
    bitis: date

    def kalan_gun(self, bugun: date) -> int:
        return (self.bitis - bugun).days


def durum_hesapla(belge: Belge, bugun: date, esik_gun: int) -> Durum:
    """Eşik değeri dahildir: kalan gün tam esik_gun ise YAKLAŞIYOR."""
    kalan = belge.kalan_gun(bugun)
    if kalan < 0:
        return Durum.SURESI_DOLDU
    if kalan <= esik_gun:
        return Durum.YAKLASIYOR
    return Durum.GECERLI
