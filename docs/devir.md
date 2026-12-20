# Devir notu

## Şu anki durum (20.12.2026)

**Teslim:** 21 Aralık 12.00, zip `S2_G12_DedektifBurosu.zip`. Sunum 22 Aralık. Üç üye Deniz'in bilgisayarında toplandı.

**Hazır:** `kisi.py`, `vaka.py`, `alibi.py`, `tarih.py`, `sorusturma.py`; `VeriTabani` (dedektif + kişi metotları);
ekranlar: Giriş, Masa, Şahıs Arşivi, Yeni Vaka, Zaman Çizelgesi, Şüphe Analizi.
Kontroller: kisi 53/53, veritabani 26/26, uygulama import ediliyor.

**Eksik:**
1. `VeriTabani` vaka metotları (Deniz): `vaka_getir`, `vaka_ekle`, `vaka_guncelle`, `vaka_sil`, `vaka_supheliler`,
   `vaka_alibileri`, `vaka_delilleri` (sözleşme CLAUDE.md'de).
2. `modeller/delil.py` (Ahmet, kendisi yazacak).
3. Vaka Dosyası + İlişki Panosu ekranları (GUI, Ahmet'in payı; delil/vaka-kişi metot adları henüz kararlaştırılmadı).
4. GUI: çıkışta onay, kaydedilmemiş değişiklikte onay, silme onaylarında "Sil/Vazgeç" (global standart) kontrol edilecek.
5. README ad-soyadlar (Haktan Yürür, Ahmet Rasim Vural) ve YZ tablosundaki fazla boş satır.
6. Teslim dosyaları: sinif_diyagrami.pdf, ekran_goruntuleri.pdf, commit_gecmisi.pdf, sunum, zip.

**Dikkat:**
- Back end'i (`modeller/**`, `veritabani.py`) YZ yazmaz; yalnızca öğretmen modu.
- Bu bilgisayarın git kimliği DeenizAcar. Arkadaşların yazdığı dosyalar onların adıyla commit edilmeli
  (kendi bilgisayarı/hesabı, yoksa `git commit --author=...`).
