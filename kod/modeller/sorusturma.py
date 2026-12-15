"""Sorusturma sınıfı: analiz motoru. Veritabanına dokunmaz, yalnızca hesap yapar."""

# guvenilirlik() 0-100 arası değer döndürür (Ahmet'in Delil sınıfları ile anlaşıldığında netleştirilecek).
GUVENILIRLIK_UST = 100

# Şüphe puanı ağırlıkları (kalemlerin toplamı min ile 100'e kesilir).
MOTIF_PUANI = 15
DELIL_TEMEL_PUANI = 10      # × güvenilirlik oranı
OLAY_ANI_YERI_PUANI = 10    # delil başına
CELISKI_PUANI = 30          # alibi çelişkisi başına (en ağır kalem)
PUAN_USTU = 100


def ayni_yer(a, b):
    return str(a).strip().lower() == str(b).strip().lower()


class Sorusturma:
    def __init__(self, vaka, supheliler, deliller, alibiler):
        self._vaka = vaka
        self._supheliler = list(supheliler)
        self._deliller = list(deliller)
        self._alibiler = list(alibiler)   # Alibi nesneleri

    def _guvenilirlik_orani(self, delil):
        deger = delil.guvenilirlik()
        if deger < 0 or deger > GUVENILIRLIK_UST:
            raise ValueError("Güvenilirlik 0-" + str(GUVENILIRLIK_UST)
                             + " arasında olmalı: " + str(deger))
        return deger / GUVENILIRLIK_UST

    # ---------- sorgular ----------
    def kisinin_delilleri(self, kisi_id):
        return [d for d in self._deliller if d.kisi_id == kisi_id]

    def kisinin_alibileri(self, kisi_id):
        return [a for a in self._alibiler if a.kisi_id == kisi_id]

    def alibi_celiskileri(self, kisi_id):
        """Delil zamanı alibi aralığında ve delil yeri alibi yerinden farklıysa çelişki.

        Zamanı None olan delil çelişki üretmez.
        """
        sonuc = []
        for alibi in self.kisinin_alibileri(kisi_id):
            for delil in self.kisinin_delilleri(kisi_id):
                if delil.zaman is None:
                    continue
                if alibi.aralikta_mi(delil.zaman) and not ayni_yer(delil.yer, alibi.yer):
                    sonuc.append((alibi, delil))
        return sonuc

    def celiskili_mi(self, kisi_id):
        return len(self.alibi_celiskileri(kisi_id)) > 0

    def _alibiyi_destekliyor_mu(self, delil):
        """Delil, kişinin bir alibisinin aralığında ve aynı yerde mi?"""
        if delil.zaman is None:
            return False
        for alibi in self.kisinin_alibileri(delil.kisi_id):
            if alibi.aralikta_mi(delil.zaman) and ayni_yer(delil.yer, alibi.yer):
                return True
        return False

    # ---------- puanlama ----------
    def _ham_kalemler(self, kisi_id):
        kalemler = []
        for supheli in self._supheliler:
            if supheli.id == kisi_id and supheli.motifi_var_mi():
                kalemler.append(("Motif var", MOTIF_PUANI))

        for delil in self.kisinin_delilleri(kisi_id):
            ad = type(delil).__name__
            if self._alibiyi_destekliyor_mu(delil):
                # Alibiyi doğrulayan delil şüpheyi artırmaz.
                kalemler.append((ad + " (" + delil.yer + "): alibiyi destekliyor", 0))
                continue
            puan = round(DELIL_TEMEL_PUANI * self._guvenilirlik_orani(delil), 1)
            kalemler.append((ad + " (" + delil.yer + "), güvenilirlik çarpanlı", puan))
            if (self._vaka.olay_aninda_mi(delil.zaman)
                    and ayni_yer(delil.yer, self._vaka.olay_yeri)):
                kalemler.append((ad + ": olay anında olay yerinde gösteriyor",
                                 OLAY_ANI_YERI_PUANI))

        for alibi, delil in self.alibi_celiskileri(kisi_id):
            kalemler.append(("Alibi çelişkisi: '" + alibi.yer + "' dediği aralıkta "
                             + type(delil).__name__ + " onu '" + delil.yer
                             + "' yerinde gösteriyor", CELISKI_PUANI))
        return kalemler

    def puan_detayi(self, kisi_id):
        kalemler = self._ham_kalemler(kisi_id)
        toplam = sum(p for _, p in kalemler)
        if toplam > PUAN_USTU:
            kalemler.append(("Üst sınır (" + str(PUAN_USTU) + ") uygulandı",
                             round(PUAN_USTU - toplam, 1)))
        return kalemler

    def supheli_puani(self, kisi_id):
        toplam = sum(p for _, p in self._ham_kalemler(kisi_id))
        return int(round(min(PUAN_USTU, toplam)))

    def siralama(self):
        puanlar = [(s, self.supheli_puani(s.id)) for s in self._supheliler]
        return sorted(puanlar, key=lambda ikili: ikili[1], reverse=True)

    def zaman_cizelgesi(self):
        olaylar = []
        for d in self._deliller:
            if d.zaman is not None:
                olaylar.append((d.zaman, "delil", d.kisi_id,
                                type(d).__name__ + ": " + d.yer))
        for a in self._alibiler:
            olaylar.append((a.baslangic, "alibi_baslangic", a.kisi_id,
                            a.yer + " alibisi başlıyor"))
            olaylar.append((a.bitis, "alibi_bitis", a.kisi_id,
                            a.yer + " alibisi bitiyor"))
        # 'YYYY-MM-DD HH:MM' metinleri sözlük sırasıyla zaman sırasındadır.
        return sorted(olaylar, key=lambda o: o[0])
