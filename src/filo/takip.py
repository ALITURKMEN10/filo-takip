from __future__ import annotations

import sqlite3
from dataclasses import dataclass, field
from datetime import date
from pathlib import Path
from typing import List, Optional, Tuple

from .durum import Belge, Durum, durum_hesapla
from .kaynak import belgeleri_oku


@dataclass
class UyariOzeti:
    kontrol_edilen: int
    uyari_adayi: int
    yeni_uyarilar: List[Tuple[Belge, Durum]] = field(default_factory=list)
    hatalar: List[str] = field(default_factory=list)


def anahtar_olustur(belge: Belge, durum: Durum) -> str:
    # Durum da anahtarda: YAKLAŞIYOR'dan SÜRESİ DOLDU'ya geçince yeniden bildirilir
    return f"{belge.plaka}|{belge.belge_turu}|{belge.bitis.isoformat()}|{durum.name}"


def uyari_adaylari(belgeler: List[Belge], bugun: date, esik: int) -> List[Tuple[Belge, Durum]]:
    adaylar = []
    for belge in belgeler:
        durum = durum_hesapla(belge, bugun, esik)
        if durum is not Durum.GECERLI:
            adaylar.append((belge, durum))
    adaylar.sort(key=lambda x: x[0].kalan_gun(bugun))
    return adaylar


def mesaj_olustur(uyarilar: List[Tuple[Belge, Durum]], bugun: date) -> str:
    satirlar = ["Aşağıdaki belgelerin süresi dolmak üzere veya dolmuş:", ""]
    for belge, _durum in uyarilar:
        kalan = belge.kalan_gun(bugun)
        bilgi = "SÜRESİ DOLDU" if kalan < 0 else f"{kalan} gün kaldı"
        satirlar.append(f"- {belge.plaka} | {belge.belge_turu} | {belge.bitis:%d.%m.%Y} | {bilgi}")
    return "\n".join(satirlar)


class BildirimKaydi:
    """Daha önce gönderilen uyarıları tutar, aynı uyarı tekrar gönderilmez."""

    def __init__(self, yol: Path) -> None:
        yol.parent.mkdir(parents=True, exist_ok=True)
        self._conn = sqlite3.connect(str(yol))
        self._conn.execute(
            "CREATE TABLE IF NOT EXISTS bildirim ("
            "anahtar TEXT PRIMARY KEY, gonderildi_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP)"
        )
        self._conn.commit()

    def gonderildi_mi(self, anahtar: str) -> bool:
        cur = self._conn.execute("SELECT 1 FROM bildirim WHERE anahtar = ?", (anahtar,))
        return cur.fetchone() is not None

    def kaydet(self, anahtarlar: List[str]) -> None:
        self._conn.executemany(
            "INSERT OR IGNORE INTO bildirim (anahtar) VALUES (?)",
            [(a,) for a in anahtarlar],
        )
        self._conn.commit()

    def kapat(self) -> None:
        self._conn.close()


def uyari_calistir(
    kaynak,
    kayit_yolu: Path,
    esik: int,
    bildirici=None,
    alici: str = "",
    bugun: Optional[date] = None,
    dry_run: bool = False,
) -> UyariOzeti:
    bugun = bugun or date.today()
    belgeler, hatalar = belgeleri_oku(kaynak)
    adaylar = uyari_adaylari(belgeler, bugun, esik)

    kayit = BildirimKaydi(kayit_yolu)
    try:
        yeniler = [
            (b, d) for b, d in adaylar if not kayit.gonderildi_mi(anahtar_olustur(b, d))
        ]
        if yeniler and not dry_run:
            if bildirici is None:
                raise ValueError("Bildirici verilmeden gönderim yapılamaz")
            bildirici.gonder(alici, "Belge süre uyarısı", mesaj_olustur(yeniler, bugun))
            # Gönderim başarılı olduktan sonra kaydet; hata olursa bir sonraki çalışmada tekrar denenir
            kayit.kaydet([anahtar_olustur(b, d) for b, d in yeniler])
    finally:
        kayit.kapat()

    return UyariOzeti(
        kontrol_edilen=len(belgeler),
        uyari_adayi=len(adaylar),
        yeni_uyarilar=yeniler,
        hatalar=hatalar,
    )
