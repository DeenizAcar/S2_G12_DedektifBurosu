"""Bir vakayı seçip analiz eden ekranların (Zaman Çizelgesi, Şüphe Analizi) taban sınıfı.

Üst bantın altında bir "vaka seçici" durur. Seçilen vaka için VakaAnalizi
nesnesi kurulur; alt sınıflar onu self.analiz üzerinden çizer.
"""
from tkinter import messagebox

import customtkinter as ctk

from gui import tema
from gui.sahne import UST_BANT, Sahne
from gui.vaka_verisi import VakaAnalizi, VeriEksik, dedektif_vakalari


class AnalizSahnesi(Sahne):
    ekran_basligi = ""

    def __init__(self, master, uygulama, vaka_id=None):
        super().__init__(master, uygulama)
        self.vakalar = []          # [(vaka_id, baslik, durum, olay_baslangic), ...]
        self._secili_secenek = "—"
        self.analiz = None         # VakaAnalizi ya da None
        self.bos_mesaj = ""        # analiz kurulamadıysa ekranda gösterilecek açıklama

        self.secici = ctk.CTkOptionMenu(
            self.canvas, values=["—"], command=self._secim_degisti, corner_radius=3,
            fg_color="#d6cba8", button_color="#b3a888", button_hover_color="#9a8f72",
            text_color=tema.RENKLER["murekkep"], font=(tema.DAKTILO, 14, "bold"),
            dropdown_font=(tema.DAKTILO, 13), dropdown_fg_color="#f3eee2",
            dropdown_text_color=tema.RENKLER["murekkep"], dropdown_hover_color="#d6cba8",
            bg_color=tema.RENKLER["masa"])

        self._vakalari_oku()
        self.vaka_yukle(self._baslangic_vakasi(vaka_id), ciz=False)

    # --- vaka listesi ----------------------------------------------------------
    def _vakalari_oku(self):
        try:
            self.vakalar = dedektif_vakalari(self.uyg)
        except VeriEksik as hata:
            self.bos_mesaj = str(hata)
        except Exception as hata:
            messagebox.showerror("Veri tabanı hatası", f"Vakalar okunamadı:\n{hata}")
            self.bos_mesaj = "Vakalar okunamadı."

        if self.vakalar:
            self.secici.configure(values=[self._secenek(v) for v in self.vakalar], state="normal")
        else:
            self.secici.configure(values=["—"], state="disabled")
            self.secici.set("VAKA YOK")
            if not self.bos_mesaj:
                self.bos_mesaj = "Henüz vaka dosyanız yok. Daktilodan yeni vaka açabilirsiniz."

    @staticmethod
    def _secenek(vaka):
        vaka_id, baslik, durum, _ = vaka
        return f"{vaka_id:04d} · {baslik} [{durum}]"

    def _baslangic_vakasi(self, vaka_id):
        """Verilen vaka; yoksa soruşturmadaki ilk vaka; o da yoksa ilk vaka."""
        kimlikler = [v[0] for v in self.vakalar]
        if vaka_id in kimlikler:
            return vaka_id
        for v in self.vakalar:
            if v[2] == "Soruşturmada":
                return v[0]
        return kimlikler[0] if kimlikler else None

    def _secim_degisti(self, secenek):
        for v in self.vakalar:
            if self._secenek(v) == secenek:
                if not self.birakilabilir():
                    self.secici.set(self._secili_secenek)
                    return
                self.uyg.ses.cal("kagit")
                self.vaka_yukle(v[0])
                return

    # --- analiz ----------------------------------------------------------------
    def vaka_yukle(self, vaka_id, ciz=True):
        self.analiz = None
        if vaka_id is not None:
            for v in self.vakalar:
                if v[0] == vaka_id:
                    self._secili_secenek = self._secenek(v)
                    self.secici.set(self._secili_secenek)
            try:
                self.analiz = self.veri_oku(vaka_id)
                self.bos_mesaj = ""
            except VeriEksik as hata:
                self.bos_mesaj = str(hata)
            except ValueError as hata:
                # model sınıfları kayıttaki bir değeri kabul etmedi
                self.bos_mesaj = f"Kayıtlardaki bir değer kurallara uymuyor:\n{hata}"
            except Exception as hata:
                self.bos_mesaj = f"Vaka okunamadı:\n{hata}"
        self.vaka_yuklendi()
        if ciz:
            self.yeniden_ciz()

    def veri_oku(self, vaka_id):
        """Seçilen vakanın verisi. Dönen nesnenin .vaka özelliği olmalıdır."""
        return VakaAnalizi(self.uyg.vt, vaka_id)

    def vaka_yuklendi(self):
        """Alt sınıflar yeni vaka yüklenince kendi durumlarını sıfırlar."""

    # --- çizim -----------------------------------------------------------------
    def ciz(self):
        c = self.canvas
        baslik_sonu = self.ust_bant_ciz(self.ekran_basligi)
        sol = self.ust_bant_dugmesi(self.W - 20, "[ ◂ MASAYA DÖN ]", self.uyg.masaya_don)
        # ipucu, başlık ile düğme arasındaki boşluğun ortasında durur
        self.ipucu_ogesi = c.create_text((baslik_sonu + sol) / 2, UST_BANT / 2, text="",
                                         font=(tema.DAKTILO, -13, "bold"), fill=tema.RENKLER["acik_metin"])

        c.create_text(*self.P(30, 20), anchor="w", text="DOSYA:", font=self.F(13, True),
                      fill=tema.RENKLER["acik_metin"])
        self.secici.configure(width=self.wpx(520), height=self.wpx(32))
        c.create_window(*self.P(96, 20), window=self.secici, anchor="w")

        if self.analiz is not None:
            vaka = self.analiz.vaka
            bitis = vaka.olay_bitis
            if bitis[:10] == vaka.olay_baslangic[:10]:
                bitis = bitis[11:]     # aynı gün: yalnızca saat
            ozet = (f"OLAY YERİ: {vaka.olay_yeri}   ·   OLAY: {vaka.olay_baslangic} – {bitis}"
                    f"   ·   DURUM: {vaka.durum.upper()}")
            c.create_text(*self.P(1250, 20), anchor="e", text=ozet, font=self.F(11),
                          fill=tema.RENKLER["soluk_metin"])

        if self.analiz is None:
            self.kagit(340, 120, 940, 520)
            c.create_text(*self.P(640, 220), text="DOSYA AÇILAMADI", font=self.F(24, True),
                          fill=tema.RENKLER["murekkep"])
            c.create_text(*self.P(640, 330), text=self.bos_mesaj, width=self.px(520), justify="center",
                          font=self.F(14), fill=tema.RENKLER["soluk_murekkep"])
            return
        self.analizi_ciz()

    def analizi_ciz(self):
        """Alt sınıflar self.analiz'i burada çizer."""
        raise NotImplementedError

    def ipucu_goster(self, metin):
        if hasattr(self, "ipucu_ogesi"):
            self.canvas.itemconfigure(self.ipucu_ogesi, text=f"▸ {metin}" if metin else "")
