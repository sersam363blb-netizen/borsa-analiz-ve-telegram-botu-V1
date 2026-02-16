Proje Mimarisi

Sistem 4 ana bileşenden oluşur:

1️⃣ İzleyici (Analiz Motoru)

Teknik analiz işlemlerini yürütür.

Özellikler:

Günlük veri üzerinden analiz (yfinance)
20 / 50 / 200 Günlük Hareketli Ortalama
RSI (14)
MA kombinasyonuna göre sinyal üretimi
RSI aşırı alım / aşırı satım kontrolü
Genel skor hesaplama sistemi
Sinyal değişim takibi
6 saat cooldown mekanizması
Telegram bildirim gönderimi
Uyarı geçmişi kaydı

2️⃣ Düzenleyici (Arka Plan Veri Güncelleyici)

Periyodik olarak çalışır.

Görevleri:

İşlem geçmişine göre toplam hisse hesaplama
Portföy tablosunu güncelleme
Anlık fiyat çekme
Portföy değer hesaplama
İzleme listesindeki hisselerin fiyat geçmişini kaydetme
Zamanlayıcı mantığı ile sürekli çalışacak şekilde tasarlanmıştır.

3️⃣ CLI Kullanıcı Arayüzü

Komut satırı üzerinden kullanıcı etkileşimi sağlar.
Kullanıcı işlemleri:
Hisse alış / satış
Portföy görüntüleme (genel / detaylı)
İşlem geçmişi
Geçmiş işlem silme
İzleme listesi oluşturma
Son 10 uyarıyı görüntüleme
Hisse haberlerini çekme
Telegram ID kaydetme (bildirim için)

4️⃣ Merkezi Modüler Sistem

Borsa botu tek başına değil, daha büyük bir sistemin parçasıdır.
Merkezi sistem üzerinden:
Borsa Analiz Botu
Vücut Kilo Takip Sistemi
Ev Kontrol Sistemi
tek bir kullanıcı girişi ile yönetilebilir.
Bu yapı modüler yazılım mimarisi prensiplerine göre tasarlanmıştır.

🧠 Analiz Mantığı
Hareketli Ortalama (MA)

20 / 50 / 200 günlük ortalamalar hesaplanır.
MA kombinasyonuna göre:
Güçlü AL
AL
Bekle
SAT
Güçlü SAT
üretimi yapılır.

RSI (14)

RSI > 70 → SAT
RSI < 30 → AL
Diğer durum → Nötr
Genel Skor Sistemi
Skor hesaplama:
RSI AL → +1
RSI SAT → -1
Güçlü AL → +2
AL → +1
SAT → -1
Güçlü SAT → -2
Toplam skor kullanıcıya bildirimle gönderilir.

Örnek:

THYAO
RSI: AL
Hareketli Ortalama: Güçlü AL
GENEL SKOR: +3
Tarih: 2026-02-17 14:32

🔔 Telegram Entegrasyonu

Telegram Bot API kullanılır.
Her kullanıcı kendi telegram_id bilgisini kaydedebilir.
Sinyal değiştiğinde:
Genel skor hesaplanır
Mesaj oluşturulur
Telegram’a gönderilir
Uyarı geçmişine kaydedilir
Token güvenliği kullanıcıya bırakılmıştır.

🗄️ Veritabanı Yapısı (SQLite)

Temel tablolar:

borsa_kullanicilar
borsa_kullanici_islem_gecmisi
borsa_kullanicilar_durum_takibi
istekteki_hisseler_listesi
indikator_formasyon_takip
uyari_gecmisi

Çok kullanıcılı tasarlanmıştır.

⚙️ Kullanılan Teknolojiler

Python
SQLite
yfinance
requests
datetime

CLI mimarisi

Telegram Bot API

🧩 Teknik Özellikler

OOP yapısı
Modüler mimari
Cooldown mekanizması
Sinyal değişim tabanlı uyarı
Veritabanı bütünlüğü
Çok kullanıcılı yapı
Zamanlayıcı loop sistemi

🎯 Projenin Amacı

Teknik analiz algoritmalarını uygulamak
Gerçek zamanlı portföy takibi yapmak
Çok kullanıcılı sistem tasarlamak
Telegram API entegrasyonu gerçekleştirmek
Modüler CLI sistem mimarisi geliştirmek

⚠️ Not
Bu sistem yatırım tavsiyesi değildir.
Eğitim ve portföy amaçlı geliştirilmiştir.

Bu sistem yatırım tavsiyesi değildir.
Eğitim ve portföy amaçlı geliştirilmiştir.
