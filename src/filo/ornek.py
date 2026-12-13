from __future__ import annotations

import random
from datetime import date, timedelta
from pathlib import Path

import pandas as pd


def ornek_belgeler_yaz(yol: Path, bugun: date) -> None:
    satirlar = [
        ("42 ABC 123", "Muayene", 12),
        ("42 ABC 123", "Trafik Sigortası", 90),
        ("42 XYZ 456", "Kasko", 25),
        ("42 XYZ 456", "SRC Belgesi", -5),
        ("42 DEF 789", "Ehliyet (Sürücü A.)", 200),
        ("42 DEF 789", "Takograf Kalibrasyonu", 28),
    ]
    df = pd.DataFrame(
        [{"plaka": p, "belge": b, "bitis": bugun + timedelta(days=g)} for p, b, g in satirlar]
    )
    yol.parent.mkdir(parents=True, exist_ok=True)
    df.to_excel(yol, index=False)


def ornek_seferler_yaz(yol: Path, seed: int = 1) -> None:
    rnd = random.Random(seed)
    guzergahlar = ["Karaman-İstanbul", "Karaman-Ankara", "Karaman-İzmir", "Karaman-Mersin"]
    plakalar = ["42 ABC 123", "42 XYZ 456", "42 DEF 789"]
    satirlar = [
        {
            "tarih": date(2026, 11, 1) + timedelta(days=rnd.randint(0, 40)),
            "plaka": rnd.choice(plakalar),
            "guzergah": rnd.choice(guzergahlar),
            "ucret": rnd.randint(15000, 30000),
            "yakit_gideri": rnd.randint(8000, 18000),
            "diger_gider": rnd.randint(500, 4000),
        }
        for _ in range(40)
    ]
    yol.parent.mkdir(parents=True, exist_ok=True)
    pd.DataFrame(satirlar).to_excel(yol, index=False)


if __name__ == "__main__":
    veri = Path("data")
    ornek_belgeler_yaz(veri / "belgeler.xlsx", date.today())
    ornek_seferler_yaz(veri / "seferler.xlsx")
    print("Örnek dosyalar data/ klasörüne yazıldı.")
