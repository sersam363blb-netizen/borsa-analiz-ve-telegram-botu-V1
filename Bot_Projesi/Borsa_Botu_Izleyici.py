import sqlite3
import pandas as pd
import numpy as np
import requests
import requests
import yfinance as yf
import time
from datetime import datetime, timedelta
# import matplotlib.pyplot as plt
# import seaborn as sns

class BorsaBotuIzleyici:
    def __init__(self):
        self.connect=sqlite3.connect("borsa_kullanicilar.db")
        self.cursor=self.connect.cursor()
        self.TOKEN="" # kullanıcı bot tokeni buraya gelecek
    
    def borsa_botu_calistir(self):
        self.database_var_mi_kontrol()
        self.formasyonlari_ve_indikatorleri_yonet()

    def duzenleyici_loop(self):
        next_duzenleyici=datetime.now()
        duzenleyici_aralik=timedelta(minutes=1)
        while True:
            now= datetime.now()
            if now >=next_duzenleyici:
                self.borsa_botu_calistir()
                next_duzenleyici= now + duzenleyici_aralik
            time.sleep(1)

    def database_var_mi_kontrol(self):
        self.cursor.execute("CREATE TABLE IF NOT EXISTS borsa_kullanicilar (kullanici_ad TEXT, hisse_ad TEXT, toplam_hisse_sayisi REAL,telegram_id TEXT)")
        self.cursor.execute("CREATE TABLE IF NOT EXISTS indikator_formasyon_takip  (hisse_ad TEXT PRIMARY KEY, for_indi_Durumu TEXT,yirmigunlukMA TEXT,elligunlukMA TEXT,ikiyuzgunlukMA TEXT,genelMA TEXT,rsi TEXT,genelskor INTEGER, tarih TEXT)")
        self.connect.commit()

    def formasyonlari_ve_indikatorleri_yonet(self):
        self.aktif_formasyonlar()
        self.aktif_indikatorler()
        self.uyari_yontemleri()
        

    def aktif_formasyonlar(self):
        self.omuz_bas_omuz()
        self.ters_omuz_bas_omuz()
        self.fincan_kulp()
        self.ters_fincan_kulp()
        self.ikili_tepe()
        self.ikili_dip()
        self.yukselen_ucgen()
        self.alcalan_ucgen()
    
    def aktif_indikatorler(self):
        self.hareketli_ortalama()
        self.rsi()
        self.hacim()
        self.macd()
        self.super_trend()
    
    def omuz_bas_omuz(self):
        pass

    def ters_omuz_bas_omuz(self):
        pass

    def fincan_kulp(self):
        pass

    def ters_fincan_kulp(self):
        pass

    def ikili_tepe(self):
        pass

    def ikili_dip(self):
        pass
    
    def yukselen_ucgen(self):
        pass

    def alcalan_ucgen(self):
        pass

    def rsi(self):
        self.cursor.execute("SELECT hisse_ad FROM borsa_kullanicilar")
        hisseler = self.cursor.fetchall()
        for hisse_ad, in hisseler:
            try:
                t = yf.Ticker(hisse_ad)
                h = t.history(period="1y", interval="1d")
                if h.empty:
                    continue
                delta = h["Close"].diff()
                gain = delta.where(delta > 0, 0)
                loss = -delta.where(delta < 0, 0)
                avg_gain = gain.rolling(window=14).mean()
                avg_loss = loss.rolling(window=14).mean()
                rs = avg_gain / avg_loss
                rsi = 100 - (100 / (1 + rs))
                rsi_son = rsi.iloc[-1]
                if rsi_son > 70:
                    rsi_sonuc = "SAT"
                elif rsi_son < 30:
                    rsi_sonuc = "AL"
                else:
                    rsi_sonuc = "Nötr"
                self.cursor.execute("SELECT rsi, tarih FROM indikator_formasyon_takip WHERE hisse_ad=?",(hisse_ad,))
                kayit = self.cursor.fetchone()
                simdi = datetime.now()
                simdi_str = simdi.strftime("%Y-%m-%d %H:%M:%S")
                if kayit is None:
                    self.cursor.execute(
                        "INSERT INTO indikator_formasyon_takip (hisse_ad, rsi, tarih) VALUES (?, ?, ?)",
                        (hisse_ad, rsi_sonuc, simdi_str)
                    )
                    self.connect.commit()
                    continue
                eski_rsi, eski_tarih = kayit
                if eski_rsi == rsi_sonuc:
                    continue
                cooldown_suresi = 21600  # 6 saat (5 saat istersen 18000 yap)
                uyari_ver = False
                if eski_tarih:
                    eski_tarih_obj = datetime.strptime(eski_tarih, "%Y-%m-%d %H:%M:%S")
                    fark = (simdi - eski_tarih_obj).total_seconds()
                    if fark > cooldown_suresi and rsi_sonuc != "Nötr":
                        uyari_ver = True
                else:
                    uyari_ver = True
                if uyari_ver:
                    self.uyari_uret(hisse_ad, eski_rsi, rsi_sonuc, "RSI")
                self.cursor.execute(
                    "UPDATE indikator_formasyon_takip SET rsi=?, tarih=? WHERE hisse_ad=?",
                    (rsi_sonuc, simdi_str, hisse_ad)
                )

                self.connect.commit()

            except Exception:
                continue

    def hacim(self):
        pass

    def macd(self):
        pass

    def hareketli_ortalama(self):
        self.cursor.execute("SELECT hisse_ad FROM borsa_kullanicilar")
        for hisse_ad, in self.cursor.fetchall():
            t = yf.Ticker(hisse_ad)
            try:
                h = t.history(period="1y", interval="1d")
                #20 günlük hareketli ortalama yazdırma
                if h.empty:
                    continue
                h["20_gunluk_ortalama"] = h["Close"].rolling(window=20).mean()
                if h["Close"].iloc[-1] > h["20_gunluk_ortalama"].iloc[-1]:
                    yirmigunlukMA = "AL"
                else:
                    yirmigunlukMA = "SAT"
                #50 günlük hareketli ortalama yazdırma
                
                h["50_gunluk_ortalama"] = h["Close"].rolling(window=50).mean()
                if h["Close"].iloc[-1] > h["50_gunluk_ortalama"].iloc[-1]:    
                    elligunlukMa = "AL"
                else:
                    elligunlukMa = "SAT"
                #200 günlük hareketli ortalama yazdırma
                
                h["200_gunluk_ortalama"] = h["Close"].rolling(window=200).mean()
                if h["Close"].iloc[-1] > h["200_gunluk_ortalama"].iloc[-1]:
                    ikiyuzgunlukMA = "AL"
                else:
                    ikiyuzgunlukMA = "SAT"
                if yirmigunlukMA=="AL" and elligunlukMa=="AL" and ikiyuzgunlukMA=="AL":
                    yeni_sonuc="Güçlü AL sinyali"
                elif yirmigunlukMA=="SAT" and elligunlukMa=="AL" and ikiyuzgunlukMA=="AL"   :
                    yeni_sonuc="Al sinyali"
                elif yirmigunlukMA=="AL" and elligunlukMa=="SAT" and ikiyuzgunlukMA=="AL":
                    yeni_sonuc="Bekle sinyali"
                elif yirmigunlukMA=="SAT" and elligunlukMa=="SAT" and ikiyuzgunlukMA=="AL":
                    yeni_sonuc="Sat sinyali"
                elif yirmigunlukMA=="SAT" and elligunlukMa=="SAT" and ikiyuzgunlukMA=="SAT":
                    yeni_sonuc="Güçlü SAT sinyali"
                else:
                    yeni_sonuc="Kararsız sinyal"
                self.cursor.execute("SELECT sonuc FROM indikator_formasyon_takip WHERE hisse_ad=?",(hisse_ad,))
                eski_sonuc = self.cursor.fetchone()
                self.cursor.execute("SELECT tarih FROM indikator_formasyon_takip WHERE hisse_ad=?",(hisse_ad,))
                eski_tarih = self.cursor.fetchone()
                if eski_sonuc and eski_sonuc[0] != "NULL" and eski_sonuc[0] != yeni_sonuc:
                    if eski_tarih is not None:
                        eski_tarih_obj = datetime.strptime(eski_tarih[0], "%Y-%m-%d %H:%M:%S")
                        fark = (datetime.now() - eski_tarih_obj).total_seconds()
                        if fark > 21600:
                            calisilan_sinyal_turu = "Hareketli Ortalama"
                            self.uyari_uret(hisse_ad, eski_sonuc[0], yeni_sonuc, calisilan_sinyal_turu)
                    self.cursor.execute("UPDATE indikator_formasyon_takip SET yirmigunlukMA=?, elli_gunlukMA=?, ikiyuzgunlukMA=?, sonuc=?, tarih=? WHERE hisse_ad=?", (yirmigunlukMA, elligunlukMa, ikiyuzgunlukMA, yeni_sonuc, datetime.now().strftime("%Y-%m-%d %H:%M:%S"), hisse_ad))    
                elif eski_sonuc is None:
                    self.cursor.execute("INSERT INTO indikator_formasyon_takip (hisse_ad, yirmigunlukMA, elli_gunlukMA, ikiyuzgunlukMA, sonuc) VALUES (?, ?, ?, ?, ?)",(hisse_ad, yirmigunlukMA, elligunlukMa, ikiyuzgunlukMA, yeni_sonuc))
                self.connect.commit()
            except Exception:
                continue
        

    def super_trend(self):
        pass

    def genel_skor(self, hisse_ad):
        self.cursor.execute("SELECT rsi, genelMA FROM indikator_formasyon_takip WHERE hisse_ad=?",(hisse_ad,))
        sonuc = self.cursor.fetchone()
        if not sonuc:
            return 0
        rsi_sonuc, genelMA_sonuc = sonuc
        skor = 0
        if rsi_sonuc == "AL":
            skor += 1
        elif rsi_sonuc == "SAT":
            skor -= 1
        if genelMA_sonuc == "Güçlü AL sinyali":
            skor += 2
        elif genelMA_sonuc == "Al sinyali":
            skor += 1
        elif genelMA_sonuc == "Sat sinyali":
            skor -= 1
        elif genelMA_sonuc == "Güçlü SAT sinyali":
            skor -= 2
        self.cursor.execute("UPDATE indikator_formasyon_takip SET genelskor=? WHERE hisse_ad=?",(skor, hisse_ad))
        self.connect.commit()
        return skor
    
    def telegram_mesaj_gonder(self, hisse_ad, mesaj):
        if not self.TOKEN:
            return  # token yoksa gönderme

        self.cursor.execute("""SELECT DISTINCT telegram_id FROM borsa_kullanicilar WHERE hisse_ad=? AND telegram_id IS NOT NULL""", (hisse_ad,))
        chatler = self.cursor.fetchall()
        if not chatler:
            return
        url = f"https://api.telegram.org/bot{self.TOKEN}/sendMessage"
        for chat_id, in chatler:
            try:
                requests.post(url, data={"chat_id": chat_id,"text": mesaj})
            except Exception as e:
                print("Telegram hata:", e)

    def uyari_uret(self, hisse_ad, eski_sonuc, yeni_sonuc, calisilan_sinyal_turu):
        skor = self.genel_skor(hisse_ad)
        suan = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        mesaj = f"""{hisse_ad}
{calisilan_sinyal_turu}: {yeni_sonuc}
GENEL SKOR: {skor}
Tarih: {suan}"""
        print(mesaj)
        self.telegram_mesaj_gonder(hisse_ad, mesaj)

    def uyari_yontemleri(self):
        pass
    
if  __name__=="__main__":
    bot=BorsaBotuIzleyici()
    bot.duzenleyici_loop()
