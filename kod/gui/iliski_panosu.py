"""İlişki Panosu: şüpheliler, tanıklar ve deliller mantar panoda kırmızı iplerle bağlanır.

Kartlar fareyle sürüklenebilir; ipler kartları izler. Kırmızı ip delilin işaret
ettiği kişiyi, kesikli mavi ip ifadeyi veren tanığı gösterir.

Kullanılan VeriTabani metotları: vaka_delilleri ve AnalizSahnesi'nin okudukları.
"""
from gui import dokular, tema
from gui.analiz_sahnesi import AnalizSahnesi
from gui.vaka_verisi import VeriEksik, metot

KISI_W, KISI_H = 120, 150
DELIL_W, DELIL_H = 176, 104
SIMGE = {"Fiziksel": "■", "Dijital": "●", "Tanık İfadesi": "▲"}


class IliskiPanosu(AnalizSahnesi):
    ekran_basligi = "İLİŞKİ PANOSU"

    def vaka_yuklendi(self):
        self.konumlar = {}          # anahtar -> [x, y] (tasarım koordinatı, kartın orta üstü)
        self.satirlar = []
        self.surukle = None
        if self.analiz is None:
            return
        try:
            self.satirlar = list(metot(self.uyg.vt, "vaka_delilleri")(self.analiz.vaka.id))
        except VeriEksik as hata:
            self.bos_mesaj, self.analiz = str(hata), None

    # --- yerleşim --------------------------------------------------------------
    def _dugumler(self):
        """[(anahtar, tur, veri)] ve ilk yerleşim."""
        supheliler = [s.id for s in self.analiz.supheliler]
        taniklar = []
        for satir in self.satirlar:
            for kisi_id in (satir[1], satir[9]):
                if kisi_id is not None and kisi_id not in supheliler and kisi_id not in taniklar:
                    taniklar.append(kisi_id)

        dugumler = []
        for i, kisi_id in enumerate(supheliler):
            x = 60 + 1160 * (i + 0.5) / max(1, len(supheliler))
            self.konumlar.setdefault(("k", kisi_id), [x, 90])
            dugumler.append((("k", kisi_id), "supheli", kisi_id))
        # deliller, işaret ettikleri kişinin sırasıyla iki sıraya dizilir (ipler az kesişsin)
        sirali = sorted(self.satirlar, key=lambda s: supheliler.index(s[1]) if s[1] in supheliler else 99)
        sutun = (len(sirali) + 1) // 2
        for i, satir in enumerate(sirali):
            x = 60 + 1160 * (i // 2 + 0.5) / max(1, sutun)
            self.konumlar.setdefault(("d", satir[0]), [x, 420 + (i % 2) * 135 + (i // 2 % 2) * 14])
            dugumler.append((("d", satir[0]), "delil", satir))
        for i, kisi_id in enumerate(taniklar):
            x = 60 + 1160 * (i + 0.5) / len(taniklar)
            self.konumlar.setdefault(("k", kisi_id), [x, 256])
            dugumler.append((("k", kisi_id), "diger", kisi_id))
        return dugumler

    # --- çizim -----------------------------------------------------------------
    def analizi_ciz(self):
        self.kagit(30, 46, 1250, 706, ton="mantar")
        c = self.canvas
        self.dugumler = self._dugumler()
        if not self.dugumler:
            self.kagit(440, 280, 840, 440)
            c.create_text(*self.P(640, 360), text="Bu dosyada panoya asılacak\nşüpheli ya da delil yok.",
                          justify="center", font=self.F(14, True), fill=tema.RENKLER["murekkep"])
            return
        for no, (anahtar, tur, veri) in enumerate(self.dugumler):
            tag = f"dugum{no}"
            x, y = self.konumlar[anahtar]
            if tur == "delil":
                self._delil_karti(x, y, veri, tag)
            else:
                self._kisi_karti(x, y, tur, veri, tag)
            c.tag_bind(tag, "<Button-1>", lambda o, t=tag, a=anahtar: self._tut(o, t, a))
            c.tag_bind(tag, "<B1-Motion>", self._tasi)
            c.tag_bind(tag, "<Enter>", lambda _, t=tur, v=veri: self._uzerinde(t, v))
            c.tag_bind(tag, "<Leave>", lambda _: (c.configure(cursor=""), self.ipucu_goster(None)))
        self._ipleri_ciz()
        c.create_text(*self.P(1236, 692), anchor="e", font=self.F(12, True), fill="#3a2412",
                      text="— kırmızı ip: delilin gösterdiği kişi   ┄ mavi ip: ifadeyi veren tanık")

    def _kisi_karti(self, x, y, tur, kisi_id, tag):
        c = self.canvas
        sol = x - KISI_W / 2
        self.kagit(sol, y, x + KISI_W / 2, y + KISI_H, ton="beyaz", tags=(tag,))
        self.resim(dokular.siluet(self.px(KISI_W - 16), self.px(KISI_H - 58)), sol + 8, y + 10, tags=(tag,))
        c.create_text(*self.P(x, y + KISI_H - 32), text=self.analiz.ad(kisi_id), width=self.px(KISI_W - 8),
                      justify="center", font=self.F(11, True), fill=tema.RENKLER["murekkep"], tags=(tag,))
        c.create_text(*self.P(x, y + KISI_H - 10), text="ŞÜPHELİ" if tur == "supheli" else "TANIK / DİĞER",
                      font=self.F(9, True), tags=(tag,),
                      fill=tema.RENKLER["kirmizi"] if tur == "supheli" else tema.RENKLER["mavi_murekkep"])

    def _delil_karti(self, x, y, satir, tag):
        c = self.canvas
        _, kisi_id, tur, aciklama, yer, zaman = satir[:6]
        sol = x - DELIL_W / 2
        self.kagit(sol, y, x + DELIL_W / 2, y + DELIL_H, ton="krem", tags=(tag,))
        baslik = f"{SIMGE.get(tur, '•')} {tur.upper()}" + ("  ?" if kisi_id is None else "")
        c.create_text(*self.P(sol + 8, y + 12), anchor="nw", text=baslik, font=self.F(10, True),
                      fill=tema.RENKLER["kirmizi"], tags=(tag,))
        kisa = aciklama if len(aciklama) <= 52 else aciklama[:50].rstrip() + "…"
        c.create_text(*self.P(sol + 8, y + 30), anchor="nw", text=kisa, width=self.px(DELIL_W - 16),
                      font=self.F(9), fill=tema.RENKLER["murekkep"], tags=(tag,))
        c.create_text(*self.P(sol + 8, y + DELIL_H - 8), anchor="sw", text=zaman or "zaman bilinmiyor",
                      font=self.F(9, True), fill=tema.RENKLER["soluk_murekkep"], tags=(tag,))

    def _ipleri_ciz(self):
        c = self.canvas
        c.delete("ip")
        for satir in self.satirlar:
            delil = self.konumlar.get(("d", satir[0]))
            for kisi_id, renk, kesik in ((satir[1], "#c0261e", ()), (satir[9], "#24457e", (6, 4))):
                kisi = self.konumlar.get(("k", kisi_id))
                if delil and kisi:
                    c.create_line(*self.K(delil[0], delil[1] + 2, kisi[0], kisi[1] + 2), fill=renk,
                                  width=self.px(2), dash=kesik, tags=("ip",))
        for x, y in (self.konumlar[a] for a, _, _ in self.dugumler):
            c.create_oval(*self.K(x - 6, y - 4, x + 6, y + 8), fill="#d4392f", outline="#7a1a12", tags=("ip",))

    # --- etkileşim -------------------------------------------------------------
    def _uzerinde(self, tur, veri):
        self.canvas.configure(cursor="hand2")
        if tur == "delil":
            metin = f"{veri[3]} ({veri[4]})"
            self.ipucu_goster(metin if len(metin) <= 80 else metin[:78] + "…")
        else:
            self.ipucu_goster(f"{self.analiz.ad(veri)}: kartı sürükleyebilirsiniz")

    def _tut(self, olay, tag, anahtar):
        self.surukle = (tag, anahtar, olay.x, olay.y)
        self.canvas.tag_raise(tag)
        self._ipleri_ciz()
        self.uyg.ses.cal("kagit")

    def _tasi(self, olay):
        if self.surukle is None:
            return
        tag, anahtar, x, y = self.surukle
        konum = self.konumlar[anahtar]
        yeni_x = min(1190, max(90, konum[0] + (olay.x - x) / self.s))
        yeni_y = min(590, max(56, konum[1] + (olay.y - y) / self.s))
        self.canvas.move(tag, (yeni_x - konum[0]) * self.s, (yeni_y - konum[1]) * self.s)
        self.konumlar[anahtar] = [yeni_x, yeni_y]
        self.surukle = (tag, anahtar, olay.x, olay.y)
        self._ipleri_ciz()
