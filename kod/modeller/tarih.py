"""Vaka ve Alibi sınıflarının ortak kullandığı tarih fonksiyonu."""

from datetime import datetime

TARIH_BICIMI = "%Y-%m-%d %H:%M"


def tarih_coz(metin, alan):
    """'YYYY-MM-DD HH:MM' metnini datetime'a çevirir. Olmazsa ValueError fırlatır."""
    if not isinstance(metin, str):
        raise ValueError(alan + " 'YYYY-MM-DD HH:MM' biçiminde bir metin olmalı.")
    metin = metin.strip()
    try:
        tarih = datetime.strptime(metin, TARIH_BICIMI)
    except ValueError:
        raise ValueError(alan + " 'YYYY-MM-DD HH:MM' biçiminde olmalı: " + metin)
    # strptime '2026-3-4 9:5' gibi sıfırsız biçimleri de kabul eder. Metin
    # karşılaştırması bozulmasın diye geri biçimlendirip aynı çıkmasını isteriz.
    if tarih.strftime(TARIH_BICIMI) != metin:
        raise ValueError(alan + " 'YYYY-MM-DD HH:MM' biçiminde olmalı: " + metin)
    return tarih
