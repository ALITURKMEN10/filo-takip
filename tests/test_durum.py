from datetime import date, timedelta

from filo.durum import Belge, Durum, durum_hesapla

BUGUN = date(2026, 12, 13)


def test_suresi_dolmus():
    b = Belge("42 XYZ 456", "SRC", BUGUN - timedelta(days=5))
    assert durum_hesapla(b, BUGUN, 30) is Durum.SURESI_DOLDU


def test_esik_siniri_dahil():
    b = Belge("42 ABC 123", "Muayene", BUGUN + timedelta(days=30))
    assert durum_hesapla(b, BUGUN, 30) is Durum.YAKLASIYOR


def test_esigin_disi_gecerli():
    b = Belge("42 ABC 123", "Sigorta", BUGUN + timedelta(days=31))
    assert durum_hesapla(b, BUGUN, 30) is Durum.GECERLI
