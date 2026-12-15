"""Vaka ekranlarının ortak veri hazırlığı.

VeriTabani'ndan gelen satırları model nesnelerine (Vaka, Supheli, Alibi, Delil)
çevirir ve bir Sorusturma kurar. Burada SQL ve iş mantığı yoktur: hesapların
hepsi model sınıflarındadır, bu modül yalnızca nesneleri bir araya getirir.

Kullanılan VeriTabani metotları (satır biçimleri CLAUDE.md'deki sözleşmede):
  dedektif_vakalari(dedektif_id) -> [(vaka_id, baslik, durum, olay_baslangic), ...]
  vaka_getir(vaka_id)            -> (id, baslik, aciklama, olay_yeri, olay_baslangic,
                                     olay_bitis, durum, dedektif_id, fail_id) veya None
  vaka_supheliler(vaka_id)       -> [(kisi_id, ad, soyad, motif), ...]
  vaka_alibileri(vaka_id)        -> [(kisi_id, yer, baslangic, bitis, aciklama, id), ...]
  vaka_delilleri(vaka_id)        -> [(id, kisi_id, tur, aciklama, yer, zaman, kayit_tarihi,
                                      analiz_turu, kaynak, tanik_id), ...]
  kisileri_listele()             -> [(id, ad, soyad, ...), ...]
"""
from modeller.alibi import Alibi
from modeller.kisi import Supheli
from modeller.sorusturma import Sorusturma
from modeller.vaka import Vaka


class VeriEksik(Exception):
    """Ekranın ihtiyaç duyduğu bağlantı, metot ya da sınıf henüz yok."""


def metot(vt, ad):
    """vt'den bir metodu alır; yoksa anlaşılır bir VeriEksik hatası fırlatır."""
    if vt is None:
        raise VeriEksik("Veri tabanı bağlı değil.")
    if not hasattr(vt, ad):
        raise VeriEksik(f"VeriTabani.{ad}() metodu henüz yazılmadı.")
    return getattr(vt, ad)


def dedektif_vakalari(uygulama):
    """Giriş yapan dedektifin vakaları. Giriş yoksa boş liste."""
    if uygulama.dedektif is None:
        raise VeriEksik("Giriş yapılmadığı için vaka listesi yok.")
    return list(metot(uygulama.vt, "dedektif_vakalari")(uygulama.dedektif[0]))


def vaka_nesnesi(satir):
    """vaka_getir() satırından Vaka nesnesi kurar."""
    vaka_id, baslik, aciklama, olay_yeri, baslangic, bitis, durum, dedektif_id, fail_id = satir
    return Vaka(baslik, olay_yeri, baslangic, bitis, dedektif_id, aciklama, durum, fail_id, vaka_id)


def vaka_oku(vt, vaka_id):
    satir = metot(vt, "vaka_getir")(vaka_id)
    if satir is None:
        raise VeriEksik(f"{vaka_id} numaralı vaka bulunamadı.")
    return vaka_nesnesi(satir)


def delil_nesneleri(satirlar):
    """vaka_delilleri() satırlarını Delil alt sınıflarına çevirir.

    Kurucular anahtar sözcüklerle çağrılır; parametre adları tablo sütun
    adlarıyla aynıdır (aciklama, yer, kayit_tarihi, zaman, kisi_id, id ve
    türe özgü analiz_turu / kaynak / tanik_id).
    """
    try:
        from modeller.delil import DijitalDelil, FizikselDelil, TanikIfadesi
    except ImportError:
        raise VeriEksik("Delil sınıfları (modeller/delil.py) henüz yok; deliller hesaba katılmadı.")

    deliller = []
    for delil_id, kisi_id, tur, aciklama, yer, zaman, kayit_tarihi, analiz_turu, kaynak, tanik_id in satirlar:
        ortak = dict(aciklama=aciklama, yer=yer, kayit_tarihi=kayit_tarihi, zaman=zaman,
                     kisi_id=kisi_id, id=delil_id)
        try:
            if tur == "Fiziksel":
                deliller.append(FizikselDelil(analiz_turu=analiz_turu, **ortak))
            elif tur == "Dijital":
                deliller.append(DijitalDelil(kaynak=kaynak, **ortak))
            else:
                deliller.append(TanikIfadesi(tanik_id=tanik_id, **ortak))
        except TypeError as hata:
            raise VeriEksik(f"Delil sınıflarının kurucusu sözleşmeye uymuyor: {hata}")
    return deliller


class VakaAnalizi:
    """Bir vakanın ekranlarda gösterilecek her şeyi: nesneler ve hesap sonuçları."""

    def __init__(self, vt, vaka_id):
        self.uyari = ""
        self.vaka = vaka_oku(vt, vaka_id)

        self.supheliler = []
        for kisi_id, ad, soyad, motif in metot(vt, "vaka_supheliler")(vaka_id):
            self.supheliler.append(Supheli(ad, soyad, id=kisi_id, motif=motif))

        self.alibiler = []
        for kisi_id, yer, baslangic, bitis, aciklama, alibi_id in metot(vt, "vaka_alibileri")(vaka_id):
            self.alibiler.append(Alibi(kisi_id, yer, baslangic, bitis, aciklama, alibi_id))

        try:
            self.deliller = delil_nesneleri(metot(vt, "vaka_delilleri")(vaka_id))
        except VeriEksik as hata:
            self.deliller = []
            self.uyari = str(hata)

        # kişi adları: önce arşivden, olmazsa yalnızca şüphelilerden
        self.adlar = {}
        try:
            for satir in metot(vt, "kisileri_listele")():
                self.adlar[satir[0]] = f"{satir[1]} {satir[2]}"
        except VeriEksik:
            pass
        for supheli in self.supheliler:
            self.adlar[supheli.id] = f"{supheli.ad} {supheli.soyad}"

        # hesaplar bir kez yapılır; model ValueError fırlatırsa çağıran ekran yakalar
        self.sorusturma = Sorusturma(self.vaka, self.supheliler, self.deliller, self.alibiler)
        self.siralama = self.sorusturma.siralama()
        self.celiskiler = {}
        self.detaylar = {}
        for supheli, _ in self.siralama:
            self.celiskiler[supheli.id] = self.sorusturma.alibi_celiskileri(supheli.id)
            self.detaylar[supheli.id] = self.sorusturma.puan_detayi(supheli.id)
        self.cizelge = self.sorusturma.zaman_cizelgesi()

    def ad(self, kisi_id):
        if kisi_id is None:
            return "Eşleşmemiş"
        return self.adlar.get(kisi_id, f"Kişi {kisi_id}")
