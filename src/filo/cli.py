from __future__ import annotations

import argparse
import sys
from datetime import date
from pathlib import Path

from .bildirim import EpostaBildirici
from .config import ConfigHatasi, smtp_ayarlari_yukle
from .kaynak import VeriHatasi
from .takip import uyari_calistir


def main(argv=None) -> int:
    parser = argparse.ArgumentParser(prog="filo", description="Filo belge takibi")
    alt = parser.add_subparsers(dest="komut", required=True)

    uyari = alt.add_parser("uyari", help="Süresi yaklaşan belgeleri e-posta ile bildir")
    uyari.add_argument("kaynak", type=Path, help="Belge Excel dosyası")
    uyari.add_argument("--esik", type=int, default=30, help="Uyarı eşiği (gün)")
    uyari.add_argument("--kayit", type=Path, default=Path("data/bildirim_kayit.sqlite"))
    uyari.add_argument("--dry-run", action="store_true", help="Gönderme, sadece listele")

    args = parser.parse_args(argv)

    try:
        if args.dry_run:
            bildirici, alici = None, ""
        else:
            ayar = smtp_ayarlari_yukle()
            bildirici, alici = EpostaBildirici(ayar), ayar.alici

        ozet = uyari_calistir(
            args.kaynak,
            args.kayit,
            args.esik,
            bildirici=bildirici,
            alici=alici,
            bugun=date.today(),
            dry_run=args.dry_run,
        )
    except (VeriHatasi, ConfigHatasi, FileNotFoundError) as e:
        print(f"Hata: {e}", file=sys.stderr)
        return 1

    print(f"Kontrol edilen belge: {ozet.kontrol_edilen}")
    print(f"Eşik içindeki belge: {ozet.uyari_adayi}")
    for belge, durum in ozet.yeni_uyarilar:
        print(f"  [yeni] {belge.plaka} - {belge.belge_turu}: {durum.value}")
    for h in ozet.hatalar:
        print(f"  [uyarı] {h}")
    if args.dry_run:
        print("Dry-run: e-posta gönderilmedi.")
    elif ozet.yeni_uyarilar:
        print(f"{alici} adresine bildirim gönderildi.")
    else:
        print("Yeni uyarı yok, e-posta gönderilmedi.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
