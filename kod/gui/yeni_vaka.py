"""Yeni Vaka Kaydı: dedektifin vakalarını açtığı, düzenlediği ve sildiği ekran.

Sol tarafta dedektifin vaka dosyaları, sağda daktilo kâğıdına yazılmış
"vaka kayıt formu" durur. Doğrulama ve durum akışı kuralları Vaka sınıfındadır;
bu ekran yalnızca hataları yakalayıp gösterir.

Kullanılan VeriTabani metotları:
  dedektif_vakalari(dedektif_id) -> [(vaka_id, baslik, durum, olay_baslangic), ...]
  vaka_getir(vaka_id)            -> (id, baslik, aciklama, olay_yeri, olay_baslangic,
                                     olay_bitis, durum, dedektif_id, fail_id)
  vaka_ekle(vaka)                -> yeni id
  vaka_guncelle(vaka)
  vaka_sil(vaka_id)
"""
import tkinter as tk
from tkinter import messagebox, ttk

import customtkinter as ctk

from gui import efektler, onay, tema
from gui.masa import tarih_bicimle
from gui.sahne import Sahne
from gui.vaka_verisi import VeriEksik, dedektif_vakalari, metot, vaka_oku
from modeller.vaka import Vaka

# (alan anahtarı, formdaki etiket, örnek, x, y, genişlik)
ALANLAR = (
    ("baslik", "VAKA BAŞLIĞI", "Moda Sahafı Cinayeti", 624, 112, 604),
    ("olay_yeri", "OLAY YERİ", "Moda Sahafı", 624, 180, 604),
    ("olay_baslangic", "OLAY BAŞLANGICI", "YYYY-AA-GG SS:DD", 624, 248, 292),
    ("olay_bitis", "OLAY BİTİŞİ", "YYYY-AA-GG SS:DD", 936, 248, 292),
)


class YeniVaka(Sahne):
    def __init__(self, master, uygulama, vaka_id=None):
        super().__init__(master, uygulama)
        self.kayitlar = {}        # vaka_id -> (vaka_id, baslik, durum, olay_baslangic)
        self.secili_id = None
        self.secili_vaka = None   # seçili kaydın veri tabanındaki hâli (Vaka nesnesi)
        self.durum_metni = ""
        self.durum_rengi = tema.RENKLER["kirmizi"]
        self.liste_notu = ""
        self.kayitli_form = ("",) * (len(ALANLAR) + 1)

        self._widgetlari_olustur()
        self.listeyi_yenile()
        if vaka_id is not None and vaka_id in self.kayitlar:
            self._vakayi_sec(vaka_id)

    # --- widget'lar ------------------------------------------------------------
    def _widgetlari_olustur(self):
        kagit = "#f3eee2"
        girdi = dict(corner_radius=3, border_width=2, fg_color="#fbf8ef", border_color="#9a8f72",
                     bg_color=kagit, text_color=tema.RENKLER["murekkep"],
                     placeholder_text_color="#b0a78f", font=(tema.DAKTILO, 15, "bold"))

        self.girdiler = {}
        for anahtar, _, ornek, *_ in ALANLAR:
            alan = ctk.CTkEntry(self.canvas, placeholder_text=ornek, **girdi)
            alan.bind("<Return>", lambda _: self.kaydet())
            self.girdiler[anahtar] = alan

        self.aciklama = ctk.CTkTextbox(self.canvas, corner_radius=3, border_width=2, fg_color="#fbf8ef",
                                       border_color="#9a8f72", bg_color=kagit,
                                       text_color=tema.RENKLER["murekkep"], font=(tema.DAKTILO, 14),
                                       wrap="word")

        dugme = dict(corner_radius=3, font=(tema.DAKTILO, 15, "bold"), text_color="#f5eedb",
                     bg_color=tema.RENKLER["masa"])
        self.yeni_dugmesi = ctk.CTkButton(self.canvas, text="+ YENİ FORM", fg_color="#5d6458",
                                          hover_color="#4a5046", command=self._yeni_istendi, **dugme)
        self.kaydet_dugmesi = ctk.CTkButton(self.canvas, text="KAYDET", fg_color=tema.RENKLER["yesil"],
                                            hover_color="#25552e", command=self.kaydet, **dugme)
        self.sil_dugmesi = ctk.CTkButton(self.canvas, text="SİL", fg_color=tema.RENKLER["kirmizi"],
                                         hover_color=tema.RENKLER["kirmizi_hover"], command=self.sil, **dugme)
        self.durum_dugmesi = ctk.CTkButton(self.canvas, text="", fg_color=tema.RENKLER["mavi_murekkep"],
                                           hover_color="#1a3060", command=self.durumu_ilerlet,
                                           text_color_disabled="#8d93a0", **dugme)

        self.liste_cercevesi = tk.Frame(self.canvas, bg=kagit, highlightthickness=0)
        stil = tema.tablo_stili_uygula(self)
        self.liste = ttk.Treeview(self.liste_cercevesi, columns=("no", "baslik", "durum", "tarih"),
                                  show="headings", style=stil, selectmode="browse")
        for sutun, baslik, genislik, yayil in (("no", "NO", 55, False), ("baslik", "BAŞLIK", 130, True),
                                                ("durum", "DURUM", 130, False), ("tarih", "TARİH", 125, False)):
            self.liste.heading(sutun, text=baslik, anchor="w")
            self.liste.column(sutun, width=genislik, stretch=yayil, anchor="w")
        self.liste.tag_configure("cift", background="#e4dcc4")
        kaydirma = ctk.CTkScrollbar(self.liste_cercevesi, command=self.liste.yview,
                                    button_color="#b3a888", button_hover_color="#9a8f72", fg_color=kagit)
        self.liste.configure(yscrollcommand=kaydirma.set)
        self.liste.pack(side="left", fill="both", expand=True)
        kaydirma.pack(side="right", fill="y")
        self.liste.bind("<<TreeviewSelect>>", self._secim_degisti)

    # --- çizim -----------------------------------------------------------------
    def ciz(self):
        c = self.canvas
        self.ust_bant_ciz("YENİ VAKA KAYDI")
        self.ust_bant_dugmesi(self.W - 20, "[ ◂ MASAYA DÖN ]", self.uyg.masaya_don)
        murekkep = tema.RENKLER["murekkep"]
        soluk = tema.RENKLER["soluk_murekkep"]

        # sol: vaka dosyaları
        self.kagit(30, 22, 560, 700, ton="beyaz")
        c.create_text(*self.P(56, 48), anchor="nw", text="VAKA DOSYALARIM", font=self.F(17, True), fill=murekkep)
        self.sayi_ogesi = c.create_text(*self.P(534, 52), anchor="ne", text="", font=self.F(12), fill=soluk)
        c.create_line(*self.K(56, 78, 534, 78), fill=murekkep, width=self.px(2))
        c.create_window(*self.P(56, 96), window=self.liste_cercevesi, anchor="nw",
                        width=self.px(478), height=self.px(584))
        self.liste_notu_ogesi = c.create_text(*self.P(295, 380), text=self.liste_notu, width=self.px(420),
                                              font=self.F(13), fill=soluk)
        self._sayiyi_guncelle()

        # sağ: daktilo kâğıdı
        self.kagit(600, 22, 1252, 566, ton="krem", tags=("form",))
        c.create_text(*self.P(624, 50), anchor="w", text="VAKA KAYIT FORMU", font=self.F(18, True),
                      fill=murekkep, tags=("form",))
        c.create_text(*self.P(624, 74), anchor="w", text="FORM 7/B  ·  İKİ NÜSHA DÜZENLENİR",
                      font=self.F(10), fill=soluk, tags=("form",))
        self.form_no_ogesi = c.create_text(*self.P(1228, 54), anchor="e", text="", font=self.F(14, True),
                                           fill=tema.RENKLER["kirmizi"], tags=("form",))
        c.create_line(*self.K(624, 90, 1228, 90), fill=murekkep, width=self.px(2), tags=("form",))

        for anahtar, etiket, _, x, y, genislik in ALANLAR:
            c.create_text(*self.P(x, y), anchor="nw", text=etiket, font=self.F(11, True), fill=soluk,
                          tags=("form",))
            alan = self.girdiler[anahtar]
            alan.configure(width=self.wpx(genislik), height=self.wpx(34))
            c.create_window(*self.P(x, y + 18), window=alan, anchor="nw", tags=("form",))

        c.create_text(*self.P(624, 316), anchor="nw", text="OLAYIN ÖZETİ", font=self.F(11, True), fill=soluk,
                      tags=("form",))
        self.aciklama.configure(width=self.wpx(604), height=self.wpx(110))
        c.create_window(*self.P(624, 334), window=self.aciklama, anchor="nw", tags=("form",))

        c.create_text(*self.P(624, 466), anchor="nw", text="DOSYA DURUMU", font=self.F(11, True), fill=soluk,
                      tags=("form",))
        self.dosya_durumu_ogesi = c.create_text(*self.P(624, 486), anchor="nw", text="", font=self.F(16, True),
                                                fill=murekkep, tags=("form",))
        self.durum_ogesi = c.create_text(*self.P(624, 520), anchor="nw", width=self.px(380),
                                         text=self.durum_metni, font=self.F(12, True),
                                         fill=self.durum_rengi, tags=("form",))

        # düğmeler
        dugmeler = ((self.yeni_dugmesi, 600, 150), (self.kaydet_dugmesi, 762, 150),
                    (self.sil_dugmesi, 924, 120), (self.durum_dugmesi, 1056, 196))
        for dugme, x, genislik in dugmeler:
            dugme.configure(width=self.wpx(genislik), height=self.wpx(46))
            c.create_window(*self.P(x, 590), window=dugme, anchor="nw")
        c.create_text(*self.P(926, 668), width=self.px(640), justify="center",
                      text="Tarihleri 2026-11-14 21:00 biçiminde yazın. Vaka \"Çözüldü\" olarak "
                           "Şüphe Analizi ekranında fail işaretlenerek kapatılır.",
                      font=self.F(11), fill=tema.RENKLER["soluk_metin"])
        self._formu_guncelle()

    def _sayiyi_guncelle(self):
        if hasattr(self, "sayi_ogesi"):
            self.canvas.itemconfigure(self.sayi_ogesi, text=f"{len(self.kayitlar)} DOSYA")

    def _formu_guncelle(self):
        """Form numarası, dosya durumu ve durum düğmesini seçili kayda göre ayarlar."""
        vaka = self.secili_vaka
        if hasattr(self, "form_no_ogesi"):
            metin = "YENİ DOSYA" if vaka is None else f"No. {vaka.id:04d}"
            self.canvas.itemconfigure(self.form_no_ogesi, text=metin)
        if hasattr(self, "dosya_durumu_ogesi"):
            durum = "Açık" if vaka is None else vaka.durum
            renk = tema.DURUM_RENKLERI.get(durum, tema.RENKLER["murekkep"])
            ek = "  (kayıtla açılır)" if vaka is None else ""
            self.canvas.itemconfigure(self.dosya_durumu_ogesi, text=durum.upper() + ek, fill=renk)

        sonraki = self._sonraki_durum()
        if vaka is None:
            self.durum_dugmesi.configure(text="DURUM DEĞİŞTİR", state="disabled")
        elif sonraki is None:
            self.durum_dugmesi.configure(text="DURUM: SON", state="disabled")
        else:
            etiket = "SORUŞTURMAYA AL" if sonraki == "Soruşturmada" else "DOSYAYI KAPAT"
            self.durum_dugmesi.configure(text=etiket, state="normal")

    def _sonraki_durum(self):
        """Durum düğmesinin götüreceği durum. Çözüldü'ye geçiş Şüphe Analizi'nden yapılır."""
        if self.secili_vaka is None:
            return None
        for durum in Vaka.IZINLI_GECISLER[self.secili_vaka.durum]:
            if durum != "Çözüldü":
                return durum
        return None

    def _durum(self, metin, renk=None):
        self.durum_metni = metin
        self.durum_rengi = renk or tema.RENKLER["kirmizi"]
        if hasattr(self, "durum_ogesi"):
            self.canvas.itemconfigure(self.durum_ogesi, text=metin, fill=self.durum_rengi)

    def _liste_notu(self, metin):
        self.liste_notu = metin
        if hasattr(self, "liste_notu_ogesi"):
            self.canvas.itemconfigure(self.liste_notu_ogesi, text=metin)

    # --- liste -----------------------------------------------------------------
    def listeyi_yenile(self):
        self.kayitlar = {}
        try:
            self.kayitlar = {satir[0]: satir for satir in dedektif_vakalari(self.uyg)}
            self._liste_notu("" if self.kayitlar else "Henüz vaka dosyanız yok. Sağdaki formdan açabilirsiniz.")
        except VeriEksik as hata:
            self._liste_notu(str(hata))
        except Exception as hata:
            messagebox.showerror("Veri tabanı hatası", f"Vakalar okunamadı:\n{hata}")

        self.liste.delete(*self.liste.get_children())
        for sira, (vaka_id, baslik, durum, tarih) in enumerate(self.kayitlar.values()):
            self.liste.insert("", "end", iid=str(vaka_id), tags=("cift",) if sira % 2 else (),
                              values=(f"{vaka_id:04d}", baslik, durum, tarih_bicimle(tarih)))
        if self.secili_id is not None and self.liste.exists(str(self.secili_id)):
            self.liste.selection_set(str(self.secili_id))
            self.liste.see(str(self.secili_id))
        self._sayiyi_guncelle()

    def _secim_degisti(self, _olay=None):
        secim = self.liste.selection()
        if secim and int(secim[0]) != self.secili_id:
            if not self.birakilabilir():
                if self.secili_id is None:
                    self.liste.selection_remove(*secim)
                else:
                    self.liste.selection_set(str(self.secili_id))
                return
            self._vakayi_sec(int(secim[0]))
            self.uyg.ses.cal("kagit")

    def _vakayi_sec(self, vaka_id):
        try:
            vaka = vaka_oku(self.uyg.vt, vaka_id)
        except VeriEksik as hata:
            self._hata_goster(str(hata))
            return
        except Exception as hata:
            self._hata_goster(f"Vaka okunamadı: {hata}")
            return

        self.secili_id = vaka_id
        self.secili_vaka = vaka
        if self.liste.exists(str(vaka_id)) and self.liste.selection() != (str(vaka_id),):
            self.liste.selection_set(str(vaka_id))
        for anahtar in self.girdiler:
            self._girdiye_yaz(anahtar, getattr(vaka, anahtar))
        self.aciklama.delete("1.0", "end")
        if vaka.aciklama:
            self.aciklama.insert("1.0", vaka.aciklama)
        self.kayitli_form = self._form_degerleri()
        self._durum("")
        self._formu_guncelle()

    def _girdiye_yaz(self, anahtar, deger):
        alan = self.girdiler[anahtar]
        alan.delete(0, "end")
        if deger:
            alan.insert(0, deger)

    def _form_degerleri(self):
        return tuple(a.get().strip() for a in self.girdiler.values()) + (self.aciklama.get("1.0", "end").strip(),)

    def kaydedilmemis(self):
        return self._form_degerleri() != self.kayitli_form

    def _yeni_istendi(self):
        if self.birakilabilir():
            self.yeni_form()

    # --- işlemler --------------------------------------------------------------
    def yeni_form(self):
        self.secili_id = None
        self.secili_vaka = None
        self.liste.selection_remove(*self.liste.selection())
        for anahtar in self.girdiler:
            self._girdiye_yaz(anahtar, None)
        self.aciklama.delete("1.0", "end")
        self.kayitli_form = self._form_degerleri()
        self._durum("")
        self._formu_guncelle()
        self.girdiler["baslik"].focus_set()
        self.uyg.ses.cal("kagit")

    def _formdaki_vaka(self):
        """Formdaki değerlerle bir Vaka nesnesi kurar. Kurallar Vaka sınıfındadır."""
        d = {anahtar: alan.get().strip() for anahtar, alan in self.girdiler.items()}
        aciklama = self.aciklama.get("1.0", "end").strip() or None
        eski = self.secili_vaka
        if eski is None:
            return Vaka(d["baslik"], d["olay_yeri"], d["olay_baslangic"], d["olay_bitis"],
                        self.uyg.dedektif[0], aciklama)
        # güncellemede durum, fail ve dedektif kayıtlı hâliyle korunur
        return Vaka(d["baslik"], d["olay_yeri"], d["olay_baslangic"], d["olay_bitis"],
                    eski.dedektif_id, aciklama, eski.durum, eski.fail_id, eski.id)

    def kaydet(self):
        if not self._hazir_mi():
            return
        try:
            vaka = self._formdaki_vaka()
        except ValueError as hata:
            self._hata_goster(str(hata))
            return

        yeni_kayit = self.secili_vaka is None
        try:
            if yeni_kayit:
                yeni_id = metot(self.uyg.vt, "vaka_ekle")(vaka)
                if isinstance(yeni_id, int):
                    vaka.id = yeni_id
            else:
                metot(self.uyg.vt, "vaka_guncelle")(vaka)
        except VeriEksik as hata:
            self._hata_goster(str(hata))
            return
        except Exception as hata:
            self._hata_goster(self._vt_hatasini_acikla(hata))
            return

        self.secili_id = vaka.id
        self.secili_vaka = vaka
        self.kayitli_form = self._form_degerleri()
        self.listeyi_yenile()
        self._formu_guncelle()
        self._durum("Vaka dosyası açıldı." if yeni_kayit else "Vaka dosyası güncellendi.", tema.RENKLER["yesil"])
        self._damga("DOSYA AÇILDI" if yeni_kayit else "GÜNCELLENDİ", tema.RENKLER["yesil"])

    def durumu_ilerlet(self):
        if not self._hazir_mi():
            return
        sonraki = self._sonraki_durum()
        if sonraki is None:
            return
        if sonraki == "Kapandı" and not onay.sor(
                self, "Dosyayı kapat", "Vaka faili bulunmadan kapatılsın mı?\nKapanan dosya yeniden açılamaz.",
                evet="Kapat"):
            return
        try:
            vaka = vaka_oku(self.uyg.vt, self.secili_id)   # formdaki kaydedilmemiş değişiklikler karışmasın
            vaka.durum_degistir(sonraki)
            metot(self.uyg.vt, "vaka_guncelle")(vaka)
        except (ValueError, VeriEksik) as hata:
            self._hata_goster(str(hata))
            return
        except Exception as hata:
            self._hata_goster(self._vt_hatasini_acikla(hata))
            return

        self.secili_vaka = vaka
        self.listeyi_yenile()
        self._formu_guncelle()
        self._durum(f"Dosya durumu: {sonraki}.", tema.RENKLER["yesil"])
        self._damga(sonraki.upper(), tema.DURUM_RENKLERI[sonraki])

    def sil(self):
        if not self._hazir_mi():
            return
        if self.secili_vaka is None:
            self._hata_goster("Silmek için önce listeden bir vaka seçin.")
            return
        if not onay.sor(
                self, "Vakayı sil", f"\"{self.secili_vaka.baslik}\" dosyası kalıcı olarak silinsin mi?\n"
                              f"Vakaya bağlı deliller, alibiler ve kişi bağlantıları da silinir.\n"
                              f"Bu işlem geri alınamaz."):
            return
        try:
            metot(self.uyg.vt, "vaka_sil")(self.secili_id)
        except VeriEksik as hata:
            self._hata_goster(str(hata))
            return
        except Exception as hata:
            self._hata_goster(self._vt_hatasini_acikla(hata))
            return

        self._damga("İPTAL", tema.RENKLER["kirmizi"])
        self.after(900, self._silme_sonrasi)

    def _silme_sonrasi(self):
        self.yeni_form()
        self.listeyi_yenile()
        self._durum("Vaka dosyası silindi.", tema.RENKLER["kirmizi"])

    # --- yardımcılar -----------------------------------------------------------
    def _hazir_mi(self):
        if self.uyg.vt is None:
            self._hata_goster("Veri tabanı bağlı değil; kayıt yapılamaz.")
            return False
        if self.uyg.dedektif is None:
            self._hata_goster("Vaka açmak için dedektif girişi gerekli.")
            return False
        return True

    @staticmethod
    def _vt_hatasini_acikla(hata):
        metin = str(hata)
        if "CHECK" in metin:
            return "Bilgilerden biri veri tabanı kurallarına uymuyor (tarih sırası ya da durum)."
        if "FOREIGN KEY" in metin:
            return "Vaka, kayıtlı olmayan bir dedektife ya da kişiye bağlanamaz."
        if "NOT NULL" in metin:
            return "Zorunlu bir alan boş bırakılmış."
        return f"Veri tabanı hatası: {metin}"

    def _hata_goster(self, metin):
        self._durum(metin)
        efektler.titret(self.canvas, "form")

    def _damga(self, metin, renk):
        x, y = self.P(1110, 510)
        efektler.damga_bas(self.canvas, x, y, metin, renk, self.px(22), aci=-10, ses=self.uyg.ses,
                           tags=("form",),
                           bitince=lambda oge: self.after(1200, lambda: self.canvas.delete(oge)))
