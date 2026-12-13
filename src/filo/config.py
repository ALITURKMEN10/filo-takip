import os
from dataclasses import dataclass

from dotenv import load_dotenv


class ConfigHatasi(Exception):
    pass


@dataclass(frozen=True)
class SmtpAyar:
    adres: str
    sifre: str
    alici: str


def smtp_ayarlari_yukle() -> SmtpAyar:
    load_dotenv()  # çalışma dizinindeki .env dosyasını okur
    gerekli = ["GMAIL_ADRES", "GMAIL_UYGULAMA_SIFRESI", "ALICI_ADRES"]
    eksik = [k for k in gerekli if not os.environ.get(k)]
    if eksik:
        raise ConfigHatasi(f"Eksik ayar: {', '.join(eksik)} (.env dosyasına ekleyin)")
    return SmtpAyar(
        adres=os.environ["GMAIL_ADRES"],
        sifre=os.environ["GMAIL_UYGULAMA_SIFRESI"],
        alici=os.environ["ALICI_ADRES"],
    )
