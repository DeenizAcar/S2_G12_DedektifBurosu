import sqlite3
from pathlib import Path


class VeriTabani:
    def __init__(self, dosya_yolu):
        dosya_yolu = Path(dosya_yolu)
        daha_once_var_mi = dosya_yolu.exists()

        self.baglanti = sqlite3.connect(dosya_yolu)
        self.baglanti.execute("PRAGMA foreign_keys = ON")

        if not daha_once_var_mi:
            sql_yolu = Path(__file__).resolve().parent.parent / "veritabani.sql"
            sql_betigi = sql_yolu.read_text(encoding="utf-8")
            self.baglanti.executescript(sql_betigi)
            self.baglanti.commit()

    def dedektif_bul(self, sicil_no):
        sorgu = "SELECT id, ad, soyad, sicil_no FROM dedektifler WHERE sicil_no = ?"
        imlec = self.baglanti.execute(sorgu, (sicil_no,))
        return imlec.fetchone()

    def dedektif_vakalari(self, dedektif_id):
        sorgu = "SELECT id, baslik, durum, olay_baslangic FROM vakalar WHERE dedektif_id = ? ORDER BY olay_baslangic"
        imlec = self.baglanti.execute(sorgu, (int(dedektif_id),))
        return imlec.fetchall()

    def kapat(self):
        self.baglanti.close()

    def kisileri_listele(self):
        sorgu = "SELECT id, ad, soyad, tc_no, dogum_tarihi, telefon, adres FROM kisiler ORDER BY soyad, ad"
        imlec = self.baglanti.execute(sorgu)
        return imlec.fetchall()

    def kisi_ekle(self, kisi):
        sorgu = "INSERT INTO kisiler (ad, soyad, tc_no, dogum_tarihi, telefon, adres) VALUES (?, ?, ?, ?, ?, ?)"
        degerler = (kisi.ad, kisi.soyad, kisi.tc, kisi.d_tarihi, kisi.telefon, kisi.adres)
        imlec = self.baglanti.execute(sorgu, degerler)
        self.baglanti.commit()
        kisi.id = imlec.lastrowid
        return kisi.id

    def kisi_guncelle(self, kisi):
        sorgu = "UPDATE kisiler SET ad = ?, soyad = ?, tc_no = ?, dogum_tarihi = ?, telefon = ?, adres = ? WHERE id = ?"
        degerler = (kisi.ad, kisi.soyad, kisi.tc, kisi.d_tarihi, kisi.telefon, kisi.adres, kisi.id)
        self.baglanti.execute(sorgu, degerler)
        self.baglanti.commit()

    def kisi_sil(self, kisi_id):
        sorgu = "DELETE FROM kisiler WHERE id = ?"
        degerler = (kisi_id,)
        self.baglanti.execute(sorgu, degerler)
        self.baglanti.commit()

    # ---------------- VAKA ----------------
    def vaka_getir(self, vaka_id):
        sorgu = ("SELECT id, baslik, aciklama, olay_yeri, olay_baslangic, olay_bitis, "
                 "durum, dedektif_id, fail_id FROM vakalar WHERE id = ?")
        return self.baglanti.execute(sorgu, (vaka_id,)).fetchone()

    def vaka_supheliler(self, vaka_id):
        sorgu = ("SELECT k.id, k.ad, k.soyad, vk.motif "
                 "FROM vaka_kisileri vk JOIN kisiler k ON k.id = vk.kisi_id "
                 "WHERE vk.vaka_id = ? AND vk.rol = 'Şüpheli' "
                 "ORDER BY k.soyad, k.ad")
        return self.baglanti.execute(sorgu, (vaka_id,)).fetchall()

    def vaka_alibileri(self, vaka_id):
        sorgu = ("SELECT kisi_id, yer, baslangic, bitis, aciklama, id "
                 "FROM alibiler WHERE vaka_id = ? ORDER BY baslangic")
        return self.baglanti.execute(sorgu, (vaka_id,)).fetchall()

    def vaka_delilleri(self, vaka_id):
        sorgu = ("SELECT id, kisi_id, tur, aciklama, yer, zaman, kayit_tarihi, "
                 "analiz_turu, kaynak, tanik_id "
                 "FROM deliller WHERE vaka_id = ? ORDER BY zaman")
        return self.baglanti.execute(sorgu, (vaka_id,)).fetchall()

    def vaka_ekle(self, vaka):
        sorgu = ("INSERT INTO vakalar (baslik, aciklama, olay_yeri, olay_baslangic, "
                 "olay_bitis, durum, dedektif_id, fail_id) VALUES (?, ?, ?, ?, ?, ?, ?, ?)")
        degerler = (vaka.baslik, vaka.aciklama, vaka.olay_yeri, vaka.olay_baslangic,
                    vaka.olay_bitis, vaka.durum, vaka.dedektif_id, vaka.fail_id)
        imlec = self.baglanti.execute(sorgu, degerler)
        self.baglanti.commit()
        vaka.id = imlec.lastrowid
        return vaka.id

    def vaka_guncelle(self, vaka):
        sorgu = ("UPDATE vakalar SET baslik = ?, aciklama = ?, olay_yeri = ?, "
                 "olay_baslangic = ?, olay_bitis = ?, durum = ?, dedektif_id = ?, "
                 "fail_id = ? WHERE id = ?")
        degerler = (vaka.baslik, vaka.aciklama, vaka.olay_yeri, vaka.olay_baslangic,
                    vaka.olay_bitis, vaka.durum, vaka.dedektif_id, vaka.fail_id, vaka.id)
        self.baglanti.execute(sorgu, degerler)
        self.baglanti.commit()

    def vaka_sil(self, vaka_id):
        # deliller, alibiler ve vaka_kisileri ON DELETE CASCADE ile silinir
        self.baglanti.execute("DELETE FROM vakalar WHERE id = ?", (vaka_id,))
        self.baglanti.commit()

    # ---------------- VAKA DOSYASI ----------------
    def vaka_kisileri(self, vaka_id):
        sorgu = ("SELECT k.id, k.ad, k.soyad, vk.rol, vk.motif, vk.guvenilirlik "
                 "FROM vaka_kisileri vk JOIN kisiler k ON k.id = vk.kisi_id "
                 "WHERE vk.vaka_id = ? ORDER BY vk.rol, k.soyad, k.ad")
        return self.baglanti.execute(sorgu, (vaka_id,)).fetchall()

    def vaka_kisi_ekle(self, vaka_id, kisi_id, rol, motif=None, guvenilirlik=None):
        sorgu = ("INSERT INTO vaka_kisileri (vaka_id, kisi_id, rol, motif, guvenilirlik) "
                 "VALUES (?, ?, ?, ?, ?)")
        self.baglanti.execute(sorgu, (vaka_id, kisi_id, rol, motif, guvenilirlik))
        self.baglanti.commit()

    def vaka_kisi_sil(self, vaka_id, kisi_id):
        self.baglanti.execute("DELETE FROM vaka_kisileri WHERE vaka_id = ? AND kisi_id = ?",
                              (vaka_id, kisi_id))
        self.baglanti.commit()

    def delil_ekle(self, vaka_id, tur, delil, analiz_turu=None, kaynak=None, tanik_id=None):
        # tur: 'Fiziksel', 'Dijital' veya 'Tanık İfadesi'; delil: Delil nesnesi
        sorgu = ("INSERT INTO deliller (vaka_id, kisi_id, tur, aciklama, yer, zaman, "
                 "kayit_tarihi, analiz_turu, kaynak, tanik_id) "
                 "VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)")
        degerler = (vaka_id, delil.kisi_id, tur, delil.aciklama, delil.yer, delil.zaman,
                    delil.kayit_tarihi, analiz_turu, kaynak, tanik_id)
        imlec = self.baglanti.execute(sorgu, degerler)
        self.baglanti.commit()
        delil.id = imlec.lastrowid
        return delil.id

    def delil_guncelle(self, tur, delil, analiz_turu=None, kaynak=None, tanik_id=None):
        sorgu = ("UPDATE deliller SET kisi_id = ?, tur = ?, aciklama = ?, yer = ?, "
                 "zaman = ?, kayit_tarihi = ?, analiz_turu = ?, kaynak = ?, tanik_id = ? "
                 "WHERE id = ?")
        degerler = (delil.kisi_id, tur, delil.aciklama, delil.yer, delil.zaman,
                    delil.kayit_tarihi, analiz_turu, kaynak, tanik_id, delil.id)
        self.baglanti.execute(sorgu, degerler)
        self.baglanti.commit()

    def delil_sil(self, delil_id):
        self.baglanti.execute("DELETE FROM deliller WHERE id = ?", (delil_id,))
        self.baglanti.commit()