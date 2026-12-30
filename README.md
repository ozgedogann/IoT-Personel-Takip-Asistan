#  IoT Personel Takip Asistanı

Bu proje, staj kapsamında geliştirilmiş bir **IoT / RTLS (Gerçek Zamanlı Konum Sistemi) Personel Takip ve Analiz** uygulamasıdır. Saatlik olarak kaydedilen konum verilerini (`.parquet`) ilişkisel veritabanındaki (`SQLite`) personel ve lokasyon bilgileriyle birleştirerek kullanıcı dostu bir web arayüzü ve soru-cevap asistanı sunar.

##  Özellikler

- **Tarih ve Saat Bazlı Veri Süzme:** Seçilen tarih ve saat dilimine ait zenginleştirilmiş RTLS (`.parquet`) hareket verilerini dinamik olarak okur.
- **Veri Birleştirme (ETL):** Hareket verilerini SQLite veritabanındaki `Personnel` ve `Location` tablolarıyla birleştirerek okunabilir bir özet tablo oluşturur.
- **Akıllı Sohbet Asistanı:** Yüklenen veri seti üzerinden Türkçe doğal dil sorgularını yanıtlar:
  - Sahadaki toplam aktif personel sayısı (*"Sahada kaç kişi var?"*)
  - En yoğun/kalabalık lokasyonlar (*"En kalabalık yer neresi?"*)
  - IoT cihaz batarya takibi (*"Bataryası düşük olan var mı?"*)
  - Rol bazlı sayım (*"Kaç operatör/formen var?"*)
  - İsim bazlı anlık konum ve zaman sorgulama (*"Ahmet nerede?"*)

##  Kullanılan Teknolojiler

- **Python**
- **Streamlit** (Web arayüzü ve sohbet bileşeni)
- **Pandas & PyArrow** (Veri işleme ve Parquet okuma)
- **SQLite** (Personel, departman ve lokasyon veritabanı)

##  Proje Yapısı

- `arayuz.py`: Streamlit tabanlı ana uygulama ve sohbet asistanı.
- `veritabani_kur.py`: Örnek `shipyard.db` SQLite veritabanını ve tabloları (`Personnel`, `Department`, `Location`) oluşturan kurulum betiği.

*(Not: Veri gizliliği ve dosya boyutu nedeniyle ham `data/` klasörü depoya dahil edilmemiştir.)*

##  Kurulum ve Çalıştırma

1. Gerekli kütüphaneleri yükleyin:
   ```bash
   pip install streamlit pandas pyarrow
