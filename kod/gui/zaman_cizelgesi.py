"""Zaman Çizelgesi: bir vakadaki alibileri ve delilleri teleks şeridi üzerinde gösterir.

Her kişi bir şerittir: alibisi mavi çubuk, kişiyi bir yerde gösteren deliller
işarettir (■ fiziksel, ● dijital, ▲ tanık ifadesi). Olay aralığı kırmızı taranır.
Alibiyle çelişen deliller kırmızı halkayla işaretlenir; çelişkiyi Sorusturma
sınıfı bulur, bu ekran yalnızca çizer. Alttaki döküm Sorusturma.zaman_cizelgesi()
sonucudur.
"""
import tkinter as tk
from datetime import datetime, timedelta
from tkinter import ttk

import customtkinter as ctk

from gui import tema
from gui.analiz_sahnesi import AnalizSahnesi

BICIM = "%Y-%m-%d %H:%M"
ADIMLAR_DK = (15, 30, 60, 120, 180, 360, 720, 1440, 2880, 10080)

# grafik alanı (tasarım koordinatları)
GX1, GX2 = 236, 1222
GY1, GY2 = 118, 418

KAYIT_ADLARI = {"delil": "DELİL", "alibi_baslangic": "ALİBİ BAŞI", "alibi_bitis": "ALİBİ SONU"}
DELIL_ADLARI = {"FizikselDelil": "Fiziksel delil", "DijitalDelil": "Dijital delil",
                "TanikIfadesi": "Tanık ifadesi"}


def zaman(metin):
    return datetime.strptime(metin, BICIM)


class ZamanCizelgesi(AnalizSahnesi):
    ekran_basligi = "ZAMAN ÇİZELGESİ"

    def __init__(self, master, uygulama, vaka_id=None):
        super().__init__(master, uygulama, vaka_id)
        self._dokum_olustur()
        self._dokumu_doldur()

    # --- döküm tablosu ---------------------------------------------------------
    def _dokum_olustur(self):
        kagit = "#f3eee2"
        self.dokum_cercevesi = tk.Frame(self.canvas, bg=kagit, highlightthickness=0)
        stil = tema.tablo_stili_uygula(self)
        self.dokum = ttk.Treeview(self.dokum_cercevesi, columns=("zaman", "kisi", "kayit", "aciklama"),
                                  show="headings", style=stil, selectmode="none")
        for sutun, baslik, genislik, yayil in (("zaman", "ZAMAN", 170, False), ("kisi", "KİŞİ", 190, False),
                                                ("kayit", "KAYIT", 130, False),
                                                ("aciklama", "AÇIKLAMA", 400, True)):
            self.dokum.heading(sutun, text=baslik, anchor="w")
            self.dokum.column(sutun, width=genislik, stretch=yayil, anchor="w")
        self.dokum.tag_configure("cift", background="#e4dcc4")
        self.dokum.tag_configure("celiski", foreground=tema.RENKLER["kirmizi"])
        kaydirma = ctk.CTkScrollbar(self.dokum_cercevesi, command=self.dokum.yview,
                                    button_color="#b3a888", button_hover_color="#9a8f72", fg_color=kagit)
        self.dokum.configure(yscrollcommand=kaydirma.set)
        self.dokum.pack(side="left", fill="both", expand=True)
        kaydirma.pack(side="right", fill="y")

    def vaka_yuklendi(self):
        self._dokumu_doldur()

    def _celiskili_deliller(self):
        """Alibiyle çelişen delil nesneleri ve alibiler (Sorusturma'nın bulduğu)."""
        deliller, alibiler = [], []
        for ciftler in self.analiz.celiskiler.values():
            for alibi, delil in ciftler:
                deliller.append(delil)
                alibiler.append(alibi)
        return deliller, alibiler

    def _dokumu_doldur(self):
        if not hasattr(self, "dokum"):
            return
        self.dokum.delete(*self.dokum.get_children())
        if self.analiz is None:
            return
        celiskili = [(d.kisi_id, d.zaman) for d in self._celiskili_deliller()[0]]
        for sira, (an, tur, kisi_id, aciklama) in enumerate(self.analiz.cizelge):
            etiketler = ["cift"] if sira % 2 else []
            if tur == "delil" and (kisi_id, an) in celiskili:
                etiketler.append("celiski")
                aciklama = "ÇELİŞKİ ▸ " + aciklama
            self.dokum.insert("", "end", tags=etiketler,
                              values=(an, self.analiz.ad(kisi_id), KAYIT_ADLARI.get(tur, tur), aciklama))

    # --- çizim -----------------------------------------------------------------
    def analizi_ciz(self):
        c = self.canvas
        murekkep = tema.RENKLER["murekkep"]
        soluk = tema.RENKLER["soluk_murekkep"]

        # teleks şeridi
        self.kagit(30, 44, 1250, 456)
        for x in range(42, 1246, 18):
            for y in (52, 448):
                c.create_oval(*self.K(x - 2.5, y - 2.5, x + 2.5, y + 2.5), fill="#8a8370", outline="")
        c.create_text(*self.P(50, 72), anchor="w", text="TELEKS  ▸  OLAY VE ALİBİ ZAMAN ÇİZELGESİ",
                      font=self.F(14, True), fill=murekkep)
        if self.analiz.uyari:
            c.create_text(*self.P(1228, 72), anchor="e", text="⚠ " + self.analiz.uyari, width=self.px(560),
                          font=self.F(10, True), fill=tema.RENKLER["kirmizi"])

        seritler = self._seritler()
        bas, bit = self._zaman_araligi()
        if not seritler or bas is None:
            c.create_text(*self.P(640, 260), text="Bu vakada zamanı belli alibi ya da delil yok.",
                          font=self.F(14), fill=soluk)
        else:
            yukseklik = min(80, (GY2 - GY1) / len(seritler))
            self._eksen_ciz(bas, bit, GY1 + yukseklik * len(seritler))
            self._olay_araligi_ciz(bas, bit, GY1 + yukseklik * len(seritler))
            self._seritleri_ciz(seritler, yukseklik, bas, bit)
        self._lejant_ciz()

        # döküm
        self.kagit(30, 474, 1250, 704, ton="beyaz")
        c.create_text(*self.P(50, 494), anchor="w", text="TELEKS DÖKÜMÜ", font=self.F(13, True), fill=murekkep)
        c.create_text(*self.P(1228, 494), anchor="e", text=f"{len(self.analiz.cizelge)} KAYIT",
                      font=self.F(11), fill=soluk)
        c.create_window(*self.P(50, 510), window=self.dokum_cercevesi, anchor="nw",
                        width=self.px(1180), height=self.px(182))

    def _seritler(self):
        """Çizilecek kişiler: önce şüpheliler (şüphe sırasıyla), sonra kalanlar."""
        kisiler = [supheli.id for supheli, _ in self.analiz.siralama]
        for alibi in self.analiz.alibiler:
            if alibi.kisi_id not in kisiler:
                kisiler.append(alibi.kisi_id)
        for delil in self.analiz.deliller:
            # zamanı bilinmeyen delil şeritte bir noktaya konamaz
            if delil.zaman is not None and delil.kisi_id not in kisiler:
                kisiler.append(delil.kisi_id)
        return kisiler

    def _zaman_araligi(self):
        anlar = [zaman(self.analiz.vaka.olay_baslangic), zaman(self.analiz.vaka.olay_bitis)]
        for alibi in self.analiz.alibiler:
            anlar += [zaman(alibi.baslangic), zaman(alibi.bitis)]
        for delil in self.analiz.deliller:
            if delil.zaman is not None:
                anlar.append(zaman(delil.zaman))
        bas, bit = min(anlar), max(anlar)
        pay = max(timedelta(minutes=20), (bit - bas) * 0.04)
        return bas - pay, bit + pay

    def _x(self, an, bas, bit):
        oran = (an - bas) / (bit - bas)
        return GX1 + oran * (GX2 - GX1)

    def _eksen_ciz(self, bas, bit, alt):
        c = self.canvas
        aralik_dk = (bit - bas).total_seconds() / 60
        adim = ADIMLAR_DK[-1]
        for aday in ADIMLAR_DK:
            if aralik_dk / aday <= 10:
                adim = aday
                break
        gece = bas.replace(hour=0, minute=0)
        isaret = gece + timedelta(minutes=adim * (int((bas - gece).total_seconds() / 60) // adim + 1))
        bicim = "%H:%M" if aralik_dk <= 24 * 60 else "%d.%m %H:%M"

        c.create_line(*self.K(GX1, GY1 - 10, GX2, GY1 - 10), fill=tema.RENKLER["murekkep"], width=self.px(1.5))
        while isaret < bit:
            x = self._x(isaret, bas, bit)
            c.create_line(*self.K(x, GY1 - 15, x, GY1 - 5), fill=tema.RENKLER["murekkep"])
            c.create_line(*self.K(x, GY1, x, alt), fill="#d4cab0", dash=(2, 4))
            c.create_text(*self.P(x, GY1 - 22), text=isaret.strftime(bicim), font=self.F(9),
                          fill=tema.RENKLER["soluk_murekkep"])
            isaret += timedelta(minutes=adim)

    def _olay_araligi_ciz(self, bas, bit, alt):
        c, vaka = self.canvas, self.analiz.vaka
        x1 = self._x(zaman(vaka.olay_baslangic), bas, bit)
        x2 = max(x1 + 2, self._x(zaman(vaka.olay_bitis), bas, bit))
        c.create_rectangle(*self.K(x1, GY1, x2, alt), fill="#c9837a", outline="", stipple="gray25")
        c.create_line(*self.K(x1, GY1, x1, alt), fill=tema.RENKLER["kirmizi"], width=self.px(1.5))
        c.create_line(*self.K(x2, GY1, x2, alt), fill=tema.RENKLER["kirmizi"], width=self.px(1.5))
        c.create_text(*self.P((x1 + x2) / 2, GY1 + 8), text="OLAY", font=self.F(9, True),
                      fill=tema.RENKLER["kirmizi"])

    def _seritleri_ciz(self, kisiler, yukseklik, bas, bit):
        c = self.canvas
        murekkep = tema.RENKLER["murekkep"]
        celiskili_deliller, celiskili_alibiler = self._celiskili_deliller()

        for sira, kisi_id in enumerate(kisiler):
            y1 = GY1 + sira * yukseklik
            orta = y1 + yukseklik / 2
            if sira % 2:
                c.create_rectangle(*self.K(50, y1, GX2, y1 + yukseklik), fill="#e3d9bd", outline="")
            c.create_line(*self.K(50, y1 + yukseklik, GX2, y1 + yukseklik), fill="#cfc4a5")

            zamansiz = 0
            for delil in self.analiz.deliller:
                if delil.kisi_id == kisi_id and delil.zaman is None:
                    zamansiz += 1
            c.create_text(*self.P(56, orta - (6 if zamansiz else 0)), anchor="w", width=self.px(170),
                          text=self.analiz.ad(kisi_id).upper(), font=self.F(11, True), fill=murekkep)
            if zamansiz:
                c.create_text(*self.P(56, orta + 10), anchor="w", text=f"+{zamansiz} zamansız delil",
                              font=self.F(9), fill=tema.RENKLER["soluk_murekkep"])

            for alibi in self.analiz.alibiler:
                if alibi.kisi_id == kisi_id:
                    self._alibi_ciz(alibi, orta, yukseklik, bas, bit, alibi in celiskili_alibiler)
            for delil in self.analiz.deliller:
                if delil.kisi_id == kisi_id and delil.zaman is not None:
                    self._delil_ciz(delil, orta, yukseklik, bas, bit, delil in celiskili_deliller)

    def _alibi_ciz(self, alibi, orta, yukseklik, bas, bit, celiskili):
        c = self.canvas
        x1 = self._x(zaman(alibi.baslangic), bas, bit)
        x2 = self._x(zaman(alibi.bitis), bas, bit)
        yari = min(9, yukseklik * 0.2)
        tag = f"alibi{id(alibi)}"
        c.create_rectangle(*self.K(x1, orta - yari, x2, orta + yari), fill="#4a6a8a",
                           outline=tema.RENKLER["kirmizi"] if celiskili else "#2c4560",
                           width=self.px(2) if celiskili else 1, dash=(4, 2) if celiskili else (), tags=tag)
        c.create_text(*self.P(x1 + 4, orta - yari - 7), anchor="w", text=alibi.yer, font=self.F(9, True),
                      fill="#2c4560", tags=tag)
        ipucu = f"Alibi ({self.analiz.ad(alibi.kisi_id)}): {alibi.yer}, {alibi.baslangic} – {alibi.bitis}"
        if alibi.aciklama:
            ipucu += f" · {alibi.aciklama}"
        self._ipucu_bagla(tag, ipucu)

    def _delil_ciz(self, delil, orta, yukseklik, bas, bit, celiskili):
        c = self.canvas
        x = self._x(zaman(delil.zaman), bas, bit)
        r = min(7, yukseklik * 0.16)
        renk = tema.RENKLER["kirmizi"] if celiskili else tema.RENKLER["murekkep"]
        tur = type(delil).__name__
        tag = f"delil{id(delil)}"
        if celiskili:
            c.create_oval(*self.K(x - r - 5, orta - r - 5, x + r + 5, orta + r + 5),
                          outline=tema.RENKLER["kirmizi"], width=self.px(2), tags=tag)
        if tur == "FizikselDelil":
            c.create_rectangle(*self.K(x - r, orta - r, x + r, orta + r), fill=renk, outline="", tags=tag)
        elif tur == "TanikIfadesi":
            c.create_polygon(*self.K(x, orta - r - 1, x + r + 1, orta + r, x - r - 1, orta + r),
                             fill=renk, outline="", tags=tag)
        else:
            c.create_oval(*self.K(x - r, orta - r, x + r, orta + r), fill=renk, outline="", tags=tag)

        ipucu = f"{DELIL_ADLARI.get(tur, tur)}: {delil.yer}, {delil.zaman}"
        if getattr(delil, "aciklama", None):
            ipucu += f" · {delil.aciklama}"
        if celiskili:
            ipucu = "ÇELİŞKİ ▸ " + ipucu
        self._ipucu_bagla(tag, ipucu)

    def _ipucu_bagla(self, tag, metin):
        c = self.canvas
        c.tag_bind(tag, "<Enter>", lambda _: (self.ipucu_goster(metin), c.configure(cursor="hand2")))
        c.tag_bind(tag, "<Leave>", lambda _: (self.ipucu_goster(None), c.configure(cursor="")))

    def _lejant_ciz(self):
        c = self.canvas
        y = 436
        x = 236
        renk = tema.RENKLER["murekkep"]
        c.create_rectangle(*self.K(x, y - 5, x + 26, y + 5), fill="#4a6a8a", outline="#2c4560")
        c.create_text(*self.P(x + 32, y), anchor="w", text="alibi", font=self.F(10), fill=renk)
        x += 92
        c.create_rectangle(*self.K(x - 5, y - 5, x + 5, y + 5), fill=renk, outline="")
        c.create_text(*self.P(x + 10, y), anchor="w", text="fiziksel", font=self.F(10), fill=renk)
        x += 100
        c.create_oval(*self.K(x - 5, y - 5, x + 5, y + 5), fill=renk, outline="")
        c.create_text(*self.P(x + 10, y), anchor="w", text="dijital", font=self.F(10), fill=renk)
        x += 92
        c.create_polygon(*self.K(x, y - 6, x + 6, y + 5, x - 6, y + 5), fill=renk, outline="")
        c.create_text(*self.P(x + 10, y), anchor="w", text="tanık ifadesi", font=self.F(10), fill=renk)
        x += 140
        c.create_oval(*self.K(x - 8, y - 8, x + 8, y + 8), outline=tema.RENKLER["kirmizi"], width=self.px(2))
        c.create_text(*self.P(x + 14, y), anchor="w", text="alibiyle çelişiyor", font=self.F(10),
                      fill=tema.RENKLER["kirmizi"])
        x += 176
        c.create_rectangle(*self.K(x - 6, y - 6, x + 20, y + 6), fill="#c9837a", outline="", stipple="gray25")
        c.create_text(*self.P(x + 26, y), anchor="w", text="olay aralığı", font=self.F(10), fill=renk)
        c.create_text(*self.P(1222, y), anchor="e", text="ayrıntı için işaretin üzerine gelin",
                      font=self.F(9), fill=tema.RENKLER["soluk_murekkep"])
