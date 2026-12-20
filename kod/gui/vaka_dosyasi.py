"""Vaka Dosyası: bir vakadaki kişiler ve deliller (ekleme, listeleme, güncelleme, silme).

Sol sayfada dosyadaki kişiler, sağ sayfada delil listesi ve delil fişi durur.
Doğrulama kuralları model sınıflarındadır (Delil alt sınıfları, Supheli, Tanik);
bu ekran yalnızca hataları yakalayıp gösterir.

Kullanılan VeriTabani metotları (biçimler CLAUDE.md'deki sözleşmede):
  vaka_getir, vaka_kisileri, vaka_delilleri, kisileri_listele,
  vaka_kisi_ekle, vaka_kisi_sil, delil_ekle, delil_guncelle, delil_sil
"""
import tkinter as tk
from datetime import datetime
from tkinter import ttk

import customtkinter as ctk

from gui import efektler, onay, tema
from gui.analiz_sahnesi import AnalizSahnesi
from gui.vaka_verisi import VeriEksik, metot, vaka_oku
from modeller.kisi import Supheli, Tanik

TURLER = ("Fiziksel", "Dijital", "Tanık İfadesi")
ROLLER = ("Şüpheli", "Tanık", "Kurban")
YOK = "— yok —"
OZEL_ETIKET = {"Fiziksel": "ANALİZ TÜRÜ", "Dijital": "KAYNAK", "Tanık İfadesi": "İFADEYİ VEREN"}


class DosyaVerisi:
    """Ekranda gösterilecek satırlar. Eksik metot varsa ilgili bölüm boş kalır."""

    def __init__(self, vt, vaka_id):
        self.vaka = vaka_oku(vt, vaka_id)
        self.uyarilar = []
        self.kisiler = self._oku(vt, "vaka_kisileri", vaka_id)
        self.deliller = self._oku(vt, "vaka_delilleri", vaka_id)
        self.arsiv = {s[0]: f"{s[1]} {s[2]}" for s in self._oku(vt, "kisileri_listele")}

    def _oku(self, vt, ad, *girdi):
        try:
            return list(metot(vt, ad)(*girdi))
        except VeriEksik as hata:
            self.uyarilar.append(str(hata))
            return []


class VakaDosyasi(AnalizSahnesi):
    ekran_basligi = "VAKA DOSYASI"

    def veri_oku(self, vaka_id):
        return DosyaVerisi(self.uyg.vt, vaka_id)

    # --- widget'lar ------------------------------------------------------------
    def vaka_yuklendi(self):
        if not hasattr(self, "kisi_listesi"):
            self._widgetlari_olustur()
        self.secili_kisi = None
        self.secili_delil = None
        self.durum_metni = ""
        self.durum_rengi = tema.RENKLER["kirmizi"]
        self._kisi_formunu_bosalt()
        self._delil_formunu_doldur(None)
        self._listeleri_doldur()

    def _widgetlari_olustur(self):
        kagit = "#f3eee2"
        girdi = dict(corner_radius=3, border_width=2, fg_color="#fbf8ef", border_color="#9a8f72",
                     bg_color=kagit, text_color=tema.RENKLER["murekkep"],
                     placeholder_text_color="#b0a78f", font=(tema.DAKTILO, 13, "bold"))
        secim = dict(corner_radius=3, fg_color="#d6cba8", button_color="#b3a888", button_hover_color="#9a8f72",
                     bg_color=kagit, text_color=tema.RENKLER["murekkep"], font=(tema.DAKTILO, 13, "bold"),
                     dropdown_font=(tema.DAKTILO, 13), dropdown_fg_color=kagit,
                     dropdown_text_color=tema.RENKLER["murekkep"], dropdown_hover_color="#d6cba8",
                     dynamic_resizing=False)
        dugme = dict(corner_radius=3, font=(tema.DAKTILO, 14, "bold"), text_color="#f5eedb",
                     bg_color=tema.RENKLER["masa"])

        self.kisi_listesi_cercevesi, self.kisi_listesi = self._tablo(
            (("ad", "AD SOYAD", 190, True), ("rol", "ROL", 90, False), ("ek", "NOT", 90, False)))
        self.kisi_listesi.bind("<<TreeviewSelect>>", self._kisi_secildi)
        self.kisi_secimi = ctk.CTkOptionMenu(self.canvas, values=[YOK], **secim)
        self.rol_secimi = ctk.CTkOptionMenu(self.canvas, values=list(ROLLER), command=self._rol_degisti, **secim)
        self.kisi_ek = ctk.CTkEntry(self.canvas, **girdi)
        self.kisi_ekle_dugmesi = ctk.CTkButton(self.canvas, text="DOSYAYA EKLE", fg_color=tema.RENKLER["yesil"],
                                               hover_color="#25552e", command=self.kisi_ekle, **dugme)
        self.kisi_cikar_dugmesi = ctk.CTkButton(self.canvas, text="ÇIKAR", fg_color=tema.RENKLER["kirmizi"],
                                                hover_color=tema.RENKLER["kirmizi_hover"],
                                                command=self.kisi_cikar, **dugme)

        self.delil_listesi_cercevesi, self.delil_listesi = self._tablo(
            (("no", "NO", 45, False), ("tur", "TÜR", 145, False), ("aciklama", "AÇIKLAMA", 235, True),
             ("kisi", "KİŞİ", 130, False), ("zaman", "ZAMAN", 150, False)))
        self.delil_listesi.bind("<<TreeviewSelect>>", self._delil_secildi)
        self.tur_secimi = ctk.CTkOptionMenu(self.canvas, values=list(TURLER), command=self._tur_degisti, **secim)
        self.delil_kisisi = ctk.CTkOptionMenu(self.canvas, values=[YOK], **secim)
        self.tanik_secimi = ctk.CTkOptionMenu(self.canvas, values=[YOK], **secim)
        self.aciklama = ctk.CTkEntry(self.canvas, placeholder_text="Delilin açıklaması", **girdi)
        self.yer = ctk.CTkEntry(self.canvas, placeholder_text="Moda Sahafı", **girdi)
        self.zaman = ctk.CTkEntry(self.canvas, placeholder_text="boş = bilinmiyor", **girdi)
        self.kayit_tarihi = ctk.CTkEntry(self.canvas, placeholder_text="YYYY-AA-GG SS:DD", **girdi)
        self.ozel = ctk.CTkEntry(self.canvas, **girdi)
        self.yeni_dugmesi = ctk.CTkButton(self.canvas, text="+ YENİ FİŞ", fg_color="#5d6458",
                                          hover_color="#4a5046", command=self.yeni_fis, **dugme)
        self.kaydet_dugmesi = ctk.CTkButton(self.canvas, text="KAYDET", fg_color=tema.RENKLER["yesil"],
                                            hover_color="#25552e", command=self.delil_kaydet, **dugme)
        self.sil_dugmesi = ctk.CTkButton(self.canvas, text="DELİLİ SİL", fg_color=tema.RENKLER["kirmizi"],
                                         hover_color=tema.RENKLER["kirmizi_hover"], command=self.delil_sil, **dugme)

    def _tablo(self, sutunlar):
        cerceve = tk.Frame(self.canvas, bg="#f3eee2", highlightthickness=0)
        liste = ttk.Treeview(cerceve, columns=[s[0] for s in sutunlar], show="headings",
                             style=tema.tablo_stili_uygula(self), selectmode="browse")
        for sutun, baslik, genislik, yayil in sutunlar:
            liste.heading(sutun, text=baslik, anchor="w")
            liste.column(sutun, width=genislik, stretch=yayil, anchor="w")
        kaydirma = ctk.CTkScrollbar(cerceve, command=liste.yview, button_color="#b3a888",
                                    button_hover_color="#9a8f72", fg_color="#f3eee2")
        liste.configure(yscrollcommand=kaydirma.set)
        liste.pack(side="left", fill="both", expand=True)
        kaydirma.pack(side="right", fill="y")
        return cerceve, liste

    # --- çizim -----------------------------------------------------------------
    def analizi_ciz(self):
        c = self.canvas
        murekkep = tema.RENKLER["murekkep"]
        soluk = tema.RENKLER["soluk_murekkep"]

        def yaz(x, y, metin, boyut=11, renk=soluk):
            c.create_text(*self.P(x, y), anchor="nw", text=metin, font=self.F(boyut, True), fill=renk,
                          tags=("form",))

        def koy(widget, x, y, genislik, yukseklik=32):
            widget.configure(width=self.wpx(genislik), height=self.wpx(yukseklik))
            c.create_window(*self.P(x, y), window=widget, anchor="nw", tags=("form",))

        def tablo(cerceve, x, y, genislik, yukseklik):
            c.create_window(*self.P(x, y), window=cerceve, anchor="nw",
                            width=self.px(genislik), height=self.px(yukseklik))

        # sol sayfa: kişiler
        self.kagit(30, 46, 460, 650, ton="krem")
        yaz(50, 62, "DOSYADAKİ KİŞİLER", 16, murekkep)
        tablo(self.kisi_listesi_cercevesi, 50, 94, 390, 290)
        yaz(50, 398, "KİŞİ EKLE (ŞAHIS ARŞİVİNDEN)")
        koy(self.kisi_secimi, 50, 418, 390)
        yaz(50, 462, "ROLÜ")
        koy(self.rol_secimi, 50, 482, 170)
        rol = self.rol_secimi.get()
        yaz(240, 462, {"Şüpheli": "MOTİF", "Tanık": "GÜVENİLİRLİK (0-100)"}.get(rol, "NOT"))
        koy(self.kisi_ek, 240, 482, 200)
        koy(self.kisi_ekle_dugmesi, 50, 540, 240, 40)
        koy(self.kisi_cikar_dugmesi, 310, 540, 130, 40)

        # sağ sayfa: deliller
        self.kagit(480, 46, 1250, 650, ton="beyaz")
        yaz(500, 62, "DELİLLER", 16, murekkep)
        tablo(self.delil_listesi_cercevesi, 500, 94, 730, 230)
        baslik = "YENİ DELİL FİŞİ" if self.secili_delil is None else f"DELİL FİŞİ No. {self.secili_delil:04d}"
        yaz(500, 336, baslik, 13, tema.RENKLER["kirmizi"])
        tur = self.tur_secimi.get()
        yaz(500, 364, "TÜR")
        koy(self.tur_secimi, 500, 382, 190)
        yaz(710, 364, "İŞARET ETTİĞİ KİŞİ")
        koy(self.delil_kisisi, 710, 382, 240)
        yaz(970, 364, OZEL_ETIKET[tur])
        koy(self.tanik_secimi if tur == "Tanık İfadesi" else self.ozel, 970, 382, 260)
        yaz(500, 424, "AÇIKLAMA")
        koy(self.aciklama, 500, 442, 730)
        yaz(500, 484, "YER")
        koy(self.yer, 500, 502, 290)
        yaz(810, 484, "ZAMAN")
        koy(self.zaman, 810, 502, 200)
        yaz(1030, 484, "KAYIT TARİHİ")
        koy(self.kayit_tarihi, 1030, 502, 200)
        self.durum_ogesi = c.create_text(*self.P(500, 556), anchor="nw", width=self.px(560),
                                         text=self.durum_metni or " ".join(self.analiz.uyarilar),
                                         font=self.F(12, True), fill=self.durum_rengi, tags=("form",))
        for dugme, x, genislik in ((self.yeni_dugmesi, 480, 170), (self.kaydet_dugmesi, 670, 170),
                                   (self.sil_dugmesi, 860, 170)):
            dugme.configure(width=self.wpx(genislik), height=self.wpx(40))
            c.create_window(*self.P(x, 662), window=dugme, anchor="nw")

    def _durum(self, metin, renk=None):
        self.durum_metni = metin
        self.durum_rengi = renk or tema.RENKLER["kirmizi"]
        if hasattr(self, "durum_ogesi"):
            self.canvas.itemconfigure(self.durum_ogesi, text=metin, fill=self.durum_rengi)

    # --- listeler --------------------------------------------------------------
    def _listeleri_doldur(self):
        self.kisi_listesi.delete(*self.kisi_listesi.get_children())
        self.delil_listesi.delete(*self.delil_listesi.get_children())
        veri = self.analiz
        if veri is None:
            return
        adlar = veri.arsiv
        for kisi_id, ad, soyad, rol, motif, guvenilirlik in veri.kisiler:
            ek = motif if rol == "Şüpheli" else guvenilirlik
            self.kisi_listesi.insert("", "end", iid=str(kisi_id),
                                     values=(f"{ad} {soyad}", rol, "—" if ek is None else ek))
        for satir in veri.deliller:
            delil_id, kisi_id, tur, aciklama, _, zaman = satir[:6]
            self.delil_listesi.insert("", "end", iid=str(delil_id),
                                      values=(f"{delil_id:04d}", tur, aciklama, adlar.get(kisi_id, "—"),
                                              zaman or "—"))

        dosyadakiler = {k[0] for k in veri.kisiler}
        self._secenekleri_ayarla(self.kisi_secimi,
                                 [self._etiket(i) for i in adlar if i not in dosyadakiler] or [YOK])
        herkes = [YOK] + [self._etiket(i) for i in adlar]
        self.delil_kisisi.configure(values=herkes)
        self.tanik_secimi.configure(values=herkes)

    @staticmethod
    def _secenekleri_ayarla(menu, degerler):
        menu.configure(values=degerler)
        menu.set(degerler[0])

    def _etiket(self, kisi_id):
        if kisi_id is None or self.analiz is None or kisi_id not in self.analiz.arsiv:
            return YOK
        return f"{self.analiz.arsiv[kisi_id]} (#{kisi_id})"

    @staticmethod
    def _kimlik(etiket):
        return None if etiket == YOK else int(etiket.rsplit("#", 1)[1].rstrip(")"))

    # --- kişiler ---------------------------------------------------------------
    def _kisi_secildi(self, _olay=None):
        secim = self.kisi_listesi.selection()
        self.secili_kisi = int(secim[0]) if secim else None

    def _rol_degisti(self, _rol):
        self.yeniden_ciz()

    def _kisi_formunu_bosalt(self):
        self.kisi_ek.delete(0, "end")

    def kisi_ekle(self):
        if self.analiz is None:
            return
        kisi_id = self._kimlik(self.kisi_secimi.get())
        if kisi_id is None:
            self._hata("Eklenecek kişi yok. Önce Şahıs Arşivi'nden kayıt açın.")
            return
        rol = self.rol_secimi.get()
        ek = self.kisi_ek.get().strip()
        motif, guvenilirlik = None, None
        ad, _, soyad = self.analiz.arsiv[kisi_id].rpartition(" ")
        try:
            if rol == "Şüpheli":
                motif = Supheli(ad, soyad, motif=ek or None).motif
            elif rol == "Tanık":
                if ek and not ek.isdigit():
                    raise ValueError("Güvenilirlik 0-100 arası bir tam sayı olmalı.")
                guvenilirlik = Tanik(ad, soyad, guvenilirlik=int(ek) if ek else 50).guvenilirlik
        except ValueError as hata:
            self._hata(str(hata))
            return
        if self._vt_islemi("vaka_kisi_ekle", self.analiz.vaka.id, kisi_id, rol, motif, guvenilirlik):
            self._kisi_formunu_bosalt()
            self._tazele("Kişi dosyaya eklendi.", "EKLENDİ")

    def kisi_cikar(self):
        if self.analiz is None:
            return
        if self.secili_kisi is None:
            self._hata("Çıkarmak için listeden bir kişi seçin.")
            return
        ad = self.kisi_listesi.item(str(self.secili_kisi), "values")[0]
        if not onay.sor(self, "Dosyadan çıkar", f"{ad} bu vaka dosyasından silinsin mi?\n"
                                                "Kişi şahıs arşivinde kalır."):
            return
        if self._vt_islemi("vaka_kisi_sil", self.analiz.vaka.id, self.secili_kisi):
            self.secili_kisi = None
            self._tazele("Kişi dosyadan çıkarıldı.", "İPTAL")

    # --- deliller --------------------------------------------------------------
    def _delil_formunu_doldur(self, satir):
        if satir is None:
            self.secili_delil = None
            tur, aciklama, yer, zaman, analiz_turu, kaynak = TURLER[0], "", "", "", None, None
            kayit, kisi_id, tanik_id = datetime.now().strftime("%Y-%m-%d %H:%M"), None, None
        else:
            (self.secili_delil, kisi_id, tur, aciklama, yer, zaman, kayit,
             analiz_turu, kaynak, tanik_id) = satir
        self.tur_secimi.set(tur)
        self.delil_kisisi.set(self._etiket(kisi_id))
        self.tanik_secimi.set(self._etiket(tanik_id))
        for alan, deger in ((self.aciklama, aciklama), (self.yer, yer), (self.zaman, zaman),
                            (self.kayit_tarihi, kayit), (self.ozel, analiz_turu or kaynak)):
            alan.delete(0, "end")
            if deger:
                alan.insert(0, deger)
        self.kayitli_fis = self._fis_degerleri()

    def _fis_degerleri(self):
        return (self.tur_secimi.get(), self.delil_kisisi.get(), self.tanik_secimi.get()) + tuple(
            a.get().strip() for a in (self.aciklama, self.yer, self.zaman, self.kayit_tarihi, self.ozel))

    def kaydedilmemis(self):
        return self.analiz is not None and hasattr(self, "kayitli_fis") and self._fis_degerleri() != self.kayitli_fis

    def _delil_secildi(self, _olay=None):
        secim = self.delil_listesi.selection()
        if not secim or int(secim[0]) == self.secili_delil:
            return
        if not self.birakilabilir():
            if self.secili_delil is None:
                self.delil_listesi.selection_remove(*secim)
            else:
                self.delil_listesi.selection_set(str(self.secili_delil))
            return
        for satir in self.analiz.deliller:
            if satir[0] == int(secim[0]):
                self._delil_formunu_doldur(satir)
        self._durum("")
        self.uyg.ses.cal("kagit")
        self.yeniden_ciz()

    def _tur_degisti(self, _tur):
        self.yeniden_ciz()

    def yeni_fis(self):
        if self.analiz is None or not self.birakilabilir():
            return
        self.delil_listesi.selection_remove(*self.delil_listesi.selection())
        self._delil_formunu_doldur(None)
        self._durum("")
        self.yeniden_ciz()

    def _formdaki_delil(self):
        """Fişteki değerlerle bir Delil nesnesi kurar. Kurallar Delil sınıflarındadır."""
        try:
            from modeller.delil import DijitalDelil, FizikselDelil, TanikIfadesi
        except ImportError:
            raise VeriEksik("Delil sınıfları (modeller/delil.py) henüz yazılmadı.")
        tur = self.tur_secimi.get()
        ozel = self.ozel.get().strip() or None
        analiz_turu = ozel if tur == "Fiziksel" else None
        kaynak = ozel if tur == "Dijital" else None
        tanik_id = self._kimlik(self.tanik_secimi.get()) if tur == "Tanık İfadesi" else None
        ortak = dict(aciklama=self.aciklama.get().strip(), yer=self.yer.get().strip(),
                     kayit_tarihi=self.kayit_tarihi.get().strip(), zaman=self.zaman.get().strip() or None,
                     kisi_id=self._kimlik(self.delil_kisisi.get()), id=self.secili_delil)
        if tur == "Fiziksel":
            delil = FizikselDelil(analiz_turu=analiz_turu, **ortak)
        elif tur == "Dijital":
            delil = DijitalDelil(kaynak=kaynak, **ortak)
        else:
            delil = TanikIfadesi(tanik_id=tanik_id, **ortak)
        return tur, delil, analiz_turu, kaynak, tanik_id

    def delil_kaydet(self):
        if self.analiz is None:
            return
        try:
            tur, delil, analiz_turu, kaynak, tanik_id = self._formdaki_delil()
        except (ValueError, VeriEksik) as hata:
            self._hata(str(hata))
            return
        except TypeError as hata:
            self._hata(f"Delil sınıfının kurucusu sözleşmeye uymuyor: {hata}")
            return
        yeni = self.secili_delil is None
        if yeni:
            tamam = self._vt_islemi("delil_ekle", self.analiz.vaka.id, tur, delil, analiz_turu, kaynak, tanik_id)
        else:
            tamam = self._vt_islemi("delil_guncelle", tur, delil, analiz_turu, kaynak, tanik_id)
        if tamam:
            self._delil_formunu_doldur(None)
            self._tazele("Delil kaydedildi." if yeni else "Delil güncellendi.",
                         "KAYDEDİLDİ" if yeni else "GÜNCELLENDİ")

    def delil_sil(self):
        if self.analiz is None:
            return
        if self.secili_delil is None:
            self._hata("Silmek için listeden bir delil seçin.")
            return
        aciklama = self.delil_listesi.item(str(self.secili_delil), "values")[2]
        if not onay.sor(self, "Delili sil", f"\"{aciklama}\" delili kalıcı olarak silinsin mi?"):
            return
        if self._vt_islemi("delil_sil", self.secili_delil):
            self._delil_formunu_doldur(None)
            self._tazele("Delil silindi.", "İPTAL")

    # --- yardımcılar -----------------------------------------------------------
    def _vt_islemi(self, ad, *girdi):
        try:
            metot(self.uyg.vt, ad)(*girdi)
        except VeriEksik as hata:
            self._hata(str(hata))
            return False
        except Exception as hata:
            metin = str(hata)
            if "UNIQUE" in metin:
                metin = "Bu kişi zaten dosyada."
            elif "CHECK" in metin or "NOT NULL" in metin:
                metin = "Bilgilerden biri veri tabanı kurallarına uymuyor."
            self._hata(metin)
            return False
        return True

    def _tazele(self, mesaj, damga):
        self.analiz = self.veri_oku(self.analiz.vaka.id)
        self._listeleri_doldur()
        self.durum_metni, self.durum_rengi = mesaj, tema.RENKLER["yesil"]
        self.yeniden_ciz()
        renk = tema.RENKLER["kirmizi"] if damga == "İPTAL" else tema.RENKLER["yesil"]
        x, y = self.P(1140, 600)
        efektler.damga_bas(self.canvas, x, y, damga, renk, self.px(22), aci=-10, ses=self.uyg.ses,
                           bitince=lambda oge: self.after(1200, lambda: self.canvas.delete(oge)))

    def _hata(self, metin):
        self._durum(metin)
        efektler.titret(self.canvas, "form")
