"""Şüphe Analizi: şüphelileri delillere göre sıralar, seçilenin analiz raporunu yazar.

Solda dedektifin not defterinde şüphe sıralaması, sağda daktiloyla yazılan
analiz raporu durur. Puanlar, puan dökümü ve alibi çelişkileri Sorusturma
sınıfından gelir; bu ekran yalnızca gösterir. Dedektif bir şüpheliyi fail
olarak işaretleyince Vaka.coz() çağrılır ve vaka güncellenir.

Kullanılan VeriTabani metotları: vaka_yukle için vaka_verisi.py'deki liste
ve vaka_guncelle(vaka).
"""
from tkinter import messagebox

import customtkinter as ctk

from gui import dokular, efektler, tema
from gui import onay
from gui.analiz_sahnesi import AnalizSahnesi
from gui.vaka_verisi import VeriEksik, metot

SATIR_Y, SATIR_H = 118, 66
EN_FAZLA_SATIR = 8
MASA_YESIL = "#9fd3a6"     # koyu masa üzerinde okunur başarı rengi
MASA_KIRMIZI = "#e8877c"   # koyu masa üzerinde okunur hata rengi


def kisalt(metin, uzunluk):
    if metin is None:
        return ""
    return metin if len(metin) <= uzunluk else metin[:uzunluk - 1] + "…"


class SupheAnalizi(AnalizSahnesi):
    ekran_basligi = "ŞÜPHE ANALİZİ"

    def __init__(self, master, uygulama, vaka_id=None):
        # secili_id, taban sınıfın kurucusundaki vaka_yuklendi() çağrısıyla dolar
        super().__init__(master, uygulama, vaka_id)
        self.yazilanlar = set()    # daktilo animasyonu yapılmış (vaka_id, kisi_id) çiftleri
        self.yazim_no = 0          # yarıda kalan eski animasyonun damgası basılmasın diye
        self.durum_metni = ""
        self.durum_rengi = MASA_KIRMIZI

        self.fail_dugmesi = ctk.CTkButton(
            self.canvas, text="FAİL OLARAK İŞARETLE", command=self.fail_isaretle, corner_radius=3,
            font=(tema.DAKTILO, 15, "bold"), text_color="#f5eedb", fg_color=tema.RENKLER["kirmizi"],
            hover_color=tema.RENKLER["kirmizi_hover"], text_color_disabled="#c9a9a5",
            bg_color=tema.RENKLER["masa"])

    def vaka_yuklendi(self):
        self.secili_id = None
        if self.analiz is not None and self.analiz.siralama:
            self.secili_id = self.analiz.siralama[0][0].id

    # --- çizim -----------------------------------------------------------------
    def analizi_ciz(self):
        self._defter_ciz()
        self._rapor_ciz()
        self._alt_kisim_ciz()

    def _defter_ciz(self):
        c = self.canvas
        mavi = tema.RENKLER["mavi_murekkep"]
        self.kagit(30, 44, 520, 704, ton="beyaz")
        for y in range(104, 700, 22):
            c.create_line(*self.K(30, y, 520, y), fill="#c9d6e3")
        c.create_line(*self.K(70, 44, 70, 704), fill="#d98c8c")
        for y in range(64, 700, 44):
            c.create_oval(*self.K(20, y - 6, 40, y + 6), outline="#555a52", width=self.px(2))
        c.create_text(*self.P(82, 76), anchor="w", text="Şüpheliler — kim, ne kadar?",
                      font=self.F(16, True, tema.EL_YAZISI), fill=mavi)

        if self.analiz.uyari:
            c.create_text(*self.P(82, 100), anchor="w", width=self.px(420), text="⚠ " + self.analiz.uyari,
                          font=self.F(9, True), fill=tema.RENKLER["kirmizi"])

        if not self.analiz.siralama:
            c.create_text(*self.P(275, 300), text="Bu vakaya bağlı şüpheli yok.", font=self.F(13),
                          fill=tema.RENKLER["soluk_murekkep"])
            return

        for sira, (supheli, puan) in enumerate(self.analiz.siralama[:EN_FAZLA_SATIR]):
            self._satir_ciz(sira, supheli, puan)
        kalan = len(self.analiz.siralama) - EN_FAZLA_SATIR
        if kalan > 0:
            c.create_text(*self.P(496, 690), anchor="e", text=f"+ {kalan} şüpheli daha",
                          font=self.F(10, True), fill=tema.RENKLER["soluk_murekkep"])

    def _satir_ciz(self, sira, supheli, puan):
        c = self.canvas
        mavi = tema.RENKLER["mavi_murekkep"]
        kirmizi = tema.RENKLER["kirmizi"]
        y = SATIR_Y + sira * SATIR_H
        t = f"satir{supheli.id}"
        secili = supheli.id == self.secili_id

        if secili:
            c.create_rectangle(*self.K(72, y, 508, y + SATIR_H - 6), fill="#f1e3a6", outline="", tags=t)
        c.create_text(*self.P(82, y + 20), anchor="w", text=f"{sira + 1}.", font=self.F(20, True, tema.EL_YAZISI),
                      fill=mavi, tags=t)
        c.create_text(*self.P(118, y + 16), anchor="w", text=f"{supheli.ad} {supheli.soyad}",
                      font=self.F(14, True), fill=tema.RENKLER["murekkep"], tags=t)
        motif = kisalt(supheli.motif, 40) if supheli.motifi_var_mi() else "motif bilinmiyor"
        c.create_text(*self.P(118, y + 40), anchor="w", text=motif, font=self.F(10),
                      fill=tema.RENKLER["soluk_murekkep"], tags=t)

        # puan çubuğu: el çizimi bir kutu, içi kırmızı mürekkeple dolar
        x1, x2 = 380, 470
        c.create_rectangle(*self.K(x1, y + 10, x2, y + 24), outline=mavi, width=self.px(1.5), tags=t)
        if puan > 0:
            c.create_rectangle(*self.K(x1 + 2, y + 12, x1 + 2 + (x2 - x1 - 4) * puan / 100, y + 22),
                               fill=kirmizi, outline="", tags=t)
        c.create_text(*self.P(500, y + 17), anchor="e", text=str(puan), font=self.F(15, True),
                      fill=kirmizi if puan >= 50 else tema.RENKLER["murekkep"], tags=t)
        if self.analiz.celiskiler.get(supheli.id):
            c.create_rectangle(*self.K(392, y + 32, 500, y + 50), outline=kirmizi, width=self.px(1.5), tags=t)
            c.create_text(*self.P(446, y + 41), text="ÇELİŞKİ", font=self.F(10, True), fill=kirmizi, tags=t)

        self.tiklanabilir(t, 72, y, 508, y + SATIR_H - 6, f"{supheli.ad} {supheli.soyad}: raporu aç",
                          lambda k=supheli.id: self._sec(k), kaldir=False)

    def _secili(self):
        for supheli, puan in self.analiz.siralama:
            if supheli.id == self.secili_id:
                return supheli, puan
        return None, 0

    def _rapor_metni(self, supheli, puan):
        vaka = self.analiz.vaka
        satirlar = [f"KONU  : VAKA {vaka.id:04d} · {vaka.baslik}",
                    f"ŞAHIS : {supheli.ad} {supheli.soyad}".upper(),
                    f"MOTİF : {supheli.motif if supheli.motifi_var_mi() else 'Bilinmiyor.'}",
                    "",
                    "PUAN DÖKÜMÜ"]
        for aciklama, deger in self.analiz.detaylar[supheli.id]:
            isaret = "+" if deger >= 0 else "−"
            satirlar.append(f"  {isaret}{abs(deger):5.1f}  {aciklama}")
        satirlar.append(f"  {'':-<8}")
        satirlar.append(f"  ŞÜPHE PUANI: {puan} / 100")
        satirlar.append("")
        satirlar.append("ALİBİ KONTROLÜ")
        ciftler = self.analiz.celiskiler[supheli.id]
        alibileri = self.analiz.sorusturma.kisinin_alibileri(supheli.id)
        if not alibileri:
            satirlar.append("  Şahıs alibi beyan etmedi.")
        elif not ciftler:
            satirlar.append("  Beyan edilen alibiyle çelişen delil bulunmadı.")
        for alibi, delil in ciftler:
            satirlar.append(f"  ✗ Alibi: {alibi.yer}, {alibi.baslangic[11:]}–{alibi.bitis[11:]}")
            satirlar.append(f"    Delil: {type(delil).__name__}, {delil.yer}, {delil.zaman}")
        return "\n".join(satirlar)

    def _rapor_ciz(self):
        c = self.canvas
        murekkep = tema.RENKLER["murekkep"]
        self.kagit(550, 44, 1250, 616, tags=("rapor",))
        c.create_text(*self.P(574, 72), anchor="w", text="ŞÜPHE ANALİZ RAPORU", font=self.F(18, True),
                      fill=murekkep, tags=("rapor",))
        c.create_text(*self.P(574, 96), anchor="w", text="GİZLİDİR  ·  YALNIZCA SORUMLU DEDEKTİF OKUYABİLİR",
                      font=self.F(10), fill=tema.RENKLER["soluk_murekkep"], tags=("rapor",))
        c.create_line(*self.K(574, 112, 1226, 112), fill=murekkep, width=self.px(2), tags=("rapor",))

        supheli, puan = self._secili()
        if supheli is None:
            c.create_text(*self.P(900, 330), text="Rapor için soldan bir şüpheli seçin.", font=self.F(13),
                          fill=tema.RENKLER["soluk_murekkep"], tags=("rapor",))
            return
        c.create_text(*self.P(1226, 72), anchor="e", text=f"No. {self.analiz.vaka.id:04d}-{supheli.id}",
                      font=self.F(14, True), fill=tema.RENKLER["kirmizi"], tags=("rapor",))

        metin = self._rapor_metni(supheli, puan)
        yazi = c.create_text(*self.P(574, 126), anchor="nw", text="", width=self.px(640),
                             font=self.F(12), fill=murekkep, tags=("rapor",))
        anahtar = (self.analiz.vaka.id, supheli.id)
        self.yazim_no += 1
        if anahtar in self.yazilanlar:
            c.itemconfigure(yazi, text=metin)
            self._rapor_damgasi(animasyonlu=False)
        else:
            self.yazilanlar.add(anahtar)
            efektler.daktilo_yaz(c, yazi, metin, hiz=12, ses=self.uyg.ses, parca=4,
                                 bitince=lambda no=self.yazim_no: self._yazim_bitti(no))

    def _yazim_bitti(self, no):
        # ekran bu arada yeniden çizildiyse bu animasyonun öğesi silinmiştir
        if no == self.yazim_no:
            self._rapor_damgasi()

    def _rapor_damgasi(self, animasyonlu=True):
        supheli, _ = self._secili()
        if supheli is None:
            return
        vaka = self.analiz.vaka
        if vaka.durum == "Çözüldü" and vaka.fail_id == supheli.id:
            metin, renk = "FAİL", tema.RENKLER["kirmizi"]
        elif self.analiz.celiskiler.get(supheli.id):
            metin, renk = "ALİBİ ÇÜRÜK", tema.RENKLER["kirmizi"]
        else:
            return
        x, y = self.P(1110, 548)
        if animasyonlu:
            efektler.damga_bas(self.canvas, x, y, metin, renk, self.px(26), aci=-12, ses=self.uyg.ses,
                               tags=("rapor",))
        else:
            self.resim_px(dokular.damga(metin, tema.rgb(renk), self.px(26), -12), x, y, anchor="center",
                          tags=("rapor",))

    def _alt_kisim_ciz(self):
        c = self.canvas
        supheli, _ = self._secili()
        vaka = self.analiz.vaka
        if vaka.durum == "Çözüldü":
            acik = False
            not_metni = f"Vaka çözüldü. Kayıtlı fail: {self.analiz.ad(vaka.fail_id)}."
        elif vaka.durum == "Kapandı":
            acik = False
            not_metni = "Vaka dosyası kapatılmış; fail işaretlenemez."
        else:
            acik = supheli is not None
            not_metni = "Puan bir öneridir; kararı dedektif verir."

        if acik:
            self.fail_dugmesi.configure(state="normal", fg_color=tema.RENKLER["kirmizi"])
        else:
            self.fail_dugmesi.configure(state="disabled", fg_color="#5a4a46")
        self.fail_dugmesi.configure(width=self.wpx(280), height=self.wpx(46))
        c.create_window(*self.P(550, 636), window=self.fail_dugmesi, anchor="nw")
        c.create_text(*self.P(850, 648), anchor="nw", width=self.px(400), text=not_metni,
                      font=self.F(11), fill=tema.RENKLER["soluk_metin"])
        self.durum_ogesi = c.create_text(*self.P(850, 670), anchor="nw", width=self.px(400),
                                         text=self.durum_metni, font=self.F(11, True), fill=self.durum_rengi)

    # --- işlemler --------------------------------------------------------------
    def _sec(self, kisi_id):
        if kisi_id == self.secili_id:
            return
        self.secili_id = kisi_id
        self._durum("")
        self.uyg.ses.cal("kagit")
        self.yeniden_ciz()

    def _durum(self, metin, basarili=False):
        # yazı koyu masa zemininde durduğu için açık tonlar kullanılır
        self.durum_metni = metin
        self.durum_rengi = MASA_YESIL if basarili else MASA_KIRMIZI
        if hasattr(self, "durum_ogesi"):
            self.canvas.itemconfigure(self.durum_ogesi, text=metin, fill=self.durum_rengi)

    def fail_isaretle(self):
        supheli, _ = self._secili()
        if supheli is None or self.analiz is None:
            return
        vaka = self.analiz.vaka
        ad = f"{supheli.ad} {supheli.soyad}"
        soru = f"{ad} fail olarak işaretlensin ve vaka \"Çözüldü\" olarak kapatılsın mı?"
        if vaka.durum == "Açık":
            soru += "\n\nVaka şu an açık; önce soruşturmaya alınacak."
        if not onay.sor(self, "Faili işaretle", soru + "\nBu işlem geri alınamaz.", evet="İşaretle"):
            return

        try:
            if vaka.durum == "Açık":
                vaka.durum_degistir("Soruşturmada")
            vaka.coz(supheli.id)
            metot(self.uyg.vt, "vaka_guncelle")(vaka)
        except (ValueError, VeriEksik) as hata:
            self._hatadan_sonra_yenile(str(hata))
            return
        except Exception as hata:
            self._hatadan_sonra_yenile(f"Veri tabanı hatası: {hata}")
            return

        vaka_id, kisi_id = vaka.id, supheli.id
        self._vakalari_oku()      # seçicideki durum yazısı da güncellensin
        self.vaka_yukle(vaka_id, ciz=False)
        self.secili_id = kisi_id
        self._durum(f"{ad} fail olarak kaydedildi.", basarili=True)
        self.yazilanlar.discard((vaka_id, kisi_id))   # rapor yeniden yazılsın, damga basılsın
        self.yeniden_ciz()

    def _hatadan_sonra_yenile(self, metin):
        """Nesne yarıda değişmiş olabilir; vakayı kayıtlı hâliyle yeniden yükler."""
        kisi_id = self.secili_id
        self.vaka_yukle(self.analiz.vaka.id, ciz=False)
        self.secili_id = kisi_id
        self._durum(metin)
        self.yeniden_ciz()
        efektler.titret(self.canvas, "rapor")
