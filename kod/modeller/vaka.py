"""Vaka sınıfı: vakalar tablosundaki bir kaydı temsil eder."""

from .tarih import tarih_coz


class Vaka:
    GECERLI_DURUMLAR = ("Açık", "Soruşturmada", "Çözüldü", "Kapandı")

    # durum_degistir için izinli geçişler. Çözüldü ve Kapandı son durumdur.
    IZINLI_GECISLER = {
        "Açık": ("Soruşturmada",),
        "Soruşturmada": ("Çözüldü", "Kapandı"),
        "Çözüldü": (),
        "Kapandı": (),
    }

    def __init__(self, baslik, olay_yeri, olay_baslangic, olay_bitis,
                 dedektif_id, aciklama=None, durum="Açık", fail_id=None, id=None):
        # Bitiş henüz yokken başlangıç atanacağı için önce boş bırakılır.
        self._olay_baslangic = None
        self._olay_bitis = None
        self.baslik = baslik
        self.olay_yeri = olay_yeri
        self.olay_baslangic = olay_baslangic
        self.olay_bitis = olay_bitis
        self.dedektif_id = dedektif_id
        self.aciklama = aciklama
        self.durum = durum
        self.fail_id = fail_id
        self.id = id

    # ---------- nitelikler ----------
    @property
    def id(self):
        return self._id

    @id.setter
    def id(self, deger):
        self._id = deger

    @property
    def baslik(self):
        return self._baslik

    @baslik.setter
    def baslik(self, deger):
        if deger is None or str(deger).strip() == "":
            raise ValueError("Vaka başlığı boş olamaz.")
        self._baslik = str(deger).strip()

    @property
    def olay_yeri(self):
        return self._olay_yeri

    @olay_yeri.setter
    def olay_yeri(self, deger):
        if deger is None or str(deger).strip() == "":
            raise ValueError("Olay yeri boş olamaz.")
        self._olay_yeri = str(deger).strip()

    @property
    def olay_baslangic(self):
        return self._olay_baslangic

    @olay_baslangic.setter
    def olay_baslangic(self, deger):
        baslangic = tarih_coz(deger, "Olay başlangıcı")
        # Bitiş zaten varsa (sonradan değiştirme) tutarlılık burada da korunur.
        if self._olay_bitis is not None:
            if tarih_coz(self._olay_bitis, "Olay bitişi") < baslangic:
                raise ValueError("Olay bitişi başlangıçtan önce olamaz.")
        self._olay_baslangic = deger.strip()

    @property
    def olay_bitis(self):
        return self._olay_bitis

    @olay_bitis.setter
    def olay_bitis(self, deger):
        bitis = tarih_coz(deger, "Olay bitişi")
        if self._olay_baslangic is not None:
            if bitis < tarih_coz(self._olay_baslangic, "Olay başlangıcı"):
                raise ValueError("Olay bitişi başlangıçtan önce olamaz.")
        self._olay_bitis = deger.strip()

    @property
    def durum(self):
        return self._durum

    @durum.setter
    def durum(self, deger):
        # Yalnızca değerin geçerliliğine bakar; akış kuralı durum_degistir'de.
        if deger not in self.GECERLI_DURUMLAR:
            raise ValueError("Geçersiz durum: " + str(deger))
        self._durum = deger

    @property
    def dedektif_id(self):
        return self._dedektif_id

    @dedektif_id.setter
    def dedektif_id(self, deger):
        if deger is None:
            raise ValueError("Vakanın bir dedektifi olmalı.")
        self._dedektif_id = deger

    @property
    def aciklama(self):
        return self._aciklama

    @aciklama.setter
    def aciklama(self, deger):
        self._aciklama = deger

    @property
    def fail_id(self):
        return self._fail_id

    @fail_id.setter
    def fail_id(self, deger):
        self._fail_id = deger

    # ---------- metotlar ----------
    def durum_degistir(self, yeni_durum):
        if yeni_durum not in self.GECERLI_DURUMLAR:
            raise ValueError("Geçersiz durum: " + str(yeni_durum))
        if yeni_durum not in self.IZINLI_GECISLER[self._durum]:
            raise ValueError(self._durum + " durumundan " + yeni_durum
                             + " durumuna geçilemez.")
        self._durum = yeni_durum

    def coz(self, fail_id):
        if self._durum != "Soruşturmada":
            raise ValueError("Yalnızca 'Soruşturmada' durumundaki vaka çözülebilir.")
        if fail_id is None:
            raise ValueError("Vakayı çözmek için fail_id gerekli.")
        self.fail_id = fail_id
        self.durum_degistir("Çözüldü")

    def aktif_mi(self):
        return self._durum == "Açık" or self._durum == "Soruşturmada"

    def olay_aninda_mi(self, zaman):
        """zaman olay aralığında mı (uçlar dahil)? None ise False.

        Metinler sıfır dolgulu 'YYYY-MM-DD HH:MM' olduğu için sözlük sırası
        zaman sırasıyla aynıdır; doğrudan metin karşılaştırılır.
        """
        if zaman is None:
            return False
        return self._olay_baslangic <= zaman <= self._olay_bitis

    def olay_suresi_dakika(self):
        baslangic = tarih_coz(self._olay_baslangic, "Olay başlangıcı")
        bitis = tarih_coz(self._olay_bitis, "Olay bitişi")
        return int((bitis - baslangic).total_seconds() // 60)

    def __str__(self):
        return "[" + self._durum + "] " + self._baslik
