"""Uygulama penceresi: ekranlar arası geçişi yönetir.

Akış: Giriş ekranı -> Masa -> (masadaki nesneye göre) ilgili ekran -> Masa ...
GUI içinde SQL veya iş mantığı yoktur; veriler VeriTabani nesnesinden (vt) istenir.
"""
import customtkinter as ctk

from gui import efektler, onay, tema
from gui.giris_ekrani import GirisEkrani
from gui.iliski_panosu import IliskiPanosu
from gui.masa import Masa
from gui.sahis_arsivi import SahisArsivi
from gui.suphe_analizi import SupheAnalizi
from gui.vaka_dosyasi import VakaDosyasi
from gui.yapim_asamasinda import YapimAsamasinda
from gui.yeni_vaka import YeniVaka
from gui.zaman_cizelgesi import ZamanCizelgesi

# Hazır olan ekranlar. Her ekran sınıfı (master, uygulama, vaka_id=None) alır.
# Burada olmayan anahtarlar için geçici "yapım aşamasında" sayfası açılır.
EKRANLAR = {
    "kisiler": SahisArsivi,
    "yeni_vaka": YeniVaka,
    "zaman_cizelgesi": ZamanCizelgesi,
    "analiz": SupheAnalizi,
    "vaka_detay": VakaDosyasi,
    "iliski_panosu": IliskiPanosu,
}

# Henüz yazılmamış ekranlar — anahtar: (ekran başlığı, ekranı hazırlayacak üye).
# Bir üye kendi ekranını yazınca yukarıdaki EKRANLAR sözlüğüne ekler.
SAYFALAR = {
    "kisiler": ("Şahıs Arşivi", "Deniz Acar"),
    "vaka_detay": ("Vaka Dosyası", "AhmetRasimVural"),
    "iliski_panosu": ("İlişki Panosu", "AhmetRasimVural"),
    "zaman_cizelgesi": ("Zaman Çizelgesi", "Xavnetex"),
    "analiz": ("Şüphe Analizi", "Xavnetex"),
    "yeni_vaka": ("Yeni Vaka Kaydı", "Xavnetex"),
}


class AnaPencere(ctk.CTk):
    def __init__(self, vt=None):
        super().__init__()
        self.vt = vt
        self.dedektif = None   # (id, ad, soyad, sicil_no) — giriş yapınca dolar
        self.ses = efektler.Ses()
        self.ekran = None

        ctk.set_appearance_mode("dark")
        self.title("Dedektif Bürosu — Vaka Yönetim Sistemi")
        self.geometry("1280x760")
        self.minsize(1000, 620)
        self.configure(fg_color=tema.RENKLER["masa"])
        self.after(0, self._tam_ekran)
        self.protocol("WM_DELETE_WINDOW", self.kapat)

        self.giris_ekrani_goster()

    def _tam_ekran(self):
        try:
            self.state("zoomed")   # Windows'ta pencereyi büyütür
        except Exception:
            pass

    def _ekran_degistir(self, yeni_ekran):
        if self.ekran is not None:
            self.ekran.destroy()
        self.ekran = yeni_ekran
        self.ekran.pack(fill="both", expand=True)

    def kapat(self):
        uyari = "Programdan çıkmak istiyor musunuz?"
        if self.ekran is not None and self.ekran.kaydedilmemis():
            uyari = "Kaydedilmemiş değişiklikler kaybolacak.\n" + uyari
        if onay.sor(self, "Çıkış", uyari, evet="Çık", hayir="Vazgeç"):
            self.destroy()

    def _ayrilabilir(self):
        return self.ekran is None or self.ekran.birakilabilir()

    def giris_ekrani_goster(self):
        self._ekran_degistir(GirisEkrani(self, self))

    def giris_yap(self, dedektif):
        self.dedektif = dedektif
        self.masaya_don()

    def cikis(self):
        if not self._ayrilabilir():
            return
        self.dedektif = None
        self.ses.cal("kagit")
        self.giris_ekrani_goster()

    def masaya_don(self):
        if not self._ayrilabilir():
            return
        self.ses.cal("kagit")
        self._ekran_degistir(Masa(self, self))

    def sayfa_ac(self, anahtar, vaka_id=None):
        if not self._ayrilabilir():
            return
        self.ses.cal("kagit")
        if anahtar in EKRANLAR:
            self._ekran_degistir(EKRANLAR[anahtar](self, self, vaka_id=vaka_id))
        else:
            baslik, sorumlu = SAYFALAR[anahtar]
            self._ekran_degistir(YapimAsamasinda(self, self, baslik, sorumlu, vaka_id))
