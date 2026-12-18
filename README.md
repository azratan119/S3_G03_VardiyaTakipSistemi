# Vardiya Takip Sistemi

**MBP 207 Görsel Programlama — Dönem Sonu Projesi**

## Amaç
Küçük/orta işletmelerde çalışanların haftalık vardiyalarını planlamak. Vardiya saatleri
açılır listelerden seçilir; haftalık tablo oluşturulur, kaydedilir, önceki haftadan
kopyalanır ve CSV olarak dışa aktarılır. Haftalık 45 saati aşan çalışanlar için uyarı verilir.

## Grup üyeleri ve görev dağılımı
| Üye (ad–soyad, section)       | GitHub kullanıcı adı | Sorumlu olduğu dosyalar |
|-------------------------------|----------------------|--------------|
| Azra Tan 3.section            | azratan119           | `modeller.py` |
| Mefkure Azra Tolan 3. section | azratolan            | `servis.py`  |

GitHub depo bağlantısı: https://github.com/azratan119/S3_G03_VardiyaTakipSistemi

## Teknolojiler
- Python 3.10+
- GUI: **CustomTkinter**
- Veri tabanı: **SQLite** (`vardiya.db`, ilk çalıştırmada otomatik oluşur)

## Kurulum ve çalıştırma
1. PyCharm'da `kod/` klasörünü açın.
2. `pip install -r requirements.txt`
3. `main.py` dosyasını çalıştırın.

(Linux'ta `python3-tk` paketi gerekebilir.)

## Katmanlar
| Katman | Dosyalar |
|---|---|
| GUI | `gui_ana.py`, `gui_plan.py`, `gui_calisanlar.py`, `gui_vardiyalar.py`, `gui_departmanlar.py`, `gui_ortak.py` |
| İş mantığı | `modeller.py`, `servis.py` |
| Veri tabanı | `veritabani.py` (tüm SQL burada) |

## Özellikler
- **Haftalık Plan:** çalışan × gün tablosu; her hücrede vardiya seçimi; hafta gezintisi; kaydet,
  önceki haftadan kopyala, haftayı temizle, CSV aktar; kişi başı haftalık toplam saat.
- **Vardiya Tipleri:** ad + başlangıç/bitiş saatini açılır listelerle seç (ekle/güncelle/sil). Gece taşan vardiyalar desteklenir (16:00-00:00 = 8 sa).
- **Çalışanlar** ve **Departmanlar:** tam CRUD.


## Veri tabanı
4 tablo: `departmanlar`, `calisanlar`, `vardiya_tipleri`, `atamalar`
(`calisanlar.departman_id → departmanlar`, `atamalar.calisan_id → calisanlar`,
`atamalar.vardiya_tipi_id → vardiya_tipleri`). Ayrıntı: `veritabani.sql`.

## Yapay Zekâ Kullanım Beyanı

Bu projede yapay zekâ (YZ) araçları, ders yönergesindeki kurallara uygun olarak aşağıdaki şekilde kullanılmıştır.

| Katman | YZ kullanımı | Açıklama |
|---|---|---|
| Arayüz (GUI) — `gui_*.py` | Kullanıldı | Pencere yerleşimi, widget'lar ve arayüz kodunun hazırlanmasında YZ'den yararlanıldı. |
| Python OOP iş mantığı — `modeller.py`, `servis.py` | **Kullanılmadı** | Sınıflar, metotlar, kalıtım, veri doğrulama ve iş kuralları tamamen grup üyeleri tarafından yazıldı. Bu dosyalarda kod üretimi, kod tamamlama (Copilot dahil) ve hata ayıklama için YZ kullanılmadı. |
| Veri tabanı — `veritabani.py` | Destek alındı | YZ'den şu konularda yardım alındı: [örn. tablo şeması ve yabancı anahtar kısıtları, `ON CONFLICT` sorgusu, SQL sözdizimi hataları]. |
| Dokümantasyon | Kullanıldı | UML sınıf diyagramı, proje sunumu ve README metninin hazırlanmasında YZ'den yararlanıldı. İçerikler kodla karşılaştırılarak kontrol edildi. |

Kullanılan araç: Claude Opus 5.5