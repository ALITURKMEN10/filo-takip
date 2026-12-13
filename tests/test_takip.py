from datetime import date

import pandas as pd

from filo.takip import uyari_calistir

BUGUN = date(2026, 12, 13)


class SahteBildirici:
    def __init__(self):
        self.gonderilenler = []

    def gonder(self, alici, konu, metin):
        self.gonderilenler.append((alici, konu, metin))


def _kaynak(tmp_path):
    yol = tmp_path / "belgeler.xlsx"
    pd.DataFrame(
        [
            {"plaka": "42 A", "belge": "Muayene", "bitis": date(2026, 12, 20)},
            {"plaka": "42 B", "belge": "Kasko", "bitis": date(2027, 6, 1)},
            {"plaka": "42 C", "belge": "SRC", "bitis": date(2026, 12, 1)},
        ]
    ).to_excel(yol, index=False)
    return yol


def test_ilk_calismada_uyari_gonderilir(tmp_path):
    bildirici = SahteBildirici()
    ozet = uyari_calistir(
        _kaynak(tmp_path), tmp_path / "k.sqlite", 30, bildirici, "a@b.c", bugun=BUGUN
    )
    assert ozet.uyari_adayi == 2
    assert len(bildirici.gonderilenler) == 1


def test_ayni_uyari_tekrar_gonderilmez(tmp_path):
    bildirici = SahteBildirici()
    kaynak = _kaynak(tmp_path)
    kayit = tmp_path / "k.sqlite"
    uyari_calistir(kaynak, kayit, 30, bildirici, "a@b.c", bugun=BUGUN)
    uyari_calistir(kaynak, kayit, 30, bildirici, "a@b.c", bugun=BUGUN)
    assert len(bildirici.gonderilenler) == 1


def test_dry_run_gondermez_ve_kaydetmez(tmp_path):
    bildirici = SahteBildirici()
    kaynak = _kaynak(tmp_path)
    kayit = tmp_path / "k.sqlite"
    ozet = uyari_calistir(kaynak, kayit, 30, bildirici, "a@b.c", bugun=BUGUN, dry_run=True)
    assert bildirici.gonderilenler == []
    assert len(ozet.yeni_uyarilar) == 2
    ozet2 = uyari_calistir(kaynak, kayit, 30, bildirici, "a@b.c", bugun=BUGUN)
    assert len(ozet2.yeni_uyarilar) == 2
