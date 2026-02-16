import sqlite3
import time
from datetime import datetime, timedelta
import yfinance as yf

class borsabotuduzenleyici:
    def __init__(self):
        self.connect=sqlite3.connect("borsa_kullanicilar.db")
        self.cursor=self.connect.cursor()

    def run_duzenleyici(self):
        print("Düzenleyici çalıştı", datetime.now())
        self.borsa_kullanicilar_db_duzenleme()
        self.borsa_kullanicilar_durum_takibi()
        self.istekteki_hisselerin_fiyat_takibi()

    def duzenleyici_loop(self):
        next_duzenleyici=datetime.now()
        duzenleyici_aralik=timedelta(minutes=1)
        while True:
            now= datetime.now()
            if now >=next_duzenleyici:
                self.run_duzenleyici()
                self.borsa_kullanicilar_db_duzenleme()
                self.borsa_kullanicilar_durum_takibi()
                self.istekteki_hisselerin_fiyat_takibi()
                next_duzenleyici= now + duzenleyici_aralik
            time.sleep(1)
    
    def kullanici_database_var_mi(self):
        self.cursor.execute("CREATE TABLE IF NOT EXISTS borsa_kullanicilar (kullanici_ad TEXT, hisse_ad TEXT, toplam_hisse_sayisi REAL,telegram_id TEXT)")
        self.cursor.execute("CREATE TABLE IF NOT EXISTS borsa_kullanici_islem_gecmisi (kullanici_ad TEXT, hisse_ad TEXT, hisse_sayisi REAL, islem_turu TEXT, islem_tarihi TEXT, islem_fiyati REAL)")
        self.cursor.execute("CREATE TABLE IF NOT EXISTS borsa_kullanicilar_durum_takibi (kullanici_ad TEXT, hisse_ad TEXT, toplam_hisse_sayisi REAL, anlik_degeri REAL, genel_bakiye REAL, sonuc_sozel TEXT, sonucsayisal REAL)")
        self.cursor.execute("CREATE TABLE IF NOT EXISTS istekteki_hisseler_listesi (kullanici_ad TEXT, istekteki_hisse_ad TEXT, hedef_fiyat REAL)")
        self.cursor.execute("CREATE TABLE IF NOT EXISTS istekteki_hisselerin_fiyat_takibi ( kullanici_ad TEXT, tarih TEXT,istekteki_hisse_ad TEXT, hisse_degeri REAL, saatlik_acilis REAL, saatlik_kapanis REAL, saatlik_yuksek REAL, saatlik_dusuk REAL, volume REAL)")
        self.connect.commit()
    
    def borsa_kullanicilar_db_duzenleme(self):
        self.borsa_kullanicilarda_tum_kullanici_ve_hisseleri_ekle()
        self.borsa_kullanicilarda_toplam_hesapla()
        self.borsa_kullanicilara_toplamlari_yaz()

    def borsa_kullanicilarda_tum_kullanici_ve_hisseleri_ekle(self):
        self.cursor.execute("SELECT DISTINCT ig.kullanici_ad, ig.hisse_ad FROM borsa_kullanici_islem_gecmisi ig LEFT JOIN borsa_kullanicilar k ON k.kullanici_ad = ig.kullanici_ad AND k.hisse_ad = ig.hisse_ad WHERE k.kullanici_ad IS NULL")
        eksikler = self.cursor.fetchall()
        if not eksikler:
            print("Eksik kayıt yok.")
            return 0
        self.cursor.executemany("""INSERT INTO borsa_kullanicilar (kullanici_ad, hisse_ad, toplam_hisse_sayisi) VALUES (?, ?, 0)""", eksikler)
        self.connect.commit()
        print(f"{len(eksikler)} yeni kayıt eklendi.")
        return len(eksikler)

    def borsa_kullanicilarda_toplam_hesapla(self):
        self.cursor.execute("""SELECT kullanici_ad, hisse_ad, hisse_sayisi, islem_turu FROM borsa_kullanici_islem_gecmisi""")
        islemler = self.cursor.fetchall()
        toplamlar = {}
        for kullanici_ad, hisse_ad, hisse_sayisi, islem_turu in islemler:
            key = (kullanici_ad, hisse_ad)
            if key not in toplamlar:
                toplamlar[key] = 0
            if islem_turu == "ALIS":
                toplamlar[key] += hisse_sayisi
            elif islem_turu == "SATIS":
                toplamlar[key] -= hisse_sayisi
        return toplamlar

    def borsa_kullanicilara_toplamlari_yaz(self):
        toplamlar = self.borsa_kullanicilarda_toplam_hesapla()
        for (kullanici_ad, hisse_ad), toplam in toplamlar.items():
            self.cursor.execute("""UPDATE borsa_kullanicilar SET toplam_hisse_sayisi = ? WHERE kullanici_ad = ? AND hisse_ad = ?""", (toplam, kullanici_ad, hisse_ad))
        self.connect.commit()

    def borsa_kullanicilar_durum_takibi(self):
        #kullanici_ad TEXT, hisse_ad TEXT, toplam_hisse_sayisi REAL, anlik_degeri REAL, genel_bakiye REAL, sonuc_sozel TEXT, sonucsayisal REAL
        self.borsa_kul_durum_takibi_tum_kullanici_ve_hisseleri_ekle()
        self.borsa_kullanicilarda_toplam_hesapla()
        self.borsa_kul_durum_takibi_toplamlari_yaz()
        self.anlik_deger_hesapla()

    def borsa_kul_durum_takibi_tum_kullanici_ve_hisseleri_ekle(self):
        self.cursor.execute("SELECT DISTINCT ig.kullanici_ad, ig.hisse_ad FROM borsa_kullanici_islem_gecmisi ig LEFT JOIN borsa_kullanicilar_durum_takibi k ON k.kullanici_ad = ig.kullanici_ad AND k.hisse_ad = ig.hisse_ad WHERE k.kullanici_ad IS NULL")
        eksikler = self.cursor.fetchall()
        if not eksikler:
            print("Eksik kayıt yok.")
            return 0
        self.cursor.executemany("""INSERT INTO borsa_kullanicilar_durum_takibi (kullanici_ad, hisse_ad, toplam_hisse_sayisi) VALUES (?, ?, 0)""", eksikler)
        self.connect.commit()
        print(f"{len(eksikler)} yeni kayıt eklendi.")
        return len(eksikler)

    def borsa_kul_durum_takibi_toplamlari_yaz(self):
        toplamlar = self.borsa_kullanicilarda_toplam_hesapla()
        for (kullanici_ad, hisse_ad), toplam in toplamlar.items():
            self.cursor.execute("UPDATE borsa_kullanicilar_durum_takibi SET toplam_hisse_sayisi = ? WHERE kullanici_ad = ? AND hisse_ad = ?", (toplam, kullanici_ad, hisse_ad))
        self.connect.commit()
    
    def anlik_deger_hesapla(self):
        self.cursor.execute("SELECT kullanici_ad, hisse_ad, toplam_hisse_sayisi FROM borsa_kullanicilar")
        portfoy = self.cursor.fetchall()
        if not portfoy:
            print("Portföy boş.")
            return
        for kullanici_ad, hisse_ad, toplam in portfoy:
            if toplam == 0:
                continue
            fiyat = self.fiyat_getir(hisse_ad)
            if fiyat is None:
                print(f"{hisse_ad} fiyatı alınamadı.")
                continue
            self.durum_takibine_yaz(kullanici_ad, hisse_ad, toplam, fiyat)
        print("Anlık değer güncellendi.")

    def fiyat_getir(self, ticker: str):
        t = yf.Ticker(ticker)
        try:
            h = t.history(period="1d", interval="1m")
            if not h.empty:
                return float(h["Close"].iloc[-1])
        except Exception:
            pass
        return None

    def portfoy_satirlarini_getir(self, kullanici_ad: str):
        self.cursor.execute("SELECT kullanici_ad, hisse_ad, toplam_hisse_sayisi FROM borsa_kullanicilar WHERE kullanici_ad=?", (kullanici_ad,))
        rows = self.cursor.fetchall()
        return rows

    def durum_takibine_yaz(self, kullanici_ad: str, hisse_ad: str, toplam: float, fiyat: float):
        genel_bakiye = toplam * fiyat
        self.cursor.execute("UPDATE borsa_kullanicilar_durum_takibi SET toplam_hisse_sayisi=?, anlik_degeri=?, genel_bakiye=?, sonuc_sozel=?, sonucsayisal=? WHERE kullanici_ad=? AND hisse_ad=?", 
                            (toplam, fiyat, genel_bakiye, "Güncellendi", genel_bakiye, kullanici_ad, hisse_ad))
        if self.cursor.rowcount == 0:
            self.cursor.execute("INSERT INTO borsa_kullanicilar_durum_takibi (kullanici_ad, hisse_ad, toplam_hisse_sayisi, anlik_degeri, genel_bakiye, sonuc_sozel, sonucsayisal) VALUES (?, ?, ?, ?, ?, ?, ?)", 
                                (kullanici_ad, hisse_ad, toplam, fiyat, genel_bakiye, "İlk kayıt",genel_bakiye))
        self.connect.commit()
        return genel_bakiye
    
    def istekteki_hisselerin_fiyat_takibi(self):
        self.cursor.execute("SELECT kullanici_ad, istekteki_hisse_ad FROM istekteki_hisseler_listesi")
        hisseler = self.cursor.fetchall()
        for kullanici_ad, hisse in hisseler:
            t = yf.Ticker(hisse)
            try:
                h = t.history(period="1d", interval="1m")
                if h.empty:
                    continue
                son = h.iloc[-1]
                self.cursor.execute("""INSERT INTO istekteki_hisselerin_fiyat_takibi (kullanici_ad, tarih, istekteki_hisse_ad, hisse_degeri, saatlik_acilis, saatlik_kapanis, saatlik_yuksek, saatlik_dusuk, volume) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)""", (kullanici_ad,datetime.now().isoformat(),hisse,float(son["Close"]),float(son["Open"]),float(son["Close"]),float(son["High"]),float(son["Low"]),float(son["Volume"])))
            except Exception:
                continue
        self.connect.commit()
        
    def istekteki_hisselere_tum_kullanici_ve_hisseleri_ekle(self):
        self.cursor.execute("SELECT DISTINCT ig.kullanici_ad, ig.istekteki_hisse_ad FROM istekteki_hisseler_listesi ig LEFT JOIN istekteki_hisselerin_fiyat_takibi k ON k.kullanici_ad = ig.kullanici_ad AND k.istekteki_hisse_ad = ig.istekteki_hisse_ad WHERE k.kullanici_ad IS NULL")
        eksikler = self.cursor.fetchall()
        if not eksikler:
            print("Eksik kayıt yok.")
            return 0
        self.cursor.executemany("""INSERT INTO istekteki_hisselerin_fiyat_takibi (kullanici_ad, istekteki_hisse_ad) VALUES (?, ?)""", eksikler)
        self.connect.commit()
        print(f"{len(eksikler)} yeni kayıt eklendi.")
        return len(eksikler)
    




if  __name__=="__main__":
    bot=borsabotuduzenleyici()
    bot.borsa_kullanicilar_db_duzenleme()
    bot.borsa_kullanicilar_durum_takibi()
    bot.istekteki_hisselerin_fiyat_takibi()
    bot.duzenleyici_loop()
