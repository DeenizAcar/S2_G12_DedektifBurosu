# DedektifBurosu — Sunum Brief'i

> Bu dosya, projeyi **hiç görmemiş birine** (sunum hazırlayacak kişiye ya da yapay zekâya) verilmek
> için yazıldı. Projenin **tamamlanmış hâlini** anlatır. Sunumda bu dosyadaki bilgilerin dışına çıkma;
> emin olmadığın bir ayrıntı varsa en sondaki "Sunumdan önce doğrulanacaklar" bölümüne bak.

---

## 1. Tek cümlede proje

**DedektifBurosu**, dedektif bürolarının vakalarını, şüphelilerini ve delillerini yönettiği; şüphelilerin
**alibilerini delillerle karşılaştırıp çelişkileri otomatik bulan** ve her şüpheliye delillere dayalı bir
**şüphe puanı** hesaplayan, Soğuk Savaş dönemi bir devlet dairesi masası görünümünde tasarlanmış Python
masaüstü uygulamasıdır.

- **Ders:** MBP 207 Görsel Programlama (Python) — Dönem Sonu Projesi
- **Grup:** S2 · G12 · 3 kişi
- **Depo:** https://github.com/DeenizAcar/S2_G12_DedektifBurosu
- **Teslim:** 21 Aralık 2026, 12.00 (tek zip: `S2_G12_DedektifBurosu.zip`)

## 2. Problem ve çözüm

**Problem.** Bir soruşturmada onlarca ifade, delil ve zaman bilgisi birbirine karışır. "Ahmet saat 21'de
sinemadaydım diyor ama telefonu aynı saatte olay yerinin baz istasyonuna bağlanmış" gibi çelişkiler
dosyalar arasında kaybolur; dedektif hangi şüpheliye daha çok odaklanacağını sezgiyle seçer.

**Çözüm.** Uygulama bu bilgileri tek yerde toplar ve iki şeyi **kendisi** yapar:
1. **Alibi çelişkisi bulur:** Bir kişi belli bir aralıkta belli bir yerde olduğunu söylüyor; aynı aralıkta
   başka bir yerde olduğunu gösteren bir delil varsa bu çelişkidir.
2. **Şüphe puanı hesaplar (0–100):** Motif, delil sayısı, delilin güvenilirliği, olay anında olay yerinde
   olmak ve alibi çelişkileri puana girer. Şüpheliler puana göre sıralanır ve her puanın **dökümü**
   (hangi kalem kaç puan getirdi) gösterilir. Puan bir "kara kutu" değil, açıklanabilir.

**Hedef kullanıcı:** Özel dedektif büroları, küçük soruşturma ekipleri, polis okulu/kriminoloji öğrencileri.

## 3. Tasarım fikri: "Dedektifin Masası"

Uygulama sıradan bir form-tablo programı gibi görünmez. Soğuk Savaş dönemi bir devlet dairesindeki
dedektif masasına bakıyorsunuz: zeytin yeşili metal masa, krem formlar, kraft dosyalar, mürekkep
damgaları, daktilo yazısı. **Masadaki her nesne bir ekrana açılır.**

| Masadaki nesne | Açtığı ekran | Ne yapılır |
|---|---|---|
| Gelen Evrak'taki kraft dosyalar | Vaka Dosyası | Vakanın kişileri ve delilleri |
| Şahıs arşivi (fiş kutusu) | Şahıs Arşivi | Kişi ekle / listele / güncelle / sil |
| Daktilo | Yeni Vaka Kaydı | Vaka aç, düzenle, sil, durum değiştir |
| Mantar pano, kırmızı iplerle | İlişki Panosu | Şüpheli–delil ağı |
| Teleks şeridi | Zaman Çizelgesi | Alibiler ve deliller saat ekseninde, çelişkiler kırmızı |
| Not defteri | Şüphe Analizi | Şüphe puanı sıralaması, rapor, faili işaretleme |
| Radyo | — | Sesi aç / kapat |
| Damga ve ped | — | Masaya rastgele bir damga basar (küçük sürpriz) |

**Efektler:** Girişte personel kartına ad daktiloyla yazılır ve yeşil **ONAYLANDI** damgası basılır;
kayıt başarılıysa **KAYDEDİLDİ / GÜNCELLENDİ**, silinince kırmızı **İPTAL** damgası; hatalı girişte kart
titrer; vaka çözülünce **ÇÖZÜLDÜ** damgası. Daktilo, damga, kâğıt ve zil sesleri vardır.

**Tasarım notu:** Hiçbir hazır görsel veya ses dosyası kullanılmadı. Kâğıt, masa, mantar, kraft dokuları
ve damgalar **Pillow ile kodla üretilir**; sesler **Python ile sentezlenmiştir**. Belirli bir oyunun veya
filmin görünümü kopyalanmadı.

## 4. Ekranlar (toplam 8)

1. **Giriş** — Personel kimlik kartı. Dedektif sicil numarasını girer (`D-1042`). Doğrulanırsa adı karta yazılır.
2. **Masa (ana ekran)** — Dedektifin kendi vakaları kraft dosya olarak masada durur; her dosyada durum
   damgası vardır (AÇIK, SORUŞTURMADA, ÇÖZÜLDÜ, KAPANDI). Günlük durum raporu duruma göre sayıları gösterir.
3. **Şahıs Arşivi** — Sol listede arama; sağda "şahıs kartı". **Dört CRUD işlemi** burada.
4. **Yeni Vaka Kaydı** — Vaka formu; durum akışı kuralı uygulanır.
5. **Vaka Dosyası** — Vakadaki kişiler (şüpheli, tanık, kurban) ve deliller; delil ekle/düzenle/sil.
6. **İlişki Panosu** — Fotoğraflar ve kırmızı iplerle şüpheli–delil bağlantıları.
7. **Zaman Çizelgesi** — Her kişi bir şerit: alibisi mavi çubuk, delilleri işaretler (■ fiziksel, ● dijital,
   ▲ tanık ifadesi). Olay aralığı kırmızı taranır; alibiyle çelişen deliller **kırmızı halkayla** işaretlenir.
8. **Şüphe Analizi** — Solda puan sıralaması, sağda daktiloyla yazılan analiz raporu (çelişkiler ve puan
   dökümü). Dedektif bir şüpheliyi **fail olarak işaretler**, vaka çözülür.

**Doğrulama ve hata yönetimi:** Her giriş kutusu model sınıfında doğrulanır; hata, kullanıcıya kart
üzerinde anlaşılır bir cümleyle gösterilir (ör. "Tc 11 haneli olmalı ve sadece rakam içermeli."). Veri
tabanı kısıtları da anlamlı mesaja çevrilir (aynı TC'yi iki kez girme, fail olan kişiyi silme).

## 5. Mimari: üç katman

```
┌─────────────────────────────────────────────────────────────┐
│  ARAYÜZ (gui/)          CustomTkinter + Tkinter Canvas      │
│  Giriş · Masa · Şahıs Arşivi · Vaka · Pano · Çizelge · Analiz│
│  İş mantığı YOK, SQL YOK. Yalnızca çağırır ve gösterir.      │
└──────────────┬──────────────────────────────┬───────────────┘
               │ nesne oluşturur              │ metot çağırır
┌──────────────▼──────────────┐  ┌────────────▼───────────────┐
│  İŞ MANTIĞI (modeller/)     │  │  VERİ ERİŞİMİ              │
│  Kisi → Supheli/Tanik/      │  │  VeriTabani sınıfı         │
│        Dedektif             │  │  Tüm SQL burada,           │
│  Delil → Fiziksel/Dijital/  │  │  parametreli sorgular (?)  │
│          TanikIfadesi       │  └────────────┬───────────────┘
│  Vaka · Alibi · Sorusturma  │               │
└─────────────────────────────┘      ┌────────▼────────┐
                                     │  SQLite (.db)   │
                                     │  6 tablo        │
                                     └─────────────────┘
```

**Kural:** Katmanlar ayrı dosyalardadır. Arayüz hiçbir zaman SQL yazmaz; iş kuralları hiçbir zaman arayüzde
durmaz. Bu ayrım hem rubrikte puan getirir hem de kodu savunmayı kolaylaştırır.

## 6. Nesne yönelimli tasarım (sunumun en önemli bölümü)

**12 sınıf** (arayüz sınıfları hariç), **iki kalıtım ağacı**:

```
Kisi                                     Delil
 ├─ Supheli   (motif)                     ├─ FizikselDelil  (analiz türü: parmak izi, DNA...)
 ├─ Tanik     (güvenilirlik puanı)        ├─ DijitalDelil   (kaynak: baz istasyonu, kamera...)
 └─ Dedektif  (sicil no, vaka listesi)    └─ TanikIfadesi   (tanık, zamanla güvenilirliği düşer)

Vaka      — durum akışı, tarih doğrulaması
Alibi     — bir kişinin "şu aralıkta şu yerdeydim" iddiası
Sorusturma — analiz motoru: çelişki bulma + şüphe puanı (veri tabanına dokunmaz)
VeriTabani — tüm SQL işlemleri
```

**Ders kitabı kavramları ve projedeki karşılıkları:**

| Kavram | Projedeki somut örnek |
|---|---|
| **Kalıtım** | `Supheli`, `Tanik` ve `Dedektif`, `Kisi`'nin ortak alanlarını (ad, soyad, TC, telefon…) tekrar yazmadan devralır. `Delil` alt sınıfları da aynı şekilde. |
| **Kapsülleme** | Alanlar `_ad`, `_tc` gibi gizlidir; `@property` ve setter üzerinden erişilir. Setter'lar **hem nesne oluşturulurken hem sonradan** değer atanırken çalıştığı için kural delinemez. `Dedektif`'in vaka listesi dışarıdan doğrudan değiştirilemez, yalnızca `vaka_ata()` ile. |
| **Polimorfizm / override** | `guvenilirlik()` her delil türünde **farklı** hesaplanır; `Sorusturma` hangi tür olduğunu bilmeden aynı metodu çağırır. `__str__` da her alt sınıfta ("Şüpheli: …", "Tanık: …", "Dedektif: …") override edilir. |
| **`super()`** | Alt sınıflar ortak bilgileri `super().__init__(...)` ile ana sınıfa gönderir; böylece ana sınıftaki doğrulama alt sınıflarda da çalışır. |
| **Doğrulama (`ValueError`)** | Model sınıfı kuralı koyar ve `ValueError` fırlatır; arayüz yalnızca `try/except` ile yakalayıp gösterir. |
| **Tek sorumluluk** | `Sorusturma` yalnızca hesap yapar; `VeriTabani` yalnızca SQL; arayüz yalnızca gösterir. |

**Model sınıflarındaki iş kuralları (sunumda örnek olarak gösterilebilir):**
- `Kisi`: ad/soyad boş (ya da yalnızca boşluk) olamaz; TC 11 haneli ve yalnızca rakam; boşluklar temizlenerek saklanır.
- `Supheli`: motif boşluk olarak girilirse "motif yok" (`None`) sayılır; `motifi_var_mi()`.
- `Tanik`: güvenilirlik 0–100 arası **tam sayı**; `guvenilir_mi()` (eşik 60).
- `Dedektif`: sicil no `D-` + 4 rakam biçiminde, küçük harf büyütülür; aynı vaka aynı dedektife iki kez atanamaz.
- `Vaka`: durum akışı **Açık → Soruşturmada → Çözüldü / Kapandı**; geri dönüş yoktur, Çözüldü ve Kapandı son
  durumdur; tarihler `YYYY-AA-GG SS:DD` biçiminde doğrulanır.
- `Alibi`: bitiş başlangıçtan sonra olmalı; `aralikta_mi(zaman)`.

## 7. Analiz motoru (`Sorusturma`) — projenin "zekâsı"

### Alibi çelişkisi
Bir kişinin bir alibisi (`yer`, `başlangıç`–`bitiş`) ve o kişiyi bir yerde gösteren bir delili (`yer`, `zaman`)
varsa: **delilin zamanı alibi aralığında VE delilin yeri alibinin yerinden farklıysa → çelişki.**
Zamanı bilinmeyen deliller (örn. parmak izi) çelişki üretmez.

### Şüphe puanı (0–100)
| Kalem | Puan |
|---|---|
| Şüphelinin motifi var | +15 |
| Kişiye bağlı her delil | +10 × güvenilirlik oranı (güvenilirlik/100) |
| Delil, kişiyi **olay anında olay yerinde** gösteriyor | +10 (delil başına) |
| **Alibi çelişkisi** (en ağır kalem) | +30 (çelişki başına) |
| Delil kişinin alibisini **destekliyor** | 0 (şüpheyi artırmaz) |
| Toplam | en fazla 100'e kesilir |

Her şüpheli için **puan dökümü** gösterilir; hangi kalem kaç puan getirdi görünür. Bu, sunumda "yapay zekâ
mı?" sorusuna cevaptır: **hayır, açıklanabilir, kural tabanlı bir hesap**; her sayının sebebi okunur.

## 8. Veri tabanı (SQLite)

**6 tablo:**

```
dedektifler ──< vakalar >── kisiler (fail_id)
                  │
                  ├──< vaka_kisileri >── kisiler    (çoka-çok; rol: Şüpheli / Tanık / Kurban)
                  ├──< deliller      >── kisiler    (kisi_id: delilin işaret ettiği kişi; tanik_id)
                  └──< alibiler      >── kisiler
```

| Tablo | Rolü | Önemli kısıtlar |
|---|---|---|
| `dedektifler` | Büronun dedektifleri | `sicil_no` UNIQUE |
| `kisiler` | Vakalarla ilgili herkes | `tc_no` UNIQUE, 11 hane CHECK |
| `vakalar` | Soruşturmalar | FK `dedektif_id`, FK `fail_id`; `durum` CHECK; bitiş ≥ başlangıç CHECK |
| `vaka_kisileri` | Vaka–kişi ilişkisi ve **rol**, motif, tanık güvenilirliği | Bileşik PK, `ON DELETE CASCADE`; güvenilirlik 0–100 CHECK |
| `deliller` | Üç delil türü | FK `vaka_id`, `kisi_id`, `tanik_id`; `tur` CHECK |
| `alibiler` | Beyan edilen alibiler | FK `vaka_id`, `kisi_id`; bitiş > başlangıç CHECK |

**Tasarım kararları (sunumda sorulabilir):**
- **Rol neden `kisiler`'de değil, `vaka_kisileri`'nde?** Aynı kişi bir vakada tanık, başka bir vakada şüpheli
  olabilir; rol vakaya bağlıdır, kişiye değil. Motif de aynı sebeple orada tutulur.
- **Üç delil türü neden tek tabloda?** Ortak alanları çok (yer, zaman, açıklama); türe özgü sütunlar diğer
  türlerde `NULL` kalır. Bu, kalıtım ağacının veri tabanındaki karşılığıdır (tek tablo kalıtımı).
- **Tarihler neden metin?** `'YYYY-AA-GG SS:DD'` biçiminde metin karşılaştırması zaman sırasıyla aynı
  sonucu verir; ayrı bir tarih tipine gerek kalmaz.
- **Yabancı anahtar koruması:** `PRAGMA foreign_keys = ON`. Bir vakada **fail olarak kayıtlı kişi silinemez**
  (FOREIGN KEY engeller); bir **tanık silinirse** vakadaki rolü de silinir (`ON DELETE CASCADE`).
- **Güvenlik:** Tüm sorgular **parametrelidir** (`?`); SQL metni değerlerle birleştirilmez, bu yüzden SQL
  enjeksiyonu mümkün değildir. `VeriTabani`'nın testlerinden biri bunu doğrudan dener.
- **Veri tabanı dosyası yoksa** `VeriTabani` ilk açılışta `veritabani.sql` dosyasını çalıştırır (tablolar +
  örnek veri). Dosya varsa dokunmaz; yoksa her açılışta veriler silinirdi.

## 9. Demo senaryosu: "Moda Sahafı Cinayeti"

Uygulamada hazır gelen vaka. Sunumda **canlı çözülür**.

**Olay.** Sahaf sahibi Kemal Aksoy, 14 Kasım 2026 akşamı 21:00–22:00 arasında dükkânında ölü bulundu.
Kasa açık, nadir kitap rafı dağınık.

**Şüpheliler:**
| Şüpheli | Motif | Alibisi | Gerçek durum |
|---|---|---|---|
| **Selin Aksoy** (yeğen) | Tek mirasçı | Evde dizi izliyordu | Akıllı TV kaydı alibisini **doğruluyor** → şüphe artmaz |
| **Murat Demir** (rakip sahaf) | Borç, kavga | Restoranda arkadaşıyla | Ödeme fişi + tanık **doğruluyor** |
| **Hakan Erdem** (koleksiyoner) | Aynı gün tartışma | Eve gidip uyudu | Dükkânda parmak izi var **ama olaydan önce** bırakılmış; kavgayı komşu 18:00'de duymuş |
| **Can Yıldız** (çırak) | Çaldığı kitaplar ortaya çıkıyordu | Sinemadaydım (19:30–22:00) | **Çelişki:** telefonu 21:20'de dükkânın baz istasyonuna bağlı, komşu 21:40'ta dükkândan çıkarken görmüş, kasada parmak izi |

**Canlı demo akışı (~4–5 dakika):**
1. `D-1042` ile giriş → kart daktiloyla "NUR KAYA" yazılır, **ONAYLANDI** damgası basılır.
2. Masada vaka dosyaları, durum raporu; Moda Sahafı dosyasında **SORUŞTURMADA** damgası.
3. **Şahıs Arşivi:** yanlış TC gir → kendi yazdığımız hata mesajı; yeni kişi ekle → **KAYDEDİLDİ**; sil → **İPTAL**;
   fail olarak kayıtlı bir kişiyi silmeyi dene → veri tabanı engeller.
4. **Zaman Çizelgesi:** Can'ın mavi "Kadıköy Sineması" alibi çubuğunun içinde, dükkânı gösteren iki delil
   **kırmızı halkayla** işaretlenmiş. "Çelişki!"
5. **Şüphe Analizi:** Can **ilk sırada**. Puan dökümü okunur: motif + güvenilirlik çarpanlı deliller + olay anı
   + alibi çelişkisi. Selin ve Murat'ın puanı düşük çünkü delilleri alibilerini destekliyor.
6. Can'ı **fail olarak işaretle** → büyük kırmızı **ÇÖZÜLDÜ** damgası → masaya dön, dosyada artık ÇÖZÜLDÜ yazıyor.

## 10. Teknolojiler
| | |
|---|---|
| Dil | Python 3 |
| Arayüz | CustomTkinter (pencere, giriş kutuları, düğmeler); Tkinter `Canvas` (masa ve çizimler); `ttk.Treeview` (listeler) |
| Görsel | Pillow (dokular, damgalar, silüetler) |
| Ses | `winsound` (Python ile hazır gelir) + kodla sentezlenmiş `.wav` dosyaları |
| Veri tabanı | SQLite (`sqlite3`, Python ile hazır gelir) |
| Geliştirme | PyCharm, Git / GitHub |
| Kurulum | `requirements.txt`: `customtkinter`, `pillow` |

## 11. Ekip ve iş bölümü

| Üye | GitHub | Back end (OOP) | Ekranlar |
|---|---|---|---|
| **Deniz Acar** | DeenizAcar | `Kisi`, `Supheli`, `Tanik`, `Dedektif`, `VeriTabani` | Giriş, Masa, Şahıs Arşivi |
| **Ahmet Rasim Vural** | AhmetRasimVural | `Delil`, `FizikselDelil`, `DijitalDelil`, `TanikIfadesi` | Vaka Dosyası, İlişki Panosu |
| **Xavnetex** *(ad-soyad eklenecek)* | Xavnetex | `Vaka`, `Alibi`, `Sorusturma` | Yeni Vaka, Zaman Çizelgesi, Şüphe Analizi |

**Önemli:** Hocanın kuralı gereği her öğrenci **yalnızca kendi yazdığı sınıfları** anlatır ve savunur. Bu
yüzden sunumda herkes kendi bölümünü kendi sesiyle anlatmalıdır.

## 12. Yapay zekâ kullanımı (dürüst ve eksiksiz beyan)

Hocanın kuralına göre katman bazında:

| Katman | YZ kullanımı | Bizim uygulamamız |
|---|---|---|
| Arayüz (GUI) | Serbest | Arayüz kodu, dokular, efektler, sesler Claude ile üretildi |
| **Back end (OOP iş mantığı)** | Kod üretimi yasak | **Tüm model sınıfları ve `VeriTabani` öğrenciler tarafından yazıldı.** YZ yalnızca kavram anlattı, hataların yerini ve nedenini söyledi (hoca bunu 23.11.2026'da onayladı); düzeltmeleri öğrenciler yaptı |
| Veri tabanı (SQL, şema) | İhtiyaç hâlinde | `VeriTabani` sınıfını öğrenci yazdı; tablo tasarımı, örnek veri ve sorgu metinleri Claude ile hazırlandı |
| Dokümantasyon | Serbest | README, diyagram, sunum |

Beyan README'nin "Yapay Zekâ Kullanım Beyanı" bölümündedir. Sunumda bu konuyu **saklama, kendin aç**:
"Arayüzü yapay zekâyla hızlıca kurduk; zamanımızı OOP tasarımına ve kendi yazdığımız sınıflara ayırdık."

## 13. Önerilen sunum akışı (süre hocanın duyuracağı kurala göre ayarlanır)

| # | Slayt | Süre | Kim |
|---|---|---|---|
| 1 | Başlık: proje adı, ekip, ders | 0:20 | Biri |
| 2 | Problem: dağınık ifadeler, kaçan çelişkiler | 0:40 | Biri |
| 3 | Çözüm: tek cümlelik fikir + masa görseli | 0:40 | Biri |
| 4 | **Canlı demo** (bölüm 9) | 4:00 | Biri anlatır, biri kullanır |
| 5 | Mimari: üç katman şeması | 0:40 | Biri |
| 6 | OOP: iki kalıtım ağacı, 12 sınıf | 1:00 | — |
| 7 | **Deniz:** `Kisi` ailesi + `VeriTabani` (setter, `super()`, parametreli sorgu) | 1:00 | Deniz |
| 8 | **Ahmet:** `Delil` ailesi (polimorfizm: `guvenilirlik()`) | 1:00 | Ahmet |
| 9 | **Xavnetex:** `Vaka` durum akışı, `Alibi`, `Sorusturma` algoritması | 1:00 | Xavnetex |
| 10 | Veri tabanı: ER diyagramı, kısıtlar, tasarım kararları | 0:50 | Biri |
| 11 | GitHub süreci: commit geçmişi, katkı dağılımı | 0:30 | Biri |
| 12 | Zorluklar ve öğrendiklerimiz | 0:40 | Hepsi |
| 13 | Sonuç ve sorular | 0:20 | — |

**Görsel öneriler:** Her slayta **uygulamadan ekran görüntüsü** koy (masa, zaman çizelgesi kırmızı halkalarla,
şüphe analizi). Kod slaytlarında 10–15 satırı geçme; tek bir setter veya `super()` çağrısı yeter. Diyagramlar
(`sinif_diyagrami.pdf`) teslim dosyalarında hazır olacak, slayta yerleştir. Renk paleti uygulamayla aynı olsun:
zeytin yeşili `#3b4236`, krem `#ece3c8`, damga kırmızısı `#9e2a22`, pirinç `#b08d3c`. Yazı tipi: daktilo
(`Courier New`).

## 14. Soru–cevap hazırlığı (bireysel 20 puan buna bağlı)

Hoca her öğrenciye **kendi yazdığı kodu** soracak ("bu satırı neden yazdın?", "şunu değiştirirsek ne olur?").
Aşağıdakiler muhtemel sorulardır; cevapları öğrenciler kendi kelimeleriyle söyleyebilmeli.

**Deniz'in bölümü (`Kisi`, alt sınıflar, `VeriTabani`):**
- `tc` setter'ı neden `__init__` içinden *dolaylı* çağrılıyor? → `self.tc = tc` atama değil, setter çağrısıdır; kural
  hem oluştururken hem sonradan değer atarken çalışır.
- `strip()` neden setter'ın içinde de var, `__init__`'te yetmez miydi? → Güncelleme `__init__`'ten geçmez, doğrudan setter'a gider.
- `Supheli` neden motifi `super().__init__`'e göndermiyor? → Motif yalnızca şüpheliye özgü; ortak alanlar ana sınıfa gider.
- `motif` boşken neden `""` değil `None` saklıyoruz? → Veri tabanında `NULL`, `motifi_var_mi()` ve şüphe puanı için tek anlam.
- `Tanik.guvenilirlik` için önce `isinstance`, sonra aralık kontrolü neden bu sırada? → Metin bir sayıyla karşılaştırılırsa `TypeError` olur, `ValueError` değil.
- `Dedektif._vakalar` neden alt çizgili? → Dışarıdan doğrudan değiştirilmesin, yalnızca `vaka_ata()` ile.
- `?` yer tutucusu neden? → SQL enjeksiyonunu önler, değerler SQL metninin parçası olmaz.
- Neden `commit()`? → INSERT/UPDATE/DELETE sonrası değişiklik kalıcı olur; okuma sorgularında gerekmez.
- Veri tabanı dosyası varken `.sql` neden çalıştırılmıyor? → Dosyanın başındaki `DROP TABLE` komutları bütün verileri silerdi.
- Neden `Path(__file__)` ve `"../veritabani.sql"` değil? → Program nereden çalıştırılırsa çalıştırılsın dosyanın yeri doğru bulunur.
- `kisi_sil`'de neden `try/except` yok? → Hata arayüze ulaşmalı ki kullanıcıya anlamlı mesaj gösterilsin; metot içinde yutulursa "kaydedildi" sanılırdı.

**Genel sorular (herkes):**
- Neden SQLite? → Kurulum gerektirmez, `.db` tek dosya, ders için yeterli.
- Kalıtımı nerede kullandınız ve neden anlamlı? → `guvenilirlik()` ve `__str__` alt sınıflarda farklı çalışıyor; sadece veri taşımıyorlar.
- Şüphe puanı yapay zekâ mı? → Hayır. Açıklanabilir kural tabanlı hesap; her kalemin puanı döküm olarak gösterilir.
- Yapay zekâyı nerede kullandınız? → Bölüm 12.
- Ekranlar neden iş mantığı içermiyor? → Üç katman: arayüz yalnızca çağırır ve gösterir.

## 15. Rubrik ile eşleme (sunumda bunu hissettir)

| Kriter (puan) | Projedeki kanıt |
|---|---|
| OOP tasarımı ve kod kalitesi (25) | 12 sınıf (asgari 5), 2 kalıtım ağacı, `@property`/setter, tek sorumluluk, tekrarsız kod |
| Veri tabanı (15) | 6 tablo (asgari 3), PK/FK/NOT NULL/CHECK, tek `VeriTabani` sınıfı, parametreli sorgular, `veritabani.sql` |
| Arayüz ve işlevsellik (15) | 8 ekran (asgari 3), 4 CRUD arayüzden, doğrulama + anlamlı hata mesajı |
| Dokümantasyon (10) | README, UML sınıf diyagramı, ekran görüntüleri (açıklamalı), YZ beyanı |
| GitHub (5) | Anlamlı Türkçe commit mesajları, her üye kendi hesabından commit |
| Sunum ve soru–cevap (20, bireysel) | Herkes kendi bölümünü anlatır ve savunur |
| Bireysel katkı (10, bireysel) | Her üyenin en az bir iş mantığı sınıfı tamamen kendisine ait |

## 16. Sunum dili için notlar
- Türkçe, sade ve kendinden emin. "Yapay zekâ yaptı" değil, "**biz tasarladık, yazdık, test ettik**".
- Teknik terimi söyleyince **hemen bir cümleyle örneğe bağla** ("kapsülleme: TC'yi yanlış girersen sınıf kabul etmez").
- Demo sırasında **sessiz kalma**; her tıklamada ne olduğunu söyle.
- Demo bozulursa yedek: önceden alınmış ekran görüntüleri ve kısa bir ekran kaydı.

---

## ⚠️ Sunumdan önce doğrulanacaklar

Bu brief tamamlanmış hâli anlatıyor. Aşağıdaki maddeler **yazıldığı gün** hazır olmayabilir; sunumdan önce
her birini uygulamada kontrol edip yanındaki kutuyu işaretle, **olmayan şeyi sunumda anlatma**:

- [ ] `modeller/delil.py` (`Delil`, `FizikselDelil`, `DijitalDelil`, `TanikIfadesi`) yazıldı mı? Her birinin `guvenilirlik()` değeri ve hesabı tablodakiyle aynı mı? (Bölüm 6 ve 7 buna dayanıyor.)
- [ ] **Vaka Dosyası** ekranı çalışıyor mu (kişiler + deliller, delil CRUD)?
- [ ] **İlişki Panosu** ekranı çalışıyor mu?
- [ ] `VeriTabani`'nda vaka ve delil metotları yazıldı mı (`vaka_getir`, `vaka_ekle`, `vaka_guncelle`, `vaka_sil`, `vaka_supheliler`, `vaka_alibileri`, `vaka_delilleri`)? Bunlar yoksa Yeni Vaka, Zaman Çizelgesi ve Şüphe Analizi ekranları "metot henüz yok" der ve demo (Bölüm 9) çalışmaz.
- [ ] Demo vakasında Can en yüksek şüphe puanını alıyor mu, Selin ve Murat düşük mü? (Puan sayıları delil sınıflarına bağlı; slayta yazmadan önce gerçek değerleri uygulamadan oku.)
- [ ] Vaka çözülünce **ÇÖZÜLDÜ** damgası ve masadaki dosya güncellemesi çalışıyor mu?
- [ ] README'de Ahmet ve Xavnetex'in **ad-soyadları** yazılı mı?
- [ ] Teslim dosyaları hazır mı: `sinif_diyagrami.pdf`, `ekran_goruntuleri.pdf`, `sunum.pdf/.pptx`, `commit_gecmisi.pdf`, `veritabani.sql`, README?
- [ ] Üyelerin commit sayıları ve görev dağılımı README ile uyuşuyor mu?
