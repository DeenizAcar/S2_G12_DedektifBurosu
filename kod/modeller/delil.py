from .tarih import tarih_coz


class Delil:
    def __init__(self, aciklama, yer, kayit_tarihi, zaman=None, kisi_id=None, id=None):
        self.aciklama = aciklama
        self.yer = yer
        self.kayit_tarihi = kayit_tarihi
        self.zaman = zaman
        self.kisi_id = kisi_id
        self.id = id

    @property
    def aciklama(self):
        return self._aciklama

    @aciklama.setter
    def aciklama(self, deger):
        if deger is None or str(deger).strip() == "":
            raise ValueError("Açıklama boş olamaz.")
        self._aciklama = str(deger).strip()

    @property
    def yer(self):
        return self._yer

    @yer.setter
    def yer(self, deger):
        if deger is None or str(deger).strip() == "":
            raise ValueError("Yer boş olamaz.")
        self._yer = str(deger).strip()

    @property
    def kayit_tarihi(self):
        return self._kayit_tarihi

    @kayit_tarihi.setter
    def kayit_tarihi(self, deger):
        tarih_coz(deger, "Kayıt tarihi")
        self._kayit_tarihi = deger.strip()

    @property
    def zaman(self):
        return self._zaman

    @zaman.setter
    def zaman(self, deger):
        if deger is not None:
            tarih_coz(deger, "Zaman")
            deger = deger.strip()
        self._zaman = deger

    def __str__(self):
        return f"{self.aciklama} ({self.yer})"


class FizikselDelil(Delil):
    def __init__(self, aciklama, yer, kayit_tarihi, zaman=None, kisi_id=None, id=None,
                 analiz_turu=None):
        super().__init__(aciklama, yer, kayit_tarihi, zaman, kisi_id, id)
        self.analiz_turu = analiz_turu

    def guvenilirlik(self):
        return 95

    def __str__(self):
        return "[Fiziksel] " + super().__str__() + " - analiz: " + str(self.analiz_turu)


class DijitalDelil(Delil):
    def __init__(self, aciklama, yer, kayit_tarihi, zaman=None, kisi_id=None, id=None,
                 kaynak=None):
        super().__init__(aciklama, yer, kayit_tarihi, zaman, kisi_id, id)
        self.kaynak = kaynak

    def guvenilirlik(self):
        if self.kaynak and str(self.kaynak).strip() != "":
            return 75
        return 40

    def __str__(self):
        kaynak = self.kaynak if self.kaynak else "kaynak belirsiz"
        return "[Dijital] " + super().__str__() + " - kaynak: " + kaynak


class TanikIfadesi(Delil):
    def __init__(self, aciklama, yer, kayit_tarihi, zaman=None, kisi_id=None, id=None,
                 tanik_id=None):
        super().__init__(aciklama, yer, kayit_tarihi, zaman, kisi_id, id)
        self.tanik_id = tanik_id

    def guvenilirlik(self):
        puan = 65
        if self.zaman is None:
            return puan
        fark = tarih_coz(self.kayit_tarihi, "Kayıt tarihi") - tarih_coz(self.zaman, "Zaman")
        gun = fark.days
        if gun < 0:
            gun = 0
        puan = puan - gun * 3
        if puan < 10:
            puan = 10
        return puan

    def __str__(self):
        return "[Tanık] " + super().__str__() + " - tanık no: " + str(self.tanik_id)
