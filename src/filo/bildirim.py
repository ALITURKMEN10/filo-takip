from __future__ import annotations

import smtplib
import ssl
from email.message import EmailMessage

import certifi

from .config import SmtpAyar


class EpostaBildirici:
    def __init__(self, ayar: SmtpAyar) -> None:
        self.ayar = ayar

    def gonder(self, alici: str, konu: str, metin: str) -> None:
        msg = EmailMessage()
        msg["Subject"] = konu
        msg["From"] = self.ayar.adres
        msg["To"] = alici
        msg.set_content(metin)

        # certifi sertifikalarını kullan: macOS'taki Python'da sistem sertifikaları eksik olabiliyor
        context = ssl.create_default_context(cafile=certifi.where())
        with smtplib.SMTP_SSL("smtp.gmail.com", 465, context=context, timeout=30) as smtp:
            smtp.login(self.ayar.adres, self.ayar.sifre)
            smtp.send_message(msg)