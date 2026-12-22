# Dedektif Bürosu

MBP 207 Görsel Programlama dönem sonu projesi (S2 · G12).

Depo: https://github.com/DeenizAcar/S2_G12_DedektifBurosu

## 1. Ekip ve senaryo

| Öğrenci | GitHub | Sorumlu olduğu sınıflar | GUI ekranı |
|---|---|---|---|
| Deniz Acar | [DeenizAcar](https://github.com/DeenizAcar) | `Kisi`, `Supheli`, `Tanik`, `Dedektif`, `VeriTabani` | Giriş, masa, şahıs arşivi |
| Ahmet Rasim Vural | [AhmetRasimVural](https://github.com/AhmetRasimVural) | `Delil`, `FizikselDelil`, `DijitalDelil`, `TanikIfadesi` | Vaka dosyası, ilişki panosu |
| Haktan Yürür | [Xavnetex](https://github.com/Xavnetex) | `Vaka`, `Alibi`, `Sorusturma` | Yeni vaka, zaman çizelgesi, şüphe analizi |

**Grup:** 12 · **Senaryo:** Dedektif bürosu

## 2. Senaryonun tanımı

Uygulama; dedektif bürolarının vakalarını, şüphelilerini ve delillerini yönetir.

- Dedektif sicil numarasıyla giriş yapar ve kendi vakalarını görür.
- Vaka durumu sırayla ilerler: Açık → Soruşturmada → Çözüldü / Kapandı.
- Her delilin güvenilirliği türüne göre hesaplanır. Fiziksel delil yüksek ve sabittir, dijital delil kaynağına bağlıdır, tanık ifadesi zamanla düşer.
- Bir delil, şüphelinin alibisindeki zaman aralığında başka bir yeri gösteriyorsa alibi çelişkisi sayılır.
- Şüpheliler motif, delil ve çelişkilere göre puanlanıp sıralanır. Fail işaretlenince vaka çözülür.
- Örnek veride "Moda Sahafı Cinayeti" vardır. Çelişki yalnızca gerçek failde (Can Yıldız) çıkar; diğer şüpheliler yanıltıcı ipuçlarıdır.

## 3. Sınıf diyagramı

[sinif_diyagrami.pdf](sinif_diyagrami.pdf)

| Sınıf | Açıklama |
|---|---|
| `Kisi` → `Supheli`, `Tanik`, `Dedektif` | Kişi bilgileri ve doğrulama kuralları. Alt sınıflar rolüne özgü alanları ekler. |
| `Delil` → `FizikselDelil`, `DijitalDelil`, `TanikIfadesi` | Her alt sınıf `guvenilirlik()` metodunu farklı hesaplar. |
| `Vaka` | Vaka bilgileri ve durum akışı. |
| `Alibi` | Bir kişinin bir zaman aralığında bir yerde olduğu iddiası (`aralikta_mi`). |
| `Sorusturma` | Alibi çelişkisi tespiti ve şüphe puanı. |
| `VeriTabani` | Bütün SQL işlemleri, parametreli sorgularla. |

Doğrulama kuralları model sınıflarındadır; hatalı değerde setter `ValueError` fırlatır, GUI hatayı yakalayıp mesaj gösterir.

## 4. Veri tabanı

SQLite, 6 tablo. Şema ve örnek veri: [veritabani.sql](veritabani.sql)

| Tablo | Açıklama |
|---|---|
| `dedektifler` | Sicil numarasıyla giriş yapan dedektifler. |
| `kisiler` | Şüpheli, tanık ve kurbanların kişi bilgileri. |
| `vakalar` | Vakalar. `dedektif_id` ve `fail_id` yabancı anahtardır. |
| `vaka_kisileri` | Vaka–kişi çoktan çoğa ilişkisi. Rol (Şüpheli, Tanık, Kurban) ve motif burada tutulur. |
| `deliller` | Deliller. Tür: Fiziksel, Dijital, Tanık İfadesi. Türe özgü sütunlar diğer türlerde NULL kalır. |
| `alibiler` | Kişinin vaka sırasındaki yer ve zaman iddiası. |

Birincil anahtar, yabancı anahtar, NOT NULL ve CHECK kısıtları tanımlıdır; `PRAGMA foreign_keys = ON` kullanılır. Tarihler `YYYY-MM-DD HH:MM` biçimindedir.

## 5. Arayüz

Uygulama, Soğuk Savaş dönemi bir devlet dairesindeki dedektif masası olarak tasarlandı. Masadaki nesnelere tıklayarak ekranlara geçilir.

| Masadaki nesne | Açılan ekran |
|---|---|
| Vaka dosyaları (Gelen Evrak) | Vaka dosyası |
| Şahıs arşivi | Kişiler (şüpheli ve tanıklar) |
| Daktilo | Yeni vaka kaydı |
| Mantar pano | İlişki panosu |
| Teleks şeridi | Zaman çizelgesi |
| Not defteri | Şüphe analizi |
| Radyo | Sesi aç / kapat |

Kişi, vaka ve delil için ekleme, listeleme, güncelleme ve silme arayüzden yapılır. Silmelerde onay istenir.

## 6. Kurulum

1. Projeyi PyCharm'da açın.
2. Kütüphaneleri kurun: `pip install -r kod/requirements.txt` (customtkinter, pillow).
3. `kod/main.py` dosyasını çalıştırın.
4. Giriş ekranına örnek sicil numarasını yazın: `D-1042` (Nur Kaya) ya da `D-0877` (Orhan Tekin).

Veri tabanı `kod/dedektif_burosu.db` dosyasıdır. Dosya yoksa ilk açılışta `veritabani.sql` ile örnek verilerle oluşturulur. Örnek verilere dönmek için dosyayı silip uygulamayı yeniden açmak yeterlidir.

## 7. Ekran görüntüleri

[ekran_goruntuleri.pdf](ekran_goruntuleri.pdf)

## 8. Kullanılan yapay zekâ araçları

| Araç | Kullanım |
|---|---|
| Claude (Anthropic) | `kod/gui/` arayüzü, `veritabani.sql` şeması ve sorgu metinlerinde destek, README, diyagram ve sunum; back end sınıflarında (`kod/modeller/`, `kod/veritabani.py`) kod yazdırılmadı, yalnızca kavram açıklaması ve hata yeri/nedeni alındı |
