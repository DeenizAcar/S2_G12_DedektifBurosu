"""Alibi sınıfı: bir kişinin belirli bir aralıkta belirli bir yerde olduğu iddiası."""

from .tarih import tarih_coz


class Alibi:
    def __init__(self, kisi_id, yer, baslangic, bitis, aciklama=None, id=None):
        self._baslangic = None
        self._bitis = None
        self.kisi_id = kisi_id
        self.yer = yer
        self.baslangic = baslangic
        self.bitis = bitis
        self.aciklama = aciklama
        self.id = id

    @property
    def id(self):
        return self._id

    @id.setter
    def id(self, deger):
        self._id = deger

    @property
    def kisi_id(self):
        return self._kisi_id

    @kisi_id.setter
    def kisi_id(self, deger):
        if deger is None:
            raise ValueError("Alibinin bir kişisi olmalı.")
        self._kisi_id = deger

    @property
    def yer(self):
        return self._yer

    @yer.setter
    def yer(self, deger):
        if deger is None or str(deger).strip() == "":
            raise ValueError("Alibi yeri boş olamaz.")
        self._yer = str(deger).strip()

    # alibiler tablosundaki CHECK bitis > baslangic olduğu için eşitlik de hata.
    @property
    def baslangic(self):
        return self._baslangic

    @baslangic.setter
    def baslangic(self, deger):
        baslangic = tarih_coz(deger, "Alibi başlangıcı")
        if self._bitis is not None:
            if tarih_coz(self._bitis, "Alibi bitişi") <= baslangic:
                raise ValueError("Alibi bitişi başlangıçtan sonra olmalı.")
        self._baslangic = deger.strip()

    @property
    def bitis(self):
        return self._bitis

    @bitis.setter
    def bitis(self, deger):
        bitis = tarih_coz(deger, "Alibi bitişi")
        if self._baslangic is not None:
            if bitis <= tarih_coz(self._baslangic, "Alibi başlangıcı"):
                raise ValueError("Alibi bitişi başlangıçtan sonra olmalı.")
        self._bitis = deger.strip()

    def aralikta_mi(self, zaman):
        """zaman alibi aralığında mı (uçlar dahil)? None ise False."""
        if zaman is None:
            return False
        return self._baslangic <= zaman <= self._bitis

    def __str__(self):
        return self._yer + " (" + self._baslangic + " - " + self._bitis + ")"
