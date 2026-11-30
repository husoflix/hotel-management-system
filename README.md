# Otel Rezervasyon Yönetim Sistemi

Bu projeyi üniversitedeki dönem ödevimiz kapsamında geliştirdik. Amacımız, bir otelde gerçekleştirilen temel işlemleri tek bir uygulama üzerinden yönetebilmeyi sağlamaktı.

Python ve SQLite kullanarak geliştirdiğimiz bu uygulama sayesinde misafir bilgilerini görüntüleyebilir, oda durumlarını kontrol edebilir, rezervasyon oluşturabilir ve ödeme kayıtlarını takip edebilirsiniz.

Uygulama terminal üzerinden çalışır ve işlemler menü aracılığıyla gerçekleştirilir.

## Projede Neler Yapılabilir?

Uygulamada bulunan temel işlemler şunlardır:

- **Odaları Görüntüleme:** Oteldeki odaları, oda tiplerini, fiyatlarını ve mevcut durumlarını görüntüleyebilirsiniz.
- **Misafirleri Görüntüleme:** Sisteme kayıtlı misafirlerin bilgilerine ulaşabilirsiniz.
- **Rezervasyonları Görüntüleme:** Mevcut rezervasyonları ve bunlara ait detayları inceleyebilirsiniz.
- **Rezervasyon Arama:** Misafir adına göre rezervasyon araması yapabilirsiniz.
- **Oda Müsaitliği Kontrolü:** Giriş ve çıkış tarihlerine, ayrıca kişi sayısına göre uygun odaları kontrol edebilirsiniz.
- **Misafir Ekleme:** Yeni misafirleri sisteme kaydedebilirsiniz.
- **Rezervasyon Oluşturma:** Misafir ve oda bilgilerini kullanarak yeni rezervasyon oluşturabilirsiniz.
- **Rezervasyon Güncelleme:** Mevcut rezervasyonların durumunu değiştirebilirsiniz.
- **Misafir Silme:** Gerekli koşullar sağlandığında misafir kayıtlarını silebilirsiniz.

## Veritabanı Yapısı

Verilerin saklanması için SQLite kullandık. SQLite tercih etmemizin nedeni, ayrıca bir veritabanı sunucusu kurmaya gerek kalmadan uygulamayla birlikte çalışabilmesidir.

Veritabanımız beş temel tablodan oluşmaktadır:

| Tablo | Açıklama |
|---|---|
| `Guests` | Misafirlerin ad, soyad ve iletişim bilgilerini tutar. |
| `RoomTypes` | Oda türlerini, fiyatlarını ve kapasite bilgilerini tutar. |
| `Rooms` | Oda numarası, kat ve oda durumlarını saklar. |
| `Reservations` | Rezervasyon tarihlerini ve misafir bilgilerini tutar. |
| `Payments` | Rezervasyonlara ait ödeme bilgilerini saklar. |

Bu tablolar arasında birincil anahtar (Primary Key) ve yabancı anahtar (Foreign Key) ilişkileri kullanılmıştır.

Veritabanı yapısını daha iyi incelemek isteyenler `docs` klasöründeki ER diyagramına göz atabilir.

## Proje Dosyaları

```text
hotel-management-system/
│
├── database/
│   ├── init_db.py
│   ├── schema.sql
│   ├── seed.sql
│   └── hotel.db
│
├── docs/
│   ├── er_diagram.md
│   └── flowchart.md
│
├── main.py
├── ER Diagram.png
└── README.md
```

## Nasıl Çalıştırılır?

Projeyi çalıştırabilmek için bilgisayarınızda Python 3.9 veya üzeri bir sürümün yüklü olması yeterlidir.

Terminal üzerinden aşağıdaki komutu çalıştırarak uygulamayı başlatabilirsiniz:

```bash
python3 main.py
```

Uygulama ilk çalıştırıldığında gerekli veritabanı ve tablolar oluşturulur. Ayrıca örnek kayıtlar veritabanına eklenir.

Kurulum tamamlandıktan sonra terminalde açılan menü üzerinden işlemlerinizi gerçekleştirebilirsiniz.

## Kullanılan Teknolojiler

- Python
- SQL
