# Filo Belge ve Sefer Takibi

Küçük lojistik ve filo firmaları için:

- **Belge süre takibi:** muayene, sigorta, ehliyet, SRC, takograf gibi belgelerin bitiş tarihlerini izler, süresi dolmak üzere olanları renkle gösterir.
- **E-posta uyarısı:** eşik içindeki belgeleri Gmail üzerinden bildirir. Aynı uyarı tekrar gönderilmez.
- **Sefer kârlılık raporu:** gelir, gider, kâr ve güzergâh bazında kârlılık.

## Kurulum

```bash
python -m venv .venv
source .venv/bin/activate
pip install -e ".[dev]"
```

## Örnek veri

```bash
python -m filo.ornek
```

`data/belgeler.xlsx` ve `data/seferler.xlsx` oluşturulur.

## Kullanım

```bash
pytest -q                          # testler
filo uyari data/belgeler.xlsx --dry-run   # göndermeden listele
streamlit run app/belge_panel.py   # belge paneli
streamlit run app/sefer_panel.py   # sefer kârlılık paneli
```

## E-posta ayarları

`.env.example` dosyasını `.env` olarak kopyalayıp bilgileri doldurun. Gmail için normal şifre değil, [uygulama şifresi](https://myaccount.google.com/apppasswords) gerekir. `.env` dosyası git'e eklenmez.

Gerçek gönderim:

```bash
filo uyari data/belgeler.xlsx
```

Her sabah 09:00 için cron satırı (`crontab -e` ile ekleyin):

```
0 9 * * * cd /ABSOLUTE/PATH/filo-takip && .venv/bin/filo uyari data/belgeler.xlsx >> logs/uyari.log 2>&1
```

Log klasörünü önce oluşturun: `mkdir -p logs`

## Notlar

- Gmail uygulama şifresi düz metin `.env` dosyasında tutulur. Prototip için uygundur; gerçek müşteri verisi için gizli bilgi yöneticisi kullanın.
- Belge listesi ve sefer verisi `data/` klasöründedir ve repoya eklenmez.
